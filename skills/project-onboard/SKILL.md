---
name: project-onboard
description: Registers a repo as one of your projects so claude-os knows its lane, stack and constraints, and gives it a minimal project CLAUDE.md plus docs skeleton. Use when starting work in a repo that the session context says is unregistered, or when a new project begins.
argument-hint: <project-id> <absolute path>
---

# project-onboard

Args: $ARGUMENTS → `<id> <path>`. If missing, ask for both.

1. **Inspect** the repo: language(s), package manager, test runner, CI, existing
   CLAUDE.md/AGENTS.md/README, docs folder, data tooling (Databricks bundles, ADF JSON,
   dbt). Do not assume; list what you actually found.
2. **Register**: add or update the entry in `<claude-os>/projects.json` — id, name, path
   (forward slashes), stack, lane, `local_only` if it must not touch external services,
   notes (one line). Keep JSON valid; run `python -m json.tool projects.json` to prove it.
3. **Project CLAUDE.md** (create only if absent; otherwise append a short claude-os
   section). Under 40 lines:
   - what the project is, in two lines
   - build / test / run commands you verified by running them
   - layout: the 5 folders that matter
   - conventions specific to this repo
   - `## Gotchas` (empty list to start)
   - a line: `Global rules: ~/.claude/CLAUDE.md (claude-os). Lane: <lane>.`
4. **Docs skeleton** if absent: `docs/DECISIONS.md` (header + first entry: "onboarded to
   claude-os"), `docs/runbooks/README.md`.
5. **Memory index**: create `<claude-os>/memory/projects/<id>.md` with a one-line header.
6. If the repo has its own `.claude/skills/`: note that path in projects.json `notes` so
   the lane can load those skills directly.
7. **Recommend automations**: if the official `claude-code-setup` plugin is installed, ask it
   to "recommend automations for this project" and put its top items into the project
   CLAUDE.md as a `## Suggested automations` list (not applied; the user picks).
8. **Stack**: for web projects run `web-stack` to choose component libraries; for data
   projects note whether a Databricks MCP is available.
9. Report what you created and changed, with paths.
