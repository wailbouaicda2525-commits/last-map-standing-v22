#!/usr/bin/env python3
"""
empire_morning_monitor.py — Daily 08:00 DZ Executive Telegram Dashboard & Health Monitor
======================================================================================
Monitors the entire 6-repo / 4-YouTube / 4-Facebook / 2-TikTok / 2-Pinterest Empire:
  1. cron-job.org live health audit (all active jobs + instant failure alerts)
  2. GitHub Actions last-24h run summary across all 6 active repositories
  3. YouTube Data API v3 live stats + 24h growth delta (Subs, Views, Videos) for all 4 channels
  4. Facebook Pages (LMS live + all 4 pages workflow health)
  5. TikTok FR 30-day warm-up phase tracker + Buffer live queue count
  6. Pinterest + Blogger V4 last-24h output count
Sends one crisp, scannable executive briefing to Telegram & persists daily baseline JSON.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

OWNER = "wailbouaicda2525-commits"
STATE_FILE = Path("empire_monitor_state.json")
TIKTOK_ANCHOR = dt.date(2026, 11, 28)

REPOS = [
    ("behind-the-curtain-v15", "🎬 Behind The Curtain"),
    ("history-unsealed-v15", "📜 History Unsealed"),
    ("last-map-standing-v22", "🗺️ Last Map Standing"),
    ("blockville-3d-autopilot", "🧱 Watch Block Ville"),
    ("-planner-2027-autopilot", "📌 Pinterest Planner"),
    ("unsealed-pinterest-autopilot", "📌 Pinterest History"),
]

YT_CHANNELS = [
    ("behind_the_curtain", "Behind The Curtain", "UCL-K8JsZ68sjxMLB_bPmqGw"),
    ("history_unsealed", "History Unsealed", "UCsY737TSMuh7KhpfzG3lFgw"),
    ("watch_block_ville", "Watch Block Ville", "UCSY2Ivgb18o3E66CklU56Rg"),
    ("last_map_standing", "Last Map Standing", "MINE"),
]


def _fmt_num(n: int) -> str:
    return f"{int(n):,}"


def _fmt_delta(cur: int, prev: Optional[int]) -> str:
    if prev is None:
        return ""
    d = int(cur) - int(prev)
    if d > 0:
        return f" (<b>+{d:,}</b>)"
    if d < 0:
        return f" ({d:,})"
    return " (+0)"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def check_cronjobs(api_key: str) -> Tuple[int, int, List[str]]:
    """Returns (enabled_count, healthy_count, list_of_alerts)."""
    if not api_key:
        return 0, 0, ["CRONJOB_API_KEY غير مضبوط"]
    try:
        r = requests.get(
            "https://api.cron-job.org/jobs",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=25,
        )
        r.raise_for_status()
        jobs = r.json().get("jobs") or []
        enabled = [j for j in jobs if j.get("enabled")]
        alerts: List[str] = []
        healthy = 0
        # lastStatus: 0=unknown/never ran yet, 1=OK, >=2=error (2=DNS, 3=conn, 4=HTTP err, 5=timeout...)
        for j in enabled:
            st = int(j.get("lastStatus") or 0)
            if st in (0, 1):
                healthy += 1
            else:
                title = (j.get("title") or f"Job #{j.get('jobId')}")[:46]
                alerts.append(f"Cron #{j.get('jobId')} ({title}): status={st}")
        return len(enabled), healthy, alerts
    except Exception as exc:
        return 0, 0, [f"خطأ في فحص cron-job.org: {exc}"]


def check_github_24h(gh_pat: str) -> Tuple[Dict[str, Tuple[int, int]], List[str]]:
    """Returns ({repo: (ok_count, fail_count)}, alerts)."""
    if not gh_pat:
        return {}, ["GH_MONITOR_PAT غير مضبوط"]
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json"}
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)
    summary: Dict[str, Tuple[int, int]] = {}
    alerts: List[str] = []

    for repo, label in REPOS:
        try:
            r = requests.get(
                f"https://api.github.com/repos/{OWNER}/{repo}/actions/runs?per_page=35",
                headers=hdr,
                timeout=20,
            )
            r.raise_for_status()
            runs = r.json().get("workflow_runs") or []
            ok_c, fail_c = 0, 0
            latest_by_wf: Dict[str, str] = {}
            for run in runs:
                if run.get("status") != "completed":
                    continue
                wf_key = run.get("path") or run.get("name") or "wf"
                concl = run.get("conclusion") or ""
                if wf_key not in latest_by_wf:
                    latest_by_wf[wf_key] = concl
                    if concl == "failure" and dt.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")) >= cutoff:
                        wf_name = (run.get("name") or wf_key)[:36]
                        alerts.append(f"{label}: فشل غير مُصلح في <code>{html.escape(wf_name)}</code>")
                created = dt.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
                if created < cutoff:
                    continue
                if concl == "success":
                    ok_c += 1
                elif concl == "failure" and latest_by_wf.get(wf_key) == "failure":
                    fail_c += 1
            summary[repo] = (ok_c, fail_c)
        except Exception as exc:
            summary[repo] = (0, 0)
            alerts.append(f"{label}: تعذر فحص GitHub ({str(exc)[:60]})")
    return summary, alerts


def fetch_youtube_stats() -> Tuple[Dict[str, Dict[str, int]], List[str]]:
    """Fetches live subscriberCount, viewCount, videoCount for all 4 YouTube channels."""
    cid = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        return {}, ["بيانات YouTube OAuth غير مضبوطة"]
    try:
        tok_r = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": cid,
                "client_secret": csec,
                "refresh_token": rtok,
                "grant_type": "refresh_token",
            },
            timeout=20,
        )
        tok_r.raise_for_status()
        access_tok = tok_r.json()["access_token"]
        hdr = {"Authorization": f"Bearer {access_tok}"}

        out: Dict[str, Dict[str, int]] = {}
        # 1) Batch-fetch public channels by ID
        pub_ids = [cid_i for _, _, cid_i in YT_CHANNELS if cid_i != "MINE"]
        r1 = requests.get(
            "https://www.googleapis.com/youtube/v3/channels",
            params={"part": "statistics,snippet", "id": ",".join(pub_ids)},
            headers=hdr,
            timeout=20,
        )
        r1.raise_for_status()
        by_id = {it["id"]: it for it in (r1.json().get("items") or [])}
        for key, _, ch_id in YT_CHANNELS:
            if ch_id != "MINE" and ch_id in by_id:
                st = by_id[ch_id].get("statistics") or {}
                out[key] = {
                    "subs": int(st.get("subscriberCount") or 0),
                    "views": int(st.get("viewCount") or 0),
                    "videos": int(st.get("videoCount") or 0),
                }

        # 2) Fetch LMS channel via mine=true
        r2 = requests.get(
            "https://www.googleapis.com/youtube/v3/channels",
            params={"part": "statistics,snippet", "mine": "true"},
            headers=hdr,
            timeout=20,
        )
        r2.raise_for_status()
        mine_items = r2.json().get("items") or []
        if mine_items:
            st = mine_items[0].get("statistics") or {}
            out["last_map_standing"] = {
                "subs": int(st.get("subscriberCount") or 0),
                "views": int(st.get("viewCount") or 0),
                "videos": int(st.get("videoCount") or 0),
            }
        return out, []
    except Exception as exc:
        return {}, [f"خطأ في قراءة إحصائيات يوتيوب: {str(exc)[:80]}"]


def check_facebook_lms() -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Checks Last Map Standing FB page token liveness + follower count."""
    pid = os.environ.get("FB_PAGE_ID", "").strip()
    ptok = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not (pid and ptok):
        return None, []
    try:
        r = requests.get(
            f"https://graph.facebook.com/v24.0/{pid}",
            params={"fields": "name,followers_count,fan_count", "access_token": ptok},
            timeout=15,
        )
        if r.status_code >= 400:
            return None, [f"تحذير Meta Token على Last Map Standing: HTTP {r.status_code}"]
        d = r.json()
        return {
            "name": d.get("name", "Last Map Standing"),
            "followers": int(d.get("followers_count") or d.get("fan_count") or 0),
        }, []
    except Exception as exc:
        return None, [f"تعذر فحص صفحة فيسبوك: {str(exc)[:60]}"]


