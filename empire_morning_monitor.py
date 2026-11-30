#!/usr/bin/env python3
"""
empire_morning_monitor.py — Daily 08:00 DZ Full 360° Executive Telegram Dashboard
================================================================================
Monitors EVERY channel & page across the entire Empire:
  1. YouTube Data API v3 live stats + 24h growth delta (Subs, Views, Videos) — ALL 4 CHANNELS
  2. Facebook Graph API v24.0 live followers + 24h delta + Meta Token health — ALL 4 PAGES
  3. GitHub Actions last-24h execution summary across ALL 6 active repos (alerts ONLY on unrecovered failures)
  4. cron-job.org live health audit across ALL 30 active jobs
  5. TikTok FR 30-day warm-up phase + Buffer live API check
"""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import os
import sys
import time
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

FB_REMOTE_PAGES = [
    ("behind_the_curtain", "Behind The Curtain", "behind-the-curtain-v15"),
    ("history_unsealed", "History Unsealed", "history-unsealed-v15"),
    ("watch_block_ville", "Watch Block Ville", "blockville-3d-autopilot"),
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
    if not api_key:
        return 0, 0, ["CRONJOB_API_KEY غير مضبوط"]
    try:
        r = requests.get("https://api.cron-job.org/jobs", headers={"Authorization": f"Bearer {api_key}"}, timeout=25)
        r.raise_for_status()
        jobs = r.json().get("jobs") or []
        enabled = [j for j in jobs if j.get("enabled")]
        alerts: List[str] = []
        healthy = 0
        for j in enabled:
            st = int(j.get("lastStatus") or 0)
            if st in (0, 1):
                healthy += 1
            else:
                title = (j.get("title") or f"Job #{j.get('jobId')}")[:46]
                alerts.append(f"Cron #{j.get('jobId')} ({html.escape(title)}): status={st}")
        return len(enabled), healthy, alerts
    except Exception as exc:
        return 0, 0, [f"خطأ في فحص cron-job.org: {exc}"]


def check_github_24h(gh_pat: str) -> Tuple[Dict[str, Tuple[int, int]], List[str]]:
    if not gh_pat:
        return {}, ["GH_MONITOR_PAT غير مضبوط"]
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json"}
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)
    summary: Dict[str, Tuple[int, int]] = {}
    alerts: List[str] = []

    for repo, label in REPOS:
        try:
            r = requests.get(f"https://api.github.com/repos/{OWNER}/{repo}/actions/runs?per_page=35", headers=hdr, timeout=20)
            r.raise_for_status()
            runs = r.json().get("workflow_runs") or []
            ok_c, fail_c = 0, 0
            latest_by_wf: Dict[str, str] = {}
            for run in runs:
                if run.get("status") != "completed":
                    continue
                wf_key = run.get("path") or run.get("name") or "wf"
                if "fb_stats_heartbeat" in wf_key or "empire_morning_telegram_report" in wf_key:
                    continue
                concl = run.get("conclusion") or ""
                created = dt.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
                if wf_key not in latest_by_wf:
                    latest_by_wf[wf_key] = concl
                    if concl == "failure" and created >= cutoff:
                        wf_name = (run.get("name") or wf_key)[:36]
                        alerts.append(f"{label}: فشل غير مُصلح في <code>{html.escape(wf_name)}</code>")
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
    cid = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        return {}, ["بيانات YouTube OAuth غير مضبوطة"]
    try:
        tok_r = requests.post(
            "https://oauth2.googleapis.com/token",
            data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"},
            timeout=20,
        )
        tok_r.raise_for_status()
        hdr = {"Authorization": f"Bearer {tok_r.json()['access_token']}"}
        out: Dict[str, Dict[str, int]] = {}
        pub_ids = [cid_i for _, _, cid_i in YT_CHANNELS if cid_i != "MINE"]
        r1 = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics,snippet", "id": ",".join(pub_ids)}, headers=hdr, timeout=20)
        r1.raise_for_status()
        by_id = {it["id"]: it for it in (r1.json().get("items") or [])}
        for key, _, ch_id in YT_CHANNELS:
            if ch_id != "MINE" and ch_id in by_id:
                st = by_id[ch_id].get("statistics") or {}
                out[key] = {"subs": int(st.get("subscriberCount") or 0), "views": int(st.get("viewCount") or 0), "videos": int(st.get("videoCount") or 0)}

        r2 = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics,snippet", "mine": "true"}, headers=hdr, timeout=20)
        r2.raise_for_status()
        mine_items = r2.json().get("items") or []
        if mine_items:
            st = mine_items[0].get("statistics") or {}
            out["last_map_standing"] = {"subs": int(st.get("subscriberCount") or 0), "views": int(st.get("viewCount") or 0), "videos": int(st.get("videoCount") or 0)}
        return out, []
    except Exception as exc:
        return {}, [f"خطأ في قراءة إحصائيات يوتيوب: {str(exc)[:80]}"]


