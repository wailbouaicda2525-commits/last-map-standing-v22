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
    render_character_cover_9x16,
    render_character_9x16,
    get_last_archival_fetch_stats,
    compute_synced_beat_schedule,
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
    upload_fb_photo_carousel,
    upload_fb_text_post,
    render_fb_carousel_slides,
    generate_fb_text_discussion,
)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def load_config():
    with open(os.path.join(BASE_DIR, "channel_config.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def pick_episode_voice(cfg, sc):
    """Rotate cleanly across 3 flagship US documentary narrators so episodes feel bespoke."""
    roster = cfg.get("voice_roster") or [cfg.get("voice", "en-US-AndrewNeural")]
    sid = sc.get("id", "lms")
    h = sum(ord(c) * (i + 5) for i, c in enumerate(sid))
    primary = roster[h % len(roster)]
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
    if slot and any(r.get("slot") == slot for r in today_rows):
        print(f"[FB WARM-UP GUARD] Slot {slot} already published today — clean no-op.", flush=True)
        return False
    if cap and len(today_rows) >= cap:
        print(f"[FB WARM-UP GUARD] Daily cap {cap} already reached — clean no-op.", flush=True)
        return False
    return True


def _record_facebook_reels_warmup_slot(video_id: str, scenario_id: str) -> None:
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


def _record_tiktok_warmup_post(post_id: str, scenario_id: str) -> None:
    """Record each accepted Buffer write so retries cannot exceed the warm-up cap."""
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    hist = json.load(open(hist_path, encoding="utf-8")) if os.path.exists(hist_path) else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    row = {
        "date": now.strftime("%Y-%m-%d"),
        "utc": now.strftime("%H:%M:%S"),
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
    # This 65s+ vertical Reel publishes exclusively to Facebook Reels ($0/mo) while TikTok runs on tiktok_autopilot.yml!
    if not fb_is_configured():
        raise RuntimeError("FB_PAGE_ID / FB_PAGE_ACCESS_TOKEN are required for the scheduled Facebook Reels warm-up")
    fb_desc = f"{sc['title_short']}\n\n{sc['premise']}\n\nWould your home survive? Tell us below! 👇\n\n#LastMapStanding #MapSimulation #Geography #USStates #WorldMap #DataVisualization"
    fb_vid = upload_fb_reel(out_mp4, fb_desc, thumb_path=short_thumb_jpg)
    if not fb_vid:
        raise RuntimeError("Facebook Reel upload returned no video id; warm-up history will not advance")
    print(f"[FB REEL 65s+ LIVE] id={fb_vid} (Facebook Reels only; zero YouTube Shorts)", flush=True)
    mark_published(sc, mode="fb_reel_65s", video_id=str(fb_vid))
    _record_facebook_reels_warmup_slot(str(fb_vid), sc["id"])
    send_telegram(f"🗺️📘 <b>LAST MAP STANDING — Facebook Reel 65s+ LIVE!</b>\n{sc['title_short']}\n📘 FB Reel ID: <code>{fb_vid}</code> (YouTube = Pure Long-Form Only)")
    return out_mp4, fb_vid


def run_longform(cfg, sim, out_dir, dry_run=False, demo_fast=False, privacy="public"):
    dry_run = force_dry_run(dry_run)
    if scheduled_build_is_held():
        print("[SUPERNOVA BUILD LOCK] Scheduled production is paused. Manual QA builds only; zero publishing.", flush=True)
        return None, None
    if not release_gate_allows(dry_run=dry_run):
        print("[V100] Last Map Standing held cleanly until the approved scheduled day.", flush=True)
        return None, None
    if not dry_run and os.environ.get("FORCE_PUBLISH", "0") != "1":
        from datetime import datetime as _dt_g, timezone as _tz_g
        _today_utc = _dt_g.now(_tz_g.utc).strftime("%Y-%m-%d")
        _lf_guard_p = os.path.join("state", "lms_longform_daily_guard.json")
        if os.path.exists(_lf_guard_p):
            try:
                if json.load(open(_lf_guard_p)).get("last_date_utc") == _today_utc:
                    print(f"[DAILY GUARD] Last Map Standing already published a Long-Form on {_today_utc} — skipping duplicate cleanly!", flush=True)
                    return None, None
            except Exception:
                pass
    sc = sim["scenario"]
    v100_plan = build_episode_plan(
        sc["title_long"], sc.get("max_day", ""), "last_map_standing", out_dir,
        history_path="state/v100_narrative_history.json",
    )
    sim["v100_plan"] = v100_plan
    sim["supernova"] = True
    write_build_manifest(
        os.path.join(out_dir, "supernova_build_manifest.json"), "last_map_standing",
        {"scenario": sc["id"], "narrative": v100_plan["architecture_id"], "publish_locked": dry_run},
    )
    th = get_theme_for_scenario(sc)
    layout = get_layout_variant(sc)
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, sc)
    print(
        f"[LONGFORM SUPERNOVA] Scenario: {sc['id']} | Narrative: {v100_plan['architecture_name']} | "
        f"Theme: {th['name']} | Layout: {layout} | Voice: {ep_voice} | {sc['title_long']}"
    )

    # 1) Generate V22.3 Multi-Theme Swiss Editorial Poster Thumbnail
    thumb_jpg = os.path.join(out_dir, f"LMS_THUMB_{sc['id']}.jpg")
    render_thumbnail_16x9(sim, thumb_jpg)
    longform_miniature_sha256 = _miniature_digest(thumb_jpg)
    _assert_unique_episode_miniature(longform_miniature_sha256, f"longform:{sc['id']}")
    print(
        f"[LONGFORM] Unique thumbnail rendered: {thumb_jpg} "
        f"sha256={longform_miniature_sha256[:16]}…"
    )

    # 2) Generate 6-act script (demo_fast produces compact ~36-second 6-act full showcase for local QA!)
    if demo_fast:
        ru_n = sim["runner_up"]["name"].replace("United States of America", "USA")
        win_n = sim["winner"]["name"].replace("United States of America", "USA")
        f1 = sim["first_out"][0]["name"].replace("United States of America", "USA")
        acts = [
            {"act_id": 0, "label": "ACT I — SIMULATION START", "scene_type": "map",
             "text": f"{sc['premise']} Only one survives to Day {sc['max_day']}."},
            {"act_id": 1, "label": "ACT II — FIRST COLLAPSE", "scene_type": "map",
             "text": f"Immediately, vulnerable territories like {f1} drop offline as early waves sweep across the map."},
            {"act_id": 2, "label": "ACT III — DATA BREAKDOWN", "scene_type": "chart1",
             "text": f"Look at the numbers behind {sim['chart1']['title'].lower()} separating top survivors from early casualties."},
            {"act_id": 3, "label": "ACT IV — HALFWAY COLLAPSE", "scene_type": "map_and_chart2",
             "text": "Past the halfway mark, secondary resource bottlenecks erase the middle tier across the board."},
            {"act_id": 4, "label": "ACT V — FINAL FIVE", "scene_type": "map",
             "text": f"Only five fortresses remain until two final contenders face off: {ru_n} versus {win_n}."},
            {"act_id": 5, "label": "ACT VI — FINAL VS SHOWDOWN", "scene_type": "vs_and_winner",
             "text": f"Side by side across all four survival pillars, {win_n} outlasts {ru_n} to become Last Map Standing."},
        ]
    else:
        adaptive_min = compute_adaptive_minutes(sim)
        print(f"[LONGFORM] Adaptive natural target runtime: {adaptive_min:.1f} min (arena={sc['arena']}, mechanic={sc['mechanic']})")
        acts = generate_longform_acts(sim, target_minutes=adaptive_min, v100_plan=v100_plan)

    # 3) Synthesize voice per act + concatenate seamlessly with exact act spans & word timings
    act_spans = []
    all_words = []
    act_mp3s = []
    cur_t = 0.0
    for act in acts:
        amp3 = os.path.join(out_dir, f"act_{act['act_id']}.mp3")
        awords = synthesize_voice(
            act["text"],
            amp3,
            voice=ep_voice,
            fallbacks=ep_fallbacks,
            rate=cfg.get("voice_rate_long", "+3%"),
            pitch=cfg.get("voice_pitch", "-2Hz"),
        )
        adur = get_audio_duration(amp3)
        for w in awords:
            all_words.append({"word": w["word"], "start": w["start"] + cur_t, "end": w["end"] + cur_t})
        act_spans.append({
            "act_id": act["act_id"],
            "label": act["label"],
            "scene_type": act["scene_type"],
            "start": cur_t,
            "end": cur_t + adur,
            "dur": adur,
        })
        act_mp3s.append(amp3)
        cur_t += adur

    concat_txt = os.path.join(out_dir, "acts_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in act_mp3s:
            f.write(f"file '{os.path.abspath(p)}'\n")
    full_voice = os.path.join(out_dir, "long_voice.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", full_voice],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    total_dur = cur_t + 1.8
    t_winner_rev = act_spans[-1]["start"] + act_spans[-1]["dur"] * 0.56
    act_cues = [sp["start"] for sp in act_spans[1:]]
    elim_cues = [act_spans[0]["start"] + 3.0 + i * ((act_spans[-1]["start"] - 4.0) / 14.0) for i in range(14)]

    sfx_wav = os.path.join(out_dir, "long_sfx.wav")
    mixed_m4a = os.path.join(out_dir, "long_mixed.m4a")
    synthesize_saul_bass_soundscape(total_dur, elim_cues, act_cues, t_winner_rev, sfx_wav)
    mix_supernova_voice_and_sfx(full_voice, sfx_wav, mixed_m4a, total_dur)

    out_mp4 = os.path.join(out_dir, f"LMS_LONG_{sc['id']}.mp4")
    print(f"[SUPERNOVA] Rendering {total_dur:.1f}s geospatial documentary (1920x1080 @ 24fps, narration-first)...")
    render_longform_16x9(sim, act_spans, all_words, mixed_m4a, total_dur, out_mp4, fps=24)
    print(f"[LONGFORM] Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")

    if dry_run:
        return out_mp4, thumb_jpg

    # Auto-chapters for YouTube description
    chap_lines = ["0:00 Introduction"]
    for sp in act_spans[1:]:
        mm = int(sp["start"] // 60)
        ss = int(sp["start"] % 60)
        chap_lines.append(f"{mm}:{ss:02d} {sp['label']}")
    chapters_str = "\n".join(chap_lines)

    try:
        from PIL import Image as _PILImg
        if os.path.exists(thumb_jpg):
            _PILImg.open(thumb_jpg).convert("RGB").save(thumb_jpg, "JPEG", quality=93, optimize=True, progressive=True, dpi=(500, 500))
    except Exception:
        pass
    _rt = sc["title_long"].strip()
    import re as _re_t
    title = (_rt[:76].rsplit(" ", 1)[0].rstrip(":,-— ") if len(_rt) > 76 else _rt)
    title = _re_t.sub(r"\s+(?:that|the|a|an|of|in|to|for|with|and|or|on|at|by|from|into)$", "", title, flags=_re_t.I).rstrip(":,-— ")
    desc = f"{sc['title_long']}\n\n{sc['premise']}\n\nCHAPTERS:\n{chapters_str}\n\n{cfg['description_footer']}\n\n{cfg['long_hashtags']}"
    pub_at_iso = pick_us_prime_publish_at("last_map_standing") if privacy == "public" else None
    if pub_at_iso:
        print(f"[US PRIME ROTATION] Scheduling native YouTube go-live at {pub_at_iso} (HD pre-processing ready!)", flush=True)
    vid_id = upload_video_to_youtube(
        out_mp4,
        title=title,
        description=desc,
        tags=cfg["default_tags"],
        privacy=privacy,
        thumbnail_path=thumb_jpg,
        category_id=cfg.get("category_id", "27"),
        publish_at=pub_at_iso,
    )
    mark_published(sc, mode="longform", video_id=vid_id)
    _record_episode_miniature(longform_miniature_sha256, f"longform:{sc['id']}", thumb_jpg)
    try:
        from datetime import datetime as _dt_g2, timezone as _tz_g2
        os.makedirs("state", exist_ok=True)
        json.dump({"last_date_utc": _dt_g2.now(_tz_g2.utc).strftime("%Y-%m-%d"), "video_id": vid_id, "title": title}, open("state/lms_longform_daily_guard.json", "w"), indent=2)
    except Exception:
        pass
    try:
        from v30_apex_engine import on_longform_published
        _segs = [(float(sp.get("start", 0)), float(sp.get("end", sp.get("start", 0) + 30)), sp.get("text", sp.get("label", ""))) for sp in act_spans]
        on_longform_published(
            brand="last_map_standing", video_id=vid_id, mp4_path=out_mp4, thumb_path=thumb_jpg,
            title=title, summary=sc.get("premise", ""), total_dur_sec=float(total_dur),
            timed_segments=_segs, privacy=privacy, upload_wave1_teaser=False, publish_at_iso=pub_at_iso,
        )
    except Exception as _v30e:
        print(f"[V30 APEX HOOK WARN] {_v30e}")

    print("[FACEBOOK REELS-ONLY] Long-form cross-post is disabled by owner policy.", flush=True)
    _sched_note = f"\n⏰ US Prime Go-Live: <code>{pub_at_iso}</code>" if pub_at_iso else ""
    send_telegram(f"🗺️ <b>LAST MAP STANDING (Long-Form LIVE!)</b>\n{title}\nhttps://www.youtube.com/watch?v={vid_id}{_sched_note}")
    return out_mp4, vid_id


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

def run_tiktok_65s(cfg, sim, out_dir, dry_run=False, batch_idx=1, batch_total=1, delay_minutes=0):
    """
    Generate & push a guaranteed 64-70s (>60s floor) TikTok Creator Rewards video for Last Map Standing!
    - Includes vertical FINAL 2 VS SHOWDOWN real-data comparison bars + Open-Loop Follow CTA.
    - Publishes PUBLIC automatically via Buffer Free GraphQL API ($0/mo unlimited, max 4/10 rolling slots)
      using truly randomized human-like spacing (no fixed posting clock!).
    """
    sc = sim["scenario"]
    th = get_theme_for_scenario(sc)
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, sc)
    prefix = f"{batch_idx:02d}_" if batch_total > 1 else ""
    tag = f"[TIKTOK 65s {batch_idx}/{batch_total}]"
    print(f"{tag} Scenario: {sc['id']} | Theme: {th['name']} | Voice: {ep_voice} | {sc['title_short']}")

    script = generate_tiktok_65s_script(sim)
    print(f"{tag} Creator Rewards script ready ({len(script.split())} words)")

    voice_mp3 = os.path.join(out_dir, f"{prefix}tiktok_voice.mp3")
    sfx_wav = os.path.join(out_dir, f"{prefix}tiktok_sfx.wav")
    mixed_m4a = os.path.join(out_dir, f"{prefix}tiktok_mixed.m4a")
    out_mp4 = os.path.join(out_dir, f"{prefix}LMS_TIKTOK_65S_{sc['id']}.mp4")
    cover_jpg = os.path.join(out_dir, f"{prefix}LMS_TIKTOK_COVER_{sc['id']}.jpg")
    caption_txt = os.path.join(out_dir, f"{prefix}LMS_TIKTOK_CAPTION_{sc['id']}.txt")

    render_short_thumbnail_9x16(sim, cover_jpg)
    miniature_sha256 = _miniature_digest(cover_jpg)
    _assert_unique_episode_miniature(miniature_sha256, sc["id"])
    print(f"{tag} Unique episode miniature locked: sha256={miniature_sha256[:16]}…")
    caption = build_tiktok_seo_caption(sim)
    with open(caption_txt, "w", encoding="utf-8") as cf:
        cf.write(caption + "\n")
    # Also append into a single ALL_CAPTIONS.txt for ultra-fast copy-paste across all 3 Drafts!
    all_caps = os.path.join(out_dir, "ALL_TIKTOK_CAPTIONS.txt")
    with open(all_caps, "a", encoding="utf-8") as af:
        af.write(f"================ DRAFT {batch_idx}/{batch_total}: {sc['id']} ================\n")
        af.write(caption + "\n\n")
    print(f"{tag} 9:16 Cover + SEO Caption saved ({cover_jpg})")

    # Slightly calmer +2% documentary pace -> precision 64-70s sweet spot for Creator Rewards (>60s rule!)
    words = synthesize_voice(
        script,
        voice_mp3,
        voice=ep_voice,
        fallbacks=ep_fallbacks,
        rate=cfg.get("voice_rate_tiktok", "+2%"),
        pitch=cfg.get("voice_pitch", "-2Hz"),
    )
    vdur = get_audio_duration(voice_mp3)
    # HARD CREATOR REWARDS FLOOR: guarantee >= 64.0s ALWAYS (just over 60s -> max Completion Rate + 100% paid!)
    total_dur = max(64.0, vdur + 1.8)
    print(f"{tag} Voice={vdur:.1f}s -> Final Duration={total_dur:.1f}s (Creator Rewards >=60s GUARANTEED)")

    t_win = max(12.0, total_dur - 5.4)
    elim_cues = [1.8 + i * ((t_win - 9.0) / 8.0) for i in range(8)]
    synthesize_saul_bass_soundscape(total_dur, elim_cues, [1.25, t_win - 7.8, t_win - 0.3], t_win, sfx_wav)
    mix_voice_and_sfx(voice_mp3, sfx_wav, mixed_m4a, total_dur)

    print(f"{tag} Rendering {total_dur:.1f}s V22.8 TikTok Video + FINAL 2 VS Showdown + Follow CTA (1080x1920 @ 30fps)...")
    render_short_9x16(
        sim,
        words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=30,
        show_vs_showdown=True,
        cta_label="NEXT MAP TOMORROW  •  FOLLOW",
    )
    print(f"{tag} Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    actual_duration = get_audio_duration(out_mp4)
    if actual_duration <= 60.0:
        raise RuntimeError(
            f"{tag} TikTok +60s QA failed: rendered duration is {actual_duration:.2f}s"
        )
    print(f"{tag} TikTok +60s QA PASS: rendered duration={actual_duration:.2f}s", flush=True)

    # Write convenient Copy-Paste Caption into GitHub Actions Step Summary when running in CI
    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_summary:
        try:
            with open(gh_summary, "a", encoding="utf-8") as sf:
                sf.write(f"## 🎵 Video {batch_idx}/{batch_total} — `{sc['id']}` (`{th['name']}`)\n")
                sf.write(f"- **Duration:** `{total_dur:.1f}s` ✅ (Creator Rewards >60s + FINAL 2 VS Showdown)\n")
                sf.write(f"- **File:** `{os.path.basename(out_mp4)}`\n\n")
                sf.write("```text\n" + caption + "\n```\n\n")
        except Exception:
            pass

    if dry_run:
        return out_mp4, None

    social_crosspost = os.environ.get("SOCIAL_CROSSPOST_FACEBOOK", "0").strip().lower() in {"1", "true", "yes", "on"}
    if social_crosspost and not _facebook_reels_warmup_slot_available(False):
        raise RuntimeError("[SOCIAL SLOT GUARD] Facebook slot is already used; TikTok cross-post was not attempted")

    pub_id = ""
    if buffer_is_configured():
        # Same frame-zero publication method as Behind The Curtain: the profile-safe cover is
        # physically baked into frame 0 and Buffer requests thumbnailOffset=0 exactly.
        delay_m = max(0, int(delay_minutes))
        pub_id = publish_tiktok_via_buffer(out_mp4, caption, delay_minutes=delay_m, thumbnail_offset_ms=0)
        hrs, mins = divmod(delay_m, 60)
        slot_note = "LIVE NOW!" if delay_m == 0 else f"RANDOM SCHEDULED PUBLIC (+{hrs}h {mins:02d}m)"
        send_telegram(
            f"🎵 <b>LAST MAP STANDING — TikTok {batch_idx}/{batch_total} ({total_dur:.0f}s) {slot_note}</b>\n"
            f"Buffer post_id={pub_id}\n\n{caption}"
        )
    elif tiktok_is_configured():
        pub_id = upload_tiktok_inbox_draft(out_mp4)
        send_telegram(
            f"🎵 <b>LAST MAP STANDING (TikTok Draft {batch_idx}/{batch_total} — {total_dur:.0f}s READY!)</b>\n"
            f"Open TikTok App → Inbox / Drafts & tap Post!\n\n{caption}"
        )
    else:
        print(f"{tag} Add BUFFER_API_KEY secret for 100% AUTOMATIC PUBLIC publishing ($0/mo unlimited via Buffer Free)!")

    mark_published(sc, mode="tiktok", video_id=pub_id or f"artifact_{sc['id']}")
    if pub_id:
        _record_tiktok_warmup_post(str(pub_id), sc["id"])
        _record_episode_miniature(miniature_sha256, sc["id"], cover_jpg)

    fb_vid = None
    if social_crosspost:
        if not pub_id:
            raise RuntimeError("[SOCIAL CROSS-POST] TikTok was not accepted; Facebook publication is blocked")
        if not fb_is_configured():
            raise RuntimeError("[SOCIAL CROSS-POST] FB_PAGE_ID / FB_PAGE_ACCESS_TOKEN are missing")
        fb_vid = upload_fb_reel(out_mp4, caption, thumb_path=cover_jpg)
        if not fb_vid:
            raise RuntimeError("[SOCIAL CROSS-POST] Facebook Reel returned no video id")
        _record_facebook_reels_warmup_slot(str(fb_vid), sc["id"])
        receipt = {
            "brand": "Last Map Standing",
            "scenario_id": sc["id"],
            "slot": os.environ.get("FB_WARMUP_SLOT", "").strip(),
            "tiktok_post_id": str(pub_id),
            "facebook_reel_id": str(fb_vid),
            "miniature_sha256": miniature_sha256,
            "miniature_unique": True,
            "visual_identity": "LMS GEO-DATA SATELLITE MAP",
            "published_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        os.makedirs(os.path.join(BASE_DIR, "state"), exist_ok=True)
        with open(os.path.join(BASE_DIR, "state", "social_release_receipt.json"), "w", encoding="utf-8") as fh:
            json.dump(receipt, fh, indent=2, ensure_ascii=False)
        print(f"[LMS SOCIAL CROSS-POST LIVE] TikTok={pub_id} Facebook={fb_vid}", flush=True)

    return out_mp4, pub_id


def run_tiktok_character_65s(cfg, char, out_dir, dry_run=False, demo_fast=False, batch_idx=1, batch_total=1, delay_minutes=0, voice_audio=None):
    """
    Generate & publish a Behance-inspired Swiss Editorial Noir 65s+ Historical Character video to TikTok ONLY.
    Never publishes to Facebook Reels or YouTube (those remain Last Map Standing maps).
    """
    ep_voice, ep_fallbacks = pick_episode_voice(cfg, char)
    prefix = f"{batch_idx:02d}_" if batch_total > 1 else ""
    tag = f"[TIKTOK CHAR 65s {batch_idx}/{batch_total}]"
    print(f"{tag} Character: {char['id']} | {char['name']} ({char['era_span']}) | Voice: {ep_voice}")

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

    plates_loaded = fetch_character_archive_plates(char, cache_dir=cache_dir, include_portrait=True)
    fetch_stats = get_last_archival_fetch_stats()
    print(f"{tag} Archival Photos Loaded: {fetch_stats['real_count']}/{fetch_stats['total_count']} real historical images")
    if not dry_run and not demo_fast and fetch_stats.get("real_count", 0) < 3:
        raise RuntimeError(
            f"{tag} Real historical photo check failed: only {fetch_stats.get('real_count', 0)}/{fetch_stats.get('total_count', 6)} fetched"
        )
    h_obj = hashlib.sha256(char["id"].encode("utf-8"))
    for pl in plates_loaded:
        h_obj.update(pl.resize((32, 32)).tobytes())
    miniature_sha256 = h_obj.hexdigest()
    _assert_unique_episode_miniature(miniature_sha256, char["id"])
    print(f"{tag} Unique Archival Episode Fingerprint locked (no miniature): sha256={miniature_sha256[:16]}…")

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

    beat_starts, t_finale = compute_synced_beat_schedule(char, words, 0.0, total_dur)
    beat_cues = beat_starts[1:]
    print(f"{tag} Synced Beat Transitions: {[round(b, 2) for b in beat_starts]} | Verdict: {t_finale:.2f}s")
    synthesize_noir_documentary_soundscape(total_dur, beat_cues, t_finale, sfx_wav)
    mix_supernova_voice_and_sfx(voice_mp3, sfx_wav, mixed_m4a, total_dur)

    print(f"{tag} Rendering {total_dur:.1f}s Behance Swiss Editorial Noir Montage (1080x1920 @ 30fps)...")
    render_character_9x16(
        char,
        words,
        mixed_m4a,
        total_dur,
        out_mp4,
        fps=30,
        cache_dir=cache_dir,
        cta_label="NEXT DOSSIER TOMORROW  •  FOLLOW",
    )
    print(f"{tag} Render complete: {out_mp4} ({os.path.getsize(out_mp4) / 1e6:.2f} MB)")
    actual_duration = get_audio_duration(out_mp4)
    if not demo_fast and actual_duration <= 60.0:
        raise RuntimeError(f"{tag} TikTok +60s QA failed: rendered duration is {actual_duration:.2f}s")
    print(f"{tag} TikTok duration QA PASS: rendered duration={actual_duration:.2f}s", flush=True)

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
        pub_id = publish_tiktok_via_buffer(out_mp4, caption, delay_minutes=delay_m, thumbnail_offset_ms=0)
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
        _record_tiktok_warmup_post(str(pub_id), char["id"])
        _record_episode_miniature(miniature_sha256, char["id"], out_mp4)
        receipt = {
            "brand": "History Unsealed Archives",
            "platform": "TikTok Only",
            "character_id": char["id"],
            "character_name": char["name"],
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
    parser.add_argument("--mode", choices=["short", "longform", "fb_versus_ab", "fb_before_after_whatif", "fb_before_after", "fb_what_if", "fb_carousel", "fb_text", "tiktok", "lms_tiktok"], default="short")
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

    if args.mode in ("tiktok", "lms_tiktok"):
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
        if publish_now:
            rand_delays = [0]
            schedule_label = "OWNER SHARE NOW"
        elif managed_delays:
            rand_delays = managed_delays
            schedule_label = "OWNER MANAGED SEPARATED US PEAK WINDOWS"
        elif n_batch == 1 and dmin_raw and dmax_raw:
            dmin = max(0, int(dmin_raw))
            dmax = max(dmin, int(dmax_raw))
            rand_delays = [random.SystemRandom().randint(dmin, dmax)]
            schedule_label = f"HUMAN ANTI-BOT RANDOM (+{dmin}..{dmax}m)"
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
            elapsed_m = int((time.time() - batch_start_ts) // 60)
            eff_delay = 0 if target_dm == 0 else max(5, target_dm - elapsed_m)

            if args.mode == "tiktok":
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
                )
            else:
                sc = pick_next_scenario(mode="tiktok", force_id=force)
                if args.dry_run and sc["id"] in dry_used:
                    from scenario_engine_v22 import build_infinite_catalog
                    for cand in build_infinite_catalog():
                        if cand["id"] not in dry_used:
                            sc = cand
                            break
                dry_used.add(sc["id"])
                sim = simulate_scenario(sc)
                run_tiktok_65s(
                    cfg,
                    sim,
                    out_dir,
                    dry_run=args.dry_run,
                    batch_idx=bi,
                    batch_total=n_batch,
                    delay_minutes=eff_delay,
                )
            if bi < n_batch and not args.dry_run and (buffer_is_configured() or tiktok_is_configured()):
                print("[TIKTOK] Cooling down 6s before next TikTok publish...")
                time.sleep(6)
        return

    selection_mode = "fb_reel_65s" if args.mode == "short" else args.mode
    sc = pick_next_scenario(mode=selection_mode, force_id=args.scenario_id)
    sim = simulate_scenario(sc)

    if args.mode == "short":
        run_short(cfg, sim, out_dir, dry_run=args.dry_run, privacy=args.privacy)
    elif args.mode == "longform":
        run_longform(cfg, sim, out_dir, dry_run=args.dry_run, demo_fast=args.demo_fast, privacy=args.privacy)
    elif args.mode in ("fb_versus_ab", "fb_before_after_whatif", "fb_before_after", "fb_what_if"):
        from fb_viral_single_cards import run_viral_single_card
        run_viral_single_card("last_map_standing", args.mode.replace("fb_", ""), out_dir=out_dir, dry_run=args.dry_run)
    elif args.mode == "fb_carousel":
        run_fb_carousel(cfg, sim, out_dir, dry_run=args.dry_run)
    else:
        run_fb_text(cfg, sim, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
