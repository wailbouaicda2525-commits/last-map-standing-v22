"""
run_daily_v22.py — Unified 5+ Year Zero-Touch Orchestrator for Last Map Standing (V22 Saul Bass Atlas).
Usage:
  python3 run_daily_v22.py --mode short
  python3 run_daily_v22.py --mode longform
  python3 run_daily_v22.py --mode longform --dry-run --demo-fast
"""
import argparse
import datetime
import hashlib
import json
import os
import random
import subprocess
import tempfile
import time

import imageio_ffmpeg

from map_geometry_v22 import BASE_DIR, get_theme_for_scenario, get_layout_variant
from scenario_engine_v22 import pick_next_scenario, simulate_scenario, mark_published
from scriptwriter_v22 import (
    generate_short_script,
    generate_tiktok_65s_script,
    generate_longform_acts,
    compute_adaptive_minutes,
)
from voice_sfx_v22 import (
    synthesize_voice,
    align_words_to_audio,
    get_audio_duration,
    synthesize_saul_bass_soundscape,
    synthesize_noir_documentary_soundscape,
    mix_voice_and_sfx,
    mix_supernova_voice_and_sfx,
)
from character_catalog_v24 import (
    pick_next_character,
    generate_character_65s_script,
    build_character_tiktok_caption,
    CURATED_CHARACTERS,
)
from character_renderer_v24 import (
    fetch_character_archive_plates,
    fetch_character_video_clips,
    render_character_cover_9x16,
    render_character_9x16,
    get_last_archival_fetch_stats,
    compute_synced_beat_schedule,
    select_montage_template,
)
from forgotten_cities_catalog import (
    pick_next_city,
    generate_city_longform_acts,
    build_city_youtube_metadata,
)
from forgotten_cities_renderer import (
    fetch_city_archive_plates,
    fetch_city_video_clips,
    get_last_city_fetch_stats,
    render_city_longform_16x9,
    render_city_thumbnail_16x9,
)
from dog_catalog import (
    pick_next_dog,
    generate_dog_longform_acts,
    build_dog_youtube_metadata,
)
from dog_renderer import (
    fetch_dog_archive_plates,
    fetch_dog_video_clips,
    get_last_dog_fetch_stats,
    render_dog_longform_16x9,
    render_dog_thumbnail_16x9,
)
from renderer_v23_geocine import (
    render_thumbnail_16x9,
    render_short_thumbnail_9x16,
    render_short_9x16,
    render_longform_16x9,
)
from uploader_v22 import upload_video_to_youtube, send_telegram, pick_us_prime_publish_at
from supernova_core import force_dry_run, scheduled_build_is_held, write_build_manifest
from v100_living_archive import build_episode_plan, release_gate_allows
from tiktok_v22 import (
    buffer_is_configured,
    publish_tiktok_via_buffer,
    tiktok_is_configured,
    upload_tiktok_inbox_draft,
    build_tiktok_seo_caption,
)
from facebook_v22 import (
    fb_is_configured,
    upload_fb_reel,
    upload_fb_story_for_publication,
    build_fb_reel_first_comment,
    post_fb_comment,
    upload_fb_photo_carousel,
    upload_fb_text_post,
    render_fb_carousel_slides,
    generate_fb_text_discussion,
)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def load_config():
    with open(os.path.join(BASE_DIR, "channel_config.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def _load_recent_style_history(hist_path: str | None = None) -> tuple[list[str], list[str]]:
    path = hist_path or os.path.join(BASE_DIR, "published_history.json")
    if not os.path.exists(path):
        return [], []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            h = json.load(fh)
        return list(h.get("recent_voices") or []), list(h.get("recent_templates") or [])
    except Exception:
        return [], []


def _record_recent_style_history(voice: str | None = None, template_id: str | None = None, hist_path: str | None = None) -> None:
    path = hist_path or os.path.join(BASE_DIR, "published_history.json")
    try:
        h = json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}
        if voice:
            rv = [v for v in (h.get("recent_voices") or []) if v != voice]
            rv.append(voice)
            h["recent_voices"] = rv[-20:]
        if template_id:
            rt = [t for t in (h.get("recent_templates") or []) if t != template_id]
            rt.append(template_id)
            h["recent_templates"] = rt[-20:]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(h, fh, indent=2)
    except Exception:
        pass


def pick_episode_voice(cfg, sc, hist_path: str | None = None):
    """Rotate cleanly across 20 English documentary narrators without repeating recent voices."""
    roster = list(cfg.get("voice_roster") or [cfg.get("voice", "en-US-AndrewNeural")])
    sid = sc.get("id", "lms")
    h = int(hashlib.sha256(str(sid).encode("utf-8")).hexdigest()[:8], 16)
    start_idx = h % len(roster)
    recent_voices, _ = _load_recent_style_history(hist_path)
    avoid = set(recent_voices[-min(12, max(1, len(roster) - 1)):])
    primary = roster[start_idx]
    for offset in range(len(roster)):
        cand = roster[(start_idx + offset) % len(roster)]
        if cand not in avoid:
            primary = cand
            break
    fallbacks = [v for v in (cfg.get("voice_fallbacks") or roster) if v != primary]
    return primary, fallbacks


def _facebook_reels_warmup_slot_available(dry_run: bool) -> bool:
    if dry_run:
        return True
    now = datetime.datetime.now(datetime.timezone.utc)
    first_date = os.environ.get("FACEBOOK_REELS_FIRST_DATE_UTC", "2026-11-30").strip()
    try:
        first_day = datetime.date.fromisoformat(first_date)
    except ValueError as exc:
        raise RuntimeError(f"Invalid FACEBOOK_REELS_FIRST_DATE_UTC={first_date!r}") from exc
    if now.date() < first_day:
        raise RuntimeError(f"[FB WARM-UP HOLD] First publication date is {first_day}; today is {now.date()}")

    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    rows = hist.get("facebook_reels_warmup", [])
    today = now.strftime("%Y-%m-%d")
    today_rows = [r for r in rows if r.get("date") == today]
    slot = os.environ.get("FB_WARMUP_SLOT", "").strip()
    try:
        cap = max(0, int(os.environ.get("FB_WARMUP_DAILY_CAP", "0") or 0))
    except ValueError:
        cap = 0
    try:
        weekly_cap = max(0, int(os.environ.get("FB_WARMUP_WEEKLY_CAP", "30") or 0))
    except ValueError:
        weekly_cap = 30
    if slot and any(r.get("slot") == slot for r in today_rows):
        print(f"[FB WARM-UP GUARD] Slot {slot} already published today — clean no-op.", flush=True)
        return False
    if cap and len(today_rows) >= cap:
        print(f"[FB WARM-UP GUARD] Daily cap {cap} already reached — clean no-op.", flush=True)
        return False
    if weekly_cap and not slot.startswith("owner-"):
        cur_iso_yr, cur_iso_wk, _ = now.date().isocalendar()
        week_rows = []
        for r in rows:
            if isinstance(r, dict) and r.get("date"):
                try:
                    rd = datetime.date.fromisoformat(str(r["date"]))
                    if rd.isocalendar()[:2] == (cur_iso_yr, cur_iso_wk):
                        week_rows.append(r)
                except Exception:
                    pass
        if len(week_rows) >= weekly_cap:
            print(f"[FB WEEKLY GUARD] Weekly cap {weekly_cap}/week already reached ({len(week_rows)}) — clean no-op.", flush=True)
            return False
    if (
        os.environ.get("FB_ENDLESS_4_5H_MODE", "0").strip().lower() in {"1", "true", "yes", "on"}
        and not slot.startswith("owner-")
        and rows
    ):
        last_ts = None
        for r in rows:
            if isinstance(r, dict) and r.get("date") and r.get("utc"):
                try:
                    t = datetime.datetime.fromisoformat(f"{r['date']}T{r['utc']}:00+00:00")
                    if last_ts is None or t > last_ts:
                        last_ts = t
                except Exception:
                    pass
        if last_ts is not None:
            elapsed_m = (now - last_ts).total_seconds() / 60.0
            if elapsed_m < 238.0:
                print(
                    f"[FB 4-5H CADENCE GUARD] Last FB Reel was {elapsed_m:.1f}m ago (<238m) — skipping to keep >=4h cadence.",
                    flush=True,
                )
                return False
    return True


def _record_facebook_reels_warmup_slot(
    video_id: str,
    scenario_id: str,
    story_id: str | None = None,
    story_type: str | None = None,
    comment_id: str | None = None,
) -> None:
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    row = {
        "date": now.strftime("%Y-%m-%d"),
        "utc": now.strftime("%H:%M"),
        "slot": os.environ.get("FB_WARMUP_SLOT", "").strip(),
        "video_id": str(video_id),
        "scenario_id": str(scenario_id),
    }
    if story_id:
        row["story_id"] = str(story_id)
    if story_type:
        row["story_type"] = str(story_type)
    if comment_id:
        row["comment_id"] = str(comment_id)
    hist.setdefault("facebook_reels_warmup", []).append(row)
    with open(hist_path, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, indent=2)


def _tiktok_warmup_remaining(requested_count: int, dry_run: bool) -> int:
    """Enforce the UTC daily cap unless endless History Unsealed Archives mode is enabled."""
    if dry_run:
        return requested_count

    if os.environ.get("TIKTOK_ENDLESS_RANDOM_MODE", "").strip().lower() in {"1", "true", "yes", "on"}:
        print(f"[TIKTOK ENDLESS] Endless ~4-5h random schedule active (requested={requested_count}, no daily day-gate).", flush=True)
        return requested_count

    owner_share_now = os.environ.get("TIKTOK_PUBLISH_NOW", "false").strip().lower() in {
        "1", "true", "yes", "on"
    }
    owner_approval = os.environ.get("TIKTOK_WARMUP_APPROVAL_TOKEN", "").strip()
    if (
        owner_share_now
        and requested_count == 1
        and owner_approval == "OWNER-APPROVED-LMS-TIKTOK-ANTI-BLOCK-WARMUP-2026-11-30"
    ):
        print(
            "[TIKTOK OWNER SHARE NOW] One owner-authorized +60s LMS episode may publish immediately.",
            flush=True,
        )
        return 1

    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    today = now.strftime("%Y-%m-%d")
    rows = [
        row for row in hist.get("tiktok_warmup", [])
        if isinstance(row, dict) and str(row.get("date") or "") == today
    ]
    try:
        daily_cap = max(0, int(os.environ.get("TIKTOK_WARMUP_DAILY_CAP", str(requested_count))))
    except ValueError as exc:
        raise RuntimeError("TIKTOK_WARMUP_DAILY_CAP must be an integer") from exc
    remaining = max(0, daily_cap - len(rows))
    allowed = min(requested_count, remaining)
    print(
        f"[TIKTOK WARM-UP GUARD] date={today} cap={daily_cap} already_accepted={len(rows)} "
        f"requested={requested_count} allowed={allowed}",
        flush=True,
    )
    return allowed


def _enforce_tiktok_min_gap_minutes(
    delay_minutes: int,
    hist_path: str | None = None,
    now_utc: datetime.datetime | None = None,
    min_gap_minutes: int = 245,
    max_gap_minutes: int = 290,
) -> int:
    """Ensure consecutive TikTok posts stay strictly ~4-5h apart even after manual catch-ups."""
    path = hist_path or os.path.join(BASE_DIR, "published_history.json")
    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    if not os.path.exists(path):
        return max(0, int(delay_minutes))
    try:
        hist = json.load(open(path, encoding="utf-8"))
    except Exception:
        return max(0, int(delay_minutes))
    rows = [r for r in (hist.get("tiktok_warmup") or []) if isinstance(r, dict)]
    if not rows:
        return max(0, int(delay_minutes))
    last_due: datetime.datetime | None = None
    for row in rows:
        due_raw = str(row.get("due_at") or "").strip()
        ts: datetime.datetime | None = None
        if due_raw:
            try:
                ts = datetime.datetime.fromisoformat(due_raw.replace("Z", "+00:00"))
            except Exception:
                ts = None
        if ts is None and row.get("date") and row.get("utc"):
            try:
                ts = datetime.datetime.fromisoformat(f"{row['date']}T{row['utc']}+00:00")
            except Exception:
                ts = None
        if ts is not None and (last_due is None or ts > last_due):
            last_due = ts
    if last_due is None:
        return max(0, int(delay_minutes))
    proposed_due = now + datetime.timedelta(minutes=max(0, int(delay_minutes)))
    floor_due = last_due + datetime.timedelta(minutes=min_gap_minutes)
    if proposed_due >= floor_due:
        return max(0, int(delay_minutes))
    target_gap = random.SystemRandom().randint(min_gap_minutes, max(min_gap_minutes, max_gap_minutes))
    pushed_due = last_due + datetime.timedelta(minutes=target_gap)
    needed_minutes = max(int(delay_minutes), int((pushed_due - now).total_seconds() // 60) + 1)
    print(
        f"[TIKTOK 4-5H CADENCE GUARD] Last post due={last_due.strftime('%Y-%m-%d %H:%MZ')}; "
        f"pushing delay {delay_minutes}m -> {needed_minutes}m (target gap {target_gap}m)",
        flush=True,
    )
    return needed_minutes


def _record_tiktok_warmup_post(post_id: str, scenario_id: str, delay_minutes: int = 0, delay_seconds: int | None = None) -> None:
    """Record each accepted Buffer write so retries cannot exceed the warm-up cap."""
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    if delay_seconds is not None and int(delay_seconds) > 0:
        due = now + datetime.timedelta(seconds=int(delay_seconds))
    else:
        due = now + datetime.timedelta(minutes=max(0, int(delay_minutes)))
    row = {
        "date": now.strftime("%Y-%m-%d"),
        "utc": now.strftime("%H:%M:%S"),
        "due_at": due.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "post_id": str(post_id),
        "scenario_id": str(scenario_id),
        "status": "accepted_by_buffer",
    }
    rows = hist.setdefault("tiktok_warmup", [])
    if not any(str(existing.get("post_id") or "") == str(post_id) for existing in rows if isinstance(existing, dict)):
        rows.append(row)
    with open(hist_path, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, indent=2)


def _miniature_digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _assert_unique_episode_miniature(digest: str, scenario_id: str) -> None:
    """Every LMS episode must carry a newly rendered miniature, never a reused file."""
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    rows = hist.get("episode_miniatures") or []
    duplicate = next((row for row in rows if str(row.get("sha256") or "") == digest), None)
    if duplicate:
        raise RuntimeError(
            f"[MINIATURE UNIQUENESS] Refusing reused cover for {scenario_id}; "
            f"already assigned to {duplicate.get('scenario_id')}"
        )


def _record_episode_miniature(digest: str, scenario_id: str, cover_path: str) -> None:
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    rows = hist.setdefault("episode_miniatures", [])
    if not any(str(row.get("sha256") or "") == digest for row in rows):
        rows.append({
            "scenario_id": str(scenario_id),
            "sha256": digest,
            "cover_file": os.path.basename(cover_path),
            "visual_identity": "LMS GEO-DATA SATELLITE MAP",
            "recorded_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        })
    with open(hist_path, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, indent=2)


def run_short(cfg, sim, out_dir, dry_run=False, privacy="public"):
    if not _facebook_reels_warmup_slot_available(dry_run):
        return None, None
    sc = sim["scenario"]
    th = get_theme_for_scenario(sc)
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, sc)
    print(f"[SHORT] Scenario: {sc['id']} | Theme: {th['name']} | Voice: {ep_voice} | {sc['title_short']}")

    script = generate_tiktok_65s_script(sim)  # 64-70s+ (+62s qualified Reel script for Facebook Reels!)
    print(f"[SHORT] Script ready ({len(script.split())} words)")

    voice_mp3 = os.path.join(out_dir, "short_voice.mp3")
    sfx_wav = os.path.join(out_dir, "short_sfx.wav")
    mixed_m4a = os.path.join(out_dir, "short_mixed.m4a")
    out_mp4 = os.path.join(out_dir, f"LMS_SHORT_{sc['id']}.mp4")
    short_thumb_jpg = os.path.join(out_dir, f"LMS_SHORT_THUMB_{sc['id']}.jpg")

    # Generate matching 9:16 Custom Shorts & FB Reels Poster Miniature!
    render_short_thumbnail_9x16(sim, short_thumb_jpg)
    print(f"[SHORT] Custom 9:16 Thumbnail rendered: {short_thumb_jpg}")

    words = synthesize_voice(
        script,
        voice_mp3,
        voice=ep_voice,
        fallbacks=ep_fallbacks,
        rate=cfg.get("voice_rate_short", "+8%"),
        pitch=cfg.get("voice_pitch", "-2Hz"),
    )
    vdur = get_audio_duration(voice_mp3)
    # Facebook Reels follows the same owner-approved +60s format as TikTok.
    total_dur = max(64.0, vdur + 1.4)
    t_win = max(6.0, total_dur - 4.2)
    elim_cues = [2.2 + i * ((t_win - 3.2) / 6.0) for i in range(6)]
    synthesize_saul_bass_soundscape(total_dur, elim_cues, [1.8, t_win - 1.2], t_win, sfx_wav)
    mix_voice_and_sfx(voice_mp3, sfx_wav, mixed_m4a, total_dur)

    print(f"[SHORT] Rendering {total_dur:.1f}s V22.8 Themed Short + Subscribe CTA (1080x1920)...")
    render_short_9x16(
        sim,
        words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=30,
        show_vs_showdown=False,
        cta_label="NEXT MAP TOMORROW  •  SUBSCRIBE",
    )
    print(f"[SHORT] Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    actual_duration = get_audio_duration(out_mp4)
    if actual_duration <= 60.0:
        raise RuntimeError(f"[FB REEL] +60s QA failed: rendered duration is {actual_duration:.2f}s")
    print(f"[FB REEL] +60s QA PASS: rendered duration={actual_duration:.2f}s", flush=True)

    if dry_run:
        return out_mp4, None

    # PURE LONG-FORM YOUTUBE LOCK: YouTube Last Map Standing publishes Long-Form ONLY (ZERO YT Shorts!).
    # This 65s+ vertical Reel publishes exclusively to Facebook Reels ($0/mo) while TikTok History Unsealed Archives runs on social_autopilot.yml!
    if not fb_is_configured():
        raise RuntimeError("FB_PAGE_ID / FB_PAGE_ACCESS_TOKEN are required for the scheduled Facebook Reels warm-up")
    fb_desc = f"{sc['title_short']}\n\n{sc['premise']}\n\nWould your home survive? Tell us below! 👇\n\n#LastMapStanding #MapSimulation #Geography #USStates #WorldMap #DataVisualization"
    fb_vid = upload_fb_reel(out_mp4, fb_desc, thumb_path=short_thumb_jpg)
    if not fb_vid:
        raise RuntimeError("Facebook Reel upload returned no video id; warm-up history will not advance")
    print(f"[FB REEL 65s+ LIVE] id={fb_vid} (Facebook Reels only; zero YouTube Shorts)", flush=True)

    # Automatic Story for every Facebook publication (Video Story <=45s primary, Photo Story 9:16 fallback)
    story_res = upload_fb_story_for_publication(
        out_mp4,
        thumb_path=short_thumb_jpg,
        story_out_path=os.path.join(out_dir, f"LMS_STORY_{sc['id']}.mp4"),
    ) or {}
    story_id = story_res.get("story_id")
    story_type = story_res.get("story_type")

    # Automatic First Comment on every Facebook publication
    comment_text = build_fb_reel_first_comment(sim)
    comment_id = post_fb_comment(str(fb_vid), comment_text)

    mark_published(sc, mode="fb_reel_65s", video_id=str(fb_vid))
    _record_facebook_reels_warmup_slot(
        str(fb_vid),
        sc["id"],
        story_id=story_id,
        story_type=story_type,
        comment_id=comment_id,
    )
    _story_tag = f"{story_type}:{story_id}" if story_id else "skipped/warn"
    _cmt_tag = comment_id if comment_id else "skipped/warn"
    send_telegram(
        f"🗺️📘 <b>LAST MAP STANDING — Facebook Reel 65s+ LIVE!</b>\n"
        f"{sc['title_short']}\n"
        f"📘 Reel ID: <code>{fb_vid}</code>\n"
        f"📲 Story: <code>{_story_tag}</code>\n"
        f"💬 First Comment: <code>{_cmt_tag}</code>"
    )
    return out_mp4, fb_vid


def _run_city_longform(cfg, sim=None, out_dir=None, dry_run=False, demo_fast=False, privacy="public", force_city_id=None):
    """
    Build & publish a calm 16:9 Long-Form Documentary for FORGOTTEN CITIES ARCHIVES:
    (Retained as the rollback engine: select with --topic cities or LMS_LONGFORM_TOPIC=cities.)
      - Real Before & After archival photography (Wikimedia Commons / Wikipedia)
      - 20 distinct Neural English voices + 20 Behance 16:9 templates with anti-repeat memory
      - Official Forgotten Cities Archives transparent Filigrane watermark
      - Zero audio-visual desync ("بدون decalage") locked to WordBoundary timestamps
      - Custom 1280x720 high-CTR YouTube thumbnail + 1 video/day guard (NO Shorts)
    """
    dry_run = force_dry_run(dry_run)
    if scheduled_build_is_held():
        print("[SUPERNOVA BUILD LOCK] Scheduled production is paused. Manual QA builds only; zero publishing.", flush=True)
        return None, None
    if not release_gate_allows(dry_run=dry_run):
        print("[V100] Forgotten Cities Archives held cleanly until the approved scheduled day.", flush=True)
        return None, None
    _force_pub = os.environ.get("FORCE_PUBLISH", "0") == "1" or os.environ.get("LMS_LONGFORM_PUBLISH_NOW", "").strip().lower() in {"1", "true", "yes", "on"}
    if not dry_run and not _force_pub:
        from datetime import datetime as _dt_g, timezone as _tz_g
        _today_utc = _dt_g.now(_tz_g.utc).strftime("%Y-%m-%d")
        _lf_guard_p = os.path.join("state", "lms_longform_daily_guard.json")
        if os.path.exists(_lf_guard_p):
            try:
                if json.load(open(_lf_guard_p)).get("last_date_utc") == _today_utc:
                    print(f"[DAILY GUARD] Forgotten Cities Archives already published a Long-Form on {_today_utc} — skipping duplicate cleanly!", flush=True)
                    return None, None
            except Exception:
                pass

    city = pick_next_city(force_id=force_city_id, mode="longform")
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, city)
    _, recent_templates = _load_recent_style_history()
    montage_tpl = select_montage_template(city["id"], recent_templates=recent_templates)
    cache_dir = os.path.join(out_dir, f"fca_archive_cache_{city['id']}")

    print(
        f"[FORGOTTEN CITIES 16:9] City: {city['id']} | {city['name']} ({city['country']}) | "
        f"Voice: {ep_voice} | Template: {montage_tpl['id']}"
    )

    # 1) Fetch >=30 real Before & After archival photos + >=10 real public-domain video clips
    plates = fetch_city_archive_plates(city, cache_dir=cache_dir, target_count=34)
    video_clips = fetch_city_video_clips(city, cache_dir=cache_dir, target_count=12)
    fstats = get_last_city_fetch_stats()
    print(
        f"[FORGOTTEN CITIES 16:9] Archival Media Loaded: "
        f"{fstats['real_count']}/{fstats['total_count']} real photos + "
        f"{fstats['real_video_count']}/{fstats['total_video_count']} real video clips"
    )
    if not dry_run and not demo_fast:
        if fstats.get("real_count", 0) < 30:
            raise RuntimeError(
                f"[FORGOTTEN CITIES 16:9] Real archival photo check failed: {fstats.get('real_count', 0)} < 30 required"
            )
        if fstats.get("real_video_count", 0) < 10:
            raise RuntimeError(
                f"[FORGOTTEN CITIES 16:9] Real video clip check failed: {fstats.get('real_video_count', 0)} < 10 required"
            )

    # 2) Generate 1280x720 High-CTR Thumbnail + unique miniature fingerprint check
    thumb_jpg = os.path.join(out_dir, f"FCA_THUMB_{city['id']}.jpg")
    render_city_thumbnail_16x9(city, thumb_jpg, cache_dir=cache_dir, montage_template=montage_tpl, plates=plates)
    longform_miniature_sha256 = _miniature_digest(thumb_jpg)
    _assert_unique_episode_miniature(longform_miniature_sha256, f"longform:{city['id']}")
    print(f"[FORGOTTEN CITIES 16:9] Unique thumbnail rendered: {thumb_jpg} sha256={longform_miniature_sha256[:16]}…")

    # 3) Generate 12-chapter calm archival documentary script (15-45 min default, supports shorter >=5m override) & synthesize voice
    _tgt_min_env = os.environ.get("FORGOTTEN_CITIES_TARGET_MIN", "").strip()
    _tgt_min = float(_tgt_min_env) if _tgt_min_env else None
    acts = generate_city_longform_acts(city, demo_fast=demo_fast, target_minutes=_tgt_min)
    act_spans = []
    all_words = []
    act_mp3s = []
    cur_t = 0.0
    for act in acts:
        amp3 = os.path.join(out_dir, f"fca_act_{act['act_id']}.mp3")
        awords = synthesize_voice(
            act["text"],
            amp3,
            voice=ep_voice,
            fallbacks=ep_fallbacks,
            rate=cfg.get("voice_rate_long", "-3%"),
            pitch=cfg.get("voice_pitch", "-2Hz"),
        )
        adur = get_audio_duration(amp3)
        for w in awords:
            all_words.append({"word": w["word"], "start": w["start"] + cur_t, "end": w["end"] + cur_t})
        act_spans.append({
            "act_id": act["act_id"],
            "label": act["label"],
            "year": act.get("year", ""),
            "scene_type": act.get("scene_type", "editorial_dossier"),
            "text": act["text"],
            "start": cur_t,
            "end": cur_t + adur,
            "dur": adur,
        })
        act_mp3s.append(amp3)
        cur_t += adur

    concat_txt = os.path.join(out_dir, "fca_acts_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in act_mp3s:
            f.write(f"file '{os.path.abspath(p)}'\n")
    full_voice = os.path.join(out_dir, "fca_long_voice.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", full_voice],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    total_dur = cur_t + 2.0
    act_cues = [sp["start"] for sp in act_spans[1:]]
    t_outro = act_spans[-1]["start"] + act_spans[-1]["dur"] * 0.45

    sfx_wav = os.path.join(out_dir, "fca_long_sfx.wav")
    mixed_m4a = os.path.join(out_dir, "fca_long_mixed.m4a")
    synthesize_noir_documentary_soundscape(total_dur, act_cues, t_outro, sfx_wav)
    mix_supernova_voice_and_sfx(full_voice, sfx_wav, mixed_m4a, total_dur)

    out_mp4 = os.path.join(out_dir, f"FCA_LONG_{city['id']}.mp4")
    print(
        f"[FORGOTTEN CITIES 16:9] Rendering {total_dur / 60.0:.1f} min ({total_dur:.1f}s) documentary "
        f"[{montage_tpl['id']}] ({len(plates)} photos + {len(video_clips)} video clips @ 1920x1080 24fps)..."
    )
    render_city_longform_16x9(
        city,
        act_spans,
        all_words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=24,
        cache_dir=cache_dir,
        montage_template=montage_tpl,
        plates=plates,
        video_clips=video_clips,
    )
    print(f"[FORGOTTEN CITIES 16:9] Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    if not dry_run and not demo_fast:
        rendered_dur = get_audio_duration(out_mp4)
        min_allowed = 4.5 * 60 if _tgt_min is not None else 15.0 * 60
        if rendered_dur < min_allowed:
            raise RuntimeError(
                f"[FORGOTTEN CITIES 16:9] Duration QA failed: {rendered_dur / 60.0:.1f} min < {min_allowed / 60.0:.1f} min minimum"
            )
        if rendered_dur > 45.0 * 60:
            raise RuntimeError(
                f"[FORGOTTEN CITIES 16:9] Duration QA failed: {rendered_dur / 60.0:.1f} min > 45.0 min maximum"
            )

    if dry_run:
        return out_mp4, thumb_jpg

    meta = build_city_youtube_metadata(
        city,
        act_spans,
        footer=cfg.get("description_footer", ""),
        hashtags=cfg.get("long_hashtags", ""),
    )
    title = meta["title"]
    desc = meta["description"]
    tags = list(dict.fromkeys(meta["tags"] + (cfg.get("default_tags") or [])))[:25]

    pub_at_iso = pick_us_prime_publish_at("last_map_standing") if privacy == "public" else None
    if pub_at_iso:
        print(f"[US PRIME ROTATION] Scheduling native YouTube go-live at {pub_at_iso}", flush=True)
    vid_id = upload_video_to_youtube(
        out_mp4,
        title=title,
        description=desc,
        tags=tags,
        privacy=privacy,
        thumbnail_path=thumb_jpg,
        category_id=cfg.get("category_id", "27"),
        publish_at=pub_at_iso,
    )
    mark_published({"id": city["id"], "title_short": title, "title_long": title}, mode="longform", video_id=vid_id)
    _record_recent_style_history(voice=ep_voice, template_id=montage_tpl["id"])
    _record_episode_miniature(longform_miniature_sha256, f"longform:{city['id']}", thumb_jpg)
    try:
        from datetime import datetime as _dt_g2, timezone as _tz_g2
        os.makedirs("state", exist_ok=True)
        json.dump(
            {
                "last_date_utc": _dt_g2.now(_tz_g2.utc).strftime("%Y-%m-%d"),
                "brand": "Forgotten Cities Archives",
                "city_id": city["id"],
                "voice_id": ep_voice,
                "montage_template_id": montage_tpl["id"],
                "video_id": vid_id,
                "title": title,
            },
            open("state/lms_longform_daily_guard.json", "w"),
            indent=2,
        )
    except Exception:
        pass
    try:
        from v30_apex_engine import on_longform_published
        _segs = [(float(sp.get("start", 0)), float(sp.get("end", sp.get("start", 0) + 30)), sp.get("text", sp.get("label", ""))) for sp in act_spans]
        on_longform_published(
            brand="last_map_standing", video_id=vid_id, mp4_path=out_mp4, thumb_path=thumb_jpg,
            title=title, summary=city.get("premise", ""), total_dur_sec=float(total_dur),
            timed_segments=_segs, privacy=privacy, upload_wave1_teaser=False, publish_at_iso=pub_at_iso,
        )
    except Exception as _v30e:
        print(f"[V30 APEX HOOK WARN] {_v30e}")

    print("[FACEBOOK REELS-ONLY] Long-form cross-post is disabled by owner policy.", flush=True)
    _sched_note = f"\n⏰ US Prime Go-Live: <code>{pub_at_iso}</code>" if pub_at_iso else ""
    send_telegram(
        f"🏛️ <b>FORGOTTEN CITIES ARCHIVES (Long-Form LIVE!)</b>\n"
        f"{title}\nVoice: {ep_voice} | Template: {montage_tpl['id']}\n"
        f"https://www.youtube.com/watch?v={vid_id}{_sched_note}"
    )
    return out_mp4, vid_id


def run_dog_longform(cfg, out_dir=None, dry_run=False, demo_fast=False, privacy="public", force_dog_id=None):
    """
    Build & publish a 16:9 Long-Form Dog Breed 101 video for FACTS ABOUT DOGS.

    This is the cat-channel formula from the reference screenshot ported to dogs:
    evergreen "Breed 101 - Watch This BEFORE Getting a ..." guides and
    "Breed Vs Breed" comparisons, monetized by Watch Page (mid-roll) ads.
      - Real breed photography/video (Wikipedia/Wikimedia, editorial fallback)
      - 12-chapter honest guide: origins, looks, temperament, energy, training,
        health, grooming, real cost, home fit, mistakes, verdict (~10-12 min, like the cat 101 guides)
      - 1280x720 high-CTR thumbnail ("LABRADOR 101" / "WATCH BEFORE YOU BUY")
      - Same owner guards as cities: SUPERNOVA lock, V100 gate, 1/day guard,
        unique-miniature check, zero YouTube Shorts
    """
    dry_run = force_dry_run(dry_run)
    if scheduled_build_is_held():
        print("[SUPERNOVA BUILD LOCK] Scheduled production is paused. Manual QA builds only; zero publishing.", flush=True)
        return None, None
    if not release_gate_allows(dry_run=dry_run):
        print("[V100] Facts About Dogs held cleanly until the approved scheduled day.", flush=True)
        return None, None
    _force_pub = os.environ.get("FORCE_PUBLISH", "0") == "1" or os.environ.get("LMS_LONGFORM_PUBLISH_NOW", "").strip().lower() in {"1", "true", "yes", "on"}
    if not dry_run and not _force_pub:
        from datetime import datetime as _dt_g, timezone as _tz_g
        _today_utc = _dt_g.now(_tz_g.utc).strftime("%Y-%m-%d")
        _lf_guard_p = os.path.join("state", "lms_longform_daily_guard.json")
        if os.path.exists(_lf_guard_p):
            try:
                if json.load(open(_lf_guard_p)).get("last_date_utc") == _today_utc:
                    print(f"[DAILY GUARD] A Long-Form already published on {_today_utc} — skipping duplicate cleanly!", flush=True)
                    return None, None
            except Exception:
                pass

    dog_cfg = cfg.get("dog_longform") or {}
    episode = pick_next_dog(force_id=force_dog_id, mode="longform")
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, episode)
    _, recent_templates = _load_recent_style_history()
    montage_tpl = select_montage_template(episode["episode_id"], recent_templates=recent_templates)
    cache_dir = os.path.join(out_dir, f"dog_archive_cache_{episode['episode_id']}")

    print(
        f"[DOGS 101 16:9] Episode: {episode['episode_id']} | {episode['name']} ({episode['episode_kind']}) | "
        f"Voice: {ep_voice} | Template: {montage_tpl['id']}"
    )

    # 1) Fetch real breed photos + video clips (fallback plates guarantee a render)
    plates = fetch_dog_archive_plates(episode, cache_dir=cache_dir, target_count=34)
    video_clips = fetch_dog_video_clips(episode, cache_dir=cache_dir, target_count=12)
    fstats = get_last_dog_fetch_stats()
    print(
        f"[DOGS 101 16:9] Media Loaded: "
        f"{fstats['real_count']}/{fstats['total_count']} real photos + "
        f"{fstats['real_video_count']}/{fstats['total_video_count']} real video clips"
    )
    if not dry_run and not demo_fast:
        min_photos = int(dog_cfg.get("min_real_photos", 15))
        min_clips = int(dog_cfg.get("min_real_clips", 5))
        if fstats.get("real_count", 0) < min_photos:
            raise RuntimeError(
                f"[DOGS 101 16:9] Real photo check failed: {fstats.get('real_count', 0)} < {min_photos} required"
            )
        if fstats.get("real_video_count", 0) < min_clips:
            raise RuntimeError(
                f"[DOGS 101 16:9] Real video clip check failed: {fstats.get('real_video_count', 0)} < {min_clips} required"
            )

    # 2) High-CTR thumbnail + unique miniature fingerprint check
    thumb_jpg = os.path.join(out_dir, f"DOG_THUMB_{episode['episode_id']}.jpg")
    render_dog_thumbnail_16x9(episode, thumb_jpg, cache_dir=cache_dir, montage_template=montage_tpl, plates=plates)
    longform_miniature_sha256 = _miniature_digest(thumb_jpg)
    _assert_unique_episode_miniature(longform_miniature_sha256, f"longform:{episode['episode_id']}")
    print(f"[DOGS 101 16:9] Unique thumbnail rendered: {thumb_jpg} sha256={longform_miniature_sha256[:16]}…")

    # 3) 12-chapter Breed-101 script & voice (10-12 min default; DOG_CHANNEL_TARGET_MIN overrides)
    _tgt_min_env = os.environ.get("DOG_CHANNEL_TARGET_MIN", "").strip()
    _tgt_min = float(_tgt_min_env) if _tgt_min_env else None
    acts = generate_dog_longform_acts(episode, demo_fast=demo_fast, target_minutes=_tgt_min)
    act_spans = []
    all_words = []
    act_mp3s = []
    cur_t = 0.0
    for act in acts:
        amp3 = os.path.join(out_dir, f"dog_act_{act['act_id']}.mp3")
        awords = synthesize_voice(
            act["text"],
            amp3,
            voice=ep_voice,
            fallbacks=ep_fallbacks,
            rate=dog_cfg.get("voice_rate_long", cfg.get("voice_rate_long", "-3%")),
            pitch=cfg.get("voice_pitch", "-2Hz"),
        )
        adur = get_audio_duration(amp3)
        for w in awords:
            all_words.append({"word": w["word"], "start": w["start"] + cur_t, "end": w["end"] + cur_t})
        act_spans.append({
            "act_id": act["act_id"],
            "label": act["label"],
            "year": act.get("year", ""),
            "scene_type": act.get("scene_type", "editorial_dossier"),
            "text": act["text"],
            "start": cur_t,
            "end": cur_t + adur,
            "dur": adur,
        })
        act_mp3s.append(amp3)
        cur_t += adur

    concat_txt = os.path.join(out_dir, "dog_acts_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in act_mp3s:
            f.write(f"file '{os.path.abspath(p)}'\n")
    full_voice = os.path.join(out_dir, "dog_long_voice.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", full_voice],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    total_dur = cur_t + 2.0
    act_cues = [sp["start"] for sp in act_spans[1:]]
    t_outro = act_spans[-1]["start"] + act_spans[-1]["dur"] * 0.45

    sfx_wav = os.path.join(out_dir, "dog_long_sfx.wav")
    mixed_m4a = os.path.join(out_dir, "dog_long_mixed.m4a")
    synthesize_noir_documentary_soundscape(total_dur, act_cues, t_outro, sfx_wav)
    mix_supernova_voice_and_sfx(full_voice, sfx_wav, mixed_m4a, total_dur)

    out_mp4 = os.path.join(out_dir, f"DOG_LONG_{episode['episode_id']}.mp4")
    print(
        f"[DOGS 101 16:9] Rendering {total_dur / 60.0:.1f} min ({total_dur:.1f}s) "
        f"[{montage_tpl['id']}] ({len(plates)} photos + {len(video_clips)} video clips @ 1920x1080 24fps)..."
    )
    render_dog_longform_16x9(
        episode,
        act_spans,
        all_words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=24,
        cache_dir=cache_dir,
        montage_template=montage_tpl,
        plates=plates,
        video_clips=video_clips,
    )
    print(f"[DOGS 101 16:9] Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    if not dry_run and not demo_fast:
        rendered_dur = get_audio_duration(out_mp4)
        min_allowed = max(5.0 * 60, _tgt_min * 0.75 * 60) if _tgt_min is not None else 8.0 * 60
        if rendered_dur < min_allowed:
            raise RuntimeError(
                f"[DOGS 101 16:9] Duration QA failed: {rendered_dur / 60.0:.1f} min < {min_allowed / 60.0:.1f} min minimum"
            )
        if rendered_dur > 35.0 * 60:
            raise RuntimeError(
                f"[DOGS 101 16:9] Duration QA failed: {rendered_dur / 60.0:.1f} min > 35.0 min maximum"
            )

    if dry_run:
        return out_mp4, thumb_jpg

    meta = build_dog_youtube_metadata(
        episode,
        act_spans,
        footer=dog_cfg.get("description_footer", ""),
        hashtags=dog_cfg.get("long_hashtags", ""),
    )
    title = meta["title"]
    desc = meta["description"]
    tags = list(dict.fromkeys(meta["tags"] + list(dog_cfg.get("default_tags") or [])))[:25]

    pub_at_iso = pick_us_prime_publish_at("last_map_standing") if privacy == "public" else None
    if pub_at_iso:
        print(f"[US PRIME ROTATION] Scheduling native YouTube go-live at {pub_at_iso}", flush=True)
    vid_id = upload_video_to_youtube(
        out_mp4,
        title=title,
        description=desc,
        tags=tags,
        privacy=privacy,
        thumbnail_path=thumb_jpg,
        category_id=dog_cfg.get("category_id", "15"),
        publish_at=pub_at_iso,
    )
    mark_published({"id": episode["episode_id"], "title_short": title, "title_long": title}, mode="longform", video_id=vid_id)
    _record_recent_style_history(voice=ep_voice, template_id=montage_tpl["id"])
    _record_episode_miniature(longform_miniature_sha256, f"longform:{episode['episode_id']}", thumb_jpg)
    try:
        from datetime import datetime as _dt_g2, timezone as _tz_g2
        os.makedirs("state", exist_ok=True)
        json.dump(
            {
                "last_date_utc": _dt_g2.now(_tz_g2.utc).strftime("%Y-%m-%d"),
                "brand": "Facts about Dogs",
                "topic": "dogs",
                "breed_id": episode.get("id"),
                "episode_id": episode["episode_id"],
                "episode_kind": episode.get("episode_kind"),
                "rival_id": (episode.get("rival") or {}).get("id"),
                "voice_id": ep_voice,
                "montage_template_id": montage_tpl["id"],
                "video_id": vid_id,
                "title": title,
            },
            open("state/lms_longform_daily_guard.json", "w"),
            indent=2,
        )
    except Exception:
        pass
    try:
        from v30_apex_engine import on_longform_published
        _segs = [(float(sp.get("start", 0)), float(sp.get("end", sp.get("start", 0) + 30)), sp.get("text", sp.get("label", ""))) for sp in act_spans]
        on_longform_published(
            brand="last_map_standing", video_id=vid_id, mp4_path=out_mp4, thumb_path=thumb_jpg,
            title=title, summary=episode.get("premise", ""), total_dur_sec=float(total_dur),
            timed_segments=_segs, privacy=privacy, upload_wave1_teaser=False, publish_at_iso=pub_at_iso,
        )
    except Exception as _v30e:
        print(f"[V30 APEX HOOK WARN] {_v30e}")

    print("[FACEBOOK REELS-ONLY] Long-form cross-post is disabled by owner policy.", flush=True)
    _sched_note = f"\n⏰ US Prime Go-Live: <code>{pub_at_iso}</code>" if pub_at_iso else ""
    send_telegram(
        f"🐶 <b>FACTS ABOUT DOGS (Long-Form LIVE!)</b>\n"
        f"{title}\nVoice: {ep_voice} | Template: {montage_tpl['id']}\n"
        f"https://www.youtube.com/watch?v={vid_id}{_sched_note}"
    )
    return out_mp4, vid_id


def run_longform(cfg, sim=None, out_dir=None, dry_run=False, demo_fast=False, privacy="public", force_city_id=None, topic=None, force_dog_id=None):
    """
    Long-form dispatcher. Default topic is now DOGS (Facts About Dogs Breed 101),
    per channel_config.json `longform_topic` / LMS_LONGFORM_TOPIC / --topic.
    Use topic="cities" to roll back to the Forgotten Cities engine.
    """
    resolved = (topic or os.environ.get("LMS_LONGFORM_TOPIC", "") or cfg.get("longform_topic", "") or "dogs").strip().lower()
    if resolved in {"dogs", "dog", "facts_about_dogs", "facts about dogs"}:
        return run_dog_longform(
            cfg, out_dir=out_dir, dry_run=dry_run, demo_fast=demo_fast, privacy=privacy,
            force_dog_id=force_dog_id or force_city_id,
        )
    return _run_city_longform(
        cfg, sim=sim, out_dir=out_dir, dry_run=dry_run, demo_fast=demo_fast,
        privacy=privacy, force_city_id=force_city_id,
    )


def run_fb_carousel(cfg, sim, out_dir, dry_run=False):
    sc = sim["scenario"]
    print(f"[FB CAROUSEL] Scenario: {sc['id']} | {sc['title_short']}")
    slides = render_fb_carousel_slides(sim, out_dir)
    print(f"[FB CAROUSEL] Rendered 3 square Saul Bass slides: {slides}")
    win = sim["winner"]["name"].replace("United States of America", "USA")
    ru = sim["runner_up"]["name"].replace("United States of America", "USA")
    f1 = sim["first_out"][0]["name"].replace("United States of America", "USA")
    msg = (
        f"🗺️ {sc['title_long']}\n\n"
        f"{sc['premise']}\n\n"
        f"Swipe through all 3 slides to see why {f1} falls first — and who survives the final {ru} vs {win} showdown!\n\n"
        f"Would YOUR home survive? Comment below 👇\n\n"
        f"#LastMapStanding #Geography #MapSimulation #DataVisualization #USStates #WorldMap"
    )
    if dry_run:
        return slides, msg
    if not fb_is_configured():
        print("[FB CAROUSEL] Skipped upload (set FB_PAGE_ID & FB_PAGE_ACCESS_TOKEN in GitHub Secrets)")
        return slides, None
    post_id = upload_fb_photo_carousel(slides, msg)
    mark_published(sc, mode="fb_carousel", video_id=post_id or "")
    send_telegram(f"📘 <b>LAST MAP STANDING (FB 3-Slide Photo Carousel LIVE!)</b>\n{sc['title_short']}\npost_id={post_id}")
    return slides, post_id


def run_fb_text(cfg, sim, dry_run=False):
    sc = sim["scenario"]
    print(f"[FB TEXT] Scenario: {sc['id']} | {sc['title_short']}")
    msg = generate_fb_text_discussion(sim)
    print("[FB TEXT] Preview:\n" + msg)
    if dry_run:
        return msg, None
    if not fb_is_configured():
        print("[FB TEXT] Skipped upload (set FB_PAGE_ID & FB_PAGE_ACCESS_TOKEN in GitHub Secrets)")
        return msg, None
    post_id = upload_fb_text_post(msg)
    mark_published(sc, mode="fb_text", video_id=post_id or "")
    send_telegram(f"💬 <b>LAST MAP STANDING (FB Text Debate Post LIVE!)</b>\n{sc['title_short']}\npost_id={post_id}")
    return msg, post_id


def generate_random_tiktok_delays(n_batch):
    """
    Generate 100% unpredictable, human-like random publish delays (in minutes from batch start at ~06:11 UTC)
    targeting US/EU PRIME PEAK HOURS (12:00-23:00 UTC = 7:00 AM-6:00 PM EST / 13:00-00:00 Algeria)!
    Uses OS entropy (SystemRandom) so NO two days ever post at the same time — even when n_batch == 1!
    """
    rng = random.SystemRandom()

    if n_batch <= 1:
        # Random US/EU Prime Peak slot: +6h15m to +14h20m from 06:11 UTC -> lands between 12:26 and 20:31 UTC!
        return [rng.randint(375, 860)]

    if n_batch == 2:
        # Video 1: US Morning/Midday (~12:00-15:30 UTC) | Video 2: US Late Afternoon/Evening (+5h15m..+7h50m)
        first_delay = rng.randint(350, 560)
        gap = rng.randint(315, 470)
        return [first_delay, min(1050, first_delay + gap)]

    if n_batch == 3:
        # Spread organically across US Morning -> Afternoon -> Evening (11:30 UTC .. 23:30 UTC)
        first_delay = rng.randint(315, 435)
        gaps = [rng.randint(235, 345), rng.randint(245, 365)]
        rng.shuffle(gaps)
        d1 = first_delay
        d2 = d1 + gaps[0]
        d3 = min(1070, d2 + gaps[1])
        return [d1, d2, d3]

    # 4-5 manual override
    first_delay = rng.randint(180, 300)
    delays = [first_delay]
    for _ in range(n_batch - 1):
        delays.append(min(1080, delays[-1] + rng.randint(175, 265)))
    return delays


def run_tiktok_character_65s(cfg, char, out_dir, dry_run=False, demo_fast=False, batch_idx=1, batch_total=1, delay_minutes=0, voice_audio=None, delay_seconds=None):
    """
    Generate & publish a Behance-inspired Swiss Editorial Noir 65s+ Historical Character video to TikTok ONLY.
    Never publishes to Facebook Reels or YouTube (those remain Last Map Standing maps).
    """
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, char)
    _, recent_templates = _load_recent_style_history()
    montage_tpl = select_montage_template(char["id"], recent_templates=recent_templates)
    prefix = f"{batch_idx:02d}_" if batch_total > 1 else ""
    tag = f"[TIKTOK CHAR 65s {batch_idx}/{batch_total}]"
    print(f"{tag} Character: {char['id']} | {char['name']} ({char['era_span']}) | Voice: {ep_voice} | Template: {montage_tpl['id']}")

    if demo_fast:
        script = f"{char['hook_fact']} {char['cta_question']}"
    else:
        script = generate_character_65s_script(char)
    print(f"{tag} Documentary script ready ({len(script.split())} words)")

    voice_mp3 = os.path.join(out_dir, f"{prefix}char_voice.mp3")
    sfx_wav = os.path.join(out_dir, f"{prefix}char_sfx.wav")
    mixed_m4a = os.path.join(out_dir, f"{prefix}char_mixed.m4a")
    out_mp4 = os.path.join(out_dir, f"{prefix}HX_TIKTOK_65S_{char['id']}.mp4")
    caption_txt = os.path.join(out_dir, f"{prefix}HX_TIKTOK_CAPTION_{char['id']}.txt")
    cache_dir = os.path.join(out_dir, f"{prefix}archive_cache_{char['id']}")

    plates_loaded = fetch_character_archive_plates(char, cache_dir=cache_dir, include_portrait=True, target_count=30)
    char_clips = fetch_character_video_clips(char, cache_dir=cache_dir, target_count=10)
    fetch_stats = get_last_archival_fetch_stats()
    print(
        f"{tag} Archival Media Loaded: {fetch_stats['real_count']}/{fetch_stats['total_count']} real photos + "
        f"{fetch_stats.get('real_video_count', 0)}/{fetch_stats.get('total_video_count', 0)} real video clips"
    )
    if not dry_run and not demo_fast and fetch_stats.get("real_count", 0) < 15:
        raise RuntimeError(
            f"{tag} Real historical photo check failed: only {fetch_stats.get('real_count', 0)}/{fetch_stats.get('total_count', 30)} fetched"
        )
    h_obj = hashlib.sha256(char["id"].encode("utf-8"))
    for pl in plates_loaded:
        h_obj.update(pl.resize((32, 32)).tobytes())
    miniature_sha256 = h_obj.hexdigest()
    _assert_unique_episode_miniature(miniature_sha256, char["id"])
    print(f"{tag} Unique Archival Cover Fingerprint locked (Frame 0..0.50s miniature): sha256={miniature_sha256[:16]}…")

    caption = build_character_tiktok_caption(char)
    with open(caption_txt, "w", encoding="utf-8") as cf:
        cf.write(caption + "\n")
    all_caps = os.path.join(out_dir, "ALL_TIKTOK_CAPTIONS.txt")
    with open(all_caps, "a", encoding="utf-8") as af:
        af.write(f"================ DOSSIER {batch_idx}/{batch_total}: {char['id']} ================\n")
        af.write(caption + "\n\n")

    if voice_audio and os.path.exists(voice_audio):
        import shutil
        if os.path.abspath(voice_audio) != os.path.abspath(voice_mp3):
            shutil.copy2(voice_audio, voice_mp3)
        words = align_words_to_audio(script, voice_mp3)
        print(f"{tag} Aligned {len(words)} words to provided voiceover: {voice_audio}")
    else:
        words = synthesize_voice(
            script,
            voice_mp3,
            voice=ep_voice,
            fallbacks=ep_fallbacks,
            rate=cfg.get("voice_rate_tiktok", "+2%"),
            pitch=cfg.get("voice_pitch", "-2Hz"),
        )
    vdur = get_audio_duration(voice_mp3)
    total_dur = max(6.0, vdur + 1.0) if demo_fast else max(64.0, vdur + 1.8)
    print(f"{tag} Voice={vdur:.1f}s -> Final Duration={total_dur:.1f}s")

    beat_starts, t_finale = compute_synced_beat_schedule(char, words, 0.50, total_dur)
    beat_cues = beat_starts[1:]
    print(f"{tag} Synced Beat Transitions: {[round(b, 2) for b in beat_starts]} | Verdict: {t_finale:.2f}s")
    synthesize_noir_documentary_soundscape(total_dur, beat_cues, t_finale, sfx_wav)
    mix_supernova_voice_and_sfx(voice_mp3, sfx_wav, mixed_m4a, total_dur)

    print(f"{tag} Rendering {total_dur:.1f}s Behance Swiss Editorial Noir Montage [{montage_tpl['id']}] (1080x1920 @ 30fps)...")
    render_character_9x16(
        char,
        words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=30,
        cache_dir=cache_dir,
        cta_label="NEXT DOSSIER TOMORROW  •  FOLLOW",
        montage_template=montage_tpl,
    )
    print(f"{tag} Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    actual_duration = get_audio_duration(out_mp4)
    if not demo_fast and actual_duration <= 60.0:
        raise RuntimeError(f"{tag} TikTok +60s QA failed: rendered duration is {actual_duration:.2f}s")
    # Verify Frame 0..0.20s opening frames carry the white-framed miniature cover (sequential read, zero seek ambiguity)
    import cv2 as _cv2_qa
    import numpy as _np_qa
    _cap_qa = _cv2_qa.VideoCapture(out_mp4)
    _ok0, _fr0 = _cap_qa.read()
    _ok6, _fr6 = False, None
    for _ in range(6):
        _ok6, _fr6 = _cap_qa.read()
    _cap_qa.release()
    if not (_ok0 and _ok6 and _fr0 is not None and _fr6 is not None):
        raise RuntimeError(f"{tag} Miniature cover QA failed: could not read opening cover frames")
    _diff_cover = float(_np_qa.mean(_np_qa.abs(_fr0.astype(_np_qa.float32) - _fr6.astype(_np_qa.float32))))
    if _diff_cover > 12.0:
        raise RuntimeError(f"{tag} Miniature cover QA failed: cover not held across 0..0.20s (diff={_diff_cover:.2f})")
    print(f"{tag} TikTok duration + Frame-0..0.50s miniature QA PASS: dur={actual_duration:.2f}s, cover_diff={_diff_cover:.2f}", flush=True)

    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_summary:
        try:
            with open(gh_summary, "a", encoding="utf-8") as sf:
                sf.write(f"## 🎞️ TikTok Character Dossier {batch_idx}/{batch_total} — `{char['name']}`\n")
                sf.write(f"- **Duration:** `{actual_duration:.1f}s` ✅ (Behance Swiss Editorial Noir)\n")
                sf.write(f"- **File:** `{os.path.basename(out_mp4)}`\n\n")
                sf.write("```text\n" + caption + "\n```\n\n")
        except Exception:
            pass

    if dry_run:
        return out_mp4, None

    pub_id = ""
    if buffer_is_configured():
        delay_m = max(0, int(delay_minutes))
        delay_s = int(delay_seconds) if (delay_seconds is not None and int(delay_seconds) > 0) else None
        pub_id = publish_tiktok_via_buffer(
            out_mp4,
            caption,
            delay_minutes=delay_m,
            thumbnail_offset_ms=0,
            delay_seconds=delay_s,
        )
        if delay_s:
            hrs, rem = divmod(delay_s, 3600)
            mins, secs = divmod(rem, 60)
            slot_note = f"SCHEDULED PUBLIC (+{hrs}h {mins:02d}m {secs:02d}s)"
        else:
            hrs, mins = divmod(delay_m, 60)
            slot_note = "LIVE NOW!" if delay_m == 0 else f"SCHEDULED PUBLIC (+{hrs}h {mins:02d}m)"
        send_telegram(
            f"🎞️ <b>HISTORY UNSEALED ARCHIVES {batch_idx}/{batch_total} — {char['name']} ({total_dur:.0f}s) {slot_note}</b>\n"
            f"Buffer post_id={pub_id}\n\n{caption}"
        )
    elif tiktok_is_configured():
        pub_id = upload_tiktok_inbox_draft(out_mp4)
        send_telegram(
            f"🎞️ <b>HISTORY UNSEALED ARCHIVES DRAFT — {char['name']} ({total_dur:.0f}s READY!)</b>\n"
            f"Open TikTok App → Inbox / Drafts & tap Post!\n\n{caption}"
        )
    else:
        print(f"{tag} Add BUFFER_API_KEY secret for 100% AUTOMATIC PUBLIC publishing!")

    mark_published({"id": char["id"], "title_short": char["title_short"], "title_long": char["title_short"]}, mode="tiktok", video_id=pub_id or f"artifact_{char['id']}")
    if pub_id:
        _record_tiktok_warmup_post(str(pub_id), char["id"], delay_minutes=max(0, int(delay_minutes)), delay_seconds=delay_seconds)
        _record_recent_style_history(voice=ep_voice, template_id=montage_tpl["id"])
        _record_episode_miniature(miniature_sha256, char["id"], out_mp4)
        receipt = {
            "brand": "History Unsealed Archives",
            "platform": "TikTok Only",
            "character_id": char["id"],
            "character_name": char["name"],
            "voice_id": ep_voice,
            "montage_template_id": montage_tpl["id"],
            "tiktok_post_id": str(pub_id),
            "miniature_sha256": miniature_sha256,
            "miniature_unique": True,
            "visual_identity": "HISTORY UNSEALED ARCHIVES // SWISS EDITORIAL NOIR",
            "published_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        os.makedirs(os.path.join(BASE_DIR, "state"), exist_ok=True)
        with open(os.path.join(BASE_DIR, "state", "tiktok_character_release_receipt.json"), "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=2, ensure_ascii=False)

    return out_mp4, pub_id


def main():
    parser = argparse.ArgumentParser(description="Last Map Standing V22 Autopilot (YouTube + Facebook + TikTok Characters)")
    parser.add_argument("--mode", choices=["short", "longform", "doglongform", "fb_versus_ab", "fb_before_after_whatif", "fb_before_after", "fb_what_if", "fb_carousel", "fb_text", "tiktok"], default="short")
    parser.add_argument("--topic", choices=["dogs", "cities"], default=None, help="Long-form topic: dogs (Facts About Dogs Breed 101, default) or cities (Forgotten Cities rollback)")
    parser.add_argument("--breed-id", default=None, help="Dog episode/breed id for --mode doglongform (e.g. labrador_retriever, labrador_vs_golden)")
    parser.add_argument("--scenario-id", default=None)
    parser.add_argument("--count", type=int, default=1, help="Number of Drafts to generate in one batch (TikTok mode: 1-5, default 3 in CI)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--demo-fast", action="store_true")
    parser.add_argument("--privacy", default="public", choices=["public", "unlisted", "private"])
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--voice-audio", default=None, help="Optional pre-synthesized narration audio path for TikTok Character rendering")
    args = parser.parse_args()
    if scheduled_build_is_held():
        print("[SUPERNOVA BUILD LOCK] Scheduled LMS video jobs are paused; no render and no publish.", flush=True)
        return
    explicit_dry = bool(args.dry_run)
    args.dry_run = force_dry_run(args.dry_run)
    if (not explicit_dry) and args.dry_run and os.environ.get("TIKTOK_WARMUP_JOB", "0").strip().lower() in {"1", "true", "yes", "on"}:
        raise RuntimeError("[TIKTOK LIVE GUARD] TIKTOK_WARMUP_JOB=1 but SUPERNOVA force_dry_run locked publishing (check TIKTOK_WARMUP_APPROVAL_TOKEN).")

    cfg = load_config()
    if args.out_dir:
        os.makedirs(args.out_dir, exist_ok=True)
        out_dir = args.out_dir
    else:
        out_dir = tempfile.mkdtemp(prefix="lms_v22_")

    if args.mode == "tiktok":
        n_batch = max(1, min(5, int(args.count or 1)))
        n_batch = _tiktok_warmup_remaining(n_batch, args.dry_run)
        if n_batch <= 0:
            print("[TIKTOK WARM-UP GUARD] Daily cap already reached — clean no-op.", flush=True)
            return
        if n_batch > 1 and args.scenario_id:
            print("[TIKTOK] --scenario-id supplied -> using it for Video 1 and auto-picking fresh entries for the rest.")

        batch_start_ts = time.time()
        publish_now = os.environ.get("TIKTOK_PUBLISH_NOW", "false").strip().lower() in {"1", "true", "yes", "on"}
        if publish_now and n_batch != 1:
            raise RuntimeError("Owner Share Now override is limited to exactly one TikTok video")
        campaign_delays_raw = os.environ.get("TIKTOK_CAMPAIGN_DELAYS", "").strip()
        managed_delays = [int(value.strip()) for value in campaign_delays_raw.split(",") if value.strip()] if campaign_delays_raw else []
        if managed_delays and len(managed_delays) != n_batch:
            raise RuntimeError(f"Managed timing count mismatch: delays={len(managed_delays)} videos={n_batch}")
        if managed_delays and any(b <= a for a, b in zip(managed_delays, managed_delays[1:])):
            raise RuntimeError("Managed TikTok delays must be strictly increasing")
        if managed_delays and any((b - a) < 60 for a, b in zip(managed_delays, managed_delays[1:])):
            raise RuntimeError("Managed TikTok videos require at least 60 minutes spacing")
        dmin_raw = os.environ.get("TIKTOK_DELAY_MIN", "").strip()
        dmax_raw = os.environ.get("TIKTOK_DELAY_MAX", "").strip()
        smin_raw = os.environ.get("TIKTOK_DELAY_SEC_MIN", "").strip()
        smax_raw = os.environ.get("TIKTOK_DELAY_SEC_MAX", "").strip()
        rand_delay_secs: list[int | None] = [None] * n_batch
        if publish_now:
            rand_delays = [0]
            schedule_label = "OWNER SHARE NOW"
        elif managed_delays:
            rand_delays = managed_delays
            schedule_label = "OWNER MANAGED SEPARATED US PEAK WINDOWS"
        elif n_batch == 1 and smin_raw and smax_raw:
            smin = max(30, int(smin_raw))
            smax = max(smin, int(smax_raw))
            sec_delay = random.SystemRandom().randint(smin, smax)
            if os.environ.get("TIKTOK_ENDLESS_RANDOM_MODE", "0").strip().lower() in {"1", "true", "yes", "on"}:
                min_pushed_m = _enforce_tiktok_min_gap_minutes(
                    sec_delay // 60,
                    min_gap_minutes=241,
                    max_gap_minutes=250,
                )
                if min_pushed_m > (sec_delay // 60):
                    sec_delay = min_pushed_m * 60 + random.SystemRandom().randint(30, 59)
            rand_delays = [sec_delay // 60]
            rand_delay_secs = [sec_delay]
            schedule_label = f"MICRO-JITTER RANDOM (+{smin}s..+{smax}s)"
        elif n_batch == 1 and dmin_raw and dmax_raw:
            dmin = max(0, int(dmin_raw))
            dmax = max(dmin, int(dmax_raw))
            raw_delay = random.SystemRandom().randint(dmin, dmax)
            if os.environ.get("TIKTOK_ENDLESS_RANDOM_MODE", "0").strip().lower() in {"1", "true", "yes", "on"}:
                raw_delay = _enforce_tiktok_min_gap_minutes(raw_delay, min_gap_minutes=241, max_gap_minutes=250)
            rand_delays = [raw_delay]
            schedule_label = f"HUMAN ANTI-BOT RANDOM (+{dmin}..{dmax}m, >=4h01m gap)"
        else:
            rand_delays = generate_random_tiktok_delays(n_batch)
            schedule_label = "VARIABLE US/EU PEAK"
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        print(f"[TIKTOK] Generated {schedule_label} schedule for {n_batch} videos:")
        sched_lines = []
        for idx_d, dm in enumerate(rand_delays):
            target_t = now_utc + datetime.timedelta(minutes=dm)
            gap_txt = "START" if idx_d == 0 else f"gap +{divmod(dm - rand_delays[idx_d - 1], 60)[0]}h {divmod(dm - rand_delays[idx_d - 1], 60)[1]:02d}m"
            line = f"  Video {idx_d + 1}/{n_batch}: +{dm // 60}h {dm % 60:02d}m ({target_t.strftime('%H:%M UTC')}) [{gap_txt}]"
            print(line)
            sched_lines.append(line)

        gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if gh_summary:
            try:
                with open(gh_summary, "a", encoding="utf-8") as sf:
                    sf.write("## Today's separated TikTok publish schedule\n```text\n")
                    sf.write("\n".join(sched_lines) + "\n```\n\n")
            except Exception:
                pass

        dry_used = set()
        for bi in range(1, n_batch + 1):
            force = args.scenario_id if bi == 1 else None
            target_dm = rand_delays[bi - 1]
            target_ds = rand_delay_secs[bi - 1]
            elapsed_s = int(time.time() - batch_start_ts)
            elapsed_m = elapsed_s // 60
            eff_delay_sec = max(30, target_ds - elapsed_s) if (target_ds is not None and target_ds > 0) else None
            eff_delay = 0 if target_dm == 0 else max(5, target_dm - elapsed_m)

            char = pick_next_character(force_id=force, mode="tiktok")
            if args.dry_run and char["id"] in dry_used:
                for cand in CURATED_CHARACTERS:
                    if cand["id"] not in dry_used:
                        char = cand
                        break
            dry_used.add(char["id"])
            run_tiktok_character_65s(
                cfg,
                char,
                out_dir,
                dry_run=args.dry_run,
                demo_fast=args.demo_fast,
                batch_idx=bi,
                batch_total=n_batch,
                delay_minutes=eff_delay,
                voice_audio=args.voice_audio,
                delay_seconds=eff_delay_sec,
            )
            if bi < n_batch and not args.dry_run and (buffer_is_configured() or tiktok_is_configured()):
                print("[TIKTOK] Cooling down 6s before next TikTok publish...")
                time.sleep(6)
        return

    if args.mode in ("longform", "doglongform"):
        _topic = args.topic or ("dogs" if args.mode == "doglongform" else None)
        run_longform(cfg, sim=None, out_dir=out_dir, dry_run=args.dry_run, demo_fast=args.demo_fast, privacy=args.privacy, force_city_id=args.scenario_id, topic=_topic, force_dog_id=args.breed_id or args.scenario_id)
        return

    selection_mode = "fb_reel_65s" if args.mode == "short" else args.mode
    sc = pick_next_scenario(mode=selection_mode, force_id=args.scenario_id)
    sim = simulate_scenario(sc)

    if args.mode == "short":
        run_short(cfg, sim, out_dir, dry_run=args.dry_run, privacy=args.privacy)
    elif args.mode in ("fb_versus_ab", "fb_before_after_whatif", "fb_before_after", "fb_what_if"):
        from fb_viral_single_cards import run_viral_single_card
        run_viral_single_card("last_map_standing", args.mode.replace("fb_", ""), out_dir=out_dir, dry_run=args.dry_run)
    elif args.mode == "fb_carousel":
        run_fb_carousel(cfg, sim, out_dir, dry_run=args.dry_run)
    else:
        run_fb_text(cfg, sim, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
