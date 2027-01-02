# Career Command Centre — Development Blueprint

**Repository:** `Abhishek-14-CFD/career-command-centre`  
**Hosting:** GitHub Pages  
**Architecture baseline:** Static HTML, CSS and vanilla JavaScript; `data.json` as the public-safe content source.  
**Status:** The deployed `main` baseline is commit `f1a5097716dc4c78115202282315bb230fc20b26` (2027-01-02). The live website is the product source of truth. This blueprint describes the current implementation and remaining evidence gates; it does not authorize changes to the website without separate approval.

## 1. Product objective

Evolve the existing six-page Career Command Centre into a reliable personal career operating dashboard for the user's Germany-based working-student search, project portfolio, skills development and German learning.

The system must remain lightweight, zero-cost where practical, maintainable in the existing repository, and safe for a public GitHub Pages deployment.

## 2. Non-negotiable constraints

- Keep the existing repository and GitHub Pages hosting. No replacement app, backend, database, framework migration or new hosting platform.
- Preserve the current dark-teal / cream visual identity and the six existing navigation areas.
- Keep the Application page as the layout reference.
- Preserve the currently stable layout. No speculative offsets, negative-margin patches or broad rewrites.
- Public website content must never include individual application records, employer-specific application status, email content, private follow-ups, personal contact information, credentials, or confidential project/customer data.
- Never fabricate vacancies, application outcomes, source checks, project milestones, learning hours, exam results or skill proficiency.
- Each phase must be implemented, tested, deployed and visually checked before the next phase begins.
- Prefer small, reviewable commits and additive data-schema changes. Keep a rollback commit identified for every release.

## 3. Target architecture

### Existing stack
- `index.html`: presentation, navigation and client-side interactions.
- `data.json`: public-safe structured content.
- `scripts/validate_public_data.py`: data and privacy validation.
- `scripts/check_html.py`: structural HTML validation.
- `.github/workflows/pages.yml`: validation and deployment.

### Current logical data domains
The deployed implementation uses one public `data.json` file (schema version 3). It is the contract consumed by `index.html` and the validators. Do not introduce a parallel schema or rename keys without updating the renderer, validators and fixtures together. Current domains include:
- `meta`: schema version, content update date, source-check timestamps and update status.
- `career_briefing`: priorities and daily summary.
- `jobs`: ready-to-review, verify-first and excluded public vacancy summaries, with source evidence and hard-gate decisions.
- `application_aggregates`: reconciled aggregate-only metrics.
- `projects`: project status, deliverables, next action, evidence and public-safe skills.
- `skills`: capability, target, practice task, evidence and last reviewed date.
- `german_learning`: plan, session logs summarized safely, assessments and evidence-backed progress.

Migration must be backward-compatible. Do not rename current keys until the renderer and validator have been updated together. Keep a documented schema version and test fixtures.

## 4. Phase-by-phase delivery plan

### Phase 2 — Career data accuracy and application reconciliation
**Outcome:** trustworthy baseline data before adding more analytics.

Deliverables:
1. Define a private reconciliation process outside the public repository. Reconcile actual submitted applications against the user's private tracker/mailbox records.
2. Publish aggregate totals only after reconciliation; do not publish company names, role-level status, dates or email excerpts.
3. Add explicit data-quality fields: `reconciled`, `reconciled_at`, `source_basis`, `coverage_note` and `last_verified_at`.
4. Keep current preliminary mailbox counts clearly marked as preliminary until reconciliation is complete.
5. Define a canonical vacancy record: stable ID, title, employer, official URL, location, work mode, paid status, student eligibility, language requirements, hours, source-check date, deadline, track, gate outcomes, evidence confidence and exclusion reason. Only public-safe vacancy fields are publishable.
6. Implement duplicate detection by canonical URL plus employer/title similarity; preserve previously applied/rejected exclusions privately and publish only aggregate exclusion counts where useful.

Acceptance:
- Validator rejects personal/private fields and inconsistent aggregate arithmetic.
- No response/conversion rates until a reconciled denominator exists.
- Unknown eligibility gates are Verify First; any failed hard gate excludes the role.
- No vacancy is Ready unless the official employer page and all mandatory gates were checked.

### Phase 3 — Job intelligence
**Outcome:** actionable, evidence-based job shortlist.

Deliverables:
1. Track A: strictly 100% remote anywhere in Germany; no onsite onboarding, occasional attendance or office visits.
2. Track B: paid hybrid roles realistically commutable from Buxtehude, including Hamburg and practical nearby locations.
3. English sufficient; German not mandatory; master's-student eligibility required.
4. Hard-gate engine separate from fit scoring. A high score must never override a failed/unknown hard gate.
5. Fit rubric (0–5): role alignment, industrial-engineering relevance, data/AI exposure, student compatibility and career value. Explain every score.
6. Evidence confidence (high/medium/low) separate from fit score.
7. Search/filter by track, role family, skills, work mode, location and freshness; compare up to three roles.
8. Staleness policy: mark a role stale when its source check exceeds a configurable window; never silently treat stale data as current.
9. Store only official employer vacancy URLs and actual check timestamps. Do not imply automated live search if updates are manually sourced.

