#!/usr/bin/env python3
"""Manage Last Map Standing's permanent daily YouTube long-form trigger.

Exactly one long-form workflow is enabled through cron-job.org. The workflow itself
hard-blocks YouTube Shorts. Credentials stay in GitHub Actions secrets and are never
printed or written to the sanitized receipt.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from pathlib import Path

import requests

CRON_API = "https://api.cron-job.org"
GITHUB_API = "https://api.github.com"
OWNER = "wailbouaicda2525-commits"
REPO = "last-map-standing-v22"
WORKFLOW = "longform_autopilot.yml"
TITLE = "Arena • Last Map Standing YouTube Long-Form Daily — No Shorts"


def require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is not configured")
    return value


def checked(response: requests.Response, label: str) -> dict:
    try:
        body = response.json() if response.content else {}
    except Exception:
        body = {"raw": response.text[:300]}
    if response.status_code >= 400:
        raise RuntimeError(f"{label} failed ({response.status_code}): {body}")
    return body


def dispatch_url() -> str:
    return f"{GITHUB_API}/repos/{OWNER}/{REPO}/actions/workflows/{WORKFLOW}/dispatches"


def payload(github_pat: str) -> dict:
    body = json.dumps(
        {
            "ref": "main",
            "inputs": {
                "external_cron": "true",
                "publish_now": "false",
                "confirm": "",
                "dry_run": "false",
                "scenario_id": "",
                "privacy": "public",
            },
        },
        separators=(",", ":"),
    )
    return {
        "job": {
            "enabled": True,
            "title": TITLE,
            "url": dispatch_url(),
            "saveResponses": True,
            "requestTimeout": 60,
            "redirectSuccess": False,
            "requestMethod": 1,
            "schedule": {
                "timezone": "UTC",
                "expiresAt": 0,
                "hours": [14],
                "mdays": [-1],
                "minutes": [10],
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


def main() -> int:
    cron_key = require("CRONJOB_API_KEY")
    github_pat = os.environ.get("GH_DISPATCH_PAT", "").strip() or require("GH_MONITOR_PAT")
    gh_headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {github_pat}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    workflow_url = f"{GITHUB_API}/repos/{OWNER}/{REPO}/actions/workflows/{WORKFLOW}"
    workflow = checked(requests.get(workflow_url, headers=gh_headers, timeout=30), "GitHub long-form workflow")
    if str(workflow.get("state") or "").lower() != "active":
        raise RuntimeError(f"Long-form workflow must be active, found {workflow.get('state')!r}")

    headers = {"Authorization": f"Bearer {cron_key}", "Content-Type": "application/json"}
    listing = checked(requests.get(f"{CRON_API}/jobs", headers=headers, timeout=30), "cron-job.org list")
    jobs = list(listing.get("jobs") or [])
    url = dispatch_url()
    matches = [row for row in jobs if str(row.get("url") or "").rstrip("/") == url.rstrip("/")]

    if matches:
        primary = sorted(matches, key=lambda row: (not bool(row.get("enabled")), int(row.get("jobId") or 0)))[0]
        job_id = int(primary["jobId"])
        checked(requests.patch(f"{CRON_API}/jobs/{job_id}", headers=headers, json=payload(github_pat), timeout=30), "update LMS long-form job")
        action = "updated"
        time.sleep(0.3)
        for duplicate in matches[1:]:
            duplicate_id = int(duplicate["jobId"])
            checked(
                requests.patch(
                    f"{CRON_API}/jobs/{duplicate_id}",
                    headers=headers,
                    json={"job": {"enabled": False, "title": f"DISABLED DUPLICATE • {TITLE}"}},
                    timeout=30,
                ),
                f"disable duplicate {duplicate_id}",
            )
            time.sleep(0.3)
    else:
        checked(requests.put(f"{CRON_API}/jobs", headers=headers, json=payload(github_pat), timeout=30), "create LMS long-form job")
        action = "created"
        time.sleep(0.3)

    verified_listing = checked(requests.get(f"{CRON_API}/jobs", headers=headers, timeout=30), "verify cron-job.org list")
    enabled = [
        row for row in verified_listing.get("jobs") or []
        if str(row.get("url") or "").rstrip("/") == url.rstrip("/") and bool(row.get("enabled"))
    ]
    if len(enabled) != 1:
        raise RuntimeError(f"Expected exactly one enabled LMS long-form job, found {len(enabled)}")
    verified = enabled[0]

    receipt = {
        "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provider": "cron-job.org",
        "repository": f"{OWNER}/{REPO}",
        "policy": "Exactly 1 YouTube long-form video/day indefinitely; YouTube Shorts permanently blocked",
        "longform_job": {
            "job_id": int(verified["jobId"]),
            "action": action,
            "title": TITLE,
            "workflow": WORKFLOW,
            "enabled": True,
            "schedule_utc": "14:10",
            "daily_count": 1,
            "next_execution": verified.get("nextExecution"),
            "notifications_on_failure": True,
        },
        "youtube_shorts_enabled": False,
        "secrets_persisted_in_receipt": False,
    }
    out = Path("state/cronjob_org_lms_youtube_sync_receipt.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
