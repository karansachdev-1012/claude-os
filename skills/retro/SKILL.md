---
name: retro
description: End-of-session retrospective that turns mistakes and corrections into durable lessons. Use when the user corrected you, something failed, the verifier rejected work, or a task took longer than it should. Appends to memory/lessons.md and proposes rule changes.
argument-hint: [what went wrong, optional]
---

# /retro — learn from this session

Context from the user (optional): $ARGUMENTS

## Steps
1. **Reconstruct** from evidence, not feeling: scan this session for (a) corrections the user
   made, (b) verifier REJECTs, (c) blocked hook actions (`memory/audit/<UTC date>.jsonl`,
   this session's entries with a `blocked` key; a session can span two files),
   (d) retries of the same command, (e) time sinks.
2. For each incident write one **lesson** in this exact shape, max 140 chars:
   `- <situation> → <do this instead> (<date>, <project-id or general>)`
   A lesson is a rule for next time, not a description of what happened.
3. **Deduplicate** against `memory/lessons.md`. If a similar lesson exists, increment its
   `×N` counter instead of adding a new line. Three or more occurrences means it should
   become a rule or a hook, not a lesson.
4. **Append** new lessons under `## Active` in `memory/lessons.md`. Keep the file under
   60 active lines: move the oldest low-count lessons to `## Archive` when it grows.
5. **Propose** (do not apply) any of: a CLAUDE.md/rules edit, a new guard pattern, a new
   skill, a plugin to add or drop. Write the proposal to
   `memory/proposals/YYYY-MM-DD-<slug>.md` with: trigger · proposed change (exact text or
   diff) · expected effect · risk. The SessionStart hook will remind the user it is waiting.
   Once one is approved and applied, rename it to `<name>.applied.md` to clear the reminder.
6. Tell the user in 3 lines: lessons added, proposals written, nothing else.

## Rules
- Lessons are about process and tools, not about the user. No judgments.
- Never edit CLAUDE.md, rules, hooks, or settings from this skill. Proposals only.
- If the session had no incidents, say so and write nothing.
