# AI log: design/tabs-logos

Branch `design/tabs-logos`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5).

## What the AI did
- Arthur asked for the ticker's logo, tabs (Recap, Graph, Credit ratios) and a ratio selector that cannot be typed
  in. The SEC data has no logo: the AI asked where logos should come from; Arthur chose a free web service
  (financialmodelingprep.com/image-stock, no key) over a letters-only badge.
- New `app/creditlens/data/logos.py`: downloads each logo once on the server, checks it is a real PNG under 200 kB,
  caches it in `app/cache/logos/`, embeds it in the page (the viewer's browser never calls the service), remembers a
  missing logo while the app runs, and falls back to the ticker's letters. 14 tests first (`tests/test_logos.py`).
- Page: three tabs, "Download Excel" above them, the top bar without section links, the selector with
  `filter_mode=None`. 5 page tests first; 3 tests moved from headings to tabs. 412 passed.
- Checked in Chrome: screenshots at 1280 and 390 px; real key presses in the selector leave its value unchanged.

## AI mistakes and how they were caught
- Its first test fixture put an attribute on a plain list: the tests errored before testing anything; fixed.
- The logo download read the response outside its error guard: an existing page test (a fake 404 object without
  content) crashed; the whole check now sits inside the guard.
- A missing logo would have been asked again at every click (up to the timeout per company): seen while reviewing
  the code, before any screenshot; now remembered.
- Nike's logo is white on transparency, so the first screenshot showed an empty tile: `is_light_logo` now puts such
  logos on a dark tile. The tab styles first targeted names this Streamlit version no longer uses (no effect): found
  by reading the page's structure in Chrome.

## What the human decided or checked
- Arthur: the logo source. *To do:* the team checks the logo service's terms of use; Arthur looks at the page.
