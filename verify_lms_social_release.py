#!/usr/bin/env python3
"""Verify an owner-authorized LMS TikTok/Facebook release and persist public URLs."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
from pathlib import Path
from typing import Any

import requests

from tiktok_v22 import _buffer_gql, get_buffer_tiktok_channel_id

GRAPH_URL = "https://graph.facebook.com/v24.0"


def _fb_creds() -> tuple[str, str]:
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        raise RuntimeError("FB_PAGE_ID / FB_PAGE_ACCESS_TOKEN are not configured")
    return page_id, token


def _check_fb_resp(response: requests.Response, label: str) -> dict[str, Any]:
    try:
        data = response.json()
    except Exception:
        data = {"raw": response.text[:400]}
    if response.status_code >= 400 or "error" in data:
        raise RuntimeError(f"[FB {label} ERROR {response.status_code}] {data}")
    return data


def iso_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def buffer_org_and_channel() -> tuple[str, str, str]:
    channel_id = str(get_buffer_tiktok_channel_id())
    data = _buffer_gql("query { account { organizations { id name } } }")
    for org in ((data.get("account") or {}).get("organizations") or []):
        channels = _buffer_gql(
            """
            query Channels($orgId: OrganizationId!) {
              channels(input: { organizationId: $orgId }) { id name service }
            }
            """,
            {"orgId": org["id"]},
        ).get("channels") or []
        for channel in channels:
            if str(channel.get("id")) == channel_id:
                return str(org["id"]), channel_id, str(channel.get("name") or "")
    raise RuntimeError("Verified TikTok channel was not found in a Buffer organization")


def query_buffer_post(org_id: str, channel_id: str, post_id: str) -> dict[str, Any] | None:
    data = _buffer_gql(
        """
        query LMSPostStatus($orgId: OrganizationId!, $channelIds: [ChannelId!]) {
          posts(first: 25, input: {
            organizationId: $orgId,
            filter: { channelIds: $channelIds, status: [scheduled, sending, sent, error] },
            sort: [{ field: createdAt, direction: desc }]
          }) { edges { node { id status dueAt sentAt externalLink } } }
        }
        """,
        {"orgId": org_id, "channelIds": [channel_id]},
    )
    for edge in ((data.get("posts") or {}).get("edges") or []):
        node = edge.get("node") or {}
        if str(node.get("id")) == str(post_id):
            return node
    return None


def wait_tiktok(post_id: str, timeout: int = 420) -> dict[str, Any]:
    org_id, channel_id, channel_name = buffer_org_and_channel()
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = query_buffer_post(org_id, channel_id, post_id)
        state = str((last or {}).get("status") or "").lower()
        print(f"[LMS VERIFY TIKTOK] status={state or 'not-found'}", flush=True)
        if state == "sent":
            return {"channel_name": channel_name, **last}
        if state == "error":
            raise RuntimeError(f"TikTok post failed in Buffer: {last}")
        time.sleep(12)
    raise RuntimeError(f"Timed out waiting for TikTok post {post_id}: {last}")


def query_facebook(video_id: str) -> dict[str, Any]:
    _, token = _fb_creds()
    response = requests.get(
        f"{GRAPH_URL}/{video_id}",
        params={"fields": "id,status,permalink_url", "access_token": token},
        timeout=60,
    )
    return _check_fb_resp(response, "REEL_VERIFY")


def wait_facebook(video_id: str, timeout: int = 420) -> dict[str, Any]:
    deadline = time.time() + timeout
    last: dict[str, Any] = {}
    while time.time() < deadline:
        last = query_facebook(video_id)
        status = last.get("status") or {}
        publishing = status.get("publishing_phase") or {}
        state = str(publishing.get("publish_status") or "").lower()
        video_state = str(status.get("video_status") or "").lower()
        print(f"[LMS VERIFY FACEBOOK] publish={state or 'pending'} video={video_state or 'pending'}", flush=True)
        if state == "published" and video_state == "ready":
            permalink = str(last.get("permalink_url") or "")
            last["public_url"] = permalink if permalink.startswith("http") else f"https://www.facebook.com{permalink}"
            return last
        if state == "error" or video_state in {"error", "expired", "upload_failed"}:
            raise RuntimeError(f"Facebook Reel failed: {last}")
        time.sleep(12)
    raise RuntimeError(f"Timed out waiting for Facebook Reel {video_id}: {last}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tiktok-post-id", required=True)
    parser.add_argument("--facebook-video-id", required=True)
    parser.add_argument("--out", default="state/lms_social_release_receipt.json")
    args = parser.parse_args()
    tiktok = wait_tiktok(args.tiktok_post_id)
    fb_arg = str(args.facebook_video_id or "").strip().lower()
    if fb_arg in {"skip", "none", "tiktok-only"}:
        facebook = {"skipped": True, "reason": "owner-authorized TikTok-only preview release"}
    else:
        facebook = wait_facebook(args.facebook_video_id)
    receipt = {
        "system": "Last Map Standing social release verification",
        "verified_at_utc": iso_now(),
        "tiktok": tiktok,
        "facebook": facebook,
    }
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[LMS SOCIAL VERIFIED] {json.dumps(receipt, ensure_ascii=False, sort_keys=True)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
