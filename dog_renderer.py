"""
dog_renderer.py — 1920x1080 Renderer for FACTS ABOUT DOGS (Dog Breed 101 Long-Form).

Mirrors the proven Forgotten Cities pipeline standards, adapted for dogs:
- >=30 unique photos per video (Wikipedia/Wikimedia first, editorial fallback)
- >=10 video clips per video (Wikimedia Commons / Internet Archive, offline fallback)
- 12 synced chapters -> ~48 visual beats locked to spoken sentence ends ("بدون decalage")
- Full-bleed dog photography with Ken Burns motion; video clips full-bleed every 3rd beat
- Kinetic captions synced to edge-tts WordBoundary timestamps
- High-CTR 1280x720 thumbnail in the cat-channel winning style:
  giant breed name + "101" + "WATCH BEFORE YOU BUY" pill (e.g. "LABRADOR 101")
- Versus episodes get a split A/B thumbnail with a VS badge

Set DOG_MEDIA_OFFLINE=1 to skip all network fetches (fast local QA / tests);
the editorial fallback plates/clips then fill the video deterministically.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from forgotten_cities_renderer import (
    _archive_org_video_urls,
    _download_image,
    _fit_cover_cv,
    _ken_burns_crop,
    _load_video_clip_frames,
    _trim_and_verify_video_clip,
    _wikimedia_search_urls,
    _wikimedia_video_search_urls,
    _wikipedia_images_for_title,
    wrap_text,
)
from map_geometry_v22 import BASE_DIR, FONT_ANTON, FONT_BLACK, FONT_BOLD, FONT_MONO, get_font

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

_LAST_DOG_FETCH_STATS: Dict[str, Any] = {
    "real_count": 0,
    "total_count": 0,
    "real_video_count": 0,
    "total_video_count": 0,
    "sources": [],
    "video_sources": [],
}

_ACCENTS = [
    (0, 191, 166),    # teal (analytics-bar green of the reference screenshot)
    (255, 122, 26),   # warm orange
    (246, 191, 58),   # amber
    (64, 164, 255),   # sky
    (255, 77, 109),   # coral
]

_FONT_MAP = {"mono": FONT_MONO, "display": FONT_ANTON, "sans": FONT_BLACK, "body": FONT_BOLD}


def _load_font(kind: str, size: int):
    return get_font(_FONT_MAP.get(kind, FONT_BOLD), size)


def get_last_dog_fetch_stats() -> Dict[str, Any]:
    return dict(_LAST_DOG_FETCH_STATS)


def _accent_for(episode: Dict[str, Any], montage_template: Optional[Dict[str, Any]] = None) -> Tuple[int, int, int]:
    if montage_template and montage_template.get("accent_rgb"):
        return tuple(montage_template["accent_rgb"])  # type: ignore[return-value]
    h = sum(ord(c) * (i + 3) for i, c in enumerate(episode.get("episode_id") or episode.get("id", "")))
    return _ACCENTS[h % len(_ACCENTS)]


def _media_offline() -> bool:
    return os.environ.get("DOG_MEDIA_OFFLINE", "").strip().lower() in {"1", "true", "yes", "on"}


def _episode_breeds(episode: Dict[str, Any]) -> List[Dict[str, Any]]:
    breeds = [episode]
    if episode.get("rival"):
        breeds.append(episode["rival"])
    return breeds


def _draw_paw(d: ImageDraw.ImageDraw, cx: int, cy: int, s: int, fill) -> None:
    """Simple paw print: one pad + four toes."""
    d.ellipse((cx - s // 2, cy - s // 4, cx + s // 2, cy + s // 2), fill=fill)
    for dx, dy in ((-s, -s // 2), (-s // 3, -s), (s // 3, -s), (s, -s // 2)):
        r = max(4, s // 3)
        d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=fill)


def _build_fallback_plate(episode: Dict[str, Any], idx: int, size: Tuple[int, int] = (1600, 900)) -> Image.Image:
    """Warm editorial placeholder plate (offline/test use only; real photos preferred)."""
    w, h = size
    acc = _accent_for(episode)
    base = (18 + (idx * 13) % 40, 22, 30)
    im = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, w, 80):
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 10), width=1)
    for y in range(0, h, 80):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 10), width=1)
    # faint paw trail
    for k in range(7):
        px = 120 + k * 210
        py = h - 180 - (k % 2) * 70
        _draw_paw(d, px, py, 34, (*acc, 70))
    d.rectangle((48, 48, w - 48, h - 48), outline=(*acc, 220), width=3)
    f1 = _load_font("mono", 28)
    f2 = _load_font("display", 72)
    short = (episode.get("short_name") or episode.get("name", "DOG")).upper()
    d.text((88, 92), f"DOG PLATE // {idx + 1:02d}  •  {short}", font=f1, fill=(*acc, 255))
    d.text((88, h // 2 - 50), short, font=f2, fill=(248, 244, 236, 255))
    d.text((88, h // 2 + 60), "FACTS ABOUT DOGS — BREED 101", font=f1, fill=(200, 205, 215, 255))
    _draw_paw(d, w - 170, h - 170, 62, (*acc, 235))
    return im


def _build_offline_clip(episode: Dict[str, Any], idx: int, out_mp4: str, dur: float = 2.0, fps: int = 12) -> str:
    W, H = 640, 360
    n = max(24, int(round(dur * fps)))
    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = np.zeros((H, W, 3), dtype=np.uint8)
    base[:, :] = (24, 30 + (idx * 7) % 26, 22)
    for f in range(n):
        fr = base.copy()
        cx = int((W * 0.15) + (W * 0.7) * (f / float(n)))
        cv2.circle(fr, (cx, H // 2), 26, (166, 191, 0), -1)
        cv2.line(fr, (40, H - 60), (W - 40, H - 60), (230, 230, 220), 2)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    return out_mp4


def fetch_dog_archive_plates(
    episode: Dict[str, Any],
    cache_dir: Optional[str] = None,
    target_count: int = 34,
) -> List[Image.Image]:
    """Fetch >=30 unique real dog photos (breed portraits, puppies, action shots)."""
    global _LAST_DOG_FETCH_STATS
    target_count = max(30, int(target_count))
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)

    plates: List[Image.Image] = []
    sources: List[str] = []
    real_count = 0

    if cache_dir:
        for i in range(target_count + 10):
            cp = os.path.join(cache_dir, f"dog_plate_{i:02d}.jpg")
            if os.path.exists(cp):
                try:
                    plates.append(Image.open(cp).convert("RGB"))
                    sources.append(f"cache:{cp}")
                    real_count += 1
                except Exception:
                    pass
        if len(plates) >= 30:
            _LAST_DOG_FETCH_STATS.update(real_count=real_count, total_count=len(plates), sources=sources)
            return plates

    candidate_urls: List[str] = []
    if not _media_offline():
        for breed in _episode_breeds(episode):
            for title in breed.get("wikipedia_titles", []):
                candidate_urls.extend(_wikipedia_images_for_title(title, limit=18))
        queries: List[str] = []
        for breed in _episode_breeds(episode):
            queries.extend(breed.get("wikimedia_queries", []))
        queries += ["dog portrait studio", "happy dog running field", "puppy playing grass"]
        for q in queries:
            if len(candidate_urls) >= target_count + 24:
                break
            for u in _wikimedia_search_urls(q, limit=12):
                if u not in candidate_urls:
                    candidate_urls.append(u)

    plates, sources, real_count = [], [], 0
    seen_hashes: set[str] = set()
    for u in candidate_urls:
        if len(plates) >= target_count:
            break
        im = _download_image(u)
        if im is None:
            continue
        sig = hashlib.md5(im.resize((24, 24)).tobytes()).hexdigest()
        if sig in seen_hashes:
            continue
        seen_hashes.add(sig)
        if cache_dir:
            cp = os.path.join(cache_dir, f"dog_plate_{len(plates):02d}.jpg")
            try:
                im.save(cp, quality=90)
            except Exception:
                pass
        plates.append(im)
        sources.append(u)
        real_count += 1

    while len(plates) < 30:
        idx = len(plates)
        plates.append(_build_fallback_plate(episode, idx))
        sources.append("fallback")

    _LAST_DOG_FETCH_STATS.update(real_count=real_count, total_count=len(plates), sources=sources)
    return plates


def fetch_dog_video_clips(
    episode: Dict[str, Any],
    cache_dir: Optional[str] = None,
    target_count: int = 12,
) -> List[str]:
    """Fetch >=10 unique real dog video clips (Wikimedia/Archive.org, offline fallback)."""
    global _LAST_DOG_FETCH_STATS
    target_count = max(10, int(target_count))
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)

    clips: List[str] = []
    v_sources: List[str] = []
    real_v_count = 0

    if cache_dir:
        for i in range(target_count + 8):
            vp = os.path.join(cache_dir, f"dog_clip_{i:02d}.mp4")
            if os.path.exists(vp) and os.path.getsize(vp) > 35_000:
                clips.append(vp)
                v_sources.append(f"cache:{vp}")
                real_v_count += 1
        if len(clips) >= 10:
            _LAST_DOG_FETCH_STATS.update(real_video_count=real_v_count, total_video_count=len(clips), video_sources=v_sources)
            return clips

    candidate_urls: List[str] = []
    if not _media_offline():
        video_queries: List[str] = []
        for breed in _episode_breeds(episode):
            video_queries.extend(breed.get("video_queries", []))
            video_queries.append(f"{breed['name']} dog")
        video_queries += ["dog playing fetch", "puppy playing grass", "dog running field slow motion"]
        for vq in video_queries:
            if len(candidate_urls) >= target_count + 16:
                break
            for u in _wikimedia_video_search_urls(vq, limit=6):
                if u not in candidate_urls:
                    candidate_urls.append(u)
        if len(candidate_urls) < target_count + 4:
            for aq in ("dog playing", "puppy training"):
                for u in _archive_org_video_urls(aq, limit=4):
                    if u not in candidate_urls:
                        candidate_urls.append(u)

    seen_urls: set[str] = set()
    for u in candidate_urls:
        if len(clips) >= target_count:
            break
        if u in seen_urls:
            continue
        seen_urls.add(u)
        out_p = os.path.join(cache_dir or "/tmp", f"dog_clip_{len(clips):02d}.mp4")
        if _trim_and_verify_video_clip(u, out_p, max_sec=12.0):
            clips.append(out_p)
            v_sources.append(u)
            real_v_count += 1

    while len(clips) < 10:
        idx = len(clips)
        out_p = os.path.join(cache_dir or "/tmp", f"dog_clip_fb_{idx:02d}.mp4")
        if not os.path.exists(out_p):
            _build_offline_clip(episode, idx, out_p)
        clips.append(out_p)
        v_sources.append("fallback_offline")

    _LAST_DOG_FETCH_STATS.update(real_video_count=real_v_count, total_video_count=len(clips), video_sources=v_sources)
    return clips


def compute_dog_beat_schedule(
    act_spans: List[Dict[str, Any]],
    words: List[Dict[str, Any]],
    plates_count: int,
    total_dur: float,
    video_clips_count: int = 10,
) -> List[Dict[str, Any]]:
    """~4 sub-beats per chapter locked to spoken sentence ends, cycling all photos/clips."""
    n_plates = max(1, plates_count)
    n_clips = max(0, video_clips_count)
    beats: List[Dict[str, Any]] = []
    plate_cursor = 0
    clip_cursor = 0

    for idx_act, sp in enumerate(act_spans):
        t0 = float(sp["start"])
        t1 = float(sp["end"])
        dur = max(0.5, t1 - t0)
        if dur >= 75.0:
            sub_count = 5
        elif dur >= 45.0:
            sub_count = 4
        elif dur >= 22.0:
            sub_count = 3
        elif dur >= 10.0:
            sub_count = 2
        else:
            sub_count = 1

        act_words = [w for w in words if t0 - 0.05 <= float(w.get("start", 0.0)) < t1]
        sentence_ends = [
            float(w["end"])
            for w in act_words
            if str(w.get("word", "")).rstrip().endswith((".", "!", "?"))
        ]

        splits = [t0]
        if sub_count > 1 and sentence_ends:
            for k in range(1, sub_count):
                target = t0 + dur * (k / sub_count)
                best = min(sentence_ends, key=lambda x: abs(x - target))
                if best > splits[-1] + 1.8 and best < t1 - 1.5:
                    splits.append(best)
        elif sub_count > 1:
            for k in range(1, sub_count):
                splits.append(t0 + dur * (k / sub_count))
        splits.append(t1)

        for j in range(len(splits) - 1):
            b_idx = len(beats)
            use_video = n_clips > 0 and (b_idx % 3 == 1 or (j == 0 and idx_act % 2 == 1 and clip_cursor < n_clips))
            clip_idx = -1
            if use_video:
                clip_idx = clip_cursor % n_clips
                clip_cursor += 1
            beats.append({
                "beat_idx": b_idx,
                "act_id": idx_act,
                "label": sp.get("label", f"CHAPTER {idx_act + 1}"),
                "year": sp.get("year", ""),
                "scene_type": sp.get("scene_type", "editorial_dossier"),
                "start": splits[j],
                "end": total_dur if (idx_act == len(act_spans) - 1 and j == len(splits) - 2) else splits[j + 1],
                "plate_a": plate_cursor % n_plates,
                "plate_b": (plate_cursor + 1) % n_plates,
                "clip_idx": clip_idx,
            })
            plate_cursor += 2 if sp.get("scene_type") == "split_before_after" else 1

    if beats:
        beats[0]["start"] = 0.0
        beats[-1]["end"] = float(total_dur)
    return beats


def _chapter_title(label: str) -> str:
    txt = (label or "").strip()
    if "//" in txt:
        txt = txt.split("//", 1)[1].strip()
    return txt.upper()


def _build_beat_overlays(
    W: int, H: int, episode: Dict[str, Any], beat: Dict[str, Any], tpl: Dict[str, Any]
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Return (top_bgr, top_alpha, bottom_bgr, bottom_alpha) uint8 arrays.
    Top band height 110, bottom band height 330 — per-frame blending stays cheap.
    """
    acc = _accent_for(episode, tpl)
    top_h, bot_h = 110, 330
    top = Image.new("RGBA", (W, top_h), (0, 0, 0, 0))
    bot = Image.new("RGBA", (W, bot_h), (0, 0, 0, 0))
    dt_ = ImageDraw.Draw(top)
    db = ImageDraw.Draw(bot)

    # top scrim
    for y in range(top_h):
        a = int(190 * (1.0 - y / top_h))
        dt_.line([(0, y), (W, y)], fill=(8, 10, 14, a))
    # breed pill (left)
    breed_txt = f"woof!  •  {(episode.get('short_name') or 'DOG').upper()}"
    f_pill = _load_font("sans", 34)
    tw = dt_.textlength(breed_txt, font=f_pill)
    dt_.rounded_rectangle((36, 26, 36 + tw + 56, 84), radius=14, fill=(*acc, 242))
    dt_.text((64, 38), breed_txt, font=f_pill, fill=(10, 12, 16, 255))
    # chapter pill (right)
    ch_txt = _chapter_title(beat.get("label", ""))
    f_ch = _load_font("mono", 30)
    cw = dt_.textlength(ch_txt, font=f_ch)
    x1 = W - 36
    x0 = max(36, x1 - cw - 48)
    dt_.rounded_rectangle((x0, 30, x1, 80), radius=12, fill=(8, 10, 14, 205), outline=(255, 255, 255, 210), width=2)
    dt_.text((x0 + 24, 40), ch_txt, font=f_ch, fill=(248, 244, 236, 255))

    # bottom scrim gradient
    for y in range(bot_h):
        a = int(245 * ((y / bot_h) ** 1.35))
        db.line([(0, y), (W, y)], fill=(8, 10, 14, a))
    # chapter title + stat (left, above caption zone)
    f_title = _load_font("display", 54)
    f_stat = _load_font("mono", 32)
    title_txt = _chapter_title(beat.get("label", "CHAPTER"))
    stat_txt = str(beat.get("year", "")).strip()
    db.text((44, 66), title_txt[:52], font=f_title, fill=(248, 244, 236, 255))
    if stat_txt:
        db.text((46, 138), stat_txt[:64].upper(), font=f_stat, fill=(*acc, 255))
    # paw mark bottom-right
    _draw_paw(db, W - 84, bot_h - 58, 30, (*acc, 220))

    def _to_bgr_alpha(im: Image.Image) -> Tuple[np.ndarray, np.ndarray]:
        arr = np.array(im)
        rgb = arr[:, :, :3]
        alpha = arr[:, :, 3:4].astype(np.uint16)
        bgr = rgb[:, :, ::-1].astype(np.uint16)
        inv = (255 - alpha)
        return bgr, inv

    top_bgr, top_inv = _to_bgr_alpha(top)
    bot_bgr, bot_inv = _to_bgr_alpha(bot)
    return top_bgr, top_inv, bot_bgr, bot_inv