def check_tiktok_buffer() -> str:
    """Computes current 30-day TikTok FR warm-up phase & verifies Buffer API liveness."""
    today = dt.datetime.now(dt.timezone.utc).date()
    day_n = (today - TIKTOK_ANCHOR).days
    if day_n < 3:
        left = 3 - day_n
        phase = f"المرحلة 0 (تهدئة آمنة — الانطلاق بعد <b>{left}</b> يوم في 1 ديسمبر)"
    elif day_n <= 9:
        phase = f"المرحلة 1 (يوم {day_n}/30 — فيديو واحد كل يومين)"
    elif day_n <= 17:
        phase = f"المرحلة 2 (يوم {day_n}/30 — فيديو واحد يومياً)"
    elif day_n <= 27:
        phase = f"المرحلة 3 (يوم {day_n}/30 — فيديوهان يومياً)"
    else:
        phase = f"المرحلة 4 (السرعة القصوى — 3 فيديوهات يومياً 🔥)"

    buf_key = os.environ.get("BUFFER_API_KEY", "").strip()
    buf_ok = ""
    if buf_key:
        try:
            r = requests.post(
                "https://api.buffer.com",
                headers={"Authorization": f"Bearer {buf_key}", "Content-Type": "application/json"},
                json={"query": "{ account { organizations { id } } }"},
                timeout=15,
            )
            buf_ok = " · Buffer متصل ✅" if r.status_code == 200 and "errors" not in r.text else " · ⚠️ تحقق من Buffer"
        except Exception:
            buf_ok = " · ⚠️ تعذر فحص Buffer"
    return f"{phase}{buf_ok}"


