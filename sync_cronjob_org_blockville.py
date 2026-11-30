#!/usr/bin/env python3
"""Manage the permanent Watch Block Ville YouTube Shorts cron-job.org trigger.

The active job dispatches exactly two Shorts per day. Any cron-job.org route that
can dispatch Watch Block Ville long-form publishing is disabled. Credentials are
read only from GitHub Actions secrets and are never printed or persisted.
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
REPO = "blockville-3d-autopilot"
SHORT_WORKFLOW = "blockville_youtube_autopilot.yml"
SHORT_TITLE = "Arena • Watch Block Ville YouTube Shorts — Permanent 2/Day"
LONGFORM_WORKFLOWS = {
    "blockville_longform_autopilot.yml",
    "blockville_season_complete_movie.yml",
}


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


def workflow_dispatch_url(workflow: str) -> str:
    return f"{GITHUB_API}/repos/{OWNER}/{REPO}/actions/workflows/{workflow}/dispatches"


def short_payload(github_pat: str) -> dict:
    dispatch_body = json.dumps(
        {
            "ref": "main",
            "inputs": {
                "count": "2",
                "share_now": "false",
                "dry_run": "false",
                "episode_id": "",
            },
        },
        separators=(",", ":"),
    )
    return {
        "job": {
            "enabled": True,
            "title": SHORT_TITLE,
            "url": workflow_dispatch_url(SHORT_WORKFLOW),
            "saveResponses": True,
            "requestTimeout": 60,
            "redirectSuccess": False,
            "requestMethod": 1,
            "schedule": {
                "timezone": "UTC",
                "expiresAt": 0,
                "hours": [14],
                "mdays": [-1],
                "minutes": [17],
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
                "body": dispatch_body,
            },
        }
    }


def verify_short_workflow(github_pat: str) -> None:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {github_pat}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    url = f"{GITHUB_API}/repos/{OWNER}/{REPO}/actions/workflows/{SHORT_WORKFLOW}"
    data = checked(requests.get(url, headers=headers, timeout=30), "GitHub Shorts workflow route")
    if str(data.get("state") or "").lower() != "active":
        raise RuntimeError(f"Shorts workflow must be active, found state={data.get('state')!r}")


def main() -> int:
    cron_key = require("CRONJOB_API_KEY")
    github_pat = require("GH_MONITOR_PAT")
    verify_short_workflow(github_pat)

    headers = {"Authorization": f"Bearer {cron_key}", "Content-Type": "application/json"}
    listing = checked(requests.get(f"{CRON_API}/jobs", headers=headers, timeout=30), "cron-job.org list")
    jobs = list(listing.get("jobs") or [])
    short_url = workflow_dispatch_url(SHORT_WORKFLOW)
    matches = [row for row in jobs if str(row.get("url") or "").rstrip("/") == short_url.rstrip("/")]
    payload = short_payload(github_pat)

    if matches:
        primary = sorted(matches, key=lambda row: (not bool(row.get("enabled")), int(row.get("jobId") or 0)))[0]
        short_job_id = int(primary["jobId"])
        checked(
            requests.patch(f"{CRON_API}/jobs/{short_job_id}", headers=headers, json=payload, timeout=30),
            "update Watch Block Ville Shorts job",
        )
        action = "updated"
        for duplicate in matches[1:]:
            duplicate_id = int(duplicate["jobId"])
            checked(
                requests.patch(
                    f"{CRON_API}/jobs/{duplicate_id}",
                    headers=headers,
                    json={"job": {"enabled": False, "title": f"DISABLED DUPLICATE • {SHORT_TITLE}"}},
                    timeout=30,
                ),
                f"disable Shorts duplicate {duplicate_id}",
            )
            time.sleep(0.25)
    else:
        checked(requests.put(f"{CRON_API}/jobs", headers=headers, json=payload, timeout=30), "create Watch Block Ville Shorts job")
        short_job_id = 0
        action = "created"

    time.sleep(0.3)
    refreshed = checked(requests.get(f"{CRON_API}/jobs", headers=headers, timeout=30), "verify cron jobs")
    jobs = list(refreshed.get("jobs") or [])
    enabled_short = [
        row for row in jobs
        if str(row.get("url") or "").rstrip("/") == short_url.rstrip("/") and bool(row.get("enabled"))
    ]
    if len(enabled_short) != 1:
        raise RuntimeError(f"Expected exactly one enabled Shorts job, found {len(enabled_short)}")
    verified = enabled_short[0]
    short_job_id = int(verified["jobId"])

    disabled_longform = []
    long_urls = {workflow_dispatch_url(name): name for name in LONGFORM_WORKFLOWS}
    for row in jobs:
        row_url = str(row.get("url") or "").rstrip("/")
        workflow = long_urls.get(row_url)
        if not workflow:
            continue
        job_id = int(row["jobId"])
        if bool(row.get("enabled")):
            checked(
                requests.patch(
                    f"{CRON_API}/jobs/{job_id}",
                    headers=headers,
                    json={"job": {"enabled": False, "title": "DISABLED • Watch Block Ville long-form — Shorts only"}},
                    timeout=30,
                ),
                f"disable long-form cron job {job_id}",
            )
            time.sleep(0.25)
        disabled_longform.append({"job_id": job_id, "workflow": workflow, "enabled": False})

    receipt = {
        "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provider": "cron-job.org",
        "repository": f"{OWNER}/{REPO}",
        "policy": "Exactly 2 YouTube Shorts/day indefinitely; no long-form publishing",
        "shorts_job": {
            "job_id": short_job_id,
            "action": action,
            "title": SHORT_TITLE,
            "workflow": SHORT_WORKFLOW,
            "enabled": True,
            "schedule_utc": "14:17",
            "dispatch_count": 2,
            "next_execution": verified.get("nextExecution"),
            "notifications_on_failure": True,
        },
        "disabled_longform_jobs": disabled_longform,
        "secrets_persisted_in_receipt": False,
    }
    out = Path("state/cronjob_org_blockville_sync_receipt.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
