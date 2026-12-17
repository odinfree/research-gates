---
name: negative-control-suite
description: "Turn passive green tests into a bug-finding suite on four mandatory axes. (1) A paired failing mutant for every verifier and precondition (lowered precision, flipped table entry, too few interpolation nodes). (2) First-degeneracy and structured or skew stress (rank-4 sign flips, 128-way ties, carry wrap, boundary values). (3) Measured shortcut thresholds with general-branch tests strictly above them. (4) Per-input XOR redistribution diffs and fail-closed oracles. Audit non-vacuity with `../tools/scope_audit.py`."
---

# Negative-control suite

A green test suite that has never caught a deliberate bug proves nothing. Build four axes so that a silent leak, a shortcut mirage, a skew blowup or an error redistribution is caught on day one.

## Steps (four axes)

1. Axis 1, verifier and precondition mutants (non-vacuity). List every critical precondition and every verifier or checker. Pair each with the cheapest deliberate mutant that must fail on the same batch.
   - Numeric or proof work. Lower the precision, flip one table entry, use too few interpolation nodes, pass a target outside the subgroup, set the carry-separation parameter to 1. The checker must reject.
   - Circuits or reversible arithmetic. Drop one uncomputation step, flip one bit, leave one scratch register dirty, break one guard width. The verifier must reject with a non-zero leak count.
   - Keep every mutant in the suite permanently. A one-off chat run is folklore. A permanent test is evidence.
2. Axis 2, first degeneracy and structured or skew adversaries. Uniform random samples do not reach adversarial corners. Test both.
   - First degeneracy. Find the exact rank, dimension, arity or width where a new pathology first appears (a sign ambiguity invisible at rank 1 and 2 and caught by an 80-branch rank-4 suite; 128-way closest-vector ties; carry wrap at the exact guard width; `r` in `{0, 1}` and empty blocks).
   - Structured or skew inputs. Skewed lattice bases, `0 / 1 / p-1` boundaries, all-ones and all-zeros masks, repeated roots, composite moduli with repeated prime factors, and the scoring tail quantile. Never trust random-mean tests alone.
3. Axis 3, shortcut-threshold separation. Measure or prove the exact threshold below which a fast or fallback branch runs (direct search below 58 bits; a lookup table for small parameters; small-`n` dispatch). Run general-branch stress strictly above the threshold and tag every test with the branch it exercised.
4. Axis 4, per-input XOR redistribution diff and fail-closed oracles.
   - Never compare net failure counts alone. A net delta of +6 (96 to 102) can hide 25 fixed and 31 newly broken inputs (XOR = 56). Always report per-input `(fixed, newly_broken, xor_total)`, split by failure kind.
   - Fail-closed oracles. Interval, ball and float checks abort on ambiguity. Never round to nearest. Track precision escalations explicitly (in the source, 16 of 869 integrals needed 1,280 bits).
5. Same-day review harvesting. Every edge case raised by an audit or review (vanishing derivative at the origin, points of order two, repeated roots, a base generating a proper subfield) becomes a permanent regression test the same day.

## Gate

```sh
# Fails if any verifier has 0 rejected negative controls, an untested general branch,
# or a failure-count comparison without per-input xor_diff_inputs:
python3 ../tools/scope_audit.py ledger.json
```

## Common failure modes

- Vacuous green suite. `10,048/10,048 PASS` when the harness forgot to check one failure kind or tested the wrong configuration. A dropped-step mutant catches this in seconds.
- Random-sample blindness. Measuring a 100,000-sample random quantile and still missing a structured blowup. The tail quantile does not subsume structured enumeration.
- Net-count mirage. Mistaking failure redistribution (XOR = 56) for steady behaviour.

## Verdict

- `COVERED`. Every verifier and precondition has a permanent rejected mutant, the general branch is tested above the shortcut threshold, skew and degeneracy stress is active, XOR diffs are logged.
- `VACUOUS`. 0 failing controls, or all tests ran inside a shortcut branch. The green suite is worthless until fixed.
- `OPEN`. A precondition has no cheap violation. Record it in `verification-scope-ledger` and supply a proof.

## What this is not for

Choosing what to build. This skill checks that the verifier can fail; it does not judge whether the result is good.

Provenance is in [DIGEST.md](../DIGEST.md) (transcripts 01 and 03, precision refusal, carry separation = 1, rank-4 sign ambiguity, 58-bit threshold, out-of-subgroup targets).
