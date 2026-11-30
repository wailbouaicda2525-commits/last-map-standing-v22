#!/usr/bin/env python3
"""Manage permanent Watch Block Ville YouTube Shorts and Facebook Reels triggers.

YouTube and Facebook each publish exactly two vertical videos per day, with their
own posts eight hours apart. Watch Block Ville long-form cron routes are disabled.
Credentials are read only from GitHub Actions secrets and never printed or saved.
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

ACTIVE_JOBS = [
    {
        "receipt_key": "youtube_shorts_job",
        "title": "Arena • Watch Block Ville YouTube Shorts — Permanent 2/Day, 8h Gap",
        "workflow": "blockville_youtube_autopilot.yml",
        "hours": [14],
        "minutes": [17],
        "inputs": {
            "count": "2",
            "share_now": "false",
            "dry_run": "false",
            "episode_id": "",
        },
        "schedule_utc": "14:17 daily trigger; publishAt slots remain 8h apart",
        "daily_count": 2,
    },
    {
        "receipt_key": "facebook_reels_job",
        "title": "Arena • Watch Block Ville Facebook Reels — Permanent 2/Day, 8h Gap",
        "workflow": "blockville_fb_reels_warmup.yml",
        "hours": [15, 23],
        "minutes": [5],
        "inputs": {
            "external_cron": "true",
            "dry_run": "false",
        },
        "schedule_utc": "15:05 and 23:05",
        "daily_count": 2,
    },
]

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


def cron_payload(spec: dict, github_pat: str) -> dict:
    dispatch_body = json.dumps(
        {"ref": "main", "inputs": spec["inputs"]},
        separators=(",", ":"),
    )
    return {
        "job": {
            "enabled": True,
            "title": spec["title"],
            "url": workflow_dispatch_url(spec["workflow"]),
            "saveResponses": True,
            "requestTimeout": 60,
            "redirectSuccess": False,
            "requestMethod": 1,
            "schedule": {
                "timezone": "UTC",
                "expiresAt": 0,
                "hours": spec["hours"],
                "mdays": [-1],
                "minutes": spec["minutes"],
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


def verify_active_workflows(github_pat: str) -> None:
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {github_pat}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    for spec in ACTIVE_JOBS:
        workflow = spec["workflow"]
        url = f"{GITHUB_API}/repos/{OWNER}/{REPO}/actions/workflows/{workflow}"
        data = checked(requests.get(url, headers=headers, timeout=30), f"GitHub workflow route {workflow}")
        if str(data.get("state") or "").lower() != "active":
            raise RuntimeError(f"Workflow must be active: {workflow}, found state={data.get('state')!r}")


def list_jobs(headers: dict) -> list[dict]:
    data = checked(requests.get(f"{CRON_API}/jobs", headers=headers, timeout=30), "cron-job.org list")
    return list(data.get("jobs") or [])


def upsert_active_job(spec: dict, jobs: list[dict], headers: dict, github_pat: str) -> tuple[dict, list[dict]]:
    url = workflow_dispatch_url(spec["workflow"])
    matches = [row for row in jobs if str(row.get("url") or "").rstrip("/") == url.rstrip("/")]
    payload = cron_payload(spec, github_pat)

    if matches:
        primary = sorted(matches, key=lambda row: (not bool(row.get("enabled")), int(row.get("jobId") or 0)))[0]
        job_id = int(primary["jobId"])
        checked(
            requests.patch(f"{CRON_API}/jobs/{job_id}", headers=headers, json=payload, timeout=30),
            f"update {spec['title']}",
        )
        action = "updated"
        time.sleep(0.3)
        for duplicate in matches[1:]:
            duplicate_id = int(duplicate["jobId"])
            checked(
                requests.patch(
                    f"{CRON_API}/jobs/{duplicate_id}",
                    headers=headers,
                    json={"job": {"enabled": False, "title": f"DISABLED DUPLICATE • {spec['title']}"}},
                    timeout=30,
                ),
                f"disable duplicate {duplicate_id}",
            )
            time.sleep(0.3)
    else:
        checked(requests.put(f"{CRON_API}/jobs", headers=headers, json=payload, timeout=30), f"create {spec['title']}")
        action = "created"
        time.sleep(0.3)

    refreshed = list_jobs(headers)
    enabled = [
        row for row in refreshed
        if str(row.get("url") or "").rstrip("/") == url.rstrip("/") and bool(row.get("enabled"))
    ]
    if len(enabled) != 1:
        raise RuntimeError(f"Expected exactly one enabled job for {spec['workflow']}, found {len(enabled)}")
    verified = enabled[0]
    receipt = {
        "job_id": int(verified["jobId"]),
        "action": action,
        "title": spec["title"],
        "workflow": spec["workflow"],
        "enabled": True,
        "schedule_utc": spec["schedule_utc"],
        "daily_count": spec["daily_count"],
        "separation_hours": 8,
        "next_execution": verified.get("nextExecution"),
        "notifications_on_failure": True,
    }
    return receipt, refreshed


def main() -> int:
    cron_key = require("CRONJOB_API_KEY")
    github_pat = require("GH_MONITOR_PAT")
    verify_active_workflows(github_pat)

    headers = {"Authorization": f"Bearer {cron_key}", "Content-Type": "application/json"}
    jobs = list_jobs(headers)
    active_receipts: dict[str, dict] = {}
    for spec in ACTIVE_JOBS:
        receipt, jobs = upsert_active_job(spec, jobs, headers, github_pat)
        active_receipts[spec["receipt_key"]] = receipt
        time.sleep(0.3)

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
                    json={"job": {"enabled": False, "title": "DISABLED • Watch Block Ville long-form — Shorts/Reels only"}},
                    timeout=30,
                ),
                f"disable long-form cron job {job_id}",
            )
            time.sleep(0.3)
        disabled_longform.append({"job_id": job_id, "workflow": workflow, "enabled": False})

    final_jobs = list_jobs(headers)
    for url, workflow in long_urls.items():
        if any(bool(row.get("enabled")) and str(row.get("url") or "").rstrip("/") == url.rstrip("/") for row in final_jobs):
            raise RuntimeError(f"Long-form cron route is still enabled: {workflow}")

    receipt = {
        "synced_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provider": "cron-job.org",
        "repository": f"{OWNER}/{REPO}",
        "policy": "YouTube: 2 Shorts/day; Facebook: 2 Reels/day; 8h separation on both; indefinite; no long-form",
        **active_receipts,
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
