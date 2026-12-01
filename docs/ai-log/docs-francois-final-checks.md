# AI log: docs/francois-final-checks

Branch `docs/francois-final-checks`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5). François's
files (`charts.py`, `export.py` and their tests), plus the slice 6 lines of the shared documents.

## What the AI did
- **NKE's "n/a" reason cut on a phone** (`plan.md`, 2026-11-28): reproduced on a 390 px screenshot (the reason
  stopped after "operating incom"). Test first (seen failing: one line), then the bar chart note is cut into lines of
  at most 28 characters between words. Checked on screenshots at 390 and 1280 px with the longest reason (5 lines,
  nothing cut). Two existing tests now compare the note without its line breaks.
- **Docstrings** for every function of `charts.py` and `export.py` that had none, plus "Returns" and "Raises" on
  the two chart functions. No code change.
- **Excel test with SEPT and DECM**: it failed on the real code. The Ratios sheet ("last 5 fiscal years") had 6
  columns (FY2021 to FY2026) while the screen shows 5. Fixed in `export.py`: the sheet uses the years of the screen
  table (`display.table_years`) and the Notes sheet repeats the screen's sentence "left out: FY2021".
- **Demo script**, charts and Excel part: `docs/demo/demo-script.md` (the other parts are left to their owners).

## Mistakes of the AI caught during the work
- The first line wrapping also broke "long-term" at its hyphen; seen in the test output, fixed.
- A first version of the Excel fix also filtered the rows, which would have broken "Latest flag" for a company whose
  years are all left out; removed before the commit.
- The first draft of the demo script said MSFT had a Net debt / EBITDA bar and showed a median on that ratio;
  `docs/plan.md` (risk 2) says MSFT tags no D&A. Rewritten; the script says it must be checked at the rehearsal.
- Earlier the same day, a proposed note on PR #15 said step 6c was done after the PR and that the screen was
  checked; both were wrong (`docs/plan.md`) and were corrected before posting.

## What the human decided or checked
- François asked for the six tasks, one commit each.
- François ran the app on Windows with AAPL, MSFT, NKE (2026-12-01), looked at the table scroll bar and opened the
  downloaded Excel file: "tout fonctionne". Recorded in `docs/plan.md` (code-reviewer #5 closed); the 6c line of
  `AI-USAGE.md` is marked read by François.
- The demo script was checked by the AI against the real cached data: MSFT and NKE have no Net debt / EBITDA bar,
  the median shows on Current ratio (1.23x).