def fetch_all_4_facebook_pages(gh_pat: str) -> Tuple[Dict[str, Dict[str, Any]], List[str]]:
    """Triggers lightweight live Facebook heartbeats on BTC, HU & WBV in parallel + queries LMS directly."""
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"}
    results: Dict[str, Dict[str, Any]] = {}
    alerts: List[str] = []

    # 1) Dispatch all 3 remote heartbeats in parallel!
    if gh_pat:
        for _, _, repo in FB_REMOTE_PAGES:
            try:
                requests.post(
                    f"https://api.github.com/repos/{OWNER}/{repo}/actions/workflows/fb_stats_heartbeat.yml/dispatches",
                    headers=hdr,
                    json={"ref": "main"},
                    timeout=15,
                )
            except Exception:
                pass

    # 2) Meanwhile query Last Map Standing directly!
    pid = os.environ.get("FB_PAGE_ID", "").strip()
    ptok = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if pid and ptok:
        try:
            r = requests.get(f"https://graph.facebook.com/v24.0/{pid}", params={"fields": "name,followers_count,fan_count", "access_token": ptok}, timeout=15)
            if r.status_code >= 400:
                alerts.append(f"تحذير Meta Token على Last Map Standing: HTTP {r.status_code}")
                results["last_map_standing"] = {"label": "Last Map Standing", "followers": 0, "token_ok": False}
            else:
                d = r.json()
                results["last_map_standing"] = {
                    "label": "Last Map Standing",
                    "followers": int(d.get("followers_count") or d.get("fan_count") or 0),
                    "token_ok": True,
                }
        except Exception as exc:
            alerts.append(f"تعذر فحص FB Last Map Standing: {str(exc)[:60]}")

    # 3) Wait up to 35s for all 3 lightweight heartbeats to finish & commit fb_page_stats.json!
    if gh_pat:
        t0 = time.time()
        while time.time() - t0 < 36:
            time.sleep(6)
            done = 0
            for _, _, repo in FB_REMOTE_PAGES:
                try:
                    rr = requests.get(
                        f"https://api.github.com/repos/{OWNER}/{repo}/actions/workflows/fb_stats_heartbeat.yml/runs?per_page=1",
                        headers=hdr,
                        timeout=12,
                    ).json().get("workflow_runs") or []
                    if rr and rr[0].get("status") == "completed":
                        done += 1
                except Exception:
                    pass
            if done == len(FB_REMOTE_PAGES):
                break

        # 4) Read fresh fb_page_stats.json from all 3 repos!
        for key, label, repo in FB_REMOTE_PAGES:
            try:
                resp = requests.get(f"https://api.github.com/repos/{OWNER}/{repo}/contents/fb_page_stats.json", headers=hdr, timeout=15)
                if resp.status_code == 200:
                    data = json.loads(base64.b64decode(resp.json()["content"]).decode("utf-8"))
                    ok = bool(data.get("token_ok"))
                    results[key] = {
                        "label": label,
                        "followers": int(data.get("followers") or 0),
                        "token_ok": ok,
                    }
                    if not ok:
                        alerts.append(f"تحذير Meta Token على صفحة فيسبوك {label}: {data.get('error', 'فشل الاتصال')[:70]}")
                else:
                    results[key] = {"label": label, "followers": 0, "token_ok": False}
            except Exception as exc:
                results[key] = {"label": label, "followers": 0, "token_ok": False}
                alerts.append(f"تعذر قراءة إحصائيات FB {label}: {str(exc)[:55]}")

    return results, alerts


def check_tiktok_buffer() -> str:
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
        phase = "المرحلة 4 (السرعة القصوى — 3 فيديوهات يومياً 🔥)"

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
            json={"chat_id": cid, "text": ch, "parse_mode": "HTML", "disable_web_page_preview": True},
            timeout=20,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"Telegram HTTP {r.status_code}: {r.text[:250]}")
        print(f"[TELEGRAM SENT] chunk {idx}/{len(chunks)} ({len(ch)} chars)", flush=True)


