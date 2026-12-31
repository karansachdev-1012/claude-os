---
name: truth-check
description: Verifies factual claims before they are stated or shipped. Use whenever an answer contains an API, flag, config key, version, number, table/column name, URL, or "best practice" that was not confirmed in this session. Also used to audit a finished document for unverified claims.
argument-hint: [text or file to check]
---

# truth-check

Input: $ARGUMENTS (a claim, a paragraph, or a file path). If empty, check your own last
answer.

## Steps
1. **Extract claims.** List every checkable statement as a numbered line. Include implicit
   ones (that a command exists, that a file is where you say, that a number is current).
2. **Classify each**: `fact-static` (does not change: math, history, language semantics) ·
   `fact-live` (versions, prices, who/what/where now, product features) · `local` (this
   codebase, this machine) · `opinion` (label it, do not verify).
3. **Verify, cheapest route first**:
   - `local` → Read / Grep / run it. Quote the line.
   - CLI or library → `--help`, `python -c "import x; help(x.f)"`, or the installed source.
   - `fact-live` → WebFetch the primary source now; note the date on the page.
   - Databricks/Azure/AWS → official docs page, fetched, URL kept.
   - Table/column → metadata query or DDL file; never from naming conventions.
4. **Mark**: `[verified: <how>]` · `[corrected: was X, is Y, source]` · `[unverified: <why>]`
   · `[removed: could not support]`.
5. **Rewrite** the text with the marks in place and wrong claims fixed or removed.
6. **Report** in 3 lines: claims checked / corrected / still unverified.

## Rules
- A search snippet is not verification. Open the page.
- One source that agrees with you is not enough for a `fact-live` number that matters
  (money, safety, production). Find a second or mark it.
- If verification is impossible right now (no network, no access), keep the mark
  `[unverified]` in the deliverable. Never silently drop the mark.
