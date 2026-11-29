#!/usr/bin/env python3
"""
Restores / repairs ALL YouTube Shorts miniatures on Last Map Standing using the
ORIGINAL V23 Esri Satellite Map 9:16 Cover (`render_short_thumbnail_9x16`).
NEVER touches Long-Form videos (their V40 IDEA-1 thumbnails stay locked!).
"""
import argparse, os, re, time
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

import scenario_engine_v22 as scen22
import renderer_v23_geocine as r23


def build_yt():
    cid = os.environ.get("YOUTUBE_CLIENT_ID") or os.environ.get("YT_CLIENT_ID")
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET") or os.environ.get("YT_CLIENT_SECRET")
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN") or os.environ.get("YT_REFRESH_TOKEN")
    creds = Credentials(token=None, refresh_token=rtok, token_uri="https://oauth2.googleapis.com/token",
                        client_id=cid, client_secret=csec)
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def dur_secs(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 9999
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)


KNOWN_SHORT_SCENARIOS = {
    "Ea0BYMkyC-s": "us_zero_electricity",
    "cTb-pC27xow": "world_oil_vanishes",
    "02jSMmw7sL0": "world_cargo_ships_stop",
    "Ycrthg9Fn2s": "us_zero_imports",
}


def _match_scenario_id(vid: str, title: str) -> str:
    if vid in KNOWN_SHORT_SCENARIOS:
        return KNOWN_SHORT_SCENARIOS[vid]
    tl = (title or "").lower()
    best_id, best_score = "us_zero_electricity", -1
    for sc in scen22.CURATED_SCENARIOS:
        sid = sc["id"]
        words = [w for w in re.findall(r"[a-z0-9]+", (sc.get("title_short", "") + " " + sc.get("title_long", "")).lower()) if len(w) >= 4]
        score = sum(1 for w in set(words) if w in tl)
        if score > best_score:
            best_score = score
            best_id = sid
    return best_id


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upgrade-v40", action="store_true", help="Re-upload original V23 Satellite Map Short covers to all live Shorts")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    yt = build_yt()
    ch = yt.channels().list(part="contentDetails,snippet", mine=True).execute()["items"][0]
    cname = ch["snippet"]["title"]
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    print(f"=== ORIGINAL V23 SATELLITE SHORTS MINIATURE SYNC ON: {cname} ===", flush=True)

    pl = yt.playlistItems().list(part="contentDetails", playlistId=uploads_pl, maxResults=35).execute()
    vids = [it["contentDetails"]["videoId"] for it in pl.get("items", [])]
    if not vids:
        print("No videos found.")
        return

    details = yt.videos().list(part="snippet,contentDetails", id=",".join(vids)).execute().get("items", [])
    updated = 0
    tmp_dir = Path("/tmp/lms_orig_shorts_covers")
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for v in details:
        vid = v["id"]
        dsec = dur_secs(v["contentDetails"].get("duration"))
        title = v["snippet"].get("title", "")
        if dsec > 185:
            print(f"  [SKIP LONG-FORM] {vid} ({dsec}s) | {title[:55]}", flush=True)
            continue

        sid = _match_scenario_id(vid, title)
        sc = scen22.pick_next_scenario(mode="short", force_id=sid)
        sim = scen22.simulate_scenario(sc)
        out_jpg = tmp_dir / f"{vid}_orig_v23_short.jpg"
        r23.render_short_thumbnail_9x16(sim, str(out_jpg))
        print(f"  [RENDERED ORIGINAL V23 SHORT] {vid} -> scenario={sid} | {title[:52]}", flush=True)

        if args.dry_run:
            updated += 1
            continue

        try:
            yt.thumbnails().set(
                videoId=vid,
                media_body=MediaFileUpload(str(out_jpg), mimetype="image/jpeg"),
            ).execute()
            updated += 1
            print(f"  [RESTORED LIVE ORIGINAL V23 SHORT] {vid} | {title[:52]}", flush=True)
        except Exception as _ue:
            print(f"  [SKIP RATE-LIMIT/ERR] {vid}: {str(_ue)[:140]}", flush=True)
        time.sleep(1.5)

    print(f"=== DONE: {updated} LMS SHORTS RESTORED TO ORIGINAL V23 SATELLITE STYLE ===", flush=True)


if __name__ == "__main__":
    main()
