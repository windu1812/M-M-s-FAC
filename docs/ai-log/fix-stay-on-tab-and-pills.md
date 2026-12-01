# AI log: fix/stay-on-tab-and-pills

Branch `fix/stay-on-tab-and-pills`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5).

## What the AI did
- Arthur: changing the EBITDA stress did not change the table, and the second debt choice was not fully outlined.
- Reproduced both in Chrome. A click on "-30 %" reran the page and the tabs went back to "Recap" (the table did
  change, but the user was no longer looking at it). Fixed by keying and tracking the tabs; a page test (seen failing
  on the old page) keeps the open tab through a stress change and a debt-definition change.
- The second choice's left border was transparent (Streamlit joins segmented buttons); each choice now gets its full
  outline. Checked by reading the computed border colours in Chrome and on screenshots.

## AI mistakes and how they were caught
- The AI's page tests of the stress tab passed because AppTest does not model which tab is open: the bug was only
  visible in a browser. Arthur saw it.

## What the human decided or checked
- Arthur reported both bugs. *To do:* Arthur checks the page again.