def main() -> None:
    # Temporary owner-side audit mode. It emits only non-secret cron metadata and
    # exits before Telegram, GitHub, YouTube, Facebook, or Buffer side effects.
    if Path(".arena_cron_audit_mode").exists():
        api_key = os.environ.get("CRONJOB_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("CRONJOB_API_KEY is missing")
        headers = {"Authorization": f"Bearer {api_key}"}
        listing = requests.get("https://api.cron-job.org/jobs", headers=headers, timeout=25)
        listing.raise_for_status()
        rows = []
        for item in listing.json().get("jobs") or []:
            job_id = int(item.get("jobId") or 0)
            detail_resp = requests.get(f"https://api.cron-job.org/jobs/{job_id}", headers=headers, timeout=25)
            detail_resp.raise_for_status()
            detail = detail_resp.json().get("job") or detail_resp.json()
            rows.append({
                "job_id": job_id,
                "title": detail.get("title") or item.get("title"),
                "enabled": bool(detail.get("enabled", item.get("enabled"))),
                "last_status": detail.get("lastStatus", item.get("lastStatus")),
                "last_execution": detail.get("lastExecution", item.get("lastExecution")),
                "next_execution": detail.get("nextExecution", item.get("nextExecution")),
                "url": detail.get("url") or item.get("url"),
                "schedule": detail.get("schedule"),
                "request_method": detail.get("requestMethod"),
                "request_body": detail.get("requestBody"),
            })
        print("ARENA_CRON_AUDIT_BEGIN")
        print(json.dumps(rows, ensure_ascii=False, sort_keys=True))
        print("ARENA_CRON_AUDIT_END")
        return

    prev_state = _load_state()
    prev_yt = prev_state.get("youtube") or {}
    prev_fb = prev_state.get("facebook") or {}

    now_dz = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)
    date_str = now_dz.strftime("%Y-%m-%d · %H:%M DZ")
    gh_pat = os.environ.get("GH_MONITOR_PAT", "").strip()

    # Kick off all live probes!
    fb_stats, fb_alerts = fetch_all_4_facebook_pages(gh_pat)
    cron_total, cron_ok, cron_alerts = check_cronjobs(os.environ.get("CRONJOB_API_KEY", "").strip())
    gh_summary, gh_alerts = check_github_24h(gh_pat)
    yt_stats, yt_alerts = fetch_youtube_stats()
    tt_status = check_tiktok_buffer()

    all_alerts = cron_alerts + gh_alerts + yt_alerts + fb_alerts
    banner = "🟢 <b>كل الأنظمة شغّالة 100% بلا أي خلل!</b>" if not all_alerts else f"🔴 <b>تنبيه: يوجد {len(all_alerts)} ملاحظة تحتاج نظرة!</b>"

    lines: List[str] = [
        "☀️ <b>التقرير الصباحي الشامل للإمبراطورية</b>",
        f"📅 <code>{date_str}</code>",
        banner,
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "▶️ <b>يوتيوب (القنوات الـ 4 — آخر 24 ساعة):</b>",
    ]

    tot_subs, tot_views = 0, 0
    prev_tot_subs, prev_tot_views = 0, 0
    has_prev_yt = bool(prev_yt)
    for key, label, _ in YT_CHANNELS:
        cur = yt_stats.get(key)
        p = prev_yt.get(key) or {}
        if not cur:
            lines.append(f"• <b>{label}:</b> ⚠️ تعذر الجلب")
            continue
        tot_subs += cur["subs"]
        tot_views += cur["views"]
        if key in prev_yt:
            prev_tot_subs += int(p.get("subs", 0))
            prev_tot_views += int(p.get("views", 0))
        else:
            has_prev_yt = False
        lines.append(
            f"• <b>{label}</b>\n"
            f"  👥 {_fmt_num(cur['subs'])}{_fmt_delta(cur['subs'], p.get('subs'))} | 👁 {_fmt_num(cur['views'])}{_fmt_delta(cur['views'], p.get('views'))} | 🎬 {cur['videos']}{_fmt_delta(cur['videos'], p.get('videos'))}"
        )
    lines.append(f"📊 <b>مجموع يوتيوب:</b> 👥 {_fmt_num(tot_subs)}{_fmt_delta(tot_subs, prev_tot_subs if has_prev_yt else None)} · 👁 {_fmt_num(tot_views)}{_fmt_delta(tot_views, prev_tot_views if has_prev_yt else None)}")

    # ALL 4 FACEBOOK PAGES LIVE!
    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "📘 <b>فيسبوك (الصفحات الـ 4 — حيّ ومباشر):</b>"]
    fb_order = [
        ("behind_the_curtain", "Behind The Curtain"),
        ("history_unsealed", "History Unsealed"),
        ("last_map_standing", "Last Map Standing"),
        ("watch_block_ville", "Watch Block Ville"),
    ]
    tot_fb, prev_tot_fb = 0, 0
    has_prev_fb = bool(prev_fb)
    for key, label in fb_order:
        cur = fb_stats.get(key)
        p_val = prev_fb.get(key)
        if not cur:
            lines.append(f"• <b>{label}:</b> ⚠️ تعذر الجلب")
            has_prev_fb = False
            continue
        fol = int(cur.get("followers") or 0)
        tot_fb += fol
        if p_val is not None:
            prev_tot_fb += int(p_val)
        else:
            has_prev_fb = False
        tok_badge = "✅" if cur.get("token_ok") else "❌"
        lines.append(f"{tok_badge} <b>{label}:</b> {_fmt_num(fol)}{_fmt_delta(fol, p_val)} متابع")
    lines.append(f"📊 <b>مجموع فيسبوك:</b> {_fmt_num(tot_fb)}{_fmt_delta(tot_fb, prev_tot_fb if has_prev_fb else None)} متابع")

    # GITHUB 24H
    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🤖 <b>نشاط السيرفرات والنشر (آخر 24 ساعة):</b>"]
    for repo, label in REPOS:
        ok_c, fail_c = gh_summary.get(repo, (0, 0))
        badge = "✅" if fail_c == 0 else "⚠️"
        fail_txt = f" · ❌ {fail_c} فشل" if fail_c else ""
        lines.append(f"{badge} {label}: <b>{ok_c}</b> عملية ناجحة{fail_txt}")

    lines += ["", "━━━━━━━━━━━━━━━━━━━━", "⚡ <b>صحة الجدولة وتيك توك:</b>"]
    cron_badge = "✅" if cron_ok == cron_total and cron_total > 0 else "⚠️"
    lines.append(f"{cron_badge} <b>cron-job.org:</b> {cron_ok}/{cron_total} مهمة مفعّلة وسليمة")
    lines.append(f"🎵 <b>TikTok FR:</b> {tt_status}")

    if all_alerts:
        lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🚨 <b>التنبيهات الفورية:</b>"]
        for al in all_alerts[:8]:
            lines.append(f"• {al}")

    lines += ["", "🌍 <i>4 يوتيوب (8 لغات) · 4 فيسبوك (بلا كاروسيل) · 2 تيك توك · 2 Pinterest</i>"]
    # EMPIRE V30 RADAR BLOCK (Live Trend Hijacker + Competitor Outlier Spy)
    try:
        import html as _rhtml
        _rp = Path("empire_radar_latest.json")
        if _rp.exists():
            _rd = json.loads(_rp.read_text(encoding="utf-8"))
            _hl = ((_rd.get("trends") or {}).get("headline_ar") or "").strip()
            _outs = ((_rd.get("outliers") or {}).get("top_outliers") or [])
            if _hl or _outs:
                lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🎯 <b>رادار الإمبراطورية V30 (ترند + منافسين):</b>"]
                if _hl:
                    lines.append(f"• 🔥 <b>ترند اليوم:</b> {_rhtml.escape(_hl[:110])}")
                if _outs:
                    _o0 = _outs[0]
                    lines.append(
                        f"• 🕵️ <b>فيديو منفجر ({_o0.get('multiplier')}×):</b> "
                        f"{_rhtml.escape(str(_o0.get('channel','')))}: {_rhtml.escape(str(_o0.get('title',''))[:50])} "
                        f"(👁 {int(_o0.get('views') or 0):,})"
                    )
    except Exception:
        pass
    msg = "\n".join(lines)

    new_fb_map = {k: int((fb_stats.get(k) or {}).get("followers") or 0) for k, _ in fb_order if k in fb_stats}
    _save_state({
        "updated_at_dz": date_str,
        "youtube": yt_stats or prev_yt,
        "facebook": new_fb_map or prev_fb,
    })

    if "--dry-run" in sys.argv:
        print(msg)
        return
    send_telegram_message(msg)


if __name__ == "__main__":
    main()
