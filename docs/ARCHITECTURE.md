# Architecture

## Layers (and why each exists)

```
┌─────────────────────────────────────────────────────────────────────┐
│ 0. You give a task                                                  │
├─────────────────────────────────────────────────────────────────────┤
│ 1. ROUTER   prompt_router hook (deterministic) + /task skill (LLM)  │
│    → Lane · Project · Skills · Agents · Verify · Checkpoints        │
├─────────────────────────────────────────────────────────────────────┤
│ 2. RULES    ~/.claude/CLAUDE.md → @claude-os/CLAUDE.md + rules/     │
│    Truth Protocol · 7 lanes · tool picking · safety · learning loop │
├─────────────────────────────────────────────────────────────────────┤
│ 3. DOERS    plugins (superpowers, egm, ponytail, impeccable, …)     │
│             + claude-os skills (databricks-lakehouse, spark-tune,   │
│               unstructured-data, creative-divergence, …)           │
├─────────────────────────────────────────────────────────────────────┤
│ 4. CHECKERS agents: verifier (cold) · data-architect · security-   │
│             reviewer · researcher · docs-writer                     │
├─────────────────────────────────────────────────────────────────────┤
│ 5. ENFORCERS hooks: guard · audit_log · stop_check · session_start  │
│    (hooks run regardless of what the model decides)                 │
├─────────────────────────────────────────────────────────────────────┤
│ 6. MEMORY   memory/lessons.md · audit/*.jsonl · projects/<id>.md    │
│             + Claude Code auto-memory + project KBs (docs/)         │
├─────────────────────────────────────────────────────────────────────┤
│ 7. LEARNING /retro (per session) → lessons + proposals              │
│             /evolve (weekly) → ranked upgrade proposals → your OK   │
└─────────────────────────────────────────────────────────────────────┘
```

**Rules advise, hooks enforce.** CLAUDE.md tells the model what to do; the model can still
drift. The five hooks make the non-negotiables mechanical: secrets, destructive commands,
audit trail, knowledge-sync before stop, lessons at start.

**One design voice, one workflow backbone.** Overlapping plugins degrade output because the
model gets contradictory style guides. Impeccable is the design voice; Superpowers is the
workflow; EGM is the gate in front of it; Ponytail is the governor on every edit.

**Verification is separate from production.** The verifier agent gets ask + output +
evidence, never the reasoning. It judges the work, not the argument for it.

**Knowledge lives with the code.** Project KBs (`docs/DECISIONS.md`, runbooks, flow docs)
live in each repo. claude-os keeps only an index line per change and the lessons. Nothing
about a project is stored twice.

**Learning is proposal-driven.** Nothing changes the rules silently. `/retro` and `/evolve`
write proposals; you approve; then the change ships through the ops lane with a doctor
run before and after.

## The 7 lanes
quick · build · data · research · design · media · ops — see CLAUDE.md §2 for the pipelines.
The router hook picks by keywords; `/task` and Claude's judgment can override, with a reason.

## Data flow of a build task
```
ask ─► router ─► egm (design, cold review, you approve)
    ─► superpowers (brainstorm → plan → worktree → TDD → implement → code review → finish)
         └ ponytail governs each edit · guard hook blocks unsafe actions · audit hook logs
    ─► impeccable critique (if UI)
    ─► verifier agent (ACCEPT / REJECT) ──REJECT──► fix, resubmit
    ─► knowledge-sync (docs-writer agent) ─► stop hook satisfied ─► done
```

## Where things are on disk (after install.ps1)
- `~/.claude/CLAUDE.md` — one line: `@<repo>/CLAUDE.md`
- `~/.claude/skills/<name>` — junctions to `claude-os/skills/<name>`
- `~/.claude/agents/<name>.md` — hardlinks to `claude-os/agents/`
- `~/.claude/rules/claude-os-*.md` — hardlinks to `claude-os/rules/`
- `~/.claude/settings.json` — hooks + env + deny rules merged in
- `~/.claude/plugins/` — managed by Claude Code

## Extending
- New domain → a skill in `skills/`, one line in CLAUDE.md §2 lane table, re-run install.
- New guardrail → a pattern in `hooks/guard.py` + a test in `tests/test_hooks.py`.
- New project → `/project-onboard`.
- New plugin → entry in `plugins.json` + row in `docs/PLUGINS.md`; security-reviewer agent
  reads the repo first.
