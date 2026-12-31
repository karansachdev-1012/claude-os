---
name: evolve
description: Weekly self-improvement review of the whole setup. Reads the audit log, lessons, proposals and plugin usage, finds patterns, and proposes concrete upgrades (rules, hooks, skills, plugins to add or remove). Proposals only; the user approves. Use weekly or when asked "how can you get better".
argument-hint: [days to look back, default 7]
---

# /evolve — improve the operating system

Window: last $ARGUMENTS days (default 7).

## Steps
1. **Gather** (facts only):
   - `memory/audit/*.jsonl` in the window: count by tool, by lane (from router hints if
     logged), blocked actions by reason, sessions that ended with a Stop nag.
   - `memory/lessons.md`: lessons with `×3` or more.
   - `memory/proposals/`: pending proposals and their age (skip `*.applied.md`).
   - `python scripts/doctor.py --json`: installed plugins, versions, Node/Python versions.
   - run the official `claude-md-management` skill on `~/.claude/CLAUDE.md` and claude-os
     rules; include its findings as candidate proposals.
   - `claude plugin list` output if available; note plugins unused in the window
     (no skill invocations in the audit log).
2. **Find patterns** — answer each in one line with the number behind it:
   - Which hook blocks fire repeatedly? (A repeated block = a rule the pipeline keeps
     fighting; fix the pipeline or add an allowed path.)
   - Which lessons recur? (Promote to a rule or a hook.)
   - Which lane is slowest / most retried?
   - Which plugins were never used? Which capability was missing (tasks done by hand
     that a skill should own)?
   - Any new official plugin or skill update worth adopting? (`WebFetch` the README of
     each installed plugin's repo; note version changes. Do not install.)
3. **Propose**, ranked by expected effect ÷ risk, max 5 items, each as a file in
   `memory/proposals/YYYY-MM-DD-<slug>.md`:
   trigger (with numbers) · exact change (diff for rules/hooks, SKILL.md draft for new
   skills, install/uninstall command for plugins) · how we will know it worked · rollback.
4. **Report** to the user: a table of the proposals with one line each, then the question
   "Apply which?". Apply only the ones they name, then run `setup-doctor` and `knowledge-sync`.
   Rename each applied proposal to `<name>.applied.md`; it then stops counting as pending.

## Rules
- Never change CLAUDE.md, rules, hooks, settings, or installed plugins without the user's word.
- Prefer removing over adding. A setup with fewer, well-used parts beats a large one.
- Every claim about plugin features must come from its README/docs fetched now.
