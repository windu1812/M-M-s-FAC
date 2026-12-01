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

Then Marc (the page), Coco (the ratios) and Maiwenn (the flags) explain what is on screen, François shows the
**Graph** tab and the Excel file, and Arthur ends with the stress test.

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

## The page: input checks, cards and ratio table (Marc, slice 5)

Start: AAPL, MSFT, NKE have been run, the **Recap** tab is open.

| Step | Do | Say |
|---|---|---|
| 1 | Point to Apple's card. | "Each card reads in two seconds: the overall alert, then net debt / EBITDA, interest coverage and current ratio, each with its unit and its flag, and the change against the previous year: Apple's net debt / EBITDA fell by 0.14x, which is better, its current ratio rose by 0.13x." |
| 2 | Point to a "not available" line on a card. | "A missing ratio says why, just under it: Apple tags no interest expense since FY2023, so its interest coverage is not available. It is never shown as 0." |
| 3 | Type **AAPL, ZZZZ** and click **Run**. | "Every input is checked. ZZZZ is not in the SEC ticker list: it gets its own message, and Apple is still shown. One bad ticker never stops the screen." |
| 4 | Type six tickers, for example **AAPL, MSFT, NKE, META, GOOG, AMZN**, and click **Run**. | "At most 5 companies: the message says how many were entered, and nothing is downloaded." Type **AAPL, MSFT, NKE** again and click **Run**. |
| 5 | Open the **Credit ratios** tab. | "One table per company, the last 5 fiscal years. The cell colour is the flag; the column 'Latest flag' writes it as a word; 'Notes' says why a value is missing, with the years." |

Backup answers for questions:

- *Why at most 5 companies?* The screen is built for a peer comparison that fits on one laptop screen; more companies
  would be a later version (business plan, next steps).
- *What does "no data" mean in the table?* The company has no 10-K figures for that fiscal year (for example a year
  before its first filing): the column is shown for the others, never filled in.

*Checked on 2026-12-01* (cached data): "ZZZZ: Ticker not found" with Apple's card still shown; six tickers give
"Enter 1 to 5 tickers: you entered 6"; Apple's card shows "-0.14x vs FY2025 (better)" (0.38x → 0.24x) and
"+0.13x vs FY2025 (better)" (0.89x → 1.02x).

## The ratios (Coco, slice 3)

Start: the **Credit ratios** tab is open, **View underlying data** is open under the tables.

| Step | Do | Say |
|---|---|---|
| 1 | Point to Apple's FY2026 inputs in the underlying data. | "Every ratio comes from these 10-K figures. Apple, FY2026, in USD millions: operating income 158,063, D&A 13,423, long-term debt 68,208, its current portion 9,906, cash 36,305." |
| 2 | Point to EBITDA, Total debt and Net debt in Apple's ratio table. | "EBITDA = operating income + D&A = 158,063 + 13,423 = 171,486. Total debt = 68,208 + 9,906 = 78,114. Net debt = total debt - cash = 41,809." |
| 3 | Point to Net debt / EBITDA and Debt / equity. | "Net debt / EBITDA = 41,809 / 171,486 = 0.24x. Debt / equity = 78,114 / 112,093 = 0.70x. We compute 9 numbers for each of the 5 years." |
| 4 | Click **Including leases and short-term borrowings**. | "The second debt definition adds commercial paper and lease liabilities: 78,114 + 1,997 + 12,912 + 1,456 = 94,479, so net debt / EBITDA = 0.34x. The 4 debt-based ratios exist in both versions." Switch back. |
| 5 | Point to Apple's Interest coverage row. | "When an input is missing, the ratio is 'not available' with the reason, never estimated. When a ratio has no meaning, for example a negative EBITDA, it is 'not meaningful', not a misleading number." |

Backup answers for questions:

- *How is free cash flow computed?* Operating cash flow - capital expenditure: Apple 145,097 - 9,041 = 136,056
  USD m.
- *How do you know the formulas are right?* Every formula has expected values worked out by hand first
  (`docs/acceptance.md`, CALC1 to CALC11), and deliberate bugs in the code made the tests fail
  (`app/tests/test_ratios.py`).

*Checked on 2026-12-01* (cached data), by hand from the inputs above: EBITDA 171,486; total debt 78,114; net debt
41,809; net debt / EBITDA 0.24x (0.34x including leases); debt / equity 0.70x; current ratio 173,857 / 169,915 =
1.02x; EBITDA margin 171,486 / 478,834 = 35.8 %; free cash flow 136,056. All equal the screen.

## The flags (Maiwenn, slice 4)

Start: the **Credit ratios** tab is open. Open `app/config/thresholds.toml` in the editor beside the app.

| Step | Do | Say |
|---|---|---|
| 1 | Show `thresholds.toml`. | "The limits are in one text file that the credit team can edit without code. For example, current ratio: green from 1.5x, orange from 1.0x, red below. Net debt / EBITDA: green up to 2.0x, orange up to 3.5x." |
| 2 | Point to Apple's current ratio, 1.02x, orange. | "1.02x is above 1.0 but below 1.5: orange. A value exactly on a limit takes the better colour, and the value is compared as it is shown on screen, so the colour always matches the number." |
| 3 | Go to the **Recap** tab, point to Apple's alert. | "The overall alert: red if one ratio is red, otherwise orange if one is orange, otherwise green. Apple: one orange flag, one ratio not available: orange." |
| 4 | Point to Nike's card. | "Nike: 3 of its 6 ratios are not available, so the company is not rated: N/A. But a known red flag would always stay visible: red is checked first." |
| 5 (optional) | In `thresholds.toml`, change the current ratio `green = 1.5` to `1.0`, save, click **Run**. | "Apple's current ratio turns green, and so does its alert: the rule changed, not the code." Put `1.5` back, save and click **Run** again; never commit this change. |

Backup answers for questions:

- *Who decides the limits?* The credit committee; in a bank the file would be under change control (business plan,
  section 4). A file with a wrong value is refused with a clear message.
- *Are the limits the same for both debt definitions?* Yes, the same limits for both, as agreed by the team on
  2026-11-20.

*Checked on 2026-12-01* (cached data): Apple current ratio 1.02x orange (1.0 ≤ 1.02 < 1.5), debt / equity 0.70x
green (≤ 1.0), alert "Orange: 1 orange flag, 1 not available"; Nike "N/A: 3 not available, 3 green flags"; the limits
of `app/config/thresholds.toml` as quoted above.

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
