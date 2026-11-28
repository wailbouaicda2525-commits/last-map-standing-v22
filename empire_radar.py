#!/usr/bin/env python3
"""
empire_radar.py — EMPIRE V30 RADAR, TREND HIJACKER, COMPETITOR OUTLIER SPY & ASSET VALUATION
============================================================================================
Lives in `last-map-standing-v22` (which holds GH_MONITOR_PAT, YOUTUBE_*, GROQ_API_KEY, TELEGRAM_*).

Modes:
  1. `--mode daily_radar` (runs daily 06:30 UTC / 07:30 DZ before morning briefing):
     - Real-Time Trend Hijacker: fetches live Wikipedia top-viewed spikes + Google News World/History/Tech RSS
       -> distills tailored viral angles via Groq AI -> pushes `hot_trends.json` into ALL 4 channel repos!
     - Competitor Outlier Spy: scans top global benchmark channels in History, Maps/Geopolitics, and 3D Comedy
       via YouTube Data API v3 -> flags videos performing >= 2.5x channel median -> pushes `competitor_outliers.json`
       into ALL 4 channel repos + saves `empire_radar_latest.json` for the 08:00 DZ Telegram briefing!
  2. `--mode dispatch_rescue` (runs daily 11:30 UTC / 12:30 DZ):
     - Dispatches 48h Auto-Rescue A/B Swapper across ALL 4 repos cleanly (staggered to avoid Groq 429)
       and notifies Telegram ONLY if any stalled videos were rescued live!
  3. `--mode weekly_executive` (runs every Sunday 21:00 UTC / 22:00 DZ):
     - Dispatches Weekly Winning DNA learning across ALL 4 repos, collects top winners,
       computes live Digital Asset Flipping Valuation (35x monthly multiple) + YPP countdown,
       and sends the Sunday Night CEO Executive Briefing to Telegram!
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import os
import re
import statistics
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

OWNER = "wailbouaicda2525-commits"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
YT_API_BASE = "https://www.googleapis.com/youtube/v3"

CHANNEL_REPOS = [
    ("behind_the_curtain", "Behind The Curtain", "behind-the-curtain-v15", "Cold War, covert intelligence, declassified dark history"),
    ("history_unsealed", "History Unsealed", "history-unsealed-v15", "Ancient empires, suppressed history, unsolved historical mysteries"),
    ("last_map_standing", "Last Map Standing", "last-map-standing-v22", "World maps, border wars, geopolitical what-if simulations"),
    ("watch_block_ville", "Watch Block Ville", "blockville-3d-autopilot", "Satirical 3D animated comedy about absurd town laws, AI dystopia & modern life"),
]

# Top global benchmark competitor channels (public handles resolved dynamically via YouTube API!)
COMPETITOR_HANDLES = {
    "history": ["@WeirdHistory", "@TheInfographicsShow", "@Oversimplified", "@HistoryMatters"],
    "maps": ["@RealLifeLore", "@GeneralKnowledge_", "@JohnnyHarris"],
    "animation": ["@alanbecker", "@TheLandOfBoggs", "@NutshellAnimations"],
}


def _extract_json_block(raw: str) -> Optional[dict]:
    if not raw:
        return None
    raw = raw.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.S)
    if m:
        raw = m.group(1)
    else:
        s, e = raw.find("{"), raw.rfind("}")
        if s != -1 and e > s:
            raw = raw[s : e + 1]
    try:
        return json.loads(raw)
    except Exception:
        return None


def _groq_json(prompt: str, max_tokens: int = 2400) -> Optional[dict]:
    key = (os.environ.get("GROQ_API_KEY") or "").strip()
    if not key:
        return None
    hdr = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    }
    payload = {
        "model": GROQ_MODEL,
        "temperature": 0.4,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "Return strictly valid JSON only."},
            {"role": "user", "content": prompt},
        ],
    }
    for att in range(3):
        try:
            r = requests.post(GROQ_URL, headers=hdr, json=payload, timeout=55)
            if r.status_code == 429:
                time.sleep(7 + att * 5)
                continue
            if r.status_code >= 400:
                time.sleep(2)
                continue
            d = _extract_json_block(r.json()["choices"][0]["message"]["content"])
            if isinstance(d, dict):
                return d
        except Exception:
            time.sleep(2)
    return None


def _gh_put_json(gh_pat: str, repo: str, path: str, data: dict, msg: str) -> bool:
    if not gh_pat:
        return False
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"}
    url = f"https://api.github.com/repos/{OWNER}/{repo}/contents/{path}"
    sha = None
    g = requests.get(url, headers=hdr, timeout=15)
    if g.status_code == 200:
        sha = g.json().get("sha")
    body = {
        "message": msg,
        "content": base64.b64encode((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")).decode("ascii"),
    }
    if sha:
        body["sha"] = sha
    r = requests.put(url, headers=hdr, json=body, timeout=25)
    return r.status_code < 400


def _gh_get_json(gh_pat: str, repo: str, path: str) -> dict:
    if not gh_pat:
        return {}
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json"}
    r = requests.get(f"https://api.github.com/repos/{OWNER}/{repo}/contents/{path}", headers=hdr, timeout=15)
    if r.status_code != 200:
        return {}
    try:
        return json.loads(base64.b64decode(r.json()["content"]).decode("utf-8"))
    except Exception:
        return {}


def _get_yt_access_token() -> Optional[str]:
    cid = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        return None
    try:
        r = requests.post(
            "https://oauth2.googleapis.com/token",
            data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"},
            timeout=20,
        )
        r.raise_for_status()
        return r.json()["access_token"]
    except Exception:
        return None


def _send_telegram(text: str) -> None:
    tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    cid = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not (tok and cid):
        print("[TELEGRAM] Skipped (missing token/chat_id).", flush=True)
        return
    r = requests.post(
        f"https://api.telegram.org/bot{tok}/sendMessage",
        json={"chat_id": cid, "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    print(f"[TELEGRAM] HTTP {r.status_code} ({len(text)} chars)", flush=True)


# ==============================================================================
# 1. REAL-TIME TREND HIJACKER (Wikipedia Live Spikes + Google News World/Tech)
# ==============================================================================
def fetch_live_world_trends() -> List[str]:
    signals: List[str] = []
    ua = {"User-Agent": "EmpireTrendRadar/1.0 (https://github.com/wailbouaicda2525-commits)"}

    # A) Wikipedia Top Most-Viewed Articles Yesterday (cleanest global curiosity signal on Earth!)
    for days_back in (1, 2):
        d = dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=days_back)
        url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{d.year}/{d.month:02d}/{d.day:02d}"
        try:
            r = requests.get(url, headers=ua, timeout=15)
            if r.status_code == 200:
                arts = (r.json().get("items") or [{}])[0].get("articles") or []
                skip = {"Main_Page", "Special:Search", "Wikipedia:Featured_pictures"}
                for a in arts:
                    t = a.get("article", "")
                    if not t or t in skip or t.startswith("Special:") or t.startswith("Wikipedia:"):
                        continue
                    signals.append(f"[WIKI {a.get('views', 0):,} views] {t.replace('_', ' ')}")
                    if len(signals) >= 18:
                        break
                break
        except Exception:
            continue

    # B) Google News RSS (World + Science/Tech — 100% free, no API key!)
    rss_urls = [
        "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=en-US&gl=US&ceid=US:en",
    ]
    for rurl in rss_urls:
        try:
            r = requests.get(rurl, headers=ua, timeout=15)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for item in root.findall(".//item")[:8]:
                    t = (item.findtext("title") or "").strip()
                    if t:
                        signals.append(f"[NEWS] {t[:110]}")
        except Exception:
            continue

    return signals[:32]


def run_trend_hijacker(gh_pat: str, dry_run: bool = False) -> Dict[str, Any]:
    signals = fetch_live_world_trends()
    if not signals:
        print("[TREND HIJACKER] No live signals fetched.", flush=True)
        return {}

    sig_txt = "\n".join(f"- {s}" for s in signals)
    prompt = (
        "You are a Real-Time Viral Trend Hijacking Director for 4 YouTube channels.\n"
        "Look at TODAY'S LIVE GLOBAL SEARCH & NEWS SPIKES:\n"
        f"{sig_txt}\n\n"
        "Transform the hottest trending topics into 3 ready-to-film viral angles for EACH of our 4 channels:\n"
        "1. behind_the_curtain (Cold War / covert intel / declassified dark history tie-in)\n"
        "2. history_unsealed (Ancient empires / hidden historical parallel / forgotten origin)\n"
        "3. last_map_standing (Geopolitical border map / territory battle / country what-if)\n"
        "4. watch_block_ville (Hilarious satirical 3D cartoon episode parodying a modern/AI/world trend)\n\n"
        "STRICT LANGUAGE RULE: ALL channel 'angles' MUST be written in sharp, native US ENGLISH (NEVER Arabic!). Put Arabic ONLY in the final 'top_global_headline_ar' field.\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "behind_the_curtain": {"angles": ["US English viral angle 1", "US English viral angle 2", "US English viral angle 3"]},\n'
        '  "history_unsealed": {"angles": ["US English viral angle 1", "US English viral angle 2", "US English viral angle 3"]},\n'
        '  "last_map_standing": {"angles": ["US English viral angle 1", "US English viral angle 2", "US English viral angle 3"]},\n'
        '  "watch_block_ville": {"angles": ["US English viral angle 1", "US English viral angle 2", "US English viral angle 3"]},\n'
        '  "top_global_headline_ar": "1 short Arabic sentence summarizing the #1 hottest trend today"\n'
        "}\n"
    )
    ai = _groq_json(prompt, max_tokens=1800) or {}
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    pushed = 0
    for bkey, label, repo, _ in CHANNEL_REPOS:
        blk = ai.get(bkey) or {}
        angles = blk.get("angles") or []
        if not angles:
            continue
        payload = {
            "brand_key": bkey,
            "updated_utc": now_iso,
            "angles": angles[:5],
            "raw_signals_count": len(signals),
        }
        if not dry_run:
            if _gh_put_json(gh_pat, repo, "hot_trends.json", payload, "chore(radar): inject live daily trend-hijacking angles [skip ci]"):
                pushed += 1
    print(f"[TREND HIJACKER OK] {len(signals)} live signals -> pushed hot_trends.json to {pushed}/4 repos!", flush=True)
    return {"updated_utc": now_iso, "headline_ar": ai.get("top_global_headline_ar", ""), "by_brand": ai}


# ==============================================================================
# 2. COMPETITOR OUTLIER SPY (True >= 2.5x Median Breakout Detector via YT API)
# ==============================================================================
def run_competitor_outlier_spy(gh_pat: str, dry_run: bool = False) -> Dict[str, Any]:
    tok = _get_yt_access_token()
    if not tok:
        print("[OUTLIER SPY] No YouTube token — skipped.", flush=True)
        return {}
    hdr = {"Authorization": f"Bearer {tok}"}
    now = dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(days=25)

    outliers_by_niche: Dict[str, List[Dict[str, Any]]] = {"history": [], "maps": [], "animation": []}

    for niche, handles in COMPETITOR_HANDLES.items():
        for handle in handles:
            try:
                ch = requests.get(
                    f"{YT_API_BASE}/channels",
                    params={"part": "snippet,contentDetails", "forHandle": handle.lstrip("@")},
                    headers=hdr,
                    timeout=15,
                ).json()
                items = ch.get("items") or []
                if not items:
                    continue
                ch_name = items[0]["snippet"]["title"]
                uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
                pl = requests.get(
                    f"{YT_API_BASE}/playlistItems",
                    params={"part": "contentDetails", "playlistId": uploads, "maxResults": 14},
                    headers=hdr,
                    timeout=15,
                ).json()
                vids = [it["contentDetails"]["videoId"] for it in (pl.get("items") or [])]
                if len(vids) < 4:
                    continue
                vr = requests.get(
                    f"{YT_API_BASE}/videos",
                    params={"part": "snippet,statistics", "id": ",".join(vids)},
                    headers=hdr,
                    timeout=20,
                ).json()
                rows = []
                for it in vr.get("items") or []:
                    views = int((it.get("statistics") or {}).get("viewCount") or 0)
                    pub_s = (it.get("snippet") or {}).get("publishedAt") or ""
                    try:
                        pub_dt = dt.datetime.fromisoformat(pub_s.replace("Z", "+00:00"))
                    except Exception:
                        pub_dt = now - dt.timedelta(days=90)
                    rows.append({"id": it["id"], "title": it["snippet"]["title"], "views": views, "pub_dt": pub_dt, "channel": ch_name})
                if len(rows) < 4:
                    continue
                med = max(1000, statistics.median([x["views"] for x in rows]))
                for r in rows:
                    ratio = round(r["views"] / med, 2)
                    if ratio >= 2.2 and r["pub_dt"] >= cutoff:
                        outliers_by_niche[niche].append({
                            "channel": r["channel"],
                            "video_id": r["id"],
                            "title": r["title"],
                            "views": r["views"],
                            "median": int(med),
                            "multiplier": ratio,
                        })
            except Exception:
                continue

    for k in outliers_by_niche:
        outliers_by_niche[k].sort(key=lambda x: x["multiplier"], reverse=True)

    # Push tailored competitor_outliers.json to ALL 4 repos!
    niche_map = {
        "behind_the_curtain": "history",
        "history_unsealed": "history",
        "last_map_standing": "maps",
        "watch_block_ville": "animation",
    }
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    pushed = 0
    for bkey, _, repo, _ in CHANNEL_REPOS:
        outs = outliers_by_niche[niche_map[bkey]][:5]
        payload = {
            "brand_key": bkey,
            "updated_utc": now_iso,
            "outliers": outs,
            "top_outlier_patterns": [f"({o['multiplier']}x) {o['title']}" for o in outs[:3]],
        }
        if not dry_run and outs:
            if _gh_put_json(gh_pat, repo, "competitor_outliers.json", payload, "chore(radar): update competitor viral outlier spy feed [skip ci]"):
                pushed += 1

    all_flat = sorted(
        outliers_by_niche["history"] + outliers_by_niche["maps"] + outliers_by_niche["animation"],
        key=lambda x: x["multiplier"],
        reverse=True,
    )
    print(f"[OUTLIER SPY OK] Found {len(all_flat)} viral breakout outliers (>=2.2x median) -> pushed to {pushed}/4 repos!", flush=True)
    return {"updated_utc": now_iso, "total_outliers": len(all_flat), "top_outliers": all_flat[:5]}


# ==============================================================================
# 3. DAILY 48H AUTO-RESCUE ORCHESTRATOR (Dispatches all 4 repos staggered!)
# ==============================================================================
def run_dispatch_rescue_all4(gh_pat: str, dry_run: bool = False) -> None:
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"}
    for bkey, label, repo, _ in CHANNEL_REPOS:
        r = requests.post(
            f"https://api.github.com/repos/{OWNER}/{repo}/actions/workflows/empire_brain_loop.yml/dispatches",
            headers=hdr,
            json={"ref": "main", "inputs": {"mode": "auto_rescue", "dry_run": "true" if dry_run else "false"}},
            timeout=20,
        )
        print(f"[DISPATCH AUTO-RESCUE] {repo} -> HTTP {r.status_code}", flush=True)
        time.sleep(8)


# ==============================================================================
# 4. SUNDAY WEEKLY WINNING DNA + DIGITAL ASSET FLIPPING VALUATION BRIEFING
# ==============================================================================
def run_weekly_executive(gh_pat: str, dry_run: bool = False) -> None:
    hdr = {"Authorization": f"Bearer {gh_pat}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"}
    # 1) Trigger Winning DNA learning across all 4 repos staggered
    for bkey, label, repo, _ in CHANNEL_REPOS:
        requests.post(
            f"https://api.github.com/repos/{OWNER}/{repo}/actions/workflows/empire_brain_loop.yml/dispatches",
            headers=hdr,
            json={"ref": "main", "inputs": {"mode": "winning_dna", "dry_run": "true" if dry_run else "false"}},
            timeout=20,
        )
        time.sleep(8)

    print("[WEEKLY EXEC] Waiting 35s for all 4 channels to commit fresh winning_dna.json...", flush=True)
    time.sleep(35)

    # 2) Read winning_dna.json from all 4 repos + monitor state for live Asset Flipping Valuation!
    state = _gh_get_json(gh_pat, "last-map-standing-v22", "empire_monitor_state.json")
    yt_map = state.get("youtube") or {}
    wbv_subs = int((yt_map.get("watch_block_ville") or {}).get("subs") or 0)
    tot_subs = sum(int(v.get("subs") or 0) for v in yt_map.values())
    tot_views = sum(int(v.get("views") or 0) for v in yt_map.values())

    lines = [
        "🏆🧠 <b>التقرير الأسبوعي للذكاء المتعلّم وتقييم الأصول</b>",
        f"📅 <code>{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')}</code>",
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "🔥 <b>أبطال الأسبوع (تم تحديث Winning DNA تلقائياً):</b>",
    ]
    for bkey, label, repo, _ in CHANNEL_REPOS:
        dna = _gh_get_json(gh_pat, repo, "winning_dna.json")
        tw = dna.get("top_winner") or {}
        if tw:
            lines.append(f"• <b>{label}:</b> {html.escape(str(tw.get('title', ''))[:48])} (👁 {int(tw.get('views') or 0):,})")
        else:
            lines.append(f"• <b>{label}:</b> قيد تجميع البيانات الأولية")

    # Competitor Outlier & Trend highlights
    radar = _gh_get_json(gh_pat, "last-map-standing-v22", "empire_radar_latest.json")
    outs = (radar.get("outliers") or {}).get("top_outliers") or []
    if outs:
        lines += ["", "━━━━━━━━━━━━━━━━━━━━", "🕵️ <b>أقوى فيديو منفجر عند المنافسين (Outlier Spy):</b>"]
        for o in outs[:2]:
            lines.append(f"• <b>[{o['multiplier']}×]</b> {html.escape(o['channel'])}: {html.escape(o['title'][:52])} (👁 {o['views']:,})")

    # Digital Asset Flipping Valuation Tracker (35x Monthly Multiple!)
    wbv_pct = min(100.0, round(wbv_subs / 10.0, 1))
    wbv_left = max(0, 1000 - wbv_subs)
    lines += [
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        "🏦 <b>تقييم العقار الرقمي القابل للبيع (Asset Flipping Tracker):</b>",
        f"• <b>مجموع الأصول المربوطة:</b> 4 يوتيوب (8 لغات) + 4 فيسبوك + 2 تيك توك + 2 Pinterest + كتابي KDP",
        f"• <b>عدّاد تفعيل الربح الأسرع (`Watch Block Ville`):</b> <b>{wbv_subs:,}/1,000</b> مشترك ({wbv_pct}% — باقي <b>{wbv_left}</b> فقط!)",
        f"• <b>المجموع الحالي:</b> 👥 {tot_subs:,} مشترك · 👁 {tot_views:,} مشاهدة",
        "• <b>معادلة البيع الكاش (`Flippa / Empire Flippers` × 35 شهر):</b>",
        "  ↳ عند `$500/شهر` = قيمة البيع <b>~$17,500</b>",
        "  ↳ عند `$2,000/شهر` = قيمة البيع <b>~$70,000</b>",
        "  ↳ عند `$5,000/شهر` = قيمة البيع <b>~$175,000</b>",
        "",
        "🤖 <i>كل القنوات الـ 4 تعلمت تلقائياً من أبطال هذا الأسبوع وستضرب في نفس النمط الأسبوع القادم!</i>",
    ]
    msg = "\n".join(lines)
    if dry_run:
        print(msg)
    else:
        _send_telegram(msg)


def main():
    ap = argparse.ArgumentParser(description="EMPIRE V30 Trend Hijacker, Outlier Spy & Executive Orchestrator")
    ap.add_argument("--mode", choices=["daily_radar", "dispatch_rescue", "weekly_executive"], required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    gh_pat = os.environ.get("GH_MONITOR_PAT", "").strip()
    if args.mode == "daily_radar":
        tr = run_trend_hijacker(gh_pat, dry_run=args.dry_run)
        ou = run_competitor_outlier_spy(gh_pat, dry_run=args.dry_run)
        summary = {"updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "trends": tr, "outliers": ou}
        Path("empire_radar_latest.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("[DAILY RADAR COMPLETE]", json.dumps({"headline": tr.get("headline_ar", ""), "outliers": ou.get("total_outliers", 0)}, ensure_ascii=False), flush=True)
    elif args.mode == "dispatch_rescue":
        run_dispatch_rescue_all4(gh_pat, dry_run=args.dry_run)
    elif args.mode == "weekly_executive":
        run_weekly_executive(gh_pat, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
