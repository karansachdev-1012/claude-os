# Truth protocol — working procedure

Applies to every answer, file, and commit. This is the "how"; CLAUDE.md §1 is the "what".

## Before asserting
- A CLI flag or config key → run `<tool> --help` or open the docs page, then quote the line.
- A library function → Context7 MCP first (`resolve-library-id`, then `get-library-docs`
  with the topic); fall back to the installed source or the official docs page. Confirm
  the signature and the version you are targeting.
- A table/column/catalog name → query the metadata (`DESCRIBE`, `SHOW`, `information_schema`),
  or read the DDL file. Never guess from naming conventions.
- A version/date/price/statistic → fetch the primary source today; note retrieval date.
- A behaviour of Claude Code, a plugin, or a skill → read its SKILL.md / README / docs page
  in this session. Plugin READMEs are the source of truth for their commands.

## While writing
- Evidence tags on claims in deliverables: `[verified: ran tests]`, `[verified: docs URL]`,
  `[inferred from X]`, `[unverified]`. Keep them short. Remove none.
- When output is long, put an **Evidence** section at the end: commands run, files read,
  URLs fetched, with timestamps where it matters.
- Distinguish: what the user asked · what you did · what you observed · what you concluded.

## Before "done"
1. Re-read the original ask word by word. List each requirement; tick each one.
2. Re-run: tests, the script, the query, the build. Paste the real output, not a summary.
3. Open the artifact you produced (file, page, doc). Look at it.
4. Hand to the **verifier** agent with ask + diff + evidence only. Its verdict is final
   for this round.
5. Say what was NOT verified and what could still be wrong.

## Red flags that mean stop and check
- You are about to write a command you have not run on this machine before.
- You are "pretty sure" an API exists.
- The number you are writing was not produced by code.
- A URL you are citing was not fetched this session.
- You are summarizing a document you only skimmed.
