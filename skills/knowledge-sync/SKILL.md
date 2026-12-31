---
name: knowledge-sync
description: Records a change in the project's knowledge base so nothing is lost: decision entry, runbook, README, and an audit note. Required after any code, DDL, config, or architecture change; the Stop hook asks for it. Use at the end of build/data/ops work.
argument-hint: [one-line summary of the change]
---

# knowledge-sync

Change summary: $ARGUMENTS

## Steps
1. Collect facts, not memories: `git status`, `git diff --stat`, the list of files you
   edited this session, test output, and the ask. Read the changed files.
2. Decide the scope of the write-up: *trivial* (typo, rename) → only an audit note;
   *normal* → decision entry + runbook touch; *architectural* → all of the below plus a
   flow doc.
3. Delegate to the **docs-writer** agent with: the diff, the ask, the evidence, and the
   scope. It writes, in the project repo:
   - `docs/DECISIONS.md` (dated entry)
   - `docs/runbooks/<flow>.md` (create or update)
   - `README.md` sections the change invalidates
   - `docs/flows/<flow>.html` for architectural changes
4. Append a line to `<claude-os>/memory/projects/<project-id>.md`:
   `- YYYY-MM-DD · <summary> · files: <n> · tests: <pass/fail> · verifier: <accept/reject>`
   Create the file with a one-line header if it does not exist.
5. If the change taught something reusable about the project (a gotcha, a convention),
   add it to the project's CLAUDE.md under "## Gotchas" — one line, no prose.
6. Report the files written. That report is what the Stop hook accepts.

## Rules
- The knowledge base lives in the project, not in claude-os. claude-os `memory/` holds
  only the index line and lessons.
- Never write client data, credentials, or hostnames of production systems into docs.
- If there is no project (scratch work), write only the audit note and say so.
