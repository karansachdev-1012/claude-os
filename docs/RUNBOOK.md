# Runbook

## Install / reinstall
```powershell
cd <where you put claude-os>
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1                    # idempotent
```
New Claude Code session → `/setup-doctor`.

## Something feels off
1. `/setup-doctor` — shows runtimes, wiring, plugins, hook test results.
2. Hook not firing? `python scripts\doctor.py` → check "hook wired" lines; re-run install.
3. A hook blocked something it should not have: look in `memory\audit\<today>.jsonl` for
   the `blocked` entry; add a test + pattern fix in `hooks\guard.py`; run
   `python tests\test_hooks.py`.
4. Need a destructive command once (you have decided): start that session with
   `$env:CLAUDE_OS_ALLOW_DESTRUCTIVE=1; claude` — it is logged.
   Credential and production-host checks still apply.

## Weekly
`/evolve` → read the table → say which proposals to apply → Claude applies through the ops
lane, renames each one to `<name>.applied.md`, and runs doctor before/after.

## Add a project
`/project-onboard <id> <absolute path>` — registers it, writes a 40-line project CLAUDE.md,
docs skeleton, memory index.

## Update plugins
Official marketplace ones auto-update. Others: `claude plugin update <name>@<marketplace>`.
`/evolve` reports upstream README changes.

## Remove everything
`.\install.ps1 -Uninstall`, then `claude plugin uninstall <name>` per plugin if wanted.
Settings backups are kept as `~\.claude\settings.json.bak-<timestamp>`.

## Files you may edit by hand
`projects.json`, `memory/lessons.md`, `rules/*.md`, `CLAUDE.md`. After editing hooks run
the tests. After editing skills/agents nothing else is needed (they are linked).
