#!/usr/bin/env python3
"""Upsert cron-job.org daily triggers for the two TikTok GitHub workflows.

Secrets are read only from GitHub Actions and are never printed or persisted.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import requests

CRON_API = "https://api.cron-job.org"
GITHUB_API = "https://api.github.com"
OWNER = "wailbouaicda2525-commits"

JOBS = [
    # TikTok — History Unsealed Archives: 5x/day (~4h40m..5h20m spaced)
    {
        "title": "Arena • History Unsealed Archives TikTok (00:15 UTC)",
        "legacy_titles": [
            "Arena • History Unsealed Archives TikTok (00:15 UTC • US Dinner)",
            "Arena • History Unsealed Archives TikTok (00:11 UTC)",
            "Arena • History Unsealed Archives TikTok (00:17 UTC)",
            "Arena • LMS TikTok Daily GitHub Trigger",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 0,
        "minute": 15,
        "inputs": {"external_cron": "true", "target": "tiktok_only", "wait_minutes": "20"},
    },
    {
        "title": "Arena • History Unsealed Archives TikTok (04:55 UTC)",
        "legacy_titles": [
            "Arena • History Unsealed Archives TikTok (04:59 UTC)",
            "Arena • History Unsealed Archives TikTok (04:43 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 4,
        "minute": 55,
        "inputs": {"external_cron": "true", "target": "tiktok_only", "wait_minutes": "20"},
    },
    {
        "title": "Arena • History Unsealed Archives TikTok (09:35 UTC)",
        "legacy_titles": [
            "Arena • History Unsealed Archives TikTok (09:47 UTC)",
            "Arena • History Unsealed Archives TikTok (09:29 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 9,
        "minute": 35,
        "inputs": {"external_cron": "true", "target": "tiktok_only", "wait_minutes": "20"},
    },
    {
        "title": "Arena • History Unsealed Archives TikTok (14:15 UTC)",
        "legacy_titles": [
            "Arena • History Unsealed Archives TikTok (13:15 UTC • US Morning)",
            "Arena • History Unsealed Archives TikTok (14:35 UTC)",
            "Arena • History Unsealed Archives TikTok (14:11 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 14,
        "minute": 15,
        "inputs": {"external_cron": "true", "target": "tiktok_only", "wait_minutes": "20"},
    },
    {
        "title": "Arena • History Unsealed Archives TikTok (18:55 UTC)",
        "legacy_titles": [
            "Arena • History Unsealed Archives TikTok (17:30 UTC • US Lunch)",
            "Arena • History Unsealed Archives TikTok (19:23 UTC)",
            "Arena • History Unsealed Archives TikTok (18:53 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 18,
        "minute": 55,
        "inputs": {"external_cron": "true", "target": "tiktok_only", "wait_minutes": "20"},
    },
    # Facebook Reels — Last Map Standing: 5x/day + Story + First Comment
    {
        "title": "Arena • LMS Facebook Reels (00:37 UTC)",
        "legacy_titles": [
            "Arena • LMS Facebook Reels (00:37 UTC • US Dinner)",
            "Arena • LMS Facebook Reels (09:29 UTC • peak-x)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 0,
        "minute": 37,
        "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "fb-1"},
    },
    {
        "title": "Arena • LMS Facebook Reels (05:17 UTC)",
        "legacy_titles": [
            "Arena • LMS Facebook Reels (05:15 UTC • Slot 4)",
            "Arena • LMS Facebook Reels (05:25 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 5,
        "minute": 17,
        "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "fb-2"},
    },
    {
        "title": "Arena • LMS Facebook Reels (09:57 UTC)",
        "legacy_titles": [
            "Arena • LMS Facebook Reels (09:30 UTC • Weekend 30/wk)",
            "Arena • LMS Facebook Reels (10:13 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 9,
        "minute": 57,
        "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "fb-3"},
    },
    {
        "title": "Arena • LMS Facebook Reels (14:37 UTC)",
        "legacy_titles": [
            "Arena • LMS Facebook Reels (13:37 UTC • US Morning)",
            "Arena • LMS Facebook Reels (15:01 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 14,
        "minute": 37,
        "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "fb-4"},
    },
    {
        "title": "Arena • LMS Facebook Reels (19:17 UTC)",
        "legacy_titles": [
            "Arena • LMS Facebook Reels (17:52 UTC • US Lunch)",
            "Arena • LMS Facebook Reels (19:49 UTC)",
        ],
        "repo": "last-map-standing-v22",
        "workflow": "social_autopilot.yml",
        "hour": 19,
        "minute": 17,
        "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "fb-5"},
    },
    {
        "title": "Arena • EMPIRE V30 Daily Radar (06:30 UTC)",
        "repo": "last-map-standing-v22",
        "workflow": "empire_v30_radar.yml",
        "hour": 6,
        "minute": 30,
        "inputs": {"mode": "daily_radar", "dry_run": "false"},
    },
    {
        "title": "Arena • V30+ Apex Watchdog (21:25 UTC)",
        "repo": "last-map-standing-v22",
        "workflow": "v30_apex_watchdog.yml",
        "hour": 21,
        "minute": 25,
        "inputs": {"mode": "watchdog"},
    },
    {
        "title": "Arena • BTC V41 Character TikTok Daily GitHub Trigger",
        "repo": "behind-the-curtain-v15",
        "workflow": "v41_napoleon_character_tiktok_60s.yml",
        "hour": 7,
        "minute": 17,
        "inputs": {"external_cron": "true", "publish_now": "false"},
    },
]


def require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is not configured")
    return value


def check(resp: requests.Response, label: str) -> dict:
    try:
        body = resp.json() if resp.content else {}
    except Exception:
        body = {"raw": resp.text[:300]}
    if resp.status_code >= 400:
        raise RuntimeError(f"{label} failed ({resp.status_code}): {body}")
    return body


def cron_request(method: str, path: str, headers: dict, label: str, json_body: dict | None = None) -> dict:
    """Call cron-job.org API with automatic 429/5xx backoff to stay well under rate limits."""
    url = f"{CRON_API}{path}"
    for attempt in range(1, 6):
        resp = requests.request(method, url, headers=headers, json=json_body, timeout=30)
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < 5:
            retry_after = float(resp.headers.get("Retry-After") or (2.5 * attempt))
            time.sleep(max(2.0, min(20.0, retry_after)))
            continue
        return check(resp, label)
    raise RuntimeError(f"{label} failed after retries")


def target_url(spec: dict) -> str:
    return f"{GITHUB_API}/repos/{OWNER}/{spec['repo']}/actions/workflows/{spec['workflow']}/dispatches"


def cron_payload(spec: dict, github_pat: str) -> dict:
    body = json.dumps({"ref": "main", "inputs": spec["inputs"]}, separators=(",", ":"))
    return {
        "job": {
            "enabled": True,
            "title": spec["title"],
            "url": target_url(spec),
            "saveResponses": True,
            "requestTimeout": 60,
            "redirectSuccess": False,
            "requestMethod": 1,
            "schedule": {
                "timezone": "UTC",
                "expiresAt": 0,
                "hours": [spec["hour"]],
                "mdays": [-1],
                "minutes": [spec["minute"]],
                "months": [-1],
                "wdays": [-1],
            },
            "notification": {
                "onFailure": True,
                "onFailureCount": 1,
                "onSuccess": False,
                "onDisable": True,
                "onSslCertExpiry": False,
            },
            "extendedData": {
                "headers": {
                    "Accept": "application/vnd.github+json",
                    "Authorization": f"Bearer {github_pat}",
                    "Content-Type": "application/json",
                    "X-GitHub-Api-Version": "2022-11-28",
                },
                "body": body,
            },
        }
    }


def active_jobs(github_pat: str) -> list[dict]:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {github_pat}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    state_by_route: dict[tuple[str, str], str] = {}
    for spec in JOBS:
        key = (spec["repo"], spec["workflow"])
        if key in state_by_route:
            continue
        url = f"{GITHUB_API}/repos/{OWNER}/{spec['repo']}/actions/workflows/{spec['workflow']}"
        data = check(requests.get(url, headers=headers, timeout=30), f"GitHub workflow route {spec['repo']}")
        state = str(data.get("state") or "").lower()
        state_by_route[key] = state
        if state != "active":
            if spec["repo"] == "last-map-standing-v22":
                raise RuntimeError(f"GitHub workflow is not active: {spec['repo']}/{spec['workflow']} ({state})")
            _diag(f"Skipping inactive external workflow: {spec['repo']}/{spec['workflow']} (state={state})")
    return [spec for spec in JOBS if state_by_route[(spec["repo"], spec["workflow"])] == "active"]


def _diag(msg: str) -> None:
    print(msg, flush=True)
    with open("/tmp/cron_sync_diag.log", "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def _write_error_receipt(err_msg: str, diag_path: str = "/tmp/cron_sync_diag.log") -> None:
    lines: list[str] = []
    if os.path.exists(diag_path):
        with open(diag_path, "r", encoding="utf-8") as fh:
            lines = [ln.strip() for ln in fh.readlines()[-30:] if ln.strip()]
    receipt_path = Path("state/cronjob_org_tiktok_sync_receipt.json")
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(
        json.dumps(
            {
                "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "provider": "cron-job.org",
                "status": "error",
                "error": str(err_msg)[:500],
                "diag": lines,
                "secrets_persisted_in_receipt": False,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def require_github_dispatch_pat() -> str:
    return (
        os.environ.get("GH_DISPATCH_PAT", "").strip()
        or os.environ.get("GH_MONITOR_PAT", "").strip()
        or require("GH_DISPATCH_PAT")
    )


def main() -> int:
    try:
        cron_key = require("CRONJOB_API_KEY")
        github_pat = require_github_dispatch_pat()
        jobs_to_sync = active_jobs(github_pat)

        headers = {"Authorization": f"Bearer {cron_key}", "Content-Type": "application/json"}
        listing = cron_request("GET", "/jobs", headers, "cron-job.org list")
        current = list(listing.get("jobs") or [])
        _diag(f"Initial cron-job.org job count: {len(current)}")

        # Delete stale disabled duplicates so free-tier job quota stays clean
        cleaned: list[dict] = []
        for job in current:
            t = str(job.get("title") or "").strip()
            if t.startswith("DISABLED DUPLICATE") and not job.get("enabled"):
                jid = int(job["jobId"])
                try:
                    time.sleep(0.8)
                    cron_request("DELETE", f"/jobs/{jid}", headers, f"delete stale duplicate {jid}")
                    _diag(f"Deleted stale duplicate jobId={jid}")
                    continue
                except Exception as exc:
                    _diag(f"Warn deleting {jid}: {exc}")
            cleaned.append(job)
        current = cleaned

        actions_by_title: dict[str, str] = {}

        for spec in jobs_to_sync:
            wanted_titles = {spec["title"], *spec.get("legacy_titles", [])}
            matches = [
                job for job in current
                if str(job.get("title") or "").strip() in wanted_titles
            ]
            if not matches and spec.get("legacy_titles"):
                matches = [
                    job for job in current
                    if str(job.get("url") or "").rstrip("/").endswith("/tiktok_autopilot.yml/dispatches")
                ]
            payload = cron_payload(spec, github_pat)
            if matches:
                primary = sorted(matches, key=lambda row: (not bool(row.get("enabled")), int(row.get("jobId") or 0)))[0]
                job_id = int(primary["jobId"])
                cron_request("PATCH", f"/jobs/{job_id}", headers, f"update {spec['title']}", json_body=payload)
                actions_by_title[spec["title"]] = "updated"
                _diag(f"Updated jobId={job_id} title={spec['title']}")
                for duplicate in matches[1:]:
                    duplicate_id = int(duplicate["jobId"])
                    time.sleep(1.1)
                    cron_request(
                        "DELETE",
                        f"/jobs/{duplicate_id}",
                        headers,
                        f"delete duplicate {duplicate_id}",
                    )
                    _diag(f"Deleted duplicate jobId={duplicate_id}")
            else:
                created = cron_request("PUT", "/jobs", headers, f"create {spec['title']}", json_body=payload)
                actions_by_title[spec["title"]] = "created"
                _diag(f"Created jobId={created.get('jobId')} title={spec['title']}")
            time.sleep(1.3)

        # Retire any leftover social_autopilot.yml jobs no longer in active JOBS (e.g. old 5x/day slots)
        active_titles = {spec["title"] for spec in jobs_to_sync}
        social_dispatch_url = f"{GITHUB_API}/repos/{OWNER}/last-map-standing-v22/actions/workflows/social_autopilot.yml/dispatches"
        for job in current:
            j_url = str(job.get("url") or "").rstrip("/")
            j_title = str(job.get("title") or "").strip()
            matched_legacy = any(j_title in set(s.get("legacy_titles", [])) for s in jobs_to_sync)
            if j_url == social_dispatch_url and j_title not in active_titles and not matched_legacy:
                obsolete_id = int(job["jobId"])
                try:
                    time.sleep(1.0)
                    cron_request("DELETE", f"/jobs/{obsolete_id}", headers, f"delete retired slot {obsolete_id}")
                    _diag(f"Deleted retired social_autopilot slot jobId={obsolete_id} title={j_title}")
                except Exception as exc:
                    _diag(f"Warn deleting retired jobId={obsolete_id}: {exc}")

        refreshed = cron_request("GET", "/jobs", headers, "cron-job.org verify list")
    except Exception as exc:
        _diag(f"FATAL: {exc}")
        _write_error_receipt(str(exc))
        raise
    all_jobs = list(refreshed.get("jobs") or [])
    receipt_jobs = []
    for spec in jobs_to_sync:
        exact = [
            job for job in all_jobs
            if str(job.get("title") or "").strip() == spec["title"] and job.get("enabled")
        ]
        if len(exact) != 1:
            raise RuntimeError(f"Expected exactly one enabled cron job for {spec['title']}, found {len(exact)}")
        verified = exact[0]
        job_id = int(verified["jobId"])
        receipt_jobs.append({
            "job_id": job_id,
            "action": actions_by_title[spec["title"]],
            "title": spec["title"],
            "repository": spec["repo"],
            "workflow": spec["workflow"],
            "enabled": bool(verified.get("enabled")),
            "schedule_utc": f"{spec['hour']:02d}:{spec['minute']:02d}",
            "next_execution": verified.get("nextExecution"),
            "notifications_on_failure": True,
        })
        current = list(refreshed.get("jobs") or [])

    receipt = {
        "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provider": "cron-job.org",
        "github_trigger_mode": "workflow_dispatch",
        "jobs": receipt_jobs,
        "secrets_persisted_in_receipt": False,
    }
    out = Path("state/cronjob_org_tiktok_sync_receipt.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


def verify_live_health() -> int:
    """Verify all 9 cron-job.org jobs, fetch execution history, and test GitHub workflow_dispatch."""
    cron_key = require("CRONJOB_API_KEY")
    github_pat = require_github_dispatch_pat()
    headers = {"Authorization": f"Bearer {cron_key}", "Content-Type": "application/json"}

    listing = cron_request("GET", "/jobs", headers, "cron-job.org list")
    all_jobs = list(listing.get("jobs") or [])
    lms_specs = [j for j in JOBS if j["repo"] == "last-map-standing-v22"]

    verified_jobs = []
    for spec in lms_specs:
        exact = [j for j in all_jobs if str(j.get("title") or "").strip() == spec["title"] and j.get("enabled")]
        if len(exact) != 1:
            raise RuntimeError(f"Healthcheck failed: expected 1 enabled job for {spec['title']}, found {len(exact)}")
        j = exact[0]
        jid = int(j["jobId"])
        time.sleep(0.9)
        hist = cron_request("GET", f"/jobs/{jid}/history", headers, f"history {jid}")
        hist_items = list(hist.get("history") or [])
        latest = hist_items[0] if hist_items else {}
        verified_jobs.append({
            "job_id": jid,
            "title": spec["title"],
            "enabled": bool(j.get("enabled")),
            "schedule_utc": f"{spec['hour']:02d}:{spec['minute']:02d}",
            "last_status": j.get("lastStatus"),
            "last_duration_ms": j.get("lastDuration"),
            "last_execution": j.get("lastExecution"),
            "next_execution": j.get("nextExecution"),
            "latest_history": {
                "status": latest.get("status"),
                "http_status": latest.get("httpStatus"),
                "date": latest.get("date"),
                "date_planned": latest.get("datePlanned"),
            } if latest else None,
        })

    # Live test of the exact workflow_dispatch HTTP call that cron-job.org executes (non-publishing dry-verify slot)
    gh_headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {github_pat}",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    dispatch_url = f"{GITHUB_API}/repos/{OWNER}/last-map-standing-v22/actions/workflows/social_autopilot.yml/dispatches"
    r = requests.post(
        dispatch_url,
        headers=gh_headers,
        json={"ref": "main", "inputs": {"external_cron": "true", "target": "facebook_only", "fb_slot": "dry-verify"}},
        timeout=30,
    )
    if r.status_code != 204:
        raise RuntimeError(f"Live workflow_dispatch test failed ({r.status_code}): {r.text[:300]}")
    dispatch_test = {"mode": "live_dry_policy_dispatch", "http_status": r.status_code, "ok": True}

    report = {
        "checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provider": "cron-job.org",
        "all_lms_jobs_enabled": len(verified_jobs) == len(lms_specs),
        "total_lms_jobs": len(verified_jobs),
        "tiktok_jobs_count": sum(1 for s in lms_specs if s["inputs"].get("target") == "tiktok_only"),
        "facebook_jobs_count": sum(1 for s in lms_specs if s["inputs"].get("target") == "facebook_only"),
        "github_dispatch_test": dispatch_test,
        "jobs": verified_jobs,
        "secrets_persisted_in_receipt": False,
    }
    out = Path("state/cronjob_org_healthcheck_receipt.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    if "--verify-only" in sys.argv:
        raise SystemExit(verify_live_health())
    raise SystemExit(main())
