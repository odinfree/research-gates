---
name: standalone-spec-audit
description: "Audit any large proof, certificate or build across three decoupled layers. (1) Correctness under standard axioms or rules only. (2) Resource or cost bounds proved apart from termination in a fixed machine or gate model. (3) A short readable standalone specification whose export is the exact byte prefix of the full export. Plus an automated transitive dependency scan that bans forbidden definitions, shortcuts and hidden environment dials. Scan dependencies with `../tools/scope_audit.py --dep-scan`."
---

# Standalone spec audit

Do not trust a 10,000-theorem proof or a billion-operation build because it compiled and passed. Decouple what it proves, what it costs and what it secretly depends on.

## Steps

1. Layer 1, correctness under standard rules only.
   - Formal proofs. The entry point returns a valid answer on all valid inputs. `#print axioms` lists only standard axioms (`propext`, `Classical.choice`, `Quot.sound`). No `sorry`, no custom axiom, no `native_decide` on the executable path.
   - Builds and circuits. The exactness verdict comes from the official evaluator plus an independent simulator. Zero value, phase, scratch and leak errors, with the resource maxima measured, not assumed.
2. Layer 2, resources, strictly decoupled from termination and correctness.
   - Formal proofs. Bound every loop count and intermediate bit length in a fixed machine model (reading raw input bits with no oracle separators). Express exponentiation and gcd counts in bit length, never in value. Fix the exponent before the input. In the source, "Lean has proved the algorithm returns the correct result; we still need a separate proof that it uses polynomial resources, to avoid mistaking termination for polynomial running time".
   - Builds. Measure executed counts, static counts, peak width, wall time and compressed archive size separately from correctness.
3. Layer 3, a standalone specification of about 100 lines with a byte-prefix check.
   - Formal proofs. Write the whole problem statement in about 100 lines using only base-library types (bits, tape cells, group axioms). Prove equivalence to the main theorem, step counts included. Export it alone and verify that the standalone export is the exact byte prefix of the full export (`../tools/checkpoint_gate.py compare-builds` on the prefix). In the source, the first 26,989,268 bytes. Price any input-representation conversion explicitly.
   - Builds. Write a one-page plain interface and boundary spec (exact input and output ranges, ownership of scratch ranges, checksums of protected tables).
4. Automated transitive dependency audit. Scan the executable path and the source tree against an explicit forbidden list, whitelisting legitimate exceptions by `FILE:PATTERN`.
   - Formal and mathematical work. A brute-force reference, an exhaustive fallback, the banned method (smooth numbers, factorisation, order finding), non-constructive existence, uncertified rounding. In the source, 27 forbidden definitions were traced, and `minFac` was allowed only in the primality test for auxiliary primes.
   - Builds. Environment-variable dials in production paths, hidden oracles or precomputation outside the rules, uncounted scratch, overlapping ownership ranges, touched protected tables.
5. Emit three separate rows in `verification-scope-ledger`. Never collapse layers 1, 2 and 3 into one checkmark.

## Gate

```sh
# Forbidden-dependency and hygiene scan (exit 0 = CLEAN, exit 1 = FORBIDDEN_DEP):
python3 ../tools/scope_audit.py --dep-scan src/ \
  --forbid '\bsorry\b' --forbid '\bnative_decide\b' --forbid 'env::var' \
  --allow 'allowed_prim\.rs:minFac'
```

## Common failure modes

- Termination-as-complexity fallacy. Proving that a Lean solver terminates and returns `x` does not bound a hidden `2^n` loop. Layer 2 must exist on its own.
- Definition smuggling. A 949-module proof whose top-level theorem hides a weakened internal definition. Only a short base-library standalone spec with a prefix check catches it in minutes.
- Silent environment dials or comment drift. Grep-based gates count `env::var` even in comments and test helpers. Run `--dep-scan` before handoff.

## Verdict

- `AUDITED`. Layers 1, 2 and 3 and `--dep-scan` all pass.
- `CORRECT_ONLY`. Layer 1 passes, layer 2 missing. Report strictly as correctness, not as cost or complexity.
- `UNREADABLE / FORBIDDEN_DEP`. Standalone spec missing, or a non-whitelisted forbidden symbol is reached. Block release.

## What this is not for

Small artefacts that a reviewer can read whole. Read them instead.

Provenance is in [DIGEST.md](../DIGEST.md) (transcript 02 +03:39, +05:30 and +07:04, three layers and the 26,989,268-byte prefix; transcript 01 +19:34, 27 forbidden definitions).
