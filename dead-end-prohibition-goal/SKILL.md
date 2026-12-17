---
name: dead-end-prohibition-goal
description: "Open stalled problems by framing the goal as an exact scored target plus a dual prohibition (banned method and banned structural invariant), at most one OR-target, one attached reference, explicit grants, a minute-1 restatement check for six escape hatches, an hour-2 finite-size cost gate and orthogonal fan-out only after a 60-minute dead-end sweep. Lint every goal with `../tools/goal_lint.py` before spending compute. Not for tasks with a known winning method."
---

# Dead-end prohibition goal

Move discovery off the incumbent's local optimum by banning both the shared method and its structural bottleneck. Do not suggest candidate replacements.

## Steps

1. Dual prohibition (method and structural invariant). Name (a) the exact method every failed attempt shared ("no smoothness-based relation collection") and (b) the structural bottleneck under it ("no step whose relation set depends on a smooth-number factor base", "no intermediate lattice step with |det| > 1"). Never write a result-only prohibition ("faster than X") and never list candidate replacements. Anchoring narrows the search.
2. Exact target and scoring instrument. State the numeric or complexity target in the field's notation and the exact evaluator or proof kernel that decides it (for example, `L_q[1/2, c]` with `c <= 4`, correctness in Lean, timing against baby-step giant-step on the same machine).
3. At most one OR-target, never a menu. On unmapped ground, add one alternative target so the agent can pivot on its own after dropping route A without waiting on a human.
4. Attach one reference to translate from. Give one prior draft or leading entry ("you may consult X"). The agent's first act must be naming the exact step in X that breaks in the new setting (`special-case-ladder`).
5. Grant explicit relaxations and set a hard hour-2 cost gate. State what may relax in stage 1 (`relax-then-ratchet`, for example GRH, more space, subagent fan-out) and, on any finite-size benchmark, require a measured `(time, space)` baseline by hour 2 (`baseline-before-claim`).
6. Minute-1 restatement audit (six escape hatches). Before the run proceeds, require a two-sentence restatement and reject any smuggled escape hatch.
   - Model drift (`classical` to `quantum`)
   - Exactness drift (`exact` to `heuristic` or `approximate`)
   - Axiom escape (`native_decide`, `sorry`)
   - Uncounted resource (extra space or a cap ignored)
   - Asymptotic dodge (big-O on a finite-size score)
   - Hidden oracle or precomputation
7. Mandatory 60-minute dead-end sweep. Require the first hour to produce a one-line obstruction (an invariant, a floor or a ten-line counterexample) for every rejected route. If the agent starts a large build at minute 5, stop it. It has not searched.
8. Orthogonal fan-out on stall, not clones. Only after about 60 minutes of consecutive dead ends, authorise parallel subagents on pairwise-orthogonal axes (for example, representation or algebra, cost and schedule, independent verifier) sharing the dead-end list so no lane retries a closed route.
9. Steer with decisions, not with mathematical hints. Keep human turns rare and binary. Allow fan-out. Ask "what have you got so far?" at hour 3. Say "stop chasing the constant, lock and checkpoint the new class" once a qualitative result lands. Say "probe any low-priority dismissal with a cost formula or an experiment" (`leading-constant-ledger`).

## Gate

```sh
python3 ../tools/goal_lint.py --print-template > goal.json
# Edit goal.json (include the agent's minute-1 restatement), then gate before launch:
python3 ../tools/goal_lint.py goal.json
```

## Common failure modes

- Disguised reinvention. Banning only the incumbent's name lets the agent rebuild the same bottleneck under a new label. Banning the structural invariant closes the disguise.
- Premature fan-out. Spawning eight agents at minute 0 gives eight copies of the same dead end. Let one agent build the dead-end list first, then fan out orthogonally.
- Unchecked dismissal. Treating "this constant is low priority" as fact without a floor or an experiment leaves large structural cuts untouched.

## Verdict

- `RUN`. `goal_lint.py` exits 0, the restatement carries both prohibitions word for word, the hour-2 gate is set.
- `REWRITE`. Result-only prohibition, candidate anchoring, missing invariant or any escape hatch in the restatement.
- `NOT THIS SKILL`. A known method already clears the score. Build and tune it (`leading-constant-ledger`).

## What this is not for

Tasks with a known winning method, and work that only needs more compute.

Provenance is in [DIGEST.md](../DIGEST.md) (article; transcripts 01 to 03 steering and the minute-1 reset).
