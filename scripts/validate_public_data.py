#!/usr/bin/env python3
"""Public-data, privacy, vacancy and aggregate validation."""
import json,re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
D=json.loads(Path("data.json").read_text(encoding="utf-8")); E=[]
def fail(s): E.append(s)
def day(v,label):
 try:
  if not isinstance(v,str): raise ValueError()
  return date.fromisoformat(v)
 except ValueError: fail(label+" must use ISO YYYY-MM-DD"); return None
required={"schema_version","content_updated_at","sources_checked_at","update_status","priorities","briefing","application_metrics","changes","ready_to_review","verify_first","closed_or_excluded","career_kpis","projects","skills_development","german_learning","job_policy"}
if required-D.keys(): fail("Missing required data fields")
if D.get("schema_version")!=3: fail("Unsupported schema version")
cd=day(D.get("content_updated_at"),"content_updated_at")
sd=day(D.get("sources_checked_at"),"sources_checked_at") if D.get("sources_checked_at") else None
if cd and sd and sd>cd: fail("Source-check date cannot be later than content update")
if not isinstance(D.get("priorities"),list) or not 1<=len(D["priorities"])<=3: fail("One to three priorities required")
for x in D.get("priorities",[]):
 if not isinstance(x,dict) or not x.get("title") or not x.get("reason"): fail("Priority title and reason required")
if not isinstance(D.get("briefing"),list) or len(D["briefing"])>5: fail("Briefing must be a list of at most five")
a=D.get("application_metrics",{}); base=("total_records","waiting_first_pass","sent_no_reply_unconfirmed","rejected_first_pass"); funnel=("submitted_total","response_count","rejected_confirmed","interview_count","offer_count")
if a.get("reconciled") not in (True,False) or not a.get("basis"): fail("Application reconciliation state and basis required")
if a.get("reconciled") is False and a.get("display_status")=="first_pass_unreconciled":
 if any(type(a.get(k)) is not int or a[k]<0 for k in base): fail("First-pass core counts must be non-negative integers")
 elif sum(a[k] for k in base[1:])!=a["total_records"]: fail("First-pass status buckets must sum to total")
 if any(a.get(k) is not None for k in ("interviews_confirmed","offers_confirmed")+funnel+("response_rate","rejection_rate")): fail("Unverified interview, offer and funnel metrics must remain null")
 if a.get("monthly_activity") not in (None,[]): fail("Unreconciled monthly activity prohibited")
 if not a.get("coverage_note"): fail("First-pass metrics require a coverage note")
elif a.get("reconciled") is False:
 if any(a.get(k) is not None for k in base+("interviews_confirmed","offers_confirmed")+funnel+("response_rate","rejection_rate")): fail("Withheld application metrics must remain null")
 if a.get("monthly_activity") not in (None,[]): fail("Unreconciled monthly activity prohibited")
 if a.get("display_status")!="withheld_pending_reconciliation": fail("Withheld display status invalid")
elif a.get("reconciled") is True:
 if any(type(a.get(k)) is not int or a[k]<0 for k in base): fail("Reconciled core counts must be non-negative integers")
 elif sum(a[k] for k in base[1:])!=a["total_records"]: fail("Application status buckets must sum to total")
 for k in ("reconciled_at","source_basis","coverage_note"):
  if not a.get(k): fail("Reconciled metrics require "+k)
 day(a.get("reconciled_at"),"reconciled_at")
 if any(a.get(k) is not None for k in funnel):
  if any(type(a.get(k)) is not int or a[k]<0 for k in funnel): fail("Funnel requires complete non-negative integers")
  elif not(a["response_count"]<=a["submitted_total"] and a["rejected_confirmed"]<=a["submitted_total"] and a["interview_count"]<=a["response_count"] and a["offer_count"]<=a["interview_count"]): fail("Funnel stages must be monotonic")
