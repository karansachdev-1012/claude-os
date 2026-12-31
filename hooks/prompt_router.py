"""UserPromptSubmit: deterministic first-pass router.

Classifies the prompt into a lane with keyword rules and injects a short routing hint as
additionalContext. Claude makes the final call; this just makes the right lane the default
and names the skills/agents so nothing is forgotten. Never blocks. Exits 0.
"""
from __future__ import annotations

import json
import re
import sys

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _common import read_input

LANES = [
    ("data", r"\b(databricks|spark|pyspark|delta|unity catalog|adf|data factory|adls|dbt|snowflake|redshift|glue|airflow|sql|etl|elt|pipeline|lakehouse|medallion|partition|z-?order|warehouse|dataset|schema|ddl|dag)\b",
     "databricks-lakehouse → build pipeline → spark-tune-loop if perf → data-architect agent review"),
    ("media", r"\b(short|shorts|reel|tiktok|video|caption|remotion|animation|voiceover|thumbnail)\b",
     "creative-divergence for the script → shorts-studio skills (local Remotion) → render → review frames"),
    ("design", r"\b(ui|ux|landing|page|poster|flyer|mockup|design|diagram|slide|deck|logo|palette|font|layout|css|tailwind|component|react|next\.?js|vite|shadcn|website|web ?app|frontend)\b",
     "creative-divergence first → app UI: frontend-design then impeccable | marketing/landing: hallmark | existing ugly screen: unslop → ui-ux-pro-max tokens → diagram-design for diagrams → web-stack for component libs"),
    ("research", r"\b(compare|research|investigate|best|which|vs\.?|versus|market|price|cost|review|trend|latest|news|options?|recommend)\b",
     "last30days for recent → WebFetch primary sources → researcher agent → cite every claim → humanizer if prose to send"),
    ("ops", r"\b(install|setup|set up|configure|config|plugin|skill|hook|mcp|environment|env|path|node|python version|upgrade|doctor)\b",
     "setup-doctor → change → setup-doctor again → knowledge-sync"),
    ("build", r"\b(build|create|implement|add|feature|refactor|fix|bug|test|script|api|endpoint|function|class|module|service|app|cli)\b",
     "egm design+cold review (skip if tiny) → superpowers plan→worktree→TDD → ponytail on every edit → verifier agent → knowledge-sync"),
]

SKIP = re.compile(r"^\s*/(task|retro|evolve|setup-doctor|project-onboard|knowledge-sync|truth-check)\b")


def classify(prompt: str) -> tuple[str, str]:
    p = prompt.lower()
    scores = []
    for lane, rx, plan in LANES:
        hits = len(re.findall(rx, p))
        if hits:
            scores.append((hits, lane, plan))
    if not scores:
        return "quick", "do it → truth-check any factual claim → done"
    scores.sort(reverse=True)
    hits, lane, plan = scores[0]
    # Short prompts with one weak hit stay quick.
    if hits == 1 and len(p.split()) < 8 and lane in ("research", "build"):
        return "quick", "do it → truth-check any factual claim → done"
    return lane, plan


def main() -> None:
    d = read_input()
    prompt = str(d.get("prompt", ""))
    if not prompt.strip() or SKIP.match(prompt):
        sys.exit(0)
    lane, plan = classify(prompt)
    hint = (f"[claude-os router] suggested lane: {lane}. pipeline: {plan}. "
            "Confirm or override in your first line as `Lane: … · Skills: … · Verify: …`. "
            "Truth Protocol applies: verify before asserting; tag claims.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": hint}}))
    sys.exit(0)


if __name__ == "__main__":
    main()
