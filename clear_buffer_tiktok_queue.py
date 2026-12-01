#!/usr/bin/env python3
"""
clear_buffer_tiktok_queue.py — Safely inspect and remove queued old Last Map Standing posts
from the Buffer TikTok channel so History Unsealed Archives takes over cleanly.

Requires BUFFER_API_KEY (and optional BUFFER_TIKTOK_CHANNEL_ID).
By default runs in dry-run preview mode; pass --execute to delete queued posts.
"""
from __future__ import annotations

import argparse
from typing import Any

from tiktok_v22 import _buffer_gql, get_buffer_tiktok_channel_id


def _get_org_and_channel() -> tuple[str, str, str]:
    channel_id = str(get_buffer_tiktok_channel_id())
    data = _buffer_gql("query { account { organizations { id name } } }")
    for org in ((data.get("account") or {}).get("organizations")) or []:
        channels = _buffer_gql(
            """
            query Channels($orgId: OrganizationId!) {
              channels(input: { organizationId: $orgId }) { id name service }
            }
            """,
            {"orgId": org["id"]},
        ).get("channels") or []
        for ch in channels:
            if str(ch.get("id")) == channel_id:
                return str(org["id"]), channel_id, str(ch.get("name") or "")
    raise RuntimeError("Verified TikTok channel not found in any Buffer organization.")


def list_queued_tiktok_posts(org_id: str, channel_id: str) -> list[dict[str, Any]]:
    data = _buffer_gql(
        """
        query QueuedTikTokPosts($orgId: OrganizationId!, $channelIds: [ChannelId!]) {
          posts(first: 50, input: {
            organizationId: $orgId,
            filter: { channelIds: $channelIds, status: [scheduled] },
            sort: [{ field: dueAt, direction: asc }]
          }) {
            edges {
              node {
                id
                status
                dueAt
                text
              }
            }
          }
        }
        """,
        {"orgId": org_id, "channelIds": [channel_id]},
    )
    return [
        edge["node"]
        for edge in ((data.get("posts") or {}).get("edges") or [])
        if isinstance(edge, dict) and isinstance(edge.get("node"), dict)
    ]


def _is_history_unsealed_post(text: str) -> bool:
    low = (text or "").lower()
    return "history unsealed archives" in low or "historical dossier" in low


def _delete_buffer_post(post_id: str) -> None:
    # Try standard Buffer GraphQL deletePost mutation variants
    attempts = [
        (
            """
            mutation DeletePost($input: DeletePostInput!) {
              deletePost(input: $input) {
                ... on DeletePostSuccess { id }
                ... on MutationError { message }
              }
            }
            """,
            {"input": {"id": post_id}},
        ),
        (
            """
            mutation DeletePost($id: PostId!) {
              deletePost(input: { id: $id }) {
                ... on DeletePostSuccess { id }
                ... on InvalidInputError { message }
                ... on UnexpectedError { message }
              }
            }
            """,
            {"id": post_id},
        ),
    ]
    last_err: Exception | None = None
    for query, variables in attempts:
        try:
            res = _buffer_gql(query, variables)
            dp = res.get("deletePost") or {}
            if dp.get("message"):
                raise RuntimeError(dp["message"])
            return
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed to delete Buffer post {post_id}: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Clear old LMS queued TikTok posts in Buffer")
    parser.add_argument("--execute", action="store_true", help="Actually delete non-HUA queued posts")
    parser.add_argument("--all", action="store_true", help="Delete ALL queued TikTok posts (even HUA)")
    args = parser.parse_args()

    org_id, channel_id, ch_name = _get_org_and_channel()
    posts = list_queued_tiktok_posts(org_id, channel_id)
    print(f"[BUFFER QUEUE] Channel={ch_name} ({channel_id}) | Queued posts={len(posts)}")

    to_delete = []
    for p in posts:
        txt = str(p.get("text") or "").replace("\n", " ")[:90]
        is_hua = _is_history_unsealed_post(p.get("text") or "")
        tag = "KEEP (HUA)" if (is_hua and not args.all) else "REMOVE (OLD LMS)"
        print(f"  - {p.get('id')} | due={p.get('dueAt')} | {tag} | {txt!r}")
        if not is_hua or args.all:
            to_delete.append(p)

    if not to_delete:
        print("[BUFFER QUEUE] Nothing to remove — queue is already clean.")
        return 0

    if not args.execute:
        print(f"[BUFFER QUEUE DRY-RUN] {len(to_delete)} post(s) would be deleted. Pass --execute to apply.")
        return 0

    deleted = 0
    for p in to_delete:
        _delete_buffer_post(str(p["id"]))
        deleted += 1
        print(f"[BUFFER QUEUE] Deleted {p['id']}")
    print(f"[BUFFER QUEUE] Done — removed {deleted}/{len(to_delete)} queued post(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
