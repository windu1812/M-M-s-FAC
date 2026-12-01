# AI log: feature/trend-median-stress

Branch `feature/trend-median-stress`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5).

## What the AI did
- Arthur asked for the three small features the AI had proposed (trend alerts, group median, stress test), placed in
  the right tabs or new ones, and one table per company with space between them.
- Wrote the expected values by hand first (CALC17-CALC19 in `docs/acceptance.md`) and the tests before the code:
  `tests/test_insights.py` (16), `tests/test_stress.py` (7), a chart test and 7 page tests. New SAMPLE DATA company
  TRND (current ratio worse every year).
- New `app/creditlens/insights.py` (trend alerts, group median, median table) and `app/creditlens/stress.py`
  (earnings cut, then the same tested ratio, flag and display code). `charts.comparison_bar_chart` gets a `median`
  line. Page: "Trend alerts" under the cards, the median on the chart and as a table, a "Stress test" tab, one table
  per company in "Credit ratios" and "Stress test". 443 passed.
- Checked: 5 deliberate bugs; screenshots of the four tabs with the real AAPL, MSFT and NKE data.

## AI mistakes and how they were caught
- The first stress test expected 800 for operating income; the financials are in USD (800,000,000): the test failed
  and was corrected (the code was right).
- "The same value counts as worse" survived as a deliberate bug: the test of equal values covered only "higher is
  better"; a test for "lower is better" was added.
- A container key used in two tabs crashed the page in every test ("multiple elements with the same key"): keys now
  carry the tab name.

## What the human decided or checked
- Arthur: the features and the layout. *To do:* Arthur looks at the page; a teammate reviews the pull request.
