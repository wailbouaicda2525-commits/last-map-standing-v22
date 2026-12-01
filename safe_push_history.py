#!/usr/bin/env python3
"""Bulletproof JSON union-merge + retry push for published_history.json.
Eliminates git push race failures when multiple workflows overlap.
"""
import json
import os
import shutil
import subprocess
import sys
import time


def run(cmd, check=True):
    r = subprocess.run(cmd, text=True, capture_output=True)
    if r.stdout:
        print(r.stdout.strip())
    if r.stderr:
        print(r.stderr.strip(), file=sys.stderr)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(cmd)}")
    return r


def main():
    commit_msg = sys.argv[1] if len(sys.argv) > 1 else "chore: update published_history.json [skip ci]"
    hist_path = "published_history.json"
    tmp_path = "/tmp/local_published_history.json"

    if not os.path.exists(hist_path):
        print("No published_history.json present, skipping.")
        return

    shutil.copy2(hist_path, tmp_path)
    run(["git", "config", "user.name", "LastMapStanding Bot"])
    run(["git", "config", "user.email", "bot@lastmapstanding.local"])

    for attempt in range(1, 5):
        run(["git", "checkout", "--", hist_path], check=False)
        run(["git", "fetch", "origin", "main"])
        run(["git", "reset", "--hard", "origin/main"])

        with open(tmp_path, "r", encoding="utf-8") as f:
            loc = json.load(f)
        if os.path.exists(hist_path):
            with open(hist_path, "r", encoding="utf-8") as f:
                rem = json.load(f)
        else:
            rem = {"published_ids": [], "published_titles": [], "count": 0}

        merged_ids = list(rem.get("published_ids", []))
        for item in loc.get("published_ids", []):
            if item not in merged_ids:
                merged_ids.append(item)

        merged_titles = list(rem.get("published_titles", []))
        for title in loc.get("published_titles", []):
            if title not in merged_titles:
                merged_titles.append(title)

        rem["published_ids"] = merged_ids
        rem["published_titles"] = merged_titles
        rem["count"] = len(merged_ids)
        if loc.get("last_updated_utc"):
            rem["last_updated_utc"] = loc["last_updated_utc"]
        if loc.get("last_video_id"):
            rem["last_video_id"] = loc["last_video_id"]

        # Preserve the Facebook Reels warm-up slot ledger across concurrent pushes.
        merged_fb = list(rem.get("facebook_reels_warmup", []))
        seen_fb = {
            (str(r.get("date", "")), str(r.get("slot", "")), str(r.get("video_id", "")))
            for r in merged_fb if isinstance(r, dict)
        }
        for row in loc.get("facebook_reels_warmup", []):
            if not isinstance(row, dict):
                continue
            key = (str(row.get("date", "")), str(row.get("slot", "")), str(row.get("video_id", "")))
            if key not in seen_fb:
                merged_fb.append(row)
                seen_fb.add(key)
        if merged_fb:
            rem["facebook_reels_warmup"] = merged_fb[-3000:]

        # Preserve the TikTok anti-block warm-up ledger across retries and concurrent jobs.
        merged_tt = list(rem.get("tiktok_warmup", []))
        seen_tt = {
            str(r.get("post_id", "")) for r in merged_tt
            if isinstance(r, dict) and str(r.get("post_id", ""))
        }
        for row in loc.get("tiktok_warmup", []):
            if not isinstance(row, dict):
                continue
            post_id = str(row.get("post_id", ""))
            if post_id and post_id not in seen_tt:
                merged_tt.append(row)
                seen_tt.add(post_id)
        if merged_tt:
            rem["tiktok_warmup"] = merged_tt[-3000:]

        # Preserve episode_miniatures SHA-256 uniqueness ledger across concurrent pushes.
        merged_min = list(rem.get("episode_miniatures", []))
        seen_min = {
            str(r.get("sha256", "")) for r in merged_min
            if isinstance(r, dict) and str(r.get("sha256", ""))
        }
        for row in loc.get("episode_miniatures", []):
            if not isinstance(row, dict):
                continue
            sha = str(row.get("sha256", ""))
            if sha and sha not in seen_min:
                merged_min.append(row)
                seen_min.add(sha)
        if merged_min:
            rem["episode_miniatures"] = merged_min[-3000:]

        with open(hist_path, "w", encoding="utf-8") as f:
            json.dump(rem, f, indent=2)

        run(["git", "add", hist_path])
        diff = run(["git", "diff", "--staged", "--quiet"], check=False)
        if diff.returncode == 0:
            print("No new published_history.json changes to commit.")
            return

        run(["git", "commit", "-m", commit_msg])
        push = run(["git", "push", "origin", "main"], check=False)
        if push.returncode == 0:
            print(f"[OK] Pushed published_history.json cleanly on attempt {attempt}.")
            return

        print(f"[RETRY] Push race on attempt {attempt}, retrying in 3s...")
        time.sleep(3)

    raise SystemExit("ERROR: Failed to push published_history.json after 4 attempts.")


if __name__ == "__main__":
    main()
