# Career Command Centre

A lightweight, public-safe career dashboard published from this repository with GitHub Pages.

## Development roadmap

See [docs/DEVELOPMENT_BLUEPRINT.md](docs/DEVELOPMENT_BLUEPRINT.md) for the phased implementation plan, data contracts, privacy rules, acceptance criteria and release gates.

## Dashboard
- **Overview:** daily priorities, concise briefing, content/source freshness and pipeline counts.
- **Job opportunities:** remote and hybrid tracks, filters, hard eligibility gates, evidence confidence, fit score and side-by-side comparison of up to three roles.
- **Applications:** displays a first-pass mailbox snapshot of 46 records: 19 waiting, 12 sent with no reply (unconfirmed), and 15 rejected (first-pass). These are preliminary, unreconciled counts—not a complete application funnel.
- **Projects:** portfolio and professional projects, evidence, status and next actions.
- **Skills development:** a separate learning workspace for technical and professional capabilities, practice actions and evidence.
- **German progress:** a dedicated A1-to-C1 learning plan with the agreed four-hour daily routine, two study sessions, 30-day A1 structure and assessment-based progress reporting.

## Career job-search rules
- **Track A:** strictly 100% remote anywhere in Germany; no mandatory onsite attendance, onboarding or occasional visits.
- **Track B:** paid hybrid roles realistically commutable from Buxtehude, including Hamburg and nearby areas.
- English must be sufficient and German must not be mandatory.
- The user must be eligible as a master's student.
- Ready-to-review roles must pass every hard gate: paid, student eligible, language, work mode/location, hours and not previously applied to or excluded.
- Unknown evidence goes to Verify First; any failed hard gate excludes the role.
- Fit score (0–5) and evidence confidence (high/medium/low) are separate.
- Only official employer vacancy URLs and actual source-check dates are accepted. Every vacancy card displays the source-check date, official-source verification status, fit rationale and source-evidence note.

## Application data and privacy
This repository and its GitHub Pages website are public. Individual application records, employer-specific statuses, email content, personal follow-up details, personal contact information and confidential data must never be published.

The current Overview and Applications views intentionally expose only first-pass aggregate mailbox counts: 46 total, split into 19 waiting, 12 sent with no reply (unconfirmed) and 15 rejected (first-pass). The dashboard labels this snapshot as unreconciled. These counts must not be interpreted as a complete submitted-application register or confirmed active statuses. Interview and offer counts, monthly activity and conversion rates remain unavailable. Partial mailbox searches are not a complete denominator; silence is not proof that an application remains pending. Keep the existing first-pass presentation until a complete private application register is reconciled. Never publish individual application records, employer-specific statuses, email content or personal follow-ups.

## Project data
Project status is descriptive and evidence-led. The dashboard distinguishes professional experience, a prototype, active learning and in-progress portfolio work. It does not invent completion percentages. Update a project only when a real deliverable or milestone is supported by evidence.

## Reliability and publishing
- data.json is the public content source.
- scripts/validate_public_data.py validates schema, dates, aggregate arithmetic, official vacancy evidence and freshness, fit scoring, job gates, project records and public-data privacy patterns.
- .github/workflows/pages.yml validates and deploys on pushes, manual runs and a daily scheduled deployment at 07:30 UTC.
- The daily GitHub Actions schedule deploys the latest committed data; it does not itself research vacancies or create new career information.
- The daily Career Command Centre update automation is responsible for checking sources and preparing public-safe updates. A source-check date must reflect an actual employer-source review; maintenance or documentation updates must not be represented as vacancy research.
- If validation fails, deployment stops and the last valid published site remains available. A green deployment is not proof that the content was freshly researched.

## Local validation
Run:

    python3 scripts/validate_public_data.py

## Current files
- index.html — responsive dashboard and client-side interactions.
- data.json — public-safe snapshot, aggregate metrics, job lanes, career focus and project records.
- scripts/validate_public_data.py — deployment data and privacy validation.
- .github/workflows/pages.yml — GitHub Pages publishing workflow.

## Phase 7 quality assurance

The browser workflow checks all six navigation areas at desktop, tablet and mobile viewports, job filters and comparisons, first-pass application labels and counts, withheld interview/offer values, data-driven project counts, project detail/back navigation, the German empty state, reduced-motion behaviour and horizontal overflow. It fails on browser-console errors and failed requests. The page includes a keyboard skip link, visible focus styles and a live publishing-status announcement.
