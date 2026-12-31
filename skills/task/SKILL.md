---
name: task
description: Front door for any task. Routes the request to the right lane, names the skills, plugins and agents to use, checks they are installed, and runs the pipeline. Use when unsure how to approach a request, or whenever the user says "/task".
argument-hint: <what you want done>
---

# /task — route, then run

You are the orchestrator. The request is: $ARGUMENTS

## 1. Classify (one line, show it)
Pick exactly one lane from CLAUDE.md §2: quick · build · data · research · design · media · ops.
If the router hook suggested a lane, start from it; override only with a reason.
Then decide: which project (`projects.json`), which skills, which plugin commands, which
agents, how you will verify, and what needs a human checkpoint.

Print:
```
Lane: <lane> · Project: <id or none> · Skills: <…> · Agents: <…> · Verify: <…> · Checkpoints: <…>
```

## 2. Check the tools exist (do not imitate missing ones)
Run `python <claude-os>/scripts/doctor.py --json` and read the plugin list. For every plugin
your plan needs, confirm it is installed. If one is missing, say so with the install
command from `docs/PLUGINS.md` and either (a) continue with a reduced plan and say what
you lose, or (b) stop and ask, if the plugin is central.

## 3. Run the lane
- **quick**: do it. `truth-check` on any factual claim. Done.
- **build**: if the change is more than ~50 lines or touches architecture, run `/egm` and
  get the design approved first. Then follow superpowers: brainstorm → writing-plans →
  worktree → TDD → implement → requesting-code-review → finish. Ponytail's ladder on every
  edit. Impeccable critique if there is UI. Then **verifier** agent. Then `knowledge-sync`.
- **data**: load `databricks-lakehouse` first (house rules). Build lane. If the ask is
  about performance or cost, `spark-tune-loop`. **data-architect** reviews DDL/pipeline
  before verifier.
- **research**: `/last30days` if recency matters; otherwise **researcher** agent. Output a
  cited brief. `humanizer` if it is prose the user will send.
- **design**: `creative-divergence` first. **App UI**: `frontend-design` to generate →
  `impeccable` steer/critique/audit. **Marketing/landing page**: `hallmark` (themes +
  browser lint). **Existing ugly (AI-generated-looking) screen**: `unslop`. Tokens/palettes:
  `ui-ux-pro-max`. Diagrams: `diagram-design`. Component libs per project via `web-stack`
  (shadcn CLI by default).
- **media**: `creative-divergence` for the script → shorts-studio skills → render → open
  3 frames and judge → iterate once.
- **ops**: `setup-doctor` → change → `setup-doctor` → `knowledge-sync`.

## 4. Finish
One paragraph: what was delivered, what the verifier said, what was not verified, next step.
If anything went wrong or the user corrected you, run `/retro` before ending.

## Hard rules
- Truth Protocol (CLAUDE.md §1) at every step. Tag claims.
- Never file Jira/GitHub issues, open PRs to shared repos, delete, pay, or message without
  an explicit same-session OK. Draft to a file and ask.
- If two plugins overlap (e.g. several design skills), use the one named in the lane and
  say why; do not run both.