Acceptance:
- Every displayed role shows checked date, official source and verification status.
- Track A rejects any required physical attendance.
- Track B includes commute feasibility evidence.
- Expired, duplicate, previously applied and rejected roles are excluded.
- Search, filters and comparison work on desktop and mobile.

### Phase 4 — Project and skills intelligence
**Outcome:** connect portfolio work and capability evidence to target roles.

Deliverables:
1. Project register for NorthStar, SAP Joule Studio learning, Business Enquiry Automation prototype and automotive CAE/CFD experience.
2. Project fields: status, objective, next action, deliverables, evidence reference, skills demonstrated, last updated and public-safe summary.
3. Skills matrix grouped into industrial engineering, supply chain/procurement/logistics, data analytics, Python/SQL/Power BI, enterprise AI/SAP, automation and communication.
4. For each skill, distinguish target, learning, practiced, demonstrated and professionally evidenced. Do not use proficiency percentages without an assessment rubric.
5. Build a role-to-skill gap view from verified job requirements; show evidence gaps and suggested project actions.
6. NorthStar milestone tracking should reference real deliverables and evidence; no invented completion percentage.
7. Keep detailed/private working notes and sensitive source material out of public `data.json`.

Acceptance:
- Every status is traceable to a deliverable or learning record.
- Job-skill mapping explains the source requirement and the evidence gap.
- No false certification, production deployment or project-completion claims.
- Project and skills cards remain responsive and consistent with the existing design.

### Phase 5 — German learning intelligence
**Outcome:** accurate, sustainable A1-to-C1 learning record.

Deliverables:
1. Preserve the agreed daily structure: 10:30–12:30 reading/writing and 16:30–18:30 speaking/listening; four hours/day and 28 hours/week as a target, not assumed completion.
2. Preserve Netzwerk Neu A1 Kursbuch and Übungsbuch as structural references.
3. Track planned vs completed study sessions separately.
4. Record actual study date, minutes, focus, exercise/resource, outcome and review note. Publish only aggregate or non-sensitive learning information.
5. Track grammar, vocabulary, reading, writing, listening and speaking separately.
6. Store assessment date, assessment type, score/level and evidence source. Do not convert an old estimate into current assessed progress.
7. Keep A1 30-study-day target as a plan; move to A2 only after A1 readiness is evidenced.
8. Retain teaching rules: explain grammar in English first, provide German examples with English translations, explain why structures are used, and do not introduce A2 grammar during A1 teaching.

Acceptance:
- Planned hours never appear as completed hours.
- Progress is derived only from recorded study logs or assessments.
- Weekly review distinguishes consistency, practice and demonstrated competence.
- No assessment means “not yet assessed,” not an invented percentage.

### Phase 6 — Automation and briefings
**Outcome:** reduce repetitive work without making public data unreliable.

Deliverables:
1. Daily career briefing based on verified current data and explicit source timestamps.
2. Job monitoring workflow that checks official employer sources and records actual check time; do not scrape sites in violation of terms or bypass access controls.
3. Follow-up reminders based on private application data, delivered privately; never publish employer-specific follow-up details.
4. Weekly project and German learning summaries based on recorded events.
5. Human approval gate before any public data update or application-related external action.
6. Failure handling: stale-source warning, failed validation alert, no partial deployment, and clear run logs.
7. Reuse existing GitHub Actions and current automation where possible. Any additional connector or service must be explicitly connected/approved by the user and should be optional.

Acceptance:
- Automation never invents or silently publishes a source check.
- Private reminders remain private.
- Failed data validation blocks deployment.
- Every generated update is auditable and reviewable.

### Phase 7 — Usability, accessibility and release hardening
**Outcome:** dependable daily-use interface.

Deliverables:
1. Keyboard navigation, visible focus, semantic headings, accessible labels and sufficient contrast.
2. Responsive checks at mobile, tablet and desktop widths.
3. Empty, loading, stale and error states for all data-driven areas.
4. Consistent date formatting and clear timezone handling (Europe/Berlin).
5. Performance checks: no unnecessary libraries, oversized assets or blocking network dependencies.
6. Browser console and navigation checks across all six pages.
7. Backup/rollback instructions and a release checklist in the repository.

Acceptance:
- All six sections render correctly at target viewports.
- No console errors, broken navigation or layout overflow.
- Application page remains visually unchanged unless a separately approved accessibility correction is necessary.
- Deployment workflow passes all checks and the live site is verified.

## 5. Execution sequence and gates

1. **Baseline capture:** record current main commit, deployment run, screenshots and current page behaviour. Do not edit layout during baseline.
2. **Phase 2:** reconcile data model and aggregate quality first.
3. **Phase 3:** build job intelligence only after Phase 2 data contracts pass.
4. **Phase 4:** add project/skills evidence mapping.
5. **Phase 5:** add German learning records and assessment-derived progress.
6. **Phase 6:** automate only after data sources and privacy boundaries are proven.
7. **Phase 7:** final usability, accessibility and release hardening.

