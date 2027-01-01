# Career Command Centre

A lightweight, public-safe career dashboard published with GitHub Pages.

## Structure
- `index.html` — responsive dashboard interface and client-side rendering.
- `data.json` — public-safe content snapshot.
- `scripts/validate_public_data.py` — validates the content schema and blocks common private application fields.
- `.github/workflows/pages.yml` — validates and deploys the site on pushes and manual runs.

## Privacy boundary
This repository and its GitHub Pages website are public. Never publish personal application records, employer-specific application statuses, email content, private follow-up details, personal contact information, or other confidential data here. The Applications page intentionally explains this boundary without exposing records.

## Updating the dashboard
A content update is made by replacing `data.json` with verified, public-safe information and committing it to `main`. Job opportunities must have an official HTTPS vacancy URL and a recorded verification date. Unverified leads belong in the verify-first lane, not the ready-to-review lane. Applied, rejected, expired, duplicate or otherwise excluded roles must not be presented as new opportunities.

The current data file is a safe starter snapshot. It contains no live-verified vacancies and no personal application counts. Its source-check timestamp is intentionally blank because no fresh vacancy-source check is being claimed.

## Reliability
Every deployment validates the JSON before publishing. If validation fails, the deployment stops and the previous published site remains available. The website displays the last content-update date separately from the last source-verification date. A deployment alone is not evidence that job listings or application information were refreshed.

## Local validation
Run:
```bash
python3 scripts/validate_public_data.py
```


Last repository rebuild: public-safe dashboard v2.
