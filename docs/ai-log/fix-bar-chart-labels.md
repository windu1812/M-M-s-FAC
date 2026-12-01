# AI log: fix/bar-chart-labels

Branch `fix/bar-chart-labels`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5). `charts.py` is
François's module (changes agreed for the chart look).

## What the AI did
- Arthur: no colour word on the bars, and a negative bar's label must not be written over the y axis.
- Tests first (2 new, 1 changed), then `comparison_bar_chart`: the bar text is the value only; with a negative value
  the x axis starts left of the lowest bar by 35 % of the drawn span (bars, limits, median), so "-150 USD m" sits in
  the plot. 446 passed. Checked on a screenshot with BETA's free cash flow (SAMPLE DATA).

## What the human decided or checked
- Arthur chose to drop the colour word (the AI had added it so that colour is not the only sign); the flag remains in
  the bar colour, the limit lines and the "Latest flag" column. *To do:* Arthur looks at the chart.
