---
name: spark-tune-loop
description: Fixed-budget experiment loop for Spark/Databricks/SQL performance and cost. Change one thing, run a bounded test, keep or discard on one metric, repeat, with every trial logged. Use when a job is slow, expensive, or skewed, or when asked to optimise a query or pipeline.
argument-hint: <job or query> [metric] [budget per trial]
---

# spark-tune-loop

Target: $ARGUMENTS. Pattern borrowed from autonomous research loops: one change per trial,
a fixed budget, a single metric, keep-or-revert, a log you can read later.

## Setup (once)
1. **Baseline**: run the job/query as-is on a fixed sample (same data, same cluster).
   Record: wall time, shuffle read/write, spill, input files, DBUs or cost, output row count
   and a checksum (e.g. `SUM(hash(*))`) to prove results are unchanged.
2. **Metric**: pick ONE primary (usually wall time at fixed cost, or cost at fixed SLA) and
   name the guardrails (output checksum identical; peak memory under X).
3. **Budget**: max minutes per trial and max trials (default 10). Write all of this to
   `docs/tuning/<job>-<date>.md` before trial 1.

## Loop (each trial)
1. Hypothesis in one line (why this change should move the metric).
2. One change only. Candidate ladder, cheapest first:
   - read fewer bytes: column pruning, predicate pushdown, partition filter, file pruning
   - fix layout: file sizes / OPTIMIZE / liquid clustering / Z-order on the join or filter key
   - join strategy: broadcast small side, AQE skew hints, salting a hot key
   - shuffle: `spark.sql.shuffle.partitions` sized to data, coalesce before write
   - caching only when reused in the same job
   - cluster: fewer bigger nodes vs more small; photon; spot
   - rewrite: window → aggregate, UDF → built-in, Python UDF → pandas/Arrow UDF
3. Run within budget. Capture the same measurements as baseline + `EXPLAIN FORMATTED`.
4. Decide: keep if metric improved ≥ 5% AND guardrails hold; else revert. Log the row:
   `trial · change · metric before→after · guardrails · keep/revert · note`.
5. Stop when: three consecutive reverts, budget exhausted, or target met.

## Finish
- Summary table of trials, final config/diff, cost impact, and what was NOT tried.
- **data-architect** agent reviews the final change. **verifier** checks checksum equality.
- `knowledge-sync` so the runbook records the new settings and the reasoning.

Rules: never tune on production data without an explicit OK; never claim a speedup you did
not measure in this session; keep the checksum test, always.
