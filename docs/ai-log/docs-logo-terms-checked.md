# AI log: docs/logo-terms-checked

Branch `docs/logo-terms-checked`, from `main` (2026-12-01). Tool: Claude Code (Claude Opus 5.5). PR #36.

## What the AI did
- Arthur said the team had checked the terms of use of the logo service. Five documents and page 8 of the business
  plan still said "not yet checked"; they now say it is checked. The business plan has no source in the repository,
  so its three lines were replaced in the PDF (same place, size and colour; Helvetica instead of the embedded font),
  checked on a rendering of the page.

## AI mistakes and how they were caught
- The commit of the PDF change carried a "Co-authored-by: Marc Grasmuck" line although Marc did not take part. The
  AI saw it right after the push and told Arthur, who chose to leave the commit as it is.
