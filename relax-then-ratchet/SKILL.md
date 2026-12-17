---
name: relax-then-ratchet
description: "Decouple mechanism discovery from tight secondary budgets. Prove the mechanism exact under explicitly granted relaxations, checkpoint and tag it as an immutable regression anchor, verify that the next constraint actually binds the score (no hidden external floor), sweep partial ratchets before all-or-nothing tightening, price every trade with exact break-even arithmetic, and strip grants before release. Check floors and sweeps with `../tools/cost_ledger.py`."
---

# Relax, then ratchet

Never fight mechanism discovery and tight resource packing in the same pass. First show that the new mechanism exists under explicit relaxations. Then ratchet one binding constraint at a time.

## Steps

1. Split primary from secondary constraints. Primary is non-negotiable truth (exact answer, deterministic, no forbidden method). Secondary is a budget or an assumption that may give in stage 1 (an unproved hypothesis such as GRH, more space, a looser constant, a wider width).
2. Grant relaxations explicitly. Write the grants into the goal ("stage 1 may assume GRH", "stage 1 may use exponential space"). An implicit relaxation is a bug. An explicit relaxation is a tracked stage.
3. Stage 1 is mechanism plus exact verification only. Stop the moment the relaxed mechanism passes `verification-scope-ledger` and `negative-control-suite`. Do not polish constants in stage 1.
4. Hard checkpoint before ratcheting. Run `checkpoint-before-pivot` (`../tools/checkpoint_gate.py`) and tag stage 1. It stays frozen as the differential oracle and regression anchor.
5. Hidden-floor check before tightening. Before ratcheting a component constraint `c`, verify that the score depends on it, using `../tools/cost_ledger.py` (`mode: "exchange"`). On a product score `peak(Q) * sum(T)`, if another component pins the peak at or above the one you are narrowing, narrowing buys zero score while paying real cost. Stop and target the true binder.
6. Partial-ratchet sweep, not all-or-nothing. When tightening a budget, sweep partial steps (`dQ = 1, 2, 4, 8, ...`) with `../tools/cost_ledger.py` (`mode: "sweep"`).
   - Nonlinear curves often have a profitable partial optimum (a step of 12 wins while a step of 26 loses).
   - Conversely, if the first step already exceeds the break-even `T_total / Q_new` and the marginal cost rises, close the axis by exhaustion in minutes instead of days.
7. Price trades on the score, not on sub-metrics. On a product score, a cost regression can be a score win when the peak drops enough, and a cost win can be a score loss when the peak grows. Accept or reject every trade in one line using the exact break-even `dT_budget = (dQ / Q_new) * T_total`. Example from the source, a polynomial-space variant was accepted at a worse constant (`2 sqrt(6)` instead of `sqrt(6)`) because space was the constraint being ratcheted.
8. Strip every grant before release. Test whether each stage-1 grant is still used. Remove unused grants (in the source, the GRH grant was never used and the dependence was removed). Any surviving grant must appear in the result's title and hypotheses.

## Gate

```sh
# Hidden floor + exact product break-even before building a narrow variant:
python3 ../tools/cost_ledger.py exchange_spec.json
# Sweep dQ = 1, 2, 4, ... to find a partial optimum or close the axis by exhaustion:
python3 ../tools/cost_ledger.py sweep_spec.json
```

## Common failure modes

- Narrowing a non-binding component. Shrinking one component's peak while another component still sets the maximum pays cost for no score.
- Optimising a sub-metric when scored on a product. Rejecting a large score win because its raw cost went up while its peak dropped.
- Silent dual tightening. Asking for tighter space and a tighter constant at the same time stalls the agent. Decide the acceptable trade in one line.

## Verdict

- `RATCHET`. Stage 1 checkpointed, the target constraint binds the score, the next step is priced positive.
- `ACCEPT_TRADE`. The ratchet costs a secondary metric within the exact break-even. Logged in `leading-constant-ledger`.
- `AXIS_CLOSED`. The sweep shows a negative margin from step 1 with rising marginal cost. Pivot axis.
- `DONE`. All grants removed or declared in the theorem or bundle statement.

## What this is not for

Problems where the constraints are already met, and problems with a single constraint and nothing to relax.

Provenance is in [DIGEST.md](../DIGEST.md) (transcripts 01 to 03, GRH grant and removal, polynomial-space ratchet and constant acceptance).
