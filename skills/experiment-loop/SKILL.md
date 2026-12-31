---
name: experiment-loop
description: Generic improve-by-measurement loop (autoresearch pattern) for anything with a score — code performance, retrieval recall, chunking quality, classification accuracy, page speed, cost. One change per trial, fixed budget, keep or revert on one metric, every trial logged. Use when asked to optimise, tune, or "make X better" and X is measurable.
argument-hint: <what to improve> <metric> [budget per trial] [max trials]
---

# experiment-loop

Target: $ARGUMENTS

Borrowed from karpathy/autoresearch: the agent edits one thing, runs a fixed-budget
experiment, keeps or discards on a single metric, and loops; the human steers by editing
the instructions, not the code. For Spark/Databricks use `spark-tune-loop` (same loop,
domain ladder included).

## Setup (write `docs/experiments/<slug>-<date>.md` before trial 1)
1. **Metric**: one number, direction, how it is computed (a command). Guardrails that must
   not regress (correctness checksum, test suite, p95 latency, cost cap).
2. **Baseline**: run it three times if noisy; record mean and spread. No baseline, no loop.
3. **Budget**: minutes per trial, max trials (default 10), stop rule (3 reverts in a row).
4. **Candidate ladder**: list 6–10 changes cheapest-first. Examples by domain —
   retrieval: chunk size/overlap → hybrid search → reranker → embedding model;
   classification: prompt → few-shot set → threshold → model;
   web perf: images → bundle split → caching → render path;
   code: algorithmic → I/O batching → caching → parallelism.

## Each trial
hypothesis (1 line) → one change → run within budget → record metric + guardrails →
keep if improved ≥ the threshold you set (default 5%) and guardrails hold, else revert →
log the row. Commit each kept change separately with the metric in the message.

## Finish
Table of trials · final diff · before/after metric · what was NOT tried · residual risk.
**verifier** confirms the final metric by re-running the command. `knowledge-sync`.

Rules: never report a gain you did not measure in this session; never loosen a guardrail
to make a trial pass; stop and ask if the metric itself looks wrong.
