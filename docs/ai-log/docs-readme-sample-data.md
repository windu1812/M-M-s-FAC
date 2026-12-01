# AI log: docs/readme-sample-data

Branch `docs/readme-sample-data`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5).

## What the AI did
- Checked the repository against the course brief (FIN_8546, section 7): synthetic data must be labelled in the
  README. The README did not say that the test companies are fictional.
- Added a "Synthetic data (tests only)" paragraph to the root `README.md`: which files and companies are synthetic
  (checked against `app/tests/synthetic_company.py` and the headers of `app/tests/fixtures/`), and which fixtures are
  real SEC extracts (AAPL, MSFT, NKE, downloaded on 2026-11-20).

## What the human decided or checked
- Arthur asked for the fix. *To do:* a teammate reviews the pull request.
