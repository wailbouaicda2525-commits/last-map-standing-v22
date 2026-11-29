#!/usr/bin/env python3
"""
Retroactively upgrades & repairs ALL YouTube Shorts miniatures on Last Map Standing:
  - Uses locked 8K IDEA-1 cinematic miniature in thumbs_v40/{vid}.jpg when present
  - Otherwise generates a fresh FLUX.1 8K orbital map IDEA-1 vertical miniature (500 DPI)
  - Ensures YouTube generates crisp `shortsAspectRatio` (`sardefault.jpg`) on every Short!
"""
import argparse, os, re, time
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

import thumbnail_v40_idea1 as v40


def build_yt():
    cid = os.environ.get("YOUTUBE_CLIENT_ID") or os.environ.get("YT_CLIENT_ID")
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET") or os.environ.get("YT_CLIENT_SECRET")
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN") or os.environ.get("YT_REFRESH_TOKEN")
    creds = Credentials(token=None, refresh_token=rtok, token_uri="https://oauth2.googleapis.com/token", client_id=cid, client_secret=csec)
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def dur_secs(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 9999
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)


CURATED_LMS_SHORTS = {
    "Ea0BYMkyC-s": ("ONLY 1 STATE", "SURVIVES"),
    "cTb-pC27xow": ("NO OIL LEFT", "WHO SURVIVES?"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upgrade-v40", action="store_true", help="Upgrade ALL LMS Shorts to V40 IDEA-1 8K miniatures")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    yt = build_yt()
    ch = yt.channels().list(part="contentDetails,snippet", mine=True).execute()["items"][0]
    cname = ch["snippet"]["title"]
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    print(f"=== V40 IDEA-1 SHORTS MINIATURE SYNC ON: {cname} ===", flush=True)

    pl = yt.playlistItems().list(part="contentDetails", playlistId=uploads_pl, maxResults=35).execute()
    vids = [it["contentDetails"]["videoId"] for it in pl.get("items", [])]
    if not vids:
        print("No videos found.")
        return

    details = yt.videos().list(part="snippet,contentDetails", id=",".join(vids)).execute().get("items", [])
    updated = 0
    tmp_dir = Path("/tmp/lms_v40_shorts")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir = Path(__file__).resolve().parent / "thumbs_v40"

    for v in details:
        vid = v["id"]
        dsec = dur_secs(v["contentDetails"].get("duration"))
        title = v["snippet"].get("title", "")
        thumbs = v["snippet"].get("thumbnails", {})
        if dsec > 185:
            continue
        locked = thumbs_dir / f"{vid}.jpg"
        need_fix = args.upgrade_v40 or ("shortsAspectRatio" not in thumbs) or locked.exists()
        if not need_fix:
            print(f"  [OK] {vid} ({dsec}s) | {title[:55]}", flush=True)
            continue

        if locked.exists():
            out_jpg = locked
            print(f"  [V40 LOCKED 8K] {vid} -> {locked.name}", flush=True)
        else:
            wtxt, rtxt = CURATED_LMS_SHORTS.get(vid) or v40.split_idea1_headline("", "", fallback_title=title)
            art = v40.generate_idea1_keyart_gemini(
                title, "last_map_standing", tmp_dir / f"{vid}_art.jpg", aspect="9:16", allow_stock_fallback=True
            )
            out_jpg = v40.render_idea1_shorts_thumbnail(art, wtxt, rtxt, tmp_dir / f"{vid}_v40.jpg")
            print(f"  [V40 FLUX 8K] {vid} -> {wtxt} [{rtxt}]", flush=True)

        if args.dry_run:
            print(f"  [DRY-RUN] Would upload {out_jpg} -> {vid}", flush=True)
        else:
            yt.thumbnails().set(
                videoId=vid,
                media_body=MediaFileUpload(str(out_jpg), mimetype="image/jpeg"),
            ).execute()
            updated += 1
            print(f"  [UPDATED LIVE V40 IDEA-1 SHORT!] {vid} | {title[:55]}", flush=True)
            time.sleep(1.5)

    print(f"=== DONE ({cname}): UPDATED_LIVE={updated} ===", flush=True)


if __name__ == "__main__":
    main()
