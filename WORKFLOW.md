# Workflow

Ten skills and four gates for hard, scored problems (cryptanalysis, formal proofs, algorithm engineering, benchmark optimisation). The loop keeps work off the incumbent's dead ends, keeps compute off non-binding constraints and keeps vacuous claims out of the record.

## Triage

| Situation | Skill | Command |
|---|---|---|
| Starting a stalled or open problem | [dead-end-prohibition-goal](dead-end-prohibition-goal/SKILL.md) | `python3 tools/goal_lint.py goal.json` |
| Full constraints keep returning the incumbent | [relax-then-ratchet](relax-then-ratchet/SKILL.md) | `python3 tools/cost_ledger.py exchange.json` |
| Special case looks solvable; general case looks impossible | [special-case-ladder](special-case-ladder/SKILL.md) | Three-way transfer audit and 15-minute obstruction inversion |
| Hour 2 reached, or someone says "it works" | [baseline-before-claim](baseline-before-claim/SKILL.md) | `python3 tools/scope_audit.py ledger.json` |
| Test suite is green, but what would it catch? | [negative-control-suite](negative-control-suite/SKILL.md) | Inject one mutant per verifier, then `scope_audit.py` |
| Proof or artefact too big to read by eye | [standalone-spec-audit](standalone-spec-audit/SKILL.md) | `python3 tools/scope_audit.py --dep-scan src/ --forbid ...` |
| Relaying numbers across parallel lanes | [verification-scope-ledger](verification-scope-ledger/SKILL.md) | `python3 tools/scope_audit.py ledger.json` |
| "Can we bring this down?" or picking the next cut | [leading-constant-ledger](leading-constant-ledger/SKILL.md) | `python3 tools/cost_ledger.py optimize.json` or `knapsack.json` |
| About to pivot, ratchet or refactor | [checkpoint-before-pivot](checkpoint-before-pivot/SKILL.md) | `python3 tools/checkpoint_gate.py checkpoint ...` |
| Ready to submit or publish | [clean-clone-release-gate](clean-clone-release-gate/SKILL.md) | `python3 tools/checkpoint_gate.py compare-builds ...` |

## The 13-stage loop

