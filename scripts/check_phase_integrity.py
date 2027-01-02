#!/usr/bin/env python3
"""Cross-domain integrity checks for the public dashboard."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
D=json.loads(Path("data.json").read_text(encoding="utf-8")); E=[]
def fail(x): E.append(x)
def day(v,label):
 try:
  if not isinstance(v,str): raise ValueError()
  return date.fromisoformat(v)
 except ValueError: fail(label+" must use YYYY-MM-DD"); return None
cd=day(D.get("content_updated_at"),"content_updated_at"); a=D.get("application_metrics",{})
if a.get("reconciled") is False and a.get("display_status")=="first_pass_unreconciled":
 for k in ("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass"):
  if type(a.get(k)) is not int or a[k]<0: fail("First-pass aggregate counts must be non-negative integers")
 if all(type(a.get(k)) is int for k in ("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass")) and sum(a[k] for k in ("waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass"))!=a["total_records"]: fail("First-pass application buckets do not sum to total")
 for k in ("interviews_confirmed","offers_confirmed","submitted_total","response_count","rejected_confirmed","interview_count","offer_count","response_rate","rejection_rate"):
  if a.get(k) is not None: fail("Unverified interview, offer and funnel metrics must remain null")
 if a.get("monthly_activity") not in (None,[]): fail("Unreconciled monthly activity prohibited")
 if not a.get("coverage_note"): fail("First-pass aggregate coverage note required")
elif a.get("reconciled") is False:
 for k in ("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass","interviews_confirmed","offers_confirmed","submitted_total","response_count","rejected_confirmed","interview_count","offer_count","response_rate","rejection_rate"):
  if a.get(k) is not None: fail("Withheld application metrics must remain null")
 if a.get("monthly_activity") not in (None,[]): fail("Unreconciled monthly activity prohibited")
elif a.get("reconciled") is True:
 for k in ("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass","reconciled_at","source_basis","coverage_note"):
  if a.get(k) in (None,""): fail("Reconciled application data missing "+k)
 day(a.get("reconciled_at"),"reconciled_at")
 if all(type(a.get(k)) is int for k in ("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass")) and sum(a[k] for k in ("waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass"))!=a["total_records"]: fail("Application buckets do not sum to total")
keys={"paid","student_eligible","language","work_mode","hours","not_applied_or_excluded"}; seen=set(); age=D.get("job_policy",{}).get("source_freshness_days",7)
for lane in ("ready_to_review","verify_first"):
 for j in D.get(lane,[]):
  u=urlparse(str(j.get("url",""))); host=(u.hostname or "").lower(); canon=(u.netloc+u.path).rstrip("/").lower()
  if u.scheme!="https" or not host: fail("Vacancy URL must be HTTPS")
  if canon in seen: fail("Duplicate active vacancy")
  seen.add(canon)
  if j.get("official_source_verified") is not True or j.get("source_domain")!=host or not j.get("source_evidence"): fail("Official employer-source evidence incomplete")
  checked=day(j.get("source_checked_at"),"source_checked_at"); verified=day(j.get("verified_at"),"verified_at")
  if cd and checked and (checked>cd or (cd-checked).days>age): fail("Active vacancy source stale or future-dated")
  if cd and verified and verified>cd: fail("Vacancy verification date future-dated")
  g=j.get("gates",{})
  if set(g)!=keys: fail("Vacancy hard-gate schema invalid")
  elif lane=="ready_to_review" and (j.get("lane")!="ready" or any(x!="pass" for x in g.values())): fail("Ready vacancy must pass all gates")
  elif lane=="verify_first" and (j.get("lane")!="verify" or "fail" in g.values()): fail("Verify-first vacancy cannot have failed gate")
  if j.get("track")=="A" and "remote" not in str(j.get("work_mode","")).lower(): fail("Track A must be remote")
  if j.get("track")=="B" and ("hybrid" not in str(j.get("work_mode","")).lower() or not j.get("commute_evidence")): fail("Track B requires commute evidence")
  dims=("role_alignment","industrial_engineering_relevance","data_ai_exposure","student_compatibility","career_value"); b=j.get("fit_breakdown",{})
  if not isinstance(b,dict) or set(b)!=set(dims) or any(type(b.get(k)) is not int or not 0<=b[k]<=5 for k in dims): fail("Five fit dimensions required")
  elif type(j.get("fit_score")) in (int,float) and abs(j["fit_score"]-sum(b.values())/5)>.11: fail("Fit score differs from dimension mean")
  if not j.get("fit_rationale"): fail("Fit rationale missing")
g=D.get("german_learning",{}); hist=g.get("history",[])
if not isinstance(hist,list): fail("German history must be list")
else:
 for x in hist:
  if not isinstance(x,dict): fail("German session must be object"); continue
  day(x.get("date"),"German session date")
  if x.get("status")!="completed" or type(x.get("minutes")) is not int or x["minutes"]<=0: fail("German session requires actual completed minutes")
 days=len({x.get("date") for x in hist if isinstance(x,dict)})
 if g.get("study_days_completed") is not None and g["study_days_completed"]!=days: fail("German study-day count mismatch")
 if g.get("progress_percent") is not None and (not days or g["progress_percent"]!=round(min(days,30)/30*100)): fail("German progress must derive from completed days")
if E: raise SystemExit("Cross-domain integrity failed:\n- "+"\n- ".join(E[:40]))
print("Cross-domain integrity checks passed.")