def _blend_roi(comp: np.ndarray, y0: int, pre_u16: np.ndarray, inv_u16: np.ndarray) -> None:
    h = pre_u16.shape[0]
    roi = comp[y0:y0 + h].astype(np.uint16) * inv_u16 + pre_u16
    comp[y0:y0 + h] = (roi >> 8).astype(np.uint8)


def _build_caption_chunks(words: List[Dict[str, Any]], per_chunk: int = 7) -> List[Tuple[float, float, str]]:
    chunks: List[Tuple[float, float, str]] = []
    cur: List[str] = []
    start = end = 0.0
    for w in words or []:
        if not cur:
            start = float(w.get("start", 0.0))
        cur.append(str(w.get("word", "")).strip())
        end = float(w.get("end", start))
        if len(cur) >= per_chunk:
            chunks.append((start, end, " ".join(cur)))
            cur = []
    if cur:
        chunks.append((start, end, " ".join(cur)))
    return chunks


def _caption_bitmap(text: str, W: int) -> Tuple[np.ndarray, np.ndarray, int, int]:
    """Render one caption pill bitmap; returns (pre_u16, inv_u16, y, height)."""
    f = _load_font("sans", 44)
    lines = wrap_text(text.upper(), f, int(W * 0.82))[:2]
    line_h = 58
    pill_h = len(lines) * line_h + 36
    im = Image.new("RGBA", (W, pill_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    max_tw = 0
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for ln in lines:
        max_tw = max(max_tw, dummy.textlength(ln, font=f))
    pw = int(max_tw + 72)
    x0 = (W - pw) // 2
    d.rounded_rectangle((x0, 4, x0 + pw, pill_h - 4), radius=18, fill=(6, 8, 12, 218))
    y = 18
    for ln in lines:
        tw = dummy.textlength(ln, font=f)
        d.text(((W - tw) // 2, y), ln, font=f, fill=(250, 248, 242, 255))
        y += line_h
    arr = np.array(im)
    alpha = arr[:, :, 3:4].astype(np.uint16)
    pre = arr[:, :, :3][:, :, ::-1].astype(np.uint16) * alpha
    inv = 255 - alpha
    return pre, inv, pill_h, pill_h


def render_dog_longform_16x9(
    episode: Dict[str, Any],
    act_spans: List[Dict[str, Any]],
    words: List[Dict[str, Any]],
    audio_path: str,
    total_dur: float,
    out_mp4: str,
    fps: int = 24,
    cache_dir: Optional[str] = None,
    montage_template: Optional[Dict[str, Any]] = None,
    plates: Optional[List[Image.Image]] = None,
    video_clips: Optional[List[str]] = None,
) -> str:
    """Render 1920x1080 dog Breed-101 MP4 locked to audio timestamps."""
    W, H = 1920, 1080
    tpl = montage_template or {}
    if plates is None:
        plates = fetch_dog_archive_plates(episode, cache_dir=cache_dir, target_count=34)
    if video_clips is None:
        video_clips = fetch_dog_video_clips(episode, cache_dir=cache_dir, target_count=12)

    beats = compute_dog_beat_schedule(act_spans, words, len(plates), total_dur, video_clips_count=len(video_clips))
    chunks = _build_caption_chunks(words)
    cap_bitmaps = [_caption_bitmap(txt, W) for (_s, _e, txt) in chunks]
    kb_sign = 1 if tpl.get("kb_direction", "push_in") == "push_in" else -1
    acc = _accent_for(episode, tpl)

    active_key: Optional[Tuple[int, int, int]] = None
    active_clip_frames: List[np.ndarray] = []
    active_beat_idx = -1
    active_bundle = None

    def _load_bundle(beat: Dict[str, Any]):
        nonlocal active_key, active_clip_frames
        top_pre, top_inv, bot_pre, bot_inv = _build_beat_overlays(W, H, episode, beat, tpl)
        c_idx = int(beat.get("clip_idx", -1))
        clip_frames: List[np.ndarray] = []
        if 0 <= c_idx < len(video_clips):
            ckey = (c_idx, W, H)
            if ckey != active_key:
                active_clip_frames = _load_video_clip_frames(video_clips[c_idx], W, H, max_frames=160)
                active_key = ckey
            clip_frames = active_clip_frames
        photo = _fit_cover_cv(plates[int(beat.get("plate_a", 0)) % len(plates)], W, H)
        push = ((int(beat.get("beat_idx", 0)) % 2) == 0) if kb_sign > 0 else ((int(beat.get("beat_idx", 0)) % 2) == 1)
        return (top_pre, top_inv, bot_pre, bot_inv, photo, push, clip_frames)

    n_frames = max(1, int(round(total_dur * fps)))
    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(fps),
        "-i", "pipe:0",
        "-i", audio_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    comp = np.empty((H, W, 3), dtype=np.uint8)
    b_ptr = 0
    c_ptr = 0
    top_h, bot_h = 110, 330

    for f_idx in range(n_frames):
        t = f_idx / float(fps)
        while b_ptr + 1 < len(beats) and t >= beats[b_ptr]["end"]:
            b_ptr += 1
        beat = beats[b_ptr]
        b_dur = max(0.2, float(beat["end"]) - float(beat["start"]))
        prog = max(0.0, min(1.0, (t - float(beat["start"])) / b_dur))

        if b_ptr != active_beat_idx or active_bundle is None:
            active_bundle = _load_bundle(beat)
            active_beat_idx = b_ptr
        top_pre, top_inv, bot_pre, bot_inv, photo, push, clip_frames = active_bundle

        if clip_frames:
            comp[:] = clip_frames[f_idx % len(clip_frames)]
        else:
            comp[:] = _ken_burns_crop(photo, W, H, prog, push_in=push)

        _blend_roi(comp, 0, top_pre, top_inv)
        _blend_roi(comp, H - bot_h, bot_pre, bot_inv)

        # synced caption pill (inside bottom band, above progress bar)
        while c_ptr < len(chunks) and t > chunks[c_ptr][1]:
            c_ptr += 1
        if c_ptr < len(chunks) and chunks[c_ptr][0] <= t <= chunks[c_ptr][1]:
            pre, inv, _pw, ph = cap_bitmaps[c_ptr]
            y0 = H - 118 - ph
            if y0 >= H - bot_h:
                _blend_roi(comp, y0, pre, inv)

        # progress bar (accent, bottom edge)
        pw = int(W * max(0.0, min(1.0, t / max(0.1, float(total_dur)))))
        if pw > 0:
            comp[H - 10:H, 0:pw] = (acc[2], acc[1], acc[0])  # BGR

        proc.stdin.write(comp.tobytes())

    proc.stdin.close()
    err_bytes = proc.stderr.read() if proc.stderr else b""
    if proc.stderr:
        proc.stderr.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg encode failed ({proc.returncode}): {err_bytes.decode('utf-8', 'ignore')[-400:]}")
    return out_mp4


def _fit_font_to_width(text: str, kind: str, start_size: int, max_w: int) -> Any:
    size = start_size
    dummy = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while size > 40:
        f = _load_font(kind, size)
        if dummy.textlength(text, font=f) <= max_w:
            return f
        size -= 8
    return _load_font(kind, size)


def _cover_pil(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    return Image.fromarray(_fit_cover_cv(img, target_w, target_h)[:, :, ::-1]).resize(
        (target_w, target_h), Image.Resampling.LANCZOS
    )


def render_dog_thumbnail_16x9(
    episode: Dict[str, Any],
    out_jpg: str,
    cache_dir: Optional[str] = None,
    montage_template: Optional[Dict[str, Any]] = None,
    plates: Optional[List[Image.Image]] = None,
) -> str:
    """
    2x supersampled 2560x1440 -> 1280x720 high-CTR thumbnail.
    Cat-channel winning style: giant breed name + 101 + WATCH BEFORE YOU BUY.
    Versus episodes: split A/B hero with VS badge.
    """
    SW, SH = 2560, 1440
    acc = _accent_for(episode, montage_template)
    if plates is None:
        plates = fetch_dog_archive_plates(episode, cache_dir=cache_dir, target_count=34)
    rival = episode.get("rival")
    title_up = (episode.get("title_long") or "").upper()

    canvas = Image.new("RGBA", (SW, SH), (10, 11, 15, 255))
    if rival and len(plates) >= 2:
        p1 = _cover_pil(plates[0], SW // 2, SH)
        p2 = ImageEnhance.Color(_cover_pil(plates[1], SW // 2, SH)).enhance(0.82)
        p1 = ImageEnhance.Contrast(p1).enhance(1.12)
        canvas.paste(p1, (0, 0))
        canvas.paste(p2, (SW // 2, 0))
        d0 = ImageDraw.Draw(canvas)
        d0.line([(SW // 2, 0), (SW // 2, SH)], fill=(*acc, 255), width=10)
        # VS badge
        cx, cy, r = SW // 2, SH // 2 - 120, 150
        d0.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*acc, 255), outline=(255, 255, 255, 255), width=8)
        f_vs = _load_font("display", 150)
        tw = d0.textlength("VS", font=f_vs)
        d0.text((cx - tw / 2, cy - 92), "VS", font=f_vs, fill=(10, 12, 16, 255))
    elif plates:
        hero = _cover_pil(plates[0], SW, SH)
        hero = ImageEnhance.Color(hero).enhance(1.08)
        hero = ImageEnhance.Contrast(hero).enhance(1.10)
        canvas.paste(hero, (0, 0))

    # dark gradient: left/bottom for text legibility
    scrim = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for x in range(SW):
        if x < int(SW * 0.68):
            a = int(225 * (1.0 - x / (SW * 0.68)))
            sd.line([(x, 0), (x, SH)], fill=(8, 9, 13, a))
    for y in range(SH):
        if y > SH - 560:
            a = int(235 * ((y - (SH - 560)) / 560) ** 1.2)
            sd.line([(0, y), (SW, y)], fill=(8, 9, 13, a))
    canvas = Image.alpha_composite(canvas, scrim)
    d = ImageDraw.Draw(canvas)

    f_badge = _load_font("mono", 44)
    # top-left channel pill
    brand = "woof!  FACTS ABOUT DOGS"
    bw = d.textlength(brand, font=f_badge)
    d.rounded_rectangle((76, 68, 76 + bw + 64, 158), radius=14, fill=(*acc, 245))
    d.text((108, 88), brand, font=f_badge, fill=(10, 12, 16, 255))
    # top-right formula pill
    if rival:
        pill = "VS  —  WHICH WINS?"
    elif "BEFORE" in title_up:
        pill = "WATCH BEFORE YOU BUY"
    elif "EVERYTHING" in title_up:
        pill = "LEARN EVERYTHING"
    else:
        pill = "DOG BREED 101"
    pw = d.textlength(pill, font=f_badge)
    d.rounded_rectangle((SW - 76 - pw - 64, 68, SW - 76, 158), radius=14, fill=(10, 12, 16, 232), outline=(*acc, 240), width=4)
    d.text((SW - 76 - pw - 32, 88), pill, font=f_badge, fill=(248, 244, 236, 255))

    if rival:
        f_name = _fit_font_to_width(episode["short_name"].upper(), "display", 150, SW // 2 - 180)
        f_name2 = _fit_font_to_width(rival["short_name"].upper(), "display", 150, SW // 2 - 180)
        d.text((84, SH - 390), episode["short_name"].upper(), font=f_name, fill=(248, 244, 236, 255))
        tw2 = d.textlength(rival["short_name"].upper(), font=f_name2)
        d.text((SW - 84 - tw2, SH - 390), rival["short_name"].upper(), font=f_name2, fill=(*acc, 255))
        sub = "FULL HEAD-TO-HEAD COMPARISON"
        f_sub = _load_font("sans", 54)
        d.text((88, SH - 165), sub, font=f_sub, fill=(*acc, 255))
    else:
        big = (episode.get("short_name") or "DOG").upper()
        f_big = _fit_font_to_width(big, "display", 210, SW - 220)
        y = SH - 500
        d.text((84, y), big, font=f_big, fill=(248, 244, 236, 255))
        # accent 101 line
        f_101 = _load_font("display", 150)
        s = episode.get("scores") or {}
        stat_line = f"{episode.get('lifespan', '')}  •  {episode.get('weight', '')}  •  ENERGY {s.get('energy', '?')}/5"
        d.text((88, y + 245), "101", font=f_101, fill=(*acc, 255))
        f_sub = _load_font("mono", 48)
        tw101 = d.textlength("101", font=f_101)
        d.text((88 + tw101 + 36, y + 300), stat_line[:46].upper(), font=f_sub, fill=(240, 236, 226, 255))

    # paw watermark top-right area below pill
    _draw_paw(d, SW - 150, 300, 54, (*acc, 200))

    final = canvas.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    final.save(out_jpg, "JPEG", quality=93, optimize=True, progressive=True, dpi=(500, 500))
    return out_jpg
