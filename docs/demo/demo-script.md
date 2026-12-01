# CreditLens demo script

The live demo runs with **AAPL, MSFT, NKE** from the local cache (no internet needed once the cache is warm). If the
live demo fails, play the recording `docs/demo/creditlens-demo.mov`.

Each member writes the part of the module they built. Parts not written yet are added by their owners.

## SEC data, Run and Recap (Arthur, slice 2 and lead)

Start: the app is open on its first screen (`cd app && .venv/bin/python -m streamlit run streamlit_app.py`,
http://localhost:8501), nothing typed yet.

| Step | Do | Say |
|---|---|---|
| 1 | Show the empty page. | "A credit analyst types up to 5 US tickers. Everything comes from SEC EDGAR, the free public database of the 10-K filings: no paid data." |
| 2 | Type **AAPL, MSFT, NKE** and click **Run** (or click "Try AAPL, MSFT, NKE"). | "For each company the app finds its SEC number, downloads its XBRL company facts once, keeps them in a local cache, and computes 5 fiscal years. From the cache it takes under a second." |
| 3 | Point to the two small lines under the inputs. | "The cache date is always shown: here the files were saved on 2026-11-20. Deleting a file downloads the newest 10-K." |
| 4 | On the **Recap** tab, point to the three cards and their logos. | "One card per company: the overall alert as a word and a colour, then three key ratios with their change against the previous year." |
| 5 | Point to the alerts. | "Apple and Microsoft are orange: one ratio is orange, the current ratio. Nike is N/A: 3 of its 6 flagged ratios cannot be computed, because Nike does not tag its operating income. When too much is missing we do not rate the company, but a known red flag would always stay visible." |
| 6 | Scroll to **Trend alerts** under the cards. | "The app also looks at the direction: Nike's current ratio got worse 3 years in a row, from 2.72x in FY2023 to 1.96x in FY2026; Microsoft's free cash flow fell 2 years in a row. These are the borrowers to look at first." |
| 7 | Click **Including leases and short-term borrowings** in "Debt definition". | "Two debt definitions: with leases and commercial paper, Apple's net debt / EBITDA goes from 0.24x to 0.34x. Everything switches at once, without downloading again." Switch back to **Financial debt only**. |
| 8 | Open the **Credit ratios** tab, then **View underlying data**. | "One table per company, 5 fiscal years, cells in their flag colour. Under it, every 10-K input with its XBRL tag and accession number: Apple's FY2026 revenue, 478,834 USD m, is exactly the figure on page 32 of its 10-K. Anyone can trace a number back to the filing." |

Then François shows the **Graph** tab and the Excel file (next part), and Arthur ends with the stress test.

Backup answers for questions:

- *How do you know the numbers are right?* Revenue, total assets and net income of the last 2 fiscal years of Apple,
  Microsoft and Nike (18 values) were read in the 10-K filings, page cited, and an automated test checks them
  (`app/tests/test_reconciliation_10k.py`). The whole app has 448 offline tests.
- *Why not take the fiscal year written in the SEC file?* The `fy` field is the year of the filing, not of the figure:
  a 10-K also repeats the two previous years. The app reads the year from the period end date, keeps only periods of
  about one year (350 to 380 days) and, when a figure appears in several filings, the most recent one.
- *What if the SEC is down during the demo?* The app reads its local cache, so it works offline; a company that cannot
  be loaded gets its own clear message and the others are still shown.
- *Where do the logos come from?* A free logo service, downloaded once and cached; no number comes from it. Without a
  logo, the card shows the ticker's letters.

*Checked on 2026-12-01* against the real cached AAPL, MSFT, NKE files (dated 2026-11-20): run from the cache in 0.5 s;
alerts AAPL "Orange: 1 orange flag, 1 not available", MSFT "Orange: 1 orange flag, 2 not available", NKE "N/A: 3 not
available, 3 green flags"; trend alerts MSFT free cash flow (74,071 → 66,987 USD m) and NKE current ratio (2.72x →
1.96x); AAPL net debt / EBITDA 0.24x, 0.34x including leases.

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

## Stress test (Arthur)

Start: after the Excel file, back in the app.

| Step | Do | Say |
|---|---|---|
| 1 | Click the **Stress test** tab. | "Last question a credit committee asks: what if earnings fall? We cut operating income and D&A, so EBITDA, by 10, 20 or 30 %, and run the same tested calculations again." |
| 2 | Leave **-20 %**. Point to Apple's table. | "Today against under stress: Apple's net debt / EBITDA goes from 0.24x to 0.30x, its EBITDA margin from 35.8 % to 28.7 %. Debt, cash and cash flows are not changed: it is a sensitivity, not a forecast." |
| 3 | Click **-30 %**. | "At -30 %, 0.35x and 25.1 %. Apple's alert stays orange: its leverage is far from the 2.0x limit, so even a 30 % fall in earnings does not change its risk. That is the information: how close each ratio is to its limit." |
| 4 | Scroll to Microsoft and Nike. | "For Microsoft and Nike, the EBITDA-based ratios stay not available: there is no EBITDA to cut, and we never invent one. Microsoft's interest coverage still moves, because it uses operating income." |

Backup answers for questions:

- *Why does nothing turn red for these three companies?* They are large, low-leverage companies. On a more indebted
  company, the same cut moves ratios across the limits; the tests check it on a sample company (net debt / EBITDA
  1.42x → 1.77x at -20 % and 2.02x, orange, at -30 %; `docs/acceptance.md`, CALC19).
- *Why not also lower revenue or cash flow?* To keep one clear, explainable shock. A full scenario (revenue, cash
  flow, rates) is in the roadmap of the business plan.

*Checked on 2026-12-01* against the real cached files: AAPL net debt / EBITDA 0.24x → 0.27x (-10 %), 0.30x (-20 %),
0.35x (-30 %); EBITDA margin 35.8 % → 32.2 %, 28.7 %, 25.1 %; AAPL alert "Orange: 1 orange flag, 1 not available" at
every level.
