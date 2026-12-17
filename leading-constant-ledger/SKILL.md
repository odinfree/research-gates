---
name: leading-constant-ledger
description: "Turn 'can we bring it down?' into exact arithmetic. Decompose the score into named terms in one or two parameters, solve the exact minimum to show whether tuning is exhausted, pair it with a three-column floor ledger (measured, formula, certified floor), rank structural what-if levers and marginal return (gain over budget) under global caps, guard against tail and skew blind spots, confirm the target criterion first, and run it with `../tools/cost_ledger.py`."
---

# Leading-constant ledger

Never tune blindly and never guess which structural cut matters most. Write the exact cost decomposition, show whether tuning is exhausted, expose the gap to the theoretical floor and rank every structural change by marginal return.

## Steps

1. Write the exact formula and cite every term. Decompose the scored quantity (`sum`, `max` or a product such as `space * time`) into named terms in one or two free parameters (`c`, window width `W`, stride `S`). Cite each term's source (measurement, evaluator definition, proof lemma). Example from the source, time constant = auxiliary primes and frequencies `4/c` + digit windows `c` + reduction and enumeration `c/2`.
2. Solve the exact minimum (`optimize`). Run `../tools/cost_ledger.py` to find `(c_opt, value_opt)`. If the current `c` differs from `c_opt`, move there first (free gain). If `c` is already at `c_opt`, declare parameter tuning exhausted and stop micro-tuning.
3. Build the three-column floor ledger (measured, formula, certified floor).
   - `measured - formula` is implementation waste, fixable by engineering.
   - `formula - certified floor` is structural headroom, fixable by an algorithm or representation change.
   - `formula` close to `floor` is a certified wall. Stop pushing this component and pivot.
4. Rank structural what-if levers, marked `ASSUMPTION_UNPROVED`. One row per structural change in one sentence. Which term changes, to what, the new optimal value and the exact stop line (the most the new mechanism may cost while still beating the incumbent). Example from the source, `2 sqrt(10)` to `2 sqrt(6)` to `2 sqrt(2)` to `sqrt(6)`, each change reported as the constant it bought.
5. Rank levers by marginal return under global caps (`knapsack`). When a secondary budget binds (evaluation seconds, operation count, archive bytes, memory), rank every lever by `gain / budget cost`. Spend the budget top-down and cut low-return items.
6. Probe finite-size slack and tail or skew adversaries. Measure upper-bound ratios across at least four sizes and at the scoring tail, plus structured inputs (boundary cases, skewed bases). Never price a width or a guard from a mean or from uniform random samples alone. Example from the source, a shell-weight table measured at about `0.08 B^2` at four sizes, with the note that a finite sample cannot prove a limitation.
7. Confirm the target criterion before chasing it, then choose constant versus architecture. Check "if term X drops to Y, the score hits target Z" with the cheapest exact instrument first (in the source, a Lean check of the criterion). Then issue an explicit decision, constant cut or exponent and architecture pivot, with the reason in one sentence.

## Gate

```sh
# 1. Parametric optimum, three-column floor gap and structural what-if table:
python3 ../tools/cost_ledger.py optimize_spec.json
# 2. Product-score exchange, hidden floors and exact stop line:
python3 ../tools/cost_ledger.py exchange_spec.json
# 3. Rank levers by marginal return under a budget cap:
python3 ../tools/cost_ledger.py knapsack_spec.json
```

## Common failure modes

- Tuning at a flat minimum. Days spent sweeping `c` when `C(c) = max(6/c + 3c/4, 12/c)` is already minimal at `c = sqrt(8)`.
- Mean-pricing a tail-bound width. Using a random-sample mean when the scoring tail and a skewed input are far larger.
- Basis drift across lanes. Two lanes pricing stop lines against different baseline values invalidate each other's verdicts. Pin one frozen ledger hash in every brief.

## Verdict

- `TUNE`. The current build is off `c_opt` by more than noise. Move to `c_opt` first.
- `CHANGE`. At `c_opt`, `formula > floor`, and the top what-if or return lever clears the stop line. Build the top row.
- `PIVOT`. No structural row clears the target, or `formula` is at the `floor`. Change architecture or exponent, or close the axis.

## What this is not for

Problems without a scored quantity, and work that has not yet passed `baseline-before-claim`.

Provenance is in [DIGEST.md](../DIGEST.md) (transcripts 01 and 03, `C(c) = max(6/c + 3c/4, 12/c)`, what-if table, four-size probe, Lean criterion).
