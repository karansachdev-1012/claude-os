# Decisions

## 2026-12-30 — Initial build from 27 reviewed repos

**Context.** About 30 Claude plugins/skills/frameworks were compared to build
one setup that is efficient, improves over time, routes tasks itself, and does not
hallucinate. Each repo's README was fetched and read on 2026-12-30.

**Decisions.**
1. One repo (`claude-os`) linked into `~/.claude`, not a pile of individually installed
   plugins. Reason: one place to version, test, and uninstall; context cost stays visible.
2. Superpowers is the workflow backbone (official marketplace, full
   lifecycle). EGM in front as the design gate (its fresh-context reviewer matches the
   verifier rule used here). Ponytail as the per-edit governor.
3. Impeccable is the only design skill. Hallmark lists Impeccable as its inspiration;
   unslop and ui-ux-pro-max overlap. ui-ux-pro-max kept only for tokens/palettes.
4. Agent-reach rejected on security grounds: for sites that need a login it copies that
   site's login from Chrome into its own local browser (its README says it stays on the
   machine), and it installs by having the agent follow a remote markdown file.
5. crewAI and Onyx rejected as duplicate orchestration / duplicate RAG platforms.
6. autoresearch's loop pattern reused as `spark-tune-loop`; the repo itself needs an
   NVIDIA GPU.
7. Anti-hallucination made structural: Truth Protocol in CLAUDE.md + `truth-check` skill +
   verifier agent that never sees reasoning + evidence tags on claims.
8. Self-improvement made proposal-driven: `/retro` per session, `/evolve` weekly, proposals
   in `memory/proposals/`, nothing applied without the user's OK.
9. Hooks in Python (stdlib) rather than bash so they run identically on Windows, WSL and
   the cloud workspace; fail-open on their own errors, logged.
10. Plugin names with *medium* confidence (impeccable, 21st) carry a printed fallback in
    the installer rather than a guessed command.

**Alternatives rejected.** Installing everything that was open (contradictory style
guides, large per-turn context); a single mega-CLAUDE.md with no hooks (advice only, no
enforcement); auto-applying `/evolve` proposals (unsafe drift).

**Consequences.** 21 plugin entries + 13 skills + 5 agents + 5 hooks. Expect the first week to
produce several `/retro` lessons as the lane keywords get tuned.

## Open items
- Confirm impeccable and 21st plugin names on first install; update `plugins.json` to
  `high` once seen in `claude plugin list`.
- claude.ai account plugins to turn off (see docs/PLUGINS.md).

## 2026-12-30 (later) — Widen the toolset; one job per tool

**Context.** The "overlap" skips were too strict for web apps, websites and media,
where hairline, astryx, unslop, hallmark and autoresearch are all useful. Separately, a wider
search found tools that serve the no-hallucination goal better than anything open.

**Decisions.**
1. Overlap is resolved by **assigning jobs**, not by dropping tools: frontend-design
   generates app UI → impeccable critiques/polishes it → hallmark owns marketing pages →
   unslop rescues existing screens → astryx/hairline are per-project libraries chosen by the
   new `web-stack` skill.
2. autoresearch's loop generalised into `experiment-loop` (any measurable thing) with
   `spark-tune-loop` as the Spark specialisation; repo kept as reference.
3. Added from outside research: **Context7 MCP** (Truth Protocol now requires it before
   library code), official **claude-code-setup**, **claude-md-management**, **github**,
   **frontend-design**, **skill-creator**, **mattpocock-skills** (Grill Me), **claude-mem**
   (off in `client: true` projects), **Databricks managed MCP** per workspace.
4. Still out, for non-overlap reasons: agent-reach (reuses Chrome logins), crewAI (second
   orchestrator), onyx (duplicate RAG platform), rea (out of scope). scrolltide and
   Visualize moved to a watch list that `/evolve` re-checks.

**Consequences.** 21 plugin entries + 13 skills + 5 agents + 5 hooks. Per-turn context
rises; `/evolve` must report unused plugins monthly and propose removals.

## 2026-12-30 — Router design hint and /retro audit date

**Context.** The router still suggested `impeccable` for all design work, unlike CLAUDE.md §2 and
`/task`. `/retro` looked for the audit log by local date, but the hooks name it by UTC date.

**Decision.** The router hint now names the tool per design job (app UI, marketing page, existing
screen). `/retro` reads the UTC-dated log and filters by session.

## 2026-12-30 — Rules for installers and public releases

**Context.** Uninstall gaps took several rounds to close, and some claims about other projects were
published before they were checked.

**Decision.** `rules/engineering.md` now covers both: check every input before the first write and
undo only what was recorded, and check a repo's content and claims before it goes public.

## 2026-12-30 — Hooks cover the PowerShell tool

**Context.** Claude Code has a separate `PowerShell` tool on Windows, and `Bash` hooks do not run for it.
With Git Bash installed, a scoped `Bash(...)` deny rule like ours turns that tool off unless
`CLAUDE_CODE_USE_POWERSHELL_TOOL=1` or a scoped `PowerShell(...)` rule is set. Without Git Bash it is the
only shell. Source: code.claude.com/docs/en/tools-reference and /hooks, read 2026-12-30.

**Decision.** The guard and audit hooks match both shells, and the guard knows the common PowerShell
aliases. No `PowerShell(...)` deny rules were added, because one would switch the tool back on.

**Consequences.** Existing installs must re-run `install.ps1` to pick up the new matcher.

## 2026-12-30 — Guard patterns match where a command starts

**Context.** The guard matched words anywhere, so `docker run --rm ... -r a -f b` was blocked, while
indirect forms such as `cmd /c rd /s /q` and `git push origin +main` got through.

**Decision.** Newer delete, `iex` and `type` patterns only match where a command can start. Force-push
flags must belong to the `git push` itself, and `env` after `venv`, `ls`, `cd`, `mkdir`, `which`,
`grep` or `rg` is a folder name or search word. `rm` directly followed by `-r -f` matches anywhere too. The
older `rm -rf` and `Remove-Item -Recurse -Force` patterns still match anywhere, to stay strict.

**Consequences.** It is still a pattern list, so unusual forms can get through. It is a safety net.
