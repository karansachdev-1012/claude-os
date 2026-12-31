# claude-os

One repo that makes Claude Code on this machine work the same way on every task: a router
that picks the lane, skills and plugins that do the work, hooks that enforce the rules,
agents that verify, and a loop that learns from every session.

```
claude-os/
├── CLAUDE.md              global rules: Truth Protocol, the 7 lanes, tool picking, safety, learning loop
├── rules/                 truth-protocol.md · engineering.md  (linked into ~/.claude/rules/)
├── skills/                task · truth-check · knowledge-sync · retro · evolve · setup-doctor ·
│                          project-onboard · databricks-lakehouse · spark-tune-loop ·
│                          unstructured-data · creative-divergence · experiment-loop · web-stack
├── agents/                verifier · security-reviewer · data-architect · researcher · docs-writer
├── hooks/                 guard (PreToolUse) · audit_log (PostToolUse) · prompt_router (UserPromptSubmit)
│                          session_start (SessionStart) · stop_check (Stop)   — Python, stdlib only
├── plugins.json           every third-party plugin we install, with the exact command and why
├── projects.json          registry of your repos: path, stack, lane, constraints
├── settings.fragment.json hooks/env/deny rules merged into ~/.claude/settings.json
├── memory/                lessons.md · audit/*.jsonl · state/ · projects/<id>.md · proposals/
├── scripts/               doctor.py · merge_settings.py
├── tests/                 test_hooks.py (46 checks)
├── docs/                  ARCHITECTURE.md · PLUGINS.md · DECISIONS.md · RUNBOOK.md
└── install.ps1            Windows installer (idempotent; -Uninstall to remove)
```

## Install (Windows, PowerShell)
```powershell
cd <where you put claude-os>
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
```
Then open a **new** Claude Code session and run `/setup-doctor`.

## Make it yours
- `CLAUDE.md` §0: describe yourself and your stack.
- `projects.json`: replace the example with your projects, or use `/project-onboard`.
- If your copy names clients or employers, keep it in a private repo.

## Daily use
- Give a task. The router hook suggests a lane; Claude states `Lane · Skills · Verify` and runs.
- Unsure? `/task <ask>`.
- End of a session where something went wrong: `/retro`.
- Weekly: `/evolve` → approve the proposals you want.
- New repo: `/project-onboard <id> <path>`.

## What the hooks enforce (not advise)
- No secrets written or passed on a command line; no `.env`/key files written.
- No `rm -rf`, force-push, hard reset, `DROP TABLE`, pipe-to-shell installs, prod hosts
  — unless you say so in that session (`CLAUDE_OS_ALLOW_DESTRUCTIVE=1`).
- Every edit and command is logged to `memory/audit/`.
- A session that edited code cannot end until the knowledge base was updated (asks once).
- Every session starts with the current lessons and project context injected.

## Uninstall
`.\install.ps1 -Uninstall` removes links, hook wiring and the deny rules it added; plugins
stay until you `claude plugin uninstall <name>`. Your own rules and any file that differs from
the claude-os version are left in place.