For each phase:
- Write a short implementation plan and list touched files.
- Create a dedicated branch or small isolated commit.
- Add/update validator tests before changing production data.
- Implement the smallest complete increment.
- Run local/static tests, then GitHub Actions.
- Review diff for privacy, scope and regressions.
- Deploy only after checks pass.
- Verify live deployment and all six navigation sections.
- Record commit, workflow URL, test results and rollback point.
- Stop and fix any failed gate before starting the next phase.

## 6. Privacy and security model

Public:
- Aggregate application statistics only after reconciliation.
- Public vacancy summaries and official employer links.
- Public-safe project summaries and evidence descriptions.
- Non-sensitive skills and German learning summaries.

Private / never publish:
- Employer-specific application outcomes or personal notes.
- Emails, names of contacts, phone numbers, addresses or identifiers.
- Individual application dates and follow-up history.
- Login tokens, API keys, OAuth secrets or personal documents.
- Confidential employer/customer data and non-public research files.

Treat all source data as untrusted. Validate types, lengths, URLs, dates and enumerations. Reject unexpected keys where feasible. Never put secrets in GitHub Pages assets, Git history or workflow logs.

## 7. Data quality rules

- Every date must use ISO 8601.
- Every external vacancy requires an official URL and actual source-check timestamp.
- Unknown is distinct from false.
- Planned, in progress, demonstrated and completed are distinct statuses.
- Evidence confidence is distinct from fit score.
- Aggregate metrics must reconcile arithmetically.
- Stale data must be labelled, not silently presented as current.
- A successful deployment proves build checks passed, not that the data is fresh or visually correct.

## 8. Current deployed baseline

**Audit correction (2027-01-02):** Active vacancies require direct official-employer source verification, matching source domain, evidence note, source-check timestamp no older than the configurable seven-day policy, five-dimension fit rationale and commute evidence for Track B. Reconciled application funnels require complete, monotonic counts. Project counts are rendered from data, not hardcoded.

At the 2027-01-02 deployed baseline:
- The six-section static dashboard is deployed on GitHub Pages: Overview, Jobs, Applications, Projects, Skills and German.
- `index.html` is the presentation/interaction source; `data.json` (schema version 3) is the public content source.
- Public Ready and Verify First job lanes are empty. The dated screening audit says no candidate passed all publication gates in that review; it is not an exhaustive market-coverage claim.
- Applications displays a first-pass, unreconciled snapshot: 46 total, 19 waiting, 12 sent/no reply (unconfirmed), 15 rejected (first-pass). Interview and offer counts are null; monthly activity is empty; no conversion rates are published. Individual application/employer records remain private.
- Overview application cards are labelled `Applications recorded` and `Rejected`. The top trust strip contains only content-update and vacancy-source freshness; publishing/data-health messaging appears in the Overview disclaimer.
- Five project records and five skills-development records exist. NorthStar remains in progress; fictional Nordwerk scenario values remain explicitly simulated.
- German learning is at the A1 learning stage, with a four-hour planned daily structure; progress, completed study days, skill progress and assessment remain unrecorded.
- `sources_checked_at` is 2027-01-01. The maintenance update does not claim that new official vacancy checks were performed on 2027-01-02.
- GitHub Pages runs public-data, phase-integrity, HTML and inline JavaScript syntax checks before deployment.

## 9. Live interface contract (2027-01-02)

The deployed interface is authoritative. Repository documentation and tests must describe it; they must not silently redefine it.

- Preserve the existing six navigation sections and current visual design. Do not change `index.html` as part of repository documentation synchronization.
- Overview trust/status strip: show only `Content updated` and `Vacancy sources checked`. Keep publishing/data-health messaging in the Overview disclaimer.
- Overview application cards: use `Applications recorded` and `Rejected`; first-pass figures must be explicitly labelled unreconciled.
- Applications: show 46 first-pass records split into 19 waiting, 12 sent/no reply (unconfirmed) and 15 rejected (first-pass). Keep interviews/offers unavailable and do not infer a complete funnel.
- Jobs: empty public Ready and Verify First lanes remain valid when no current candidate passes official-source and eligibility gates.
- Projects: derive counts from the five data records; do not hardcode the count or imply all projects are complete.
- German: show the plan and assessment-not-recorded state; do not infer study completion from planned hours.
- Current `data.json` dates and update status govern freshness claims. A content-maintenance commit is not a vacancy source check.

## 10. Remediation notes

- Public-data validation checks blocked private field names, email-like values, common credential formats and street-address patterns.
- Active vacancies require official employer evidence, matching source domain, fresh timestamps, hard-gate decisions and explainable fit scoring.
- Application metrics remain withheld until reconciliation; funnel stages must be complete and monotonic before rates are rendered.
- Project counts and application status are data-driven; in-progress workstreams do not receive invented percentage bars.
- Browser checks cover project detail navigation, application withholding, reduced-motion mode and responsive overflow.
- Historical Git commit author metadata cannot be retroactively changed by this remediation; future commits should use GitHub's verified `noreply` address.

## 11. Definition of done

The project is complete only when each phase has passed its acceptance criteria, deployment is successful, the live site has been visually verified, privacy checks pass, and the user has received a concise release report. Do not mark a phase complete based solely on code commits or green CI.