def send_telegram_message(text: str) -> None:
    tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    cid = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not (tok and cid):
        raise RuntimeError("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID missing!")

    # Split cleanly if over 3900 chars
    chunks: List[str] = []
    cur = text
    while len(cur) > 3900:
        cut = cur.rfind("\n", 0, 3900)
        if cut < 500:
            cut = 3900
        chunks.append(cur[:cut])
        cur = cur[cut:].lstrip("\n")
    chunks.append(cur)

    for idx, ch in enumerate(chunks, 1):
        r = requests.post(
            f"https://api.telegram.org/bot{tok}/sendMessage",
            json={
                "chat_id": cid,
                "text": ch,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=20,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"Telegram HTTP {r.status_code}: {r.text[:250]}")
        print(f"[TELEGRAM SENT] chunk {idx}/{len(chunks)} ({len(ch)} chars)", flush=True)


def main() -> None:
    prev_state = _load_state()
    prev_yt = prev_state.get("youtube") or {}

    now_dz = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)
    date_str = now_dz.strftime("%Y-%m-%d · %H:%M DZ")

    cron_total, cron_ok, cron_alerts = check_cronjobs(os.environ.get("CRONJOB_API_KEY", "").strip())
    gh_summary, gh_alerts = check_github_24h(os.environ.get("GH_MONITOR_PAT", "").strip())
    yt_stats, yt_alerts = fetch_youtube_stats()
    fb_lms, fb_alerts = check_facebook_lms()
    tt_status = check_tiktok_buffer()

    all_alerts = cron_alerts + gh_alerts + yt_alerts + fb_alerts

    if not all_alerts:
        banner = "🟢 <b>كل الأنظمة شغّالة 100% بلا أي خلل!</b>"
    else:
        banner = f"🔴 <b>تنبيه: يوجد {len(all_alerts)} ملاحظة تحتاج نظرة سريعة!</b>"

    lines: List[str] = [
        f"☀️ <b>التقرير الصباحي للإمبراطورية</b>",
        f"📅 <code>{date_str}</code>",
        banner,
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "▶️ <b>يوتيوب (القنوات الـ 4 — آخر 24 ساعة):</b>",
    ]

    tot_subs, tot_views, tot_vids = 0, 0, 0
    prev_tot_subs, prev_tot_views = 0, 0
    has_prev_tot = bool(prev_yt)

    for key, label, _ in YT_CHANNELS:
        cur = yt_stats.get(key)
        p = prev_yt.get(key) or {}
        if not cur:
            lines.append(f"• <b>{label}:</b> ⚠️ تعذر الجلب")
            continue
        tot_subs += cur["subs"]
        tot_views += cur["views"]
        tot_vids += cur["videos"]
        if key in prev_yt:
            prev_tot_subs += int(p.get("subs", 0))
            prev_tot_views += int(p.get("views", 0))
        else:
            has_prev_tot = False

        ds = _fmt_delta(cur["subs"], p.get("subs"))
        dv = _fmt_delta(cur["views"], p.get("views"))
        dn = _fmt_delta(cur["videos"], p.get("videos"))
        lines.append(
            f"• <b>{label}</b>\n"
            f"  👥 {_fmt_num(cur['subs'])}{ds} | 👁 {_fmt_num(cur['views'])}{dv} | 🎬 {cur['videos']}{dn}"
        )

    tot_ds = _fmt_delta(tot_subs, prev_tot_subs if has_prev_tot else None)
    tot_dv = _fmt_delta(tot_views, prev_tot_views if has_prev_tot else None)
    lines.append(f"📊 <b>المجموع:</b> 👥 {_fmt_num(tot_subs)}{tot_ds} · 👁 {_fmt_num(tot_views)}{tot_dv}")

    # GitHub 24h execution & output
    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🤖 <b>نشاط السيرفرات والنشر (آخر 24 ساعة):</b>"]
    total_ok_24h = 0
    total_fail_24h = 0
    for repo, label in REPOS:
        ok_c, fail_c = gh_summary.get(repo, (0, 0))
        total_ok_24h += ok_c
        total_fail_24h += fail_c
        badge = "✅" if fail_c == 0 else "⚠️"
        fail_txt = f" · ❌ {fail_c} فشل" if fail_c else ""
        lines.append(f"{badge} {label}: <b>{ok_c}</b> عملية ناجحة{fail_txt}")

    # Facebook + TikTok + Crons
    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "⚡ <b>صحة المنصّات والجدولة:</b>"]
    cron_badge = "✅" if cron_ok == cron_total and cron_total > 0 else "⚠️"
    lines.append(f"{cron_badge} <b>cron-job.org:</b> {cron_ok}/{cron_total} مهمة مفعّلة وسليمة")
    if fb_lms:
        p_fb = (prev_state.get("fb_lms_followers"))
        lines.append(f"📘 <b>Facebook API:</b> متصل ✅ (LMS: {_fmt_num(fb_lms['followers'])}{_fmt_delta(fb_lms['followers'], p_fb)} متابع)")
    else:
        lines.append("📘 <b>Facebook Pages (4):</b> مراقَبة عبر GitHub Actions أعلاه")
    lines.append(f"🎵 <b>TikTok FR:</b> {tt_status}")

    if all_alerts:
        lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🚨 <b>التنبيهات الفورية:</b>"]
        for al in all_alerts[:8]:
            lines.append(f"• {al}")
        if len(all_alerts) > 8:
            lines.append(f"• ... و {len(all_alerts) - 8} تنبيهات أخرى")

    lines += ["", "🌍 <i>كل القنوات الـ 4 مفعّلة بـ 8 لغات + فيسبوك بلا كاروسيل</i>"]
    msg = "\n".join(lines)

    # Persist today's snapshot for tomorrow's +24h delta!
    new_state = {
        "updated_at_dz": date_str,
        "youtube": yt_stats or prev_yt,
        "fb_lms_followers": fb_lms["followers"] if fb_lms else prev_state.get("fb_lms_followers"),
        "last_24h_ok": total_ok_24h,
        "last_24h_fail": total_fail_24h,
    }
    _save_state(new_state)

    if "--dry-run" in sys.argv:
        print(msg)
        return
    send_telegram_message(msg)


if __name__ == "__main__":
    main()
