# Plugins — what, why, how to install, how to use

Source of truth is `plugins.json`; this page is the readable version. Commands checked
against each repo's README or the official marketplace on 2026-12-30 unless marked
*medium confidence* (the installer prints a fallback for those).

## Workflow backbone
| Plugin | Job | Install | Try |
|---|---|---|---|
| **superpowers** | brainstorm → plan → worktree → TDD → review → finish | `claude plugin install superpowers@claude-plugins-official` | start any build task |
| **mattpocock-skills** | *Grill Me*: interrogates the plan before code; small engineering habits | `claude plugin install mattpocock-skills@claude-plugins-official` then `/setup-matt-pocock-skills` once per repo | "grill me on this plan" |
| **egm** | design gate: elephant drafts, goldfish reviews cold, you approve; drift reports | `claude plugin install egm --marketplace google/elephant-goldfish-model` | `/egm` |
| **ponytail** | write less code; ladder before every edit | `claude plugin install ponytail --marketplace DietrichGebert/ponytail` | `/ponytail-review` |

## Truth / anti-hallucination
| Plugin | Job | Install | Try |
|---|---|---|---|
| **context7** (MCP) | live, version-specific library docs; required before coding against any library | set `CONTEXT7_API_KEY` (free, context7.com), then `claude mcp add --scope user context7 -- npx -y @upstash/context7-mcp --api-key $env:CONTEXT7_API_KEY` | "use context7" or just write code — the rule triggers it |
| **Databricks managed MCP** (per workspace) | read real catalogs/schemas/lineage instead of guessing | OAuth setup per workspace: learn.microsoft.com/azure/databricks/agents/mcp-tools/connect-clients | `DESCRIBE` through MCP before any merge |
| **github** (official) | GitHub MCP: issues, PRs, code search | `claude plugin install github@claude-plugins-official` | draft-then-confirm before filing anything |

## Design (one job each — never run two on the same screen)
| Plugin | Job | Install | Try |
|---|---|---|---|
| **frontend-design** (official) | generate distinctive new app UI | `claude plugin install frontend-design@claude-plugins-official` | "design the plant-list screen" |
| **impeccable** | steer / critique / audit / polish app UI; 63-rule slop detector | `claude plugin install impeccable --marketplace pbakaus/impeccable` *(medium; fallback `npx impeccable install`)* | `/impeccable init`, `/impeccable critique` |
| **hallmark** | marketing/landing pages from 50 themes, real-browser lint | `claude plugin marketplace add nutlope/hallmark` then `claude plugin install hallmark@hallmark` | `/hallmark redesign <path>` |
| **unslop** | rescue an existing AI-looking screen | `claude plugin install unslop --marketplace heydamir/unslop` | run after a low `impeccable critique` score |
| **ui-ux-pro-max** | design system: palettes, fonts, DTCG tokens | `claude plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` then `claude plugin install ui-ux-pro-max@ui-ux-pro-max-skill` | "generate a design system for X" |
| **diagram-design** | 45 diagram types, offline HTML+SVG | `claude plugin marketplace add cathrynlavery/diagram-design` then `claude plugin install diagram-design@diagram-design` | "draw the architecture" |
| **antialgorithm** | anti-default scripts for creative work | `claude plugin install antialgorithm --marketplace mankidev/antialgorithm` | used by `creative-divergence` |

Per-project libraries (installed by `web-stack` when the stack fits, never globally):
**Astryx** (React 19 design system, 150+ components), **hairline** (pointer-reactive
isometric figures), **Scrapling** (scraping + MCP).

## Research, writing, memory, media
| Plugin | Job | Install | Try |
|---|---|---|---|
| **last30days** | 30-day research across ~30 sources; core sources need no keys | `claude plugin marketplace add mvanhorn/last30days-skill` then `claude plugin install last30days` | `/last30days <topic>` |
| **humanizer** | removes AI-writing tells; keeps facts (Claude Code ≥ 2.1.142) | `claude plugin marketplace add blader/humanizer` then `claude plugin install humanizer@humanizer` | "humanize this" |
| **claude-mem** | searchable local memory of past sessions (SQLite) — OFF in `client: true` projects | `claude plugin install claude-mem --marketplace thedotmack/claude-mem` *(medium)* | "what did we do on X last week" |
| **claude-code-setup** (official) | scans a repo, recommends hooks/skills/MCP/subagents | `claude plugin install claude-code-setup@claude-plugins-official` | used by `/project-onboard` |
| **claude-md-management** (official) | audits and improves CLAUDE.md files | `claude plugin install claude-md-management@claude-plugins-official` | used by `/evolve` |
| **skill-creator** (official) | build and measure new skills | `claude plugin install skill-creator@claude-plugins-official` | when `/evolve` proposes a skill |
| **shorts-studio** (script) | local vertical video: 3D cartoon, Minecraft story, captions (Node 20+, ffmpeg) | `git clone https://github.com/fahniazz/shorts-studio-skills` then `node install.mjs claude` | `/captions`, `/cartoon-3d-short` |

## Optional keys
last30days: `X_BEARER_TOKEN`, `BRAVE_API_KEY`, ScrapeCreators, Perplexity · shorts-studio:
ElevenLabs · context7: `CONTEXT7_API_KEY` (required). All in the user environment, never in files.

## Reference only / watch list / skipped
- **Reference**: karpathy/autoresearch (loop lives in `experiment-loop` + `spark-tune-loop`), anthropics/claude-cookbooks.
- **Watch** (`/evolve` re-checks): scrolltide/ai-studio-skill, Aaryan1524/Visualize, 21st-dev/skill (external service; publishing themes or templates needs an API key; shadcn CLI used instead).
- **Skipped**: agent-reach (reuses Chrome logins, one site at a time; agent follows a remote install file), crewAI (second orchestrator), onyx (full RAG platform), rea (reverse engineering).

## claude.ai side (not Claude Code)
Turn **off**: bio-research, sales, legal, human-resources, marketing, finance,
customer-support, small-business, operations, enterprise-search. Keep: engineering, data,
design, productivity, pdf-viewer, cowork-plugin-management.
`winget upgrade OpenJS.NodeJS.LTS` fixes the PDF viewer crash.
