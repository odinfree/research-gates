---
name: baseline-before-claim
description: "Run an hour-2 cold check before anything is called progress. Measure the candidate and the simplest working baseline on the same machine, inputs and evaluator. Report paired metrics (time and space) and keep static and executed counts apart. Break cost down by step. Compute full-size static counts without running. Name the branch that ran. Classify in one plain sentence inside the artefact. Audit with `../tools/scope_audit.py`."
---

# Baseline before claim

Correctness is not progress. On any scored finite-size problem, run the cold baseline comparison by hour 2, not hour 16.

## Steps

1. Name the real baseline. The simplest working solver or the current public leader (baby-step giant-step or Pollard rho for a discrete log; the current `main` branch for a build; the current leader's entry on the same evaluator release for a benchmark).
2. Report paired metrics and keep static apart from executed. Always report pairs, `(time, space)` or `(constant, exponent)` or `(peak width, operation count)`. When dynamic or conditional steps exist (early-exit loops, data-dependent branches), report static and executed counts in separate columns. Never let one stand in for the other.
3. Same machine, inputs, seeds and evaluator. Run candidate and baseline on the same host and CPU pin, the same input batch and seeds, the same evaluator release. Separate setup (order finding, precomputation) from per-call work.
4. Step-by-step cost breakdown (sums to about 100 percent). Break runtime or operation count down by component (for example, lattice summation 93 percent). This shows at once whether the gap is the core idea or one kernel.
5. Static full-size extrapolation, quarantined. If the full size cannot run yet, count worst-case loop iterations or gate formulas from the code, label the column `STATIC COUNT, NOT RUN` and never place it in a measured table.
6. Name the branch that executed. Small inputs often take a fast fallback (direct search below a bit-length threshold, a lookup table for small parameters). Put shortcut and general branches in separate columns.
7. Hour-2 stop rule and one-line classification. By hour 2 on a scored benchmark, write one plain verdict into the artefact, not only into chat.
   - Beats the baseline on the whole workload on the scored metric. `PROGRESS`
   - Loses on the whole, beats on one component, with a clear slope toward the certified floor. `COMPONENT_WIN / KEEP`
   - Correct but more than 10x off with no structural lever in `leading-constant-ledger`. `THEORETICAL / DROP FOR LEADERBOARD`

## Gate

```sh
# Every 'progress' claim needs same_machine=true, same_inputs=true, paired metrics,
# and no static estimate in a measured table:
python3 ../tools/scope_audit.py ledger.json
```

## Common failure modes

- Hour-16 shock. Sixteen hours spent perfecting 235 proof modules before discovering a 7.8 x 10^8 slowdown (468 s against 0.6 microseconds for baby-step giant-step) that an hour-2 check would have shown at once.
- Apples-to-oranges comparison. Comparing a static count of one component against an executed total of another corrupts every downstream stop line.
- Premature drop of a clean-sheet design. On a new architecture, do not judge an unoptimised first build on its raw total alone. Check the step breakdown (the `leading-constant-ledger` floor gap) before dropping it.

## Verdict

- `PROGRESS`. Beats the baseline on the whole, on the scored metric, same machine, same inputs, paired metrics.
- `THEORETICAL`. Correct but uncompetitive at runnable sizes. Label it so and keep it only if the idea is new.
- `UNMEASURED`. No paired baseline run yet. May not be cited as a win.

## What this is not for

Correctness checks, proofs without a scored metric and work where no baseline exists yet. Use `verification-scope-ledger` for those.

Provenance is in [DIGEST.md](../DIGEST.md) (transcript 01 +16:24 baseline hinge; transcript 03 paired time-space tables).
