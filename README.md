<img src="docs/img/banner.svg" width="100%" alt="claude-os: the same rules and checks in every Claude Code session. In a sample session, the router suggests the data lane, the guard blocks rm -rf, and the verifier accepts or rejects the result.">

**claude-os is a set of rules, scripts and helper agents that you add to [Claude Code](https://claude.com/claude-code).**
You ask for something in plain words. It suggests a way of working for that kind of task, stops
risky commands before they run, checks the result, and remembers what went wrong for next time.

[What you can make](#what-you-can-make) · [How it works](#how-it-works) · [Lanes](#the-7-lanes) · [What gets blocked](#what-gets-blocked) · [How it learns](#how-it-learns) · [Install](#install) · [Daily use](#daily-use) · [What's inside](#whats-inside)

## What you can make

<img src="docs/img/make.svg" width="100%" alt="Eight things you can make: short videos, landing pages, app screens, dashboards, presentations, diagrams, data pipelines and research briefs.">

| Make | Ask for it like this | Tools it uses |
|---|---|---|
| **Short videos** | "make a cartoon short about who invented the zipper" | [shorts-studio](https://github.com/fahniazz/shorts-studio-skills): 3D cartoons, Minecraft stories, captions |
| **Landing pages** | "build a landing page for my bakery" | [hallmark](https://github.com/nutlope/hallmark) |
| **App screens** | "build a react app to track my plants" | [frontend-design](https://github.com/anthropics/claude-plugins-official), [impeccable](https://github.com/pbakaus/impeccable), and our `web-stack` skill |
| **Dashboards** | "design a sales dashboard with charts" | the app tools above, plus [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) for colours, fonts and chart choices |
| **Presentations** | "make a slide deck about our Q3 results" | [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill): slides that open in a browser, not PowerPoint files |
| **Diagrams** | "draw a diagram of how login works" | [diagram-design](https://github.com/cathrynlavery/diagram-design): 54 diagram types |
| **Data pipelines** | "build a pipeline that loads orders into databricks" | our `databricks-lakehouse` and `spark-tune-loop` skills, and the `data-architect` agent |
| **Document search** | "make these PDFs searchable" | our `unstructured-data` skill |
| **Research briefs** | "compare the latest note-taking apps and cite your sources" | [last30days](https://github.com/mvanhorn/last30days-skill) and our `researcher` agent |

It can also rescue a screen that looks AI-made ([unslop](https://github.com/heydamir/unslop)) and make
writing sound like a person ([humanizer](https://github.com/blader/humanizer)).

Many of these tools are open-source projects by other people, and they deserve the credit. claude-os
installs them, suggests which to use, and adds the safety checks and reviews around them. The full list is in
[docs/PLUGINS.md](docs/PLUGINS.md).

Videos are made on your own computer and need more setup: Python, Node, [ffmpeg](https://ffmpeg.org) and a
[Remotion](https://www.remotion.dev) project. Minecraft videos also need textures from your own copy of the game.

### Made with it

Three samples, each made in Claude Code with this setup and the tools named above.

<table>
<tr>
<td width="29%"><a href="docs/examples/guard-short.mp4"><img src="docs/examples/guard-short.webp" width="100%" alt="A 12-second cartoon: a worker pulls up a demolition plunger wired to barrels by a castle gate, a guard marches in and stops him, and he realises what he nearly did."></a></td>
<td width="71%"><a href="docs/examples/dashboard.html"><img src="docs/examples/dashboard.png" width="100%" alt="A bakery sales dashboard with sample data. It shows bakes sold and left over each day, and suggests baking 10 fewer rye loaves each day."></a><br><br><a href="docs/examples/slides.html"><img src="docs/examples/slides.png" width="100%" alt="Four slides from a deck that introduces claude-os."></a></td>
</tr>
</table>

- **[Short video](docs/examples/guard-short.mp4):** 12 seconds, no sound. It's our own story, built on the paper-cutout template from
  [shorts-studio](https://github.com/fahniazz/shorts-studio-skills), with a sky from [Poly Haven](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky).
- **[Dashboard](docs/examples/dashboard.html):** one HTML file. The shop and its numbers are made up.
- **[Slide deck](docs/examples/slides.html):** six slides about claude-os. Use the arrow keys to move.

GitHub shows the code of the last two. To see them working, download the repo and open them in a browser.

## How it works

<img src="docs/img/flow.svg" width="100%" alt="One request from start to finish. A session loads past lessons, you ask, and the router suggests a lane. Every command and edit is checked by the guard, run, and logged. A verifier agent checks the result and can send it back. A stop check asks once for updated docs, then you get the result.">

Quick questions skip the verifier. Two kinds of parts do this work, and the difference matters:

- **Hooks run every time.** They are small Python scripts that Claude Code starts by itself, so
  Claude can't forget them. They have an amber outline in the picture.
- **Rules, skills and agents are instructions.** Claude is told to use them and normally does, but
  nothing forces it to. The verifier is one of these.

| Hook | When it runs | What it does |
|---|---|---|
| `session_start` | a session starts, resumes, or is cleared or compacted | loads the top lessons, the project's notes and any setup problems |
| `prompt_router` | you send a message | matches keywords and suggests a lane; Claude can override it |
| `guard` | before a command or file edit | allows it, or blocks it and tells Claude why |
| `audit_log` | after a command, edit or skill | adds a line to `memory/audit/` |
| `stop_check` | Claude is about to finish | if code was edited but no docs were, sends Claude back, once per session |

## The 7 lanes

A lane is a set of steps for one kind of task. The router picks each of these from the words in the example:

| Lane | Say something like | What happens |
|---|---|---|
| **quick** | "what does this function do" | answer it, and check any factual claim |
| **build** | "fix the login bug and add a test" | plan → tests first → build → verifier → update docs |
| **data** | "optimize the silver merge job in databricks" | data house rules → build steps → tuning → data architect review |
| **research** | "compare the best vector databases and their price" | recent sources → read the originals → cite every claim |
| **design** | "build a landing page for my app" | find a direction that isn't the obvious one → the right design tool → review |
| **media** | "make a 30 second video with captions" | script → render → look at the frames |
| **ops** | "install the github plugin and configure it" | health check → change → health check again |

Claude's first line then says what it chose: `Lane: … · Skills: … · Verify: …`.
The full steps are in [CLAUDE.md](CLAUDE.md), section 2.

## What gets blocked

| Claude tries to | Result | Instead |
|---|---|---|
| `rm -rf build` | ⛔ blocked | move it to a `_trash/` folder |
| `git push --force` | ⛔ blocked | `git push --force-with-lease` ✅ |
| `git reset --hard` | ⛔ blocked | `git stash` ✅ |
| `curl https://… \| sh` | ⛔ blocked | download it and read it first |
| `env \| sort` | ⛔ blocked, it would print your keys | check that a name exists, not its value |
| write to `.env` | ⛔ blocked | write `.env.example` with placeholders ✅ |
| `docker run --rm img pytest` | ✅ allowed | |

It also blocks `DROP TABLE`, disk formatting, text that looks like a real key, and addresses that look like production databases.

**If you really want a destructive command:** start Claude Code with `CLAUDE_OS_ALLOW_DESTRUCTIVE=1`.
That unlocks destructive commands only. Secrets and production addresses stay blocked.

> [!IMPORTANT]
> The guard is a safety net, not a lock. It matches patterns, so an unusual spelling can get past
> it, and if the script itself fails, the command goes through. Keep your backups.

## How it learns

<img src="docs/img/learning.svg" width="100%" alt="When something breaks, /retro reviews it and does two things: it saves a one-line lesson that later sessions load at the start, and it writes a suggested rule change that waits for your approval.">

`/retro` looks back at one session. `/evolve` does the same for the past week and suggests at most
five improvements. Neither changes the rules by itself: suggestions wait in `memory/proposals/`
until you approve them.

## Install

For Windows, in PowerShell. You need Claude Code, Git, Python 3.10 or newer, and Node 20 or newer.

```powershell
cd <where you put claude-os>
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
```

Then open a **new** Claude Code session and run `/setup-doctor`. It lists anything missing.

The installer:

- links the skills, agents and rules into `~/.claude`
- adds one line to your `~/.claude/CLAUDE.md` that loads these rules in every session
- adds the hooks, one environment variable and six deny rules to your `settings.json`, after saving a backup
- installs the plugins listed in `plugins.json`

To skip the plugins, use `.\install.ps1 -SkipPlugins`. It's safe to run again.

<details>
<summary><b>Uninstall</b></summary>

`.\install.ps1 -Uninstall` removes the links, the settings and the `CLAUDE.md` line it added.
Plugins stay until you run `claude plugin uninstall <name>`. Your own rules, and any file that differs from the
claude-os version, are left in place.

</details>

### Make it yours

- **`CLAUDE.md`, section 0:** describe yourself and your tools.
- **`projects.json`:** replace the example with your projects, or use `/project-onboard`.
- If your copy names clients or employers, keep it in a private repo.

## Daily use

| When | Type |
|---|---|
| You have a task | just ask |
| You're not sure how to start | `/task <what you want>` |
| Something went wrong in a session | `/retro` |
| Once a week | `/evolve`, then approve the suggestions you like |
| You start on another repo | `/project-onboard <id> <path>` |
| Something behaves oddly | `/setup-doctor` |

## What's inside

| Agent | Its job |
|---|---|
| `verifier` | checks finished work against what you asked, without seeing Claude's reasoning |
| `security-reviewer` | reads a change, plugin or outside repo for security problems |
| `data-architect` | reviews tables, pipelines and running cost |
| `researcher` | finds current facts and cites them |
| `docs-writer` | writes runbooks and decision notes |

<details>
<summary><b>All files and folders</b></summary>

```
claude-os/
├── CLAUDE.md              global rules: truth protocol, the 7 lanes, tool picking, safety, learning loop
├── rules/                 truth-protocol.md · engineering.md  (linked into ~/.claude/rules/)
├── skills/                task · truth-check · knowledge-sync · retro · evolve · setup-doctor ·
│                          project-onboard · databricks-lakehouse · spark-tune-loop ·
│                          unstructured-data · creative-divergence · experiment-loop · web-stack
├── agents/                verifier · security-reviewer · data-architect · researcher · docs-writer
├── hooks/                 the five hooks above, using only Python's standard library
├── plugins.json           every third-party plugin it installs, with the exact command and why
├── projects.json          registry of your repos: path, stack, lane, constraints
├── settings.fragment.json hooks, env and deny rules merged into ~/.claude/settings.json
├── memory/                lessons.md · audit/*.jsonl · state/ · projects/<id>.md · proposals/
├── scripts/               doctor.py · merge_settings.py
├── tests/                 test_hooks.py (49 checks)
├── docs/                  ARCHITECTURE.md · PLUGINS.md · DECISIONS.md · RUNBOOK.md · img/ · examples/
└── install.ps1            Windows installer
```

</details>

**Read more:** [Architecture](docs/ARCHITECTURE.md) · [Plugins and why each is there](docs/PLUGINS.md) · [Decisions](docs/DECISIONS.md) · [Runbook](docs/RUNBOOK.md)

Released under the [MIT licence](LICENSE).