age=D.get("job_policy",{}).get("source_freshness_days")
if type(age) is not int or not 1<=age<=30: fail("source_freshness_days must be 1–30")
gates={"paid","student_eligible","language","work_mode","hours","not_applied_or_excluded"}; seen=set()
if not isinstance(D.get("closed_or_excluded"),list): fail("closed_or_excluded must be a list")
for lane in ("ready_to_review","verify_first"):
 if not isinstance(D.get(lane),list): fail(lane+" must be list"); continue
 for j in D[lane]:
  if not isinstance(j,dict): fail("Job must be object"); continue
  for k in ("title","company","location","track","work_mode","summary","url","verified_at","source_checked_at","source_domain","source_evidence","official_source_verified","fit_score","fit_breakdown","fit_rationale","confidence","gates","skills"):
   if j.get(k) in (None,""): fail("Job missing "+k)
  u=urlparse(str(j.get("url",""))); host=(u.hostname or "").lower(); canon=(u.netloc+u.path).rstrip("/").lower()
  if u.scheme!="https" or not host: fail("Vacancy URL must be HTTPS")
  if canon in seen: fail("Duplicate active vacancy")
  seen.add(canon)
  if j.get("source_domain")!=host or j.get("official_source_verified") is not True or not j.get("source_evidence"): fail("Official employer-source evidence incomplete")
  checked=day(j.get("source_checked_at"),"source_checked_at"); verified=day(j.get("verified_at"),"verified_at")
  if cd and checked and (checked>cd or (cd-checked).days>age): fail("Active vacancy source stale or future-dated")
  if cd and verified and verified>cd: fail("Vacancy verified_at future-dated")
  gs=j.get("gates",{})
  if set(gs)!=gates or any(v not in ("pass","fail","unknown") for v in gs.values()): fail("Vacancy hard-gate schema invalid")
  elif lane=="ready_to_review" and (j.get("lane")!="ready" or any(v!="pass" for v in gs.values())): fail("Ready vacancy must pass all gates")
  elif lane=="verify_first" and (j.get("lane")!="verify" or "fail" in gs.values()): fail("Verify-first vacancy cannot have failed gate")
  if j.get("track")=="A" and "remote" not in str(j.get("work_mode","")).lower(): fail("Track A must be fully remote")
  if j.get("track")=="B" and ("hybrid" not in str(j.get("work_mode","")).lower() or not j.get("commute_evidence")): fail("Track B requires commute evidence")
  dims=("role_alignment","industrial_engineering_relevance","data_ai_exposure","student_compatibility","career_value"); b=j.get("fit_breakdown",{})
  if not isinstance(b,dict) or set(b)!=set(dims) or any(type(b.get(k)) is not int or not 0<=b[k]<=5 for k in dims): fail("Fit breakdown needs five 0–5 dimensions")
  elif type(j.get("fit_score")) in (int,float) and abs(j["fit_score"]-sum(b.values())/5)>.11: fail("Fit score must match rounded dimension mean")
  if not j.get("fit_rationale"): fail("Fit rationale missing")
  if j.get("confidence") not in ("high","medium","low"): fail("Invalid vacancy confidence")
  if type(j.get("fit_score")) not in (int,float) or not 0<=j["fit_score"]<=5: fail("Fit score must be 0–5")
projects=D.get("projects",[])
if not isinstance(projects,list) or not projects: fail("At least one project required")
ids=set()
for p in projects:
 if not isinstance(p,dict): fail("Project must be object"); continue
 for k in ("id","name","category","status","summary","next_action","evidence","skills"):
  if not p.get(k): fail("Project missing "+k)
 if p.get("id") in ids: fail("Duplicate project id")
 ids.add(p.get("id"))
 if p.get("status") not in ("in_progress","learning","prototype","professional","completed","paused"): fail("Invalid project status")
s=D.get("skills_development",[])
if not isinstance(s,list) or not s: fail("Skills list required")
for x in s:
 if x.get("evidence_state") not in ("target","learning","practiced","demonstrated","professionally_evidenced"): fail("Invalid skill evidence state")
g=D.get("german_learning",{}); hist=g.get("history",[])
if not isinstance(hist,list): fail("German history must be a list")
else:
 for x in hist:
  if not isinstance(x,dict): fail("German session must be object"); continue
  day(x.get("date"),"German study date")
  if x.get("status")!="completed" or type(x.get("minutes")) is not int or x["minutes"]<=0: fail("German history requires completed sessions with actual minutes")
 days=len({x.get("date") for x in hist if isinstance(x,dict)})
 if g.get("study_days_completed") is not None and g["study_days_completed"]!=days: fail("German study-day count mismatch")
 if g.get("progress_percent") is not None and (not days or g["progress_percent"]!=round(min(days,30)/30*100)): fail("German progress must derive from completed days")
blocked={"application","applications","application_records","email","email_address","email_content","emails","phone","phone_number","mobile","telephone","street_address","home_address","postal_address","candidate_name","rejection_history","personal_followups","application_count","rejected_count","waiting_count","employer_statuses","application_events","contact_details","application_timeline","submission_dates","private_notes","private_email","oauth_token","access_token","refresh_token","api_key","password","secret","token","ssn","passport_number"}
blocked={re.sub(r"[^a-z0-9]","",x) for x in blocked}
email=re.compile(r"(?i)(?<![\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![\w.-])")
secret=re.compile(r"(?i)(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-(?:live|proj)-[A-Za-z0-9_-]{16,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----)")
address=re.compile(r"(?i)\b(?:[A-ZÄÖÜ][\wÄÖÜäöüß.-]+\s+){0,3}(?:straße|strasse|street|road|avenue|weg|platz)\s+\d+[a-z]?\b")
phone=re.compile(r"(?<!\\w)(?:(?:\\+|00)\\d{1,3}[\\s()./-]*)?0\\d{2,5}(?:[\\s()./-]*\\d){6,10}(?!\\w)|(?<!\\w)(?:\\+|00)\\d{1,3}(?:[\\s()./-]*\\d){7,12}(?!\\w)")
def scan(v,path="root"):
 if isinstance(v,dict):
  for k,x in v.items():
   norm=re.sub(r"[^a-z0-9]","",str(k).lower())
   if norm in blocked: fail("Private field prohibited at "+path+"."+str(k))
   scan(x,path+"."+str(k))
 elif isinstance(v,list):
  for i,x in enumerate(v): scan(x,path+"["+str(i)+"]")
 elif isinstance(v,str):
  if email.search(v): fail("Email address detected at "+path)
  if secret.search(v): fail("Credential pattern detected at "+path)
  if phone.search(v): fail("Phone-number pattern detected at "+path)
  if address.search(v): fail("Street address detected at "+path)
scan(D)
if E: raise SystemExit("Public data validation failed:\n- "+"\n- ".join(E[:40]))
print("Public data and privacy validation passed.")
