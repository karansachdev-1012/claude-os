---
name: web-stack
description: Chooses and wires the front-end stack and component libraries for a web app or site — React/Next/Vite, shadcn via its CLI, Astryx design system, hairline interactive figures, Tailwind — and records the choice. Use when starting or restyling a web project (apps, dashboards, landing pages).
argument-hint: <project> [goal]
---

# web-stack

Project: $ARGUMENTS

## 1. Decide, do not default
Run `creative-divergence` if the ask is visual. Then pick ONE path and write why in
`docs/DECISIONS.md`:

| Need | Pick | Notes |
|---|---|---|
| App UI, fast, shadcn ecosystem | **shadcn CLI** (`npx shadcn@latest add <component>`), docs via Context7 | default for app UI; `frontend-design` generates, `impeccable` critiques |
| Full accessible design system, React 19 | **Astryx** (`npx @astryxdesign/cli init`) | writes its guide into CLAUDE.md; needs StyleX; heavier, choose only for a long-lived app |
| Hero / landing / "wow" visuals | **hairline** (`npm i @lucasmarkes/hairline`) + `hallmark` page | pointer-reactive isometric figures; keep to 1–2 per page |
| Marketing page from a theme | **hallmark** | 50 themes, browser lint; not for app screens |
| Existing vibecoded screen | **unslop** | after an `impeccable critique` scores it low |
| Design tokens / palette / type | **ui-ux-pro-max** | export DTCG tokens; commit them |
| Data viz | project's charting lib via Context7 docs | no screenshots-of-charts; real data |

## 2. Wire it
- Pull current docs for every library through **Context7** before writing config.
- Install only what the row needs. Record versions in `docs/DECISIONS.md`.
- For `local_only` projects: no SaaS SDKs, no analytics, no CDN fonts.

## 3. Verify
`impeccable audit` (or `hallmark audit` for marketing pages) → Lighthouse or equivalent for
perf/a11y → **verifier** agent with screenshots at 3 widths → `knowledge-sync`.
