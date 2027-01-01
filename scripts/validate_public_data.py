#!/usr/bin/env python3
"""Validate the public-safe Career Command Centre content file."""
import json
from pathlib import Path

path = Path("data.json")
data = json.loads(path.read_text(encoding="utf-8"))
required = {"schema_version", "content_updated_at", "sources_checked_at", "update_status", "priorities", "changes", "ready_to_review", "verify_first", "closed_or_excluded"}
missing = required - data.keys()
if missing:
    raise SystemExit(f"Missing required fields: {sorted(missing)}")
if data["schema_version"] != 1:
    raise SystemExit("Unsupported data schema version")
if not isinstance(data["priorities"], list) or len(data["priorities"]) > 3:
    raise SystemExit("Priorities must be a list of no more than three items")
if not all(isinstance(x, dict) and x.get("title") and x.get("reason") for x in data["priorities"]):
    raise SystemExit("Each priority needs a title and reason")
if not isinstance(data["changes"], list):
    raise SystemExit("Changes must be a list")
for lane in ("ready_to_review", "verify_first", "closed_or_excluded"):
    if not isinstance(data[lane], list):
        raise SystemExit(f"{lane} must be a list")
for lane in ("ready_to_review", "verify_first"):
    for job in data[lane]:
        for key in ("title", "company", "location", "track", "work_mode", "summary", "url", "verified_at", "fit_score", "confidence"):
            if not job.get(key):
                raise SystemExit(f"Job in {lane} is missing {key}")
        if not str(job["url"]).startswith("https://"):
            raise SystemExit("Job URLs must use HTTPS")
        if job.get("lane") not in ("ready", "verify"):
            raise SystemExit("Job lane must be ready or verify")
# These keys must never appear in the public data, even nested.
blocked = {"applications", "application_records", "emails", "email_content", "phone", "street_address", "candidate_name", "rejection_history", "personal_followups", "application_count", "rejected_count", "waiting_count"}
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
