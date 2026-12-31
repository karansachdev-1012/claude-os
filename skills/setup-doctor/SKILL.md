---
name: setup-doctor
description: Checks the health of the claude-os setup on this machine: runtimes, hooks, plugins installed vs expected, settings wiring, pending proposals. Use before and after any install/config change, when something behaves oddly, or when asked "is everything set up".
---

# setup-doctor

1. Run `python <claude-os>/scripts/doctor.py` and show its output verbatim.
2. For every ❌ or ⚠ line, give the fix as an exact command (PowerShell). The expected
   plugins and their install commands are in `docs/PLUGINS.md`; do not invent names.
3. Confirm hooks are wired: `~/.claude/settings.json` must contain the five claude-os hook
   entries (PreToolUse guard, PostToolUse audit, UserPromptSubmit router, SessionStart,
   Stop). If not, say to re-run `install.ps1`.
4. Run the hook tests: `python <claude-os>/tests/test_hooks.py`. Report pass/fail count.
5. If the user asked after a change: compare with the previous doctor output in
   `memory/state/last-doctor.json` and list what changed.
6. End with one line: HEALTHY / NEEDS ATTENTION (n items).

Never run `claude mcp list`, `claude mcp get`, or print `~/.claude.json`: they expose stored
credentials into the transcript (the guard hook blocks them). To check an MCP server, read
`/mcp` in the UI yourself or test for the *presence* of a key in the file with a script that
prints only names.

Do not change anything from this skill. It diagnoses; the fixes are run by the user or by
the ops lane with their OK.
