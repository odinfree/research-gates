---
name: special-case-ladder
description: "Approach general hard problems by ordering restrictions from weakest to general with numeric thresholds fixed in advance, running rungs in parallel, injecting solved drafts upward through a mandatory three-way transfer audit (carries over, intermediate family, blocked), running an obstruction-inversion probe on every blocked object to find weaker shadows, simplifying against the frozen prior version as a differential oracle, and tagging every result with the exact property it relied on."
---

# Special-case ladder

Do not start on the general case cold when richer special cases exist. Solve the weakest rung, extract transferable objects (not proofs) and invert every obstruction that blocks the climb.

## Steps

1. Order rungs from weakest to general with explicit extra structure. For each rung, name in one line the extra property it has that the general case lacks (characteristic 2, then characteristic 3, then a general field; small `n`, then one block, then full width; known order, then arbitrary input).
2. Fix numeric passing thresholds before starting. Every rung gets a binary pass threshold checked by its cheapest exact instrument. "Make it faster" is not a rung.
3. Run rungs in parallel and feed finished drafts upward. Attach rung `k`'s self-contained draft (code, tests and known failures, never raw chat logs) as the reference for rung `k+1` (`dead-end-prohibition-goal`).
4. Mandatory three-way transfer audit before writing code on rung `k+1`. Sort every mechanism in rung `k`'s draft into three buckets.
   - (a) Carries over. Uses only properties shared by rung `k+1`. Port and verify at once.
   - (b) Intermediate family. Survives on a narrower family (characteristic 3, supersingular curves, a fixed modulus). Spin off as a separately labelled result.
   - (c) Blocked by obstruction `O`. Record the exact obstruction in the dead-end ledger so no lane repeats it.
5. Obstruction-inversion probe. For every blocked object, spend 15 minutes testing two escapes before accepting the wall.
   - Weaker shadow. Does a weaker form of the easy property survive on rung `k+1`? (Matrix symmetry to unimodularity `det = +-1`; additive equations in characteristic 2 to additive cubics in characteristic 3.)
   - Representation swap. Does changing the state representation dissolve `O`? (In the source, a bilinear sum that relied on the multiplicative group was replaced by a weight on the curve side, found in elliptic nets.)
6. Carry objects up and expect to replace proofs. Keep the core gadgets (lattice sums, prefix-count reduction, table constructions) and replace the surrounding proof or schedule at each rung.
7. Simplify with the superseded version as a differential oracle. Never delete a working proof or build while simplifying. Cross-check every simplified pass against the frozen prior version on the full test suite plus boundary cases (0 mismatches) before retiring the old version. In the source, two table constructions agreed up to a unit and old and new plane-finding agreed on 5,202 sections.
8. Separate the core result from constant tuning and label every restriction. Ship the shortest proof or build of the core win apart from tuning appendices so a bug in an appendix cannot sink the core. State the exact restriction in sentence 1 ("supersingular, characteristic 2", "n = 64 rung only") and mark the general rung `OPEN` until solved.

## Common failure modes

- Small-rung mirage cliffs. Dispatch cutoffs, shortcut branches (direct search below 58 bits) and fixed-cut laws make narrow rungs look several times cheaper than full width. Audit cutoffs at every rung jump (`negative-control-suite`).
- Over-strong sufficient invariants. Mistaking a sufficient condition on rung `k` (symmetric matrices) for a necessary condition on rung `k+1` drops the winning family too early.
- Label laundering. Quoting a narrow rung's score, or a reduced-parameter 256-bit example, as general security or full-size performance. In the source, the reading guide states that the 256-bit example uses specially chosen parameters.

## Verdict

- `CLIMB`. Rung `k` passed its threshold and at least one object audits as carries over. Inject into rung `k+1`.
- `INVERT`. The main object is blocked, but the probe found a weaker shadow or a representation swap. Test on a toy rung first.
- `BRANCH`. The object survives only on an intermediate family. Spin off a labelled result.
- `STOP`. The general rung is solved. Retire the ladder and run `baseline-before-claim`.

## What this is not for

Problems with no natural special case, and problems where the general case is already within reach.

Provenance is in [DIGEST.md](../DIGEST.md) (article; transcripts 02 and 03, characteristic 2 to 3 to general, the forty-minute transfer audit, three simplification passes).
