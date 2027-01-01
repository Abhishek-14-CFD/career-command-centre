#!/usr/bin/env python3
"""Validate public-safe Career Command Centre data before GitHub Pages deployment."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

data = json.loads(Path("data.json").read_text(encoding="utf-8"))
required = {"schema_version", "content_updated_at", "sources_checked_at", "update_status",
            "priorities", "briefing", "application_metrics", "changes",
            "ready_to_review", "verify_first", "closed_or_excluded",
            "career_kpis", "projects", "skills_development", "german_learning", "job_policy"}
missing = required - data.keys()
if missing:
    raise SystemExit(f"Missing required fields: {sorted(missing)}")
if data["schema_version"] != 3:
    raise SystemExit("Unsupported data schema version")
try:
    date.fromisoformat(data["content_updated_at"])
    if data["sources_checked_at"] is not None:
        date.fromisoformat(data["sources_checked_at"])
except (TypeError, ValueError):
    raise SystemExit("Dates must be ISO YYYY-MM-DD or null")
if not isinstance(data["priorities"], list) or not 1 <= len(data["priorities"]) <= 3:
    raise SystemExit("Priorities must contain one to three items")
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
if metrics.get("reconciled") not in (True, False) or not metrics.get("basis"):
    raise SystemExit("Application metrics must declare reconciliation state and provenance")
if metrics.get("reconciled") is False:
    # First-pass mailbox classifications may be displayed only with explicit provenance;
    # they must never be treated as reconciled submitted-application outcomes.
    for key in metric_keys:
        value = metrics.get(key)
        if not isinstance(value, int) or value < 0:
            raise SystemExit(f"Preliminary application metric {key} must be a non-negative integer")
    if sum(metrics[k] for k in metric_keys[1:]) != metrics["total_records"]:
        raise SystemExit("Preliminary mailbox categories must sum to total_records")
    if not metrics.get("basis") or metrics.get("display_status") != "preliminary_first_pass":
        raise SystemExit("Preliminary application counts require provenance and explicit display status")
    if metrics.get("monthly_activity") not in (None, []):
        raise SystemExit("Unreconciled metrics cannot publish monthly activity")
    if any(metrics.get(k) is not None for k in ("interviews_confirmed", "offers_confirmed")):
        raise SystemExit("Unreconciled metrics cannot publish confirmed interview or offer counts")
elif metrics.get("reconciled") is True:
    for key in metric_keys:
        if not isinstance(metrics.get(key), int) or metrics[key] < 0:
            raise SystemExit(f"Reconciled application metric {key} must be a non-negative integer")
    if sum(metrics[k] for k in metric_keys[1:]) != metrics["total_records"]:
        raise SystemExit("Reconciled application categories must sum to total_records")
    for key in ("reconciled_at", "source_basis", "coverage_note"):
        if not metrics.get(key):
            raise SystemExit(f"Reconciled metrics require {key}")
    try:
        date.fromisoformat(metrics["reconciled_at"])
    except (TypeError, ValueError):
        raise SystemExit("reconciled_at must be an ISO YYYY-MM-DD date")
    if metrics.get("source_basis") == metrics.get("basis"):
        raise SystemExit("Reconciled metrics must identify their reconciliation source separately")
for key in ("interviews_confirmed", "offers_confirmed"):
    if metrics.get(key) is not None and (not isinstance(metrics[key], int) or metrics[key] < 0):
        raise SystemExit(f"{key} must be a non-negative integer or null")
monthly = metrics.get("monthly_activity", [])
if not isinstance(monthly, list):
    raise SystemExit("monthly_activity must be a list")
for item in monthly:
    if not isinstance(item, dict) or not item.get("month") or not isinstance(item.get("submitted"), int) or item["submitted"] < 0:
        raise SystemExit("Monthly activity requires a month and non-negative submitted count")
if not isinstance(data["changes"], list):
    raise SystemExit("changes must be a list")
for lane in ("ready_to_review", "verify_first", "closed_or_excluded"):
    if not isinstance(data[lane], list):
        raise SystemExit(f"{lane} must be a list")
required_job = ("title", "company", "location", "track", "work_mode", "summary",
                "url", "verified_at", "fit_score", "confidence", "gates", "skills")
gate_names = ("paid", "student_eligible", "language", "work_mode", "hours", "not_applied_or_excluded")
for lane in ("ready_to_review", "verify_first"):
    for job in data[lane]:
        for key in required_job:
            if key not in job or job[key] in (None, ""):
                raise SystemExit(f"Job in {lane} is missing {key}")
        url = urlparse(str(job["url"]))
        if url.scheme != "https" or not url.netloc:
            raise SystemExit("Job URLs must be valid HTTPS URLs")
        if job["track"] not in ("A", "B"):
            raise SystemExit("Job track must be A or B")
        if not isinstance(job["fit_score"], (int, float)) or not 0 <= job["fit_score"] <= 5:
            raise SystemExit("Job fit_score must be between 0 and 5")
        if job["confidence"] not in ("high", "medium", "low"):
            raise SystemExit("Job confidence must be high, medium or low")
        if not isinstance(job["skills"], list):
            raise SystemExit("Job skills must be a list")
        if not isinstance(job["gates"], dict) or set(job["gates"]) != set(gate_names) or any(job["gates"].get(k) not in ("pass", "fail", "unknown") for k in gate_names):
            raise SystemExit("Every job needs six explicit pass/fail/unknown eligibility gates")
        states = list(job["gates"].values())
        if lane == "ready_to_review" and (job.get("lane") != "ready" or any(job["gates"][k] != "pass" for k in gate_names)):
            raise SystemExit("Ready jobs must pass every hard eligibility gate")
        if lane == "verify_first" and (job.get("lane") != "verify" or "fail" in states):
            raise SystemExit("Verify-first jobs cannot contain a failed hard eligibility gate")
projects = data["projects"]
if not isinstance(projects, list) or not projects:
    raise SystemExit("At least one project record is required")
project_ids = set()
for project in projects:
    for key in ("id", "name", "category", "status", "summary", "next_action", "evidence", "skills"):
        if key not in project or project[key] in (None, ""):
            raise SystemExit(f"Project is missing {key}")
    if project["id"] in project_ids:
        raise SystemExit("Project IDs must be unique")
    project_ids.add(project["id"])
    if project["status"] not in ("in_progress", "learning", "prototype", "professional", "completed", "paused"):
        raise SystemExit("Unsupported project status")
    if not isinstance(project["skills"], list):
        raise SystemExit("Project skills must be a list")
if not isinstance(data["career_kpis"].get("target_tracks"), list) or not isinstance(data["career_kpis"].get("focus_areas"), list):
    raise SystemExit("Career KPI target tracks and focus areas must be lists")
skills = data["skills_development"]
if not isinstance(skills, list) or not skills:
    raise SystemExit("skills_development must contain at least one skill record")
skill_ids = set()
for skill in skills:
    for key in ("id", "name", "category", "goal", "next_action", "evidence"):
        if not skill.get(key):
            raise SystemExit(f"Skill development record is missing {key}")
    if skill["id"] in skill_ids:
        raise SystemExit("Skill development IDs must be unique")
    skill_ids.add(skill["id"])
german = data["german_learning"]
if not isinstance(german, dict):
    raise SystemExit("german_learning must be an object")
for key in ("current_level", "long_term_target", "main_resource", "session_1", "session_2", "a1_target", "roadmap", "reporting_fields"):
    if not german.get(key):
        raise SystemExit(f"German learning plan is missing {key}")
if german.get("daily_hours") != 4 or german.get("weekly_target_hours") != 28:
    raise SystemExit("German learning plan must preserve the agreed 4-hour daily / 28-hour weekly target")
if german.get("progress_percent") is not None and not 0 <= german["progress_percent"] <= 100:
    raise SystemExit("German progress must be between 0 and 100 percent or null")
if not isinstance(german["roadmap"], list) or not isinstance(german["reporting_fields"], list):
    raise SystemExit("German roadmap and reporting fields must be lists")
# Prevent individual application details and personal data from entering the public JSON.
blocked = {"applications", "application_records", "emails", "email_content", "phone",
           "street_address", "candidate_name", "rejection_history", "personal_followups",
           "application_count", "rejected_count", "waiting_count", "employer_statuses",
           "application_events", "contact_details", "application_timeline", "submission_dates"}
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
