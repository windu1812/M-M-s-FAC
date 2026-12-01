# CreditLens demo script

The live demo runs with **AAPL, MSFT, NKE** from the local cache (no internet needed once the cache is warm). If the
live demo fails, play the recording `docs/demo/creditlens-demo.mov`.

Each member writes the part of the module they built. Parts not written yet are added by their owners.

## Charts and Excel (François, slice 6)

Start: the three companies have been run, the **Recap** tab is open.

| Step | Do | Say |
|---|---|---|
| 1 | Click the **Graph** tab. | "Two charts answer two questions: how do the companies compare in their latest fiscal year, and how did a ratio change over 5 years." |
| 2 | Leave **Net debt / EBITDA** in "Ratio shown in the charts". Point to the bars. | "Each bar is a company's latest fiscal year, in the colour of its flag. The dotted lines are the green and orange limits from `thresholds.toml`." |
| 3 | Point to MSFT and NKE on the bar chart. | "MSFT and NKE have no bar. It is not zero: MSFT does not report a total D&A, NKE no operating income, so EBITDA cannot be computed. The note says why, and we never estimate a missing number." |
| 4 | Pick **Current ratio** in the selector. | "Both charts switch together. The three companies have a value here, so the grey dashed line shows the group median." |
| 5 | Scroll to the trend chart. | "One line per company over its own fiscal years. A missing year is a gap, never joined across, and listed under the chart. Year ends differ: Apple ends in September, Microsoft in June, Nike in May; the note under the chart gives each date." |
| 6 | Pick **Debt / equity**, then click **Including leases and short-term borrowings** in "Debt definition". | "The debt-based ratios switch at once, without downloading again: lease liabilities and commercial paper are added to debt." Switch back to **Financial debt only**. |
| 7 | Click **Download Excel** (above the tabs). Open the file. | "The file has the values shown on screen, in four sheets." |
| 8 | Show the sheets **Summary**, **Ratios**, **Financials**, **Notes**. | "Summary: one row per company with the overall alert. Ratios: the last 5 fiscal years, both debt definitions. Financials: each 10-K figure with its XBRL tag and accession number, so it can be traced to the filing. Notes: source, date, definitions and limits. A missing value is written as its reason, never as 0." |

Backup answers for questions:

- *Why are some ratios not shown?* The companies do not tag every figure in standard XBRL: MSFT no total D&A, NKE no
  operating income and no gross interest expense, AAPL no interest expense after FY2023. The app shows the reason
  instead of deriving a number (decision of 2026-11-20, `docs/plan.md`, risk 2).

*Checked on 2026-12-01* against the real cached AAPL, MSFT, NKE files: on Net debt / EBITDA only AAPL has a bar
(MSFT "D&A not reported", NKE "operating income not reported"); the group median shows on Current ratio (1.23x).
- *Are the Excel values the same as the screen?* Yes: the file is built from the same display table, with the screen
  rounding as Excel number formats (tested in `app/tests/test_export.py`, AC9).
