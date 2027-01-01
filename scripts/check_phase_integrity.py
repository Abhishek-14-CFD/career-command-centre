#!/usr/bin/env python3
"""Cross-domain integrity checks for the public Career Command Centre snapshot."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

DATA = json.loads(Path("data.json").read_text(encoding="utf-8"))
errors = []

def fail(message):
    errors.append(message)

def iso_day(value, label):
    if not isinstance(value, str):
        fail(f"{label} must be an ISO date string")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        fail(f"{label} must use YYYY-MM-DD")
        return None

# Application reporting: preliminary figures must never be treated as conversion metrics.
apps = DATA.get("application_metrics", {})
if apps.get("reconciled") is False:
    preliminary = ("total_records", "waiting_first_pass", "sent_no_reply_unconfirmed", "rejected_first_pass")
    if apps.get("display_status") == "preliminary_first_pass":
        if any(not isinstance(apps.get(k), int) or apps[k] < 0 for k in preliminary):
            fail("Preliminary mailbox classifications must be non-negative integers")
        elif sum(apps[k] for k in preliminary[1:]) != apps["total_records"]:
            fail("Preliminary mailbox categories must reconcile to total_records")
        if not apps.get("basis"):
            fail("Preliminary mailbox counts require source provenance")
    elif any(apps.get(k) is not None for k in preliminary):
        fail("Unreconciled counts require explicit preliminary_first_pass display status")
    if apps.get("monthly_activity") not in (None, []):
        fail("Unreconciled applications cannot publish monthly activity")
    forbidden_derived = ("submitted_total", "response_count", "rejected_confirmed",
                        "interview_count", "offer_count", "response_rate", "rejection_rate")
    if any(apps.get(k) is not None for k in forbidden_derived):
        fail("Unreconciled applications cannot publish derived funnel metrics")
elif apps.get("reconciled") is True:
    for key in ("reconciled_at", "source_basis", "coverage_note"):
        if not apps.get(key):
            fail(f"Reconciled application data requires {key}")
    iso_day(apps.get("reconciled_at"), "application_metrics.reconciled_at")

# Vacancy integrity: no duplicates, and no role can be Ready with unknown/failed gates.
seen_urls = set()
gate_keys = {"paid", "student_eligible", "language", "work_mode", "hours", "not_applied_or_excluded"}
for lane_name in ("ready_to_review", "verify_first"):
    for role in DATA.get(lane_name, []):
        url = role.get("url", "").strip()
        parsed = urlparse(url)
        canonical = url.rstrip("/").lower()
        if parsed.scheme != "https" or not parsed.netloc:
            fail(f"Invalid official HTTPS vacancy URL in {lane_name}")
        if canonical in seen_urls:
            fail("Duplicate vacancy URL appears in public job lanes")
        seen_urls.add(canonical)
        gates = role.get("gates", {})
        if set(gates) != gate_keys:
            fail(f"Vacancy {role.get('title', '(untitled)')} must declare all hard gates")
            continue
        if lane_name == "ready_to_review" and any(v != "pass" for v in gates.values()):
            fail("Ready vacancy contains a failed or unknown hard gate")
        if lane_name == "verify_first" and "fail" in gates.values():
            fail("A vacancy with a failed hard gate must not appear in Verify First")
        if role.get("track") == "A" and "remote" not in str(role.get("work_mode", "")).lower():
            fail("Track A must explicitly state fully remote work mode")
        if role.get("track") == "B" and "hybrid" not in str(role.get("work_mode", "")).lower():
            fail("Track B must explicitly state hybrid work mode")
        iso_day(role.get("verified_at"), "vacancy.verified_at")

# Skills are evidence states, not invented proficiency percentages.
allowed_evidence = {"target", "learning", "practiced", "demonstrated", "professionally_evidenced"}
for skill in DATA.get("skills_development", []):
    state = skill.get("evidence_state")
    if state is not None and state not in allowed_evidence:
        fail(f"Unsupported skill evidence_state: {state}")
    if skill.get("proficiency_percent") is not None:
        fail("Skill proficiency percentages are not supported; use evidence states")

# German progress must come from dated completed study records or assessments.
german = DATA.get("german_learning", {})
history = german.get("history", [])
if not isinstance(history, list):
    fail("German learning history must be a list")
else:
    for entry in history:
        iso_day(entry.get("date"), "German study record date")
        if entry.get("status") != "completed":
            fail("German history may contain completed records only")
        if not isinstance(entry.get("minutes"), int) or entry["minutes"] <= 0:
            fail("Completed German study records require positive actual minutes")
if german.get("study_days_completed") is not None and not history:
    fail("German completed study days cannot be published without study records")
if german.get("progress_percent") is not None and not history:
    fail("German progress cannot be published without study records")
if german.get("latest_assessment") not in (None, "", "Not recorded in this dashboard"):
    if not german.get("assessment_date"):
        fail("A published German assessment requires assessment_date")
    else:
        iso_day(german["assessment_date"], "German assessment_date")

# Public-data privacy guard: key names and values that look like credentials/secrets.
blocked_keys = {
    "email_content", "emails", "phone", "street_address", "candidate_name",
    "rejection_history", "personal_followups", "employer_statuses",
    "application_events", "contact_details", "application_timeline",
    "submission_dates", "application_records", "oauth_token", "access_token",
    "refresh_token", "api_key", "password", "private_notes", "private_email"
}
def scan(value, path="root"):
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() in blocked_keys:
                fail(f"Private field is prohibited: {path}.{key}")
            scan(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            scan(child, f"{path}[{index}]")
    elif isinstance(value, str):
        low = value.lower()
        if any(marker in low for marker in ("-----begin private key-----", "ghp_", "github_pat_", "sk-live-")):
            fail(f"Possible credential material detected at {path}")
scan(DATA)

if errors:
    raise SystemExit("Phase integrity checks failed:\n- " + "\n- ".join(errors))
print("Cross-domain phase integrity checks passed.")
