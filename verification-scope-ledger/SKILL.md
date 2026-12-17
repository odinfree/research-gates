---
name: verification-scope-ledger
description: "Keep every claim honest across parallel lanes. Tag every number with (instrument, scope, branch, status in {mechanised, written, executed, static}). Separate correctness from cost. Name the single weakest link up front. Apply a scope-decay rule that propagates SUSPENDED or MODELLED flags at once whenever a bug, caveat or unverified rate assumption surfaces. Disclose human-review status plainly. Validate with `../tools/scope_audit.py`."
---

# Verification scope ledger

Never let a static estimate pass as a measurement, a partial kernel pass as a whole system, or a withdrawn preliminary number poison downstream lanes.

## Steps

1. Four mandatory columns on every number. Every claim in a note, report or relay must carry
   - `instrument`. Official evaluator, own counter, static code count, formal proof kernel, written proof, finite test set, independent reimplementation.
   - `scope`. Exact component versus whole system, input set, seed or sample count, parameter range.
   - `branch`. The exact code path that executed (`general` versus `shortcut`, `long-interval` versus `short-interval`, `reduced parameters` versus `full`).
   - `status`, strictly one of four. `mechanised` (kernel-replayed, standard axioms, open hypotheses listed), `written` (paper or hand proof only), `executed` (actually ran, reduced parameters flagged), `static` (counted or plugged into a formula, never placed in a measured table).
2. Decouple correctness from cost. Passing a checker is correctness. A static count is not an executed count. An executed count on one block is not a whole-system result. Separate rows always. In the source, "Lean proves correctness and the weighted count; bit time and space stay in the paper".
3. Scope-decay rule (against contagion).
   - Never promote a provisional or preliminary label into a sealed verdict. A lane's "preliminary" or "optimistic" estimate is not evidence for a drop or go call.
   - Immediate suspension propagation. The moment a bug (a wrong comparator input) or a scope caveat (the spec allows lossless padding; a cost figure is a modelled rate on a measured count) is found, mark the source entry `SUSPENDED` or `MODELLED` and suspend every downstream verdict that depended on it. `scope_audit.py` enforces this.
   - Separate measured fact from conditional model. Write "the iteration count is MEASURED; the time is MODELLED at an assumed 1 to 1.5 units per bit". Never let a modelled rate travel as a measured price.
4. Put the scope sentence next to the number, not in a footnote. In the source, "this test checks only the interval expansion" and "this verifies a single bilinear sum, it gives no basis for estimating a full computation". Record every interrupted or out-of-memory run as excluded and rerun it cleanly.
5. Name the single weakest link and the shortest reading path. State the riskiest step up front (one lemma, one guard, one example) and separate conditional corollaries from core claims.
6. Disclose human-review status plainly. Answer from the ledger, never from effort spent. "None yet; machine-checked only" is a valid answer when true, and in the source it was the answer entered on the submission form.

## Gate

```sh
# Enforces the four columns, no static-in-measured, no partial-as-whole,
# no dependence on SUSPENDED entries, and a present human_review_status:
python3 ../tools/scope_audit.py ledger.json
```

## Common failure modes

- Evidence laundering across relays. Lane A labels a sweep "preliminary", lane B builds a drop verdict on it, lane C seals it. `depends_on` plus `suspended: true` breaks the chain.
- Unscoping a conditional drop. Claiming a route is "unconditionally dead" when only two of three allowed policies were tested. Volunteer the narrower scope at once.
- Hidden unit mismatch. Quoting a reduced-parameter 256-bit example or a single-block static count next to whole-system evaluator numbers.

## Verdict

- `ESTABLISHED`. `scope_audit.py` exits 0, the claim wording matches the scope column, a non-vacuous negative control exists for its instrument.
- `OVERSTATED`. The wording exceeds the scope column. Rewrite the wording, never inflate the ledger.
- `SUSPENDED`. An upstream bug or unverified assumption surfaced. Freeze dependent verdicts until re-measured.

## What this is not for

Deciding whether a result is good. The ledger records what was checked and how; `baseline-before-claim` and `leading-constant-ledger` judge value.

Provenance is in [DIGEST.md](../DIGEST.md) (transcripts 01 to 03 scope sentences, the transcripts' README four-evidence rule, weakest-link and review disclosures).