| Stage | Step | Skill | Gate or exit condition |
|---|---|---|---|
| 1. Seed | Write the exact scored target, a dual prohibition (banned method and banned structural invariant), at most one OR-target, one reference and the grants. Check the minute-1 restatement for all six escape hatches. | [dead-end-prohibition-goal](dead-end-prohibition-goal/SKILL.md) | `tools/goal_lint.py goal.json` prints `RUN` (exit 0). |
| 2. Relax | Split primary constraints (truth) from secondary ones (budget, assumptions). Grant explicit stage-1 relaxations so mechanism discovery is not crowded out by packing. | [relax-then-ratchet](relax-then-ratchet/SKILL.md) | Primary and secondary lists written into the goal. |
| 3. Ladder | Order restrictions from weakest to general, fix numeric thresholds first, run rungs in parallel. | [special-case-ladder](special-case-ladder/SKILL.md) | Rung table with the extra property and the threshold per rung. |
| 4. Sweep and fan out | Spend the first 60 minutes building a dead-end list (one obstruction per rejected route). Only on a stall, fan out across orthogonal axes, never clones. | [dead-end-prohibition-goal](dead-end-prohibition-goal/SKILL.md) | Dead-end list logged; status decision at hour 3. |
| 5. Hour-2 cost gate | Same machine, same inputs, against the simplest working baseline. Paired metrics (time and space), static and executed counts kept apart, step breakdown, branch named. | [baseline-before-claim](baseline-before-claim/SKILL.md) | Drop or reclassify at once if more than 10x off with no floor headroom. |
| 6. Negative controls | Four axes. One permanent failing mutant per verifier and precondition, first-degeneracy and skew stress, tests above the shortcut threshold, per-input XOR diff, fail-closed oracles. | [negative-control-suite](negative-control-suite/SKILL.md) | `tools/scope_audit.py` prints `ESTABLISHED` (no `VACUOUS` verifier). |
| 7. Three-layer audit | Decouple layer 1 (correctness), layer 2 (resources) and layer 3 (a short standalone spec with a byte-prefix check), plus the forbidden-symbol scan. | [standalone-spec-audit](standalone-spec-audit/SKILL.md) | `tools/scope_audit.py --dep-scan` prints `CLEAN`. |
| 8. Scope ledger | Tag every number with (instrument, scope, branch, status), name the weakest link, propagate `SUSPENDED` or `MODELLED` on any bug or caveat, disclose review status plainly. | [verification-scope-ledger](verification-scope-ledger/SKILL.md) | `tools/scope_audit.py ledger.json` prints `ESTABLISHED`. |
| 9. Checkpoint | Deterministic archive, fresh-directory extract, per-file SHA-256 check, archive cap, immutable git tag, pinned legacy scripts. | [checkpoint-before-pivot](checkpoint-before-pivot/SKILL.md) | `tools/checkpoint_gate.py checkpoint` prints `PIVOT_SAFE`. |
| 10. Inject and invert | Hand the solved rung's draft upward. Run the three-way audit (carries over, intermediate family, blocked) and a 15-minute obstruction inversion on blocked objects. Simplify against the frozen prior oracle. | [special-case-ladder](special-case-ladder/SKILL.md) | Transfer table logged, simplification matches the old version with 0 differences. |
| 11. Bottleneck and return | Solve the parametric optimum, write the three-column floor ledger, the what-if table and the stop line, rank levers by marginal return, choose constant versus architecture. | [leading-constant-ledger](leading-constant-ledger/SKILL.md) | `tools/cost_ledger.py` (`optimize`, `knapsack`) confirms the target criterion first. |
| 12. Ratchet | Check for a hidden external floor, sweep partial steps, tighten one binding constraint at a time, price trades on the score, strip grants before release. | [relax-then-ratchet](relax-then-ratchet/SKILL.md) | `tools/cost_ledger.py` (`exchange`, `sweep`) prints `WIN` or `AXIS_CLOSED`. |
| 13. Clean-clone release | Two builds matched byte for byte (`compare-builds`), independent checkers replayed, fresh anonymous clone rebuilt, links checked (`check-links`), post-upload checksums, historical labels. | [clean-clone-release-gate](clean-clone-release-gate/SKILL.md) | `tools/checkpoint_gate.py` prints `MATCH` and `LINKS_OK`; independent checkers pass. |

Stages 5 to 9 repeat after every claim. Stages 10 to 12 repeat on every rung and ratchet.

## Parallel roles

When fanning out after a 60-minute stall (stage 4), assign four orthogonal roles that share one pinned baseline ledger hash and one dead-end list.

1. Coordinator (synthesiser, not builder). Runs `goal_lint.py`, pins the single frozen baseline ledger so lanes do not price against different bases, routes solved rung drafts upward, enforces stage-9 checkpoints before pivots and issues binary stop or ratchet decisions.
2. Explorer or builder lanes (one per orthogonal representation or rung). Own disjoint files and scratch ranges, run the 60-minute dead-end sweep, the obstruction-inversion probes and the hour-2 prototypes.
3. Cost analyst. Runs `cost_ledger.py` (`optimize`, `exchange`, `sweep`, `knapsack`) to compute stop lines, detect hidden external floors before anyone codes a non-binding variant and rank levers by marginal return.
4. Independent verifier (not an author). Shares no build code with the builders, builds the four-axis negative-control suite, runs `scope_audit.py` and `checkpoint_gate.py`, re-derives every score and digest from the files on disk and suspends dependants at once on any bug.

## Self-check

```sh
python3 verify.py
```

Runs structural checks (ten skills, frontmatter, link integrity) plus positive ground-truth tests and negative controls on all four tools in `tools/`.
