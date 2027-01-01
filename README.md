# Career Command Centre

A lightweight, public-safe career dashboard published with GitHub Pages.

## Structure
- `index.html` — responsive four-section dashboard, job search/filter controls and aggregate application analytics.
- `data.json` — public-safe content snapshot and aggregate metrics.
- `scripts/validate_public_data.py` — validates schema, aggregate arithmetic, job eligibility gates and private-field exclusions.
- `.github/workflows/pages.yml` — validates and deploys the site on pushes, manual runs and the configured daily schedule.

## Privacy boundary
This repository and its GitHub Pages website are public. Individual application records, employer-specific statuses, email content, personal follow-up details, personal contact information and confidential data must never be published. The Applications page displays only aggregate first-pass mailbox statistics with an explicit unreconciled label. Interview and offer counts remain blank until verified.

## Application metrics
The current 46-record / 19 waiting / 12 sent-no-reply / 15 rejected figures come from an initial Gmail mailbox review on 1 January 2027. They are preliminary and not exhaustive. Silence is not treated as proof that an application remains pending. Reconcile against the private tracker before treating the metrics as final or calculating conversion rates.

## Job eligibility
Ready-to-review roles must pass all hard gates: paid, master's-student eligible, English sufficient/German not mandatory, work-mode and location fit, hours fit, and not already applied to or excluded. Unknown facts go to Verify First; any failed hard gate excludes the role. Fit score (0–5) and evidence confidence are separate. Employer official vacancy URLs and actual source-check dates are required.

Track A means 100% remote in Germany with no mandatory onsite attendance, including onboarding or occasional visits. Track B means paid hybrid work realistically commutable from Buxtehude. German-required roles are excluded unless explicitly requested.

## Updating and reliability
ChatGPT updates only public-safe data in this existing repository. The workflow validates the JSON before publishing. If validation fails, deployment stops and the previous published site remains available. A deployment alone is not evidence that vacancies were freshly researched. The source-check date must remain blank unless employer sources were actually opened and checked.

## Local validation
Run:
```bash
python3 scripts/validate_public_data.py
```
