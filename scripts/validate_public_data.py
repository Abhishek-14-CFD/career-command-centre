#!/usr/bin/env python3
"""Validate public-safe Career Command Centre content and aggregate metrics."""
import json
from datetime import date
from pathlib import Path

data = json.loads(Path("data.json").read_text(encoding="utf-8"))
required = {"schema_version", "content_updated_at", "sources_checked_at", "update_status",
            "priorities", "briefing", "application_metrics", "changes",
            "ready_to_review", "verify_first", "closed_or_excluded"}
missing = required - data.keys()
if missing:
    raise SystemExit(f"Missing required fields: {sorted(missing)}")
if data["schema_version"] != 2:
    raise SystemExit("Unsupported data schema version")
if not isinstance(data["priorities"], list) or len(data["priorities"]) > 3:
    raise SystemExit("Priorities must be a list of no more than three items")
for item in data["priorities"]:
    if not isinstance(item, dict) or not item.get("title") or not item.get("reason"):
        raise SystemExit("Each priority needs a title and reason")
if not isinstance(data["briefing"], list) or len(data["briefing"]) > 5:
    raise SystemExit("Briefing must be a list of no more than five items")
for item in data["briefing"]:
    if not isinstance(item, dict) or not item.get("title") or not item.get("detail"):
        raise SystemExit("Each briefing item needs title and detail")
metrics = data["application_metrics"]
metric_keys = ("total_records", "waiting_first_pass", "sent_no_reply_unconfirmed", "rejected_first_pass")
for key in metric_keys:
    if not isinstance(metrics.get(key), int) or metrics[key] < 0:
        raise SystemExit(f"Application metric {key} must be a non-negative integer")
if sum(metrics[k] for k in metric_keys[1:]) != metrics["total_records"]:
    raise SystemExit("First-pass application categories must sum to total_records")
if metrics.get("reconciled") is not False:
    raise SystemExit("Preliminary application figures must remain marked unreconciled")
if not metrics.get("basis"):
    raise SystemExit("Application metrics need a provenance note")
if not isinstance(data["changes"], list):
    raise SystemExit("Changes must be a list")
for lane in ("ready_to_review", "verify_first", "closed_or_excluded"):
    if not isinstance(data[lane], list):
        raise SystemExit(f"{lane} must be a list")
required_job = ("title", "company", "location", "track", "work_mode", "summary",
                "url", "verified_at", "fit_score", "confidence", "gates")
gate_names = ("paid", "student_eligible", "language", "work_mode", "hours", "not_applied_or_excluded")
for lane in ("ready_to_review", "verify_first"):
    for job in data[lane]:
        for key in required_job:
            if key not in job or job[key] in (None, ""):
                raise SystemExit(f"Job in {lane} is missing {key}")
        if not str(job["url"]).startswith("https://"):
            raise SystemExit("Job URLs must use HTTPS")
        if job["track"] not in ("A", "B"):
            raise SystemExit("Job track must be A or B")
        if not isinstance(job["fit_score"], (int, float)) or not 0 <= job["fit_score"] <= 5:
            raise SystemExit("Job fit_score must be between 0 and 5")
        if not isinstance(job["gates"], dict) or any(job["gates"].get(k) not in ("pass", "fail", "unknown") for k in gate_names):
            raise SystemExit("Every job needs explicit pass/fail/unknown eligibility gates")
        states = list(job["gates"].values())
        if lane == "ready_to_review" and (job.get("lane") != "ready" or any(job["gates"][k] != "pass" for k in gate_names)):
            raise SystemExit("Ready jobs must pass every eligibility gate")
        if lane == "verify_first" and (job.get("lane") != "verify" or "fail" in states):
            raise SystemExit("Verify-first jobs cannot contain a failed hard eligibility gate")
# Block individual application records and personal data; aggregate metrics are explicitly allowed.
blocked = {"applications", "application_records", "emails", "email_content", "phone",
           "street_address", "candidate_name", "rejection_history", "personal_followups",
           "application_count", "rejected_count", "waiting_count", "employer_statuses",
           "application_events", "contact_details"}
def walk(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() in blocked:
                raise SystemExit(f"Private field is not allowed in public data: {key}")
            walk(child)
    elif isinstance(value, list):
        for child in value:
            walk(child)
walk(data)
print("Public data validation passed.")
