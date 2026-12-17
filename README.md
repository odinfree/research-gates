# research-gates

Workflow skills for AI-assisted research where claims are hard to verify. They were distilled from Kaiyi Zhang's (GitHub `kzoacn`, Tsinghua) public account of driving OpenAI Codex through discrete-logarithm research in December 2026, and from the English transcripts of those sessions. Ten skills cover goal setting, baselines, negative controls, scope ledgers, cost ledgers, checkpoints and release. Four small Python gates check goal statements, cost ledgers, verification-scope ledgers and release checkpoints. Nothing here redistributes his mathematics. The skills capture the method, which is how to steer, falsify, price and verify.

- [WORKFLOW.md](WORKFLOW.md) has a triage table, a 13-stage loop and a four-role split for parallel work.
- [DIGEST.md](DIGEST.md) is the provenance digest of both sources with every unverified mathematical claim labelled.
- `tools/` and [verify.py](verify.py) hold the four gates and the self-check.

## Install

The skills are plain Markdown. To use them as Claude Code skills, copy or symlink each skill folder into `~/.claude/skills/`, for example `ln -s "$PWD/baseline-before-claim" ~/.claude/skills/`. The tools need Python 3.9 or later and no dependencies.

```sh
python3 verify.py                                    # self-check with positive and negative controls
python3 tools/goal_lint.py --print-template          # print a goal spec template
python3 tools/checkpoint_gate.py check-links .       # check all local Markdown links
```

## Skills

| Skill | Core method and gate | Example |
|---|---|---|
| [dead-end-prohibition-goal](dead-end-prohibition-goal/SKILL.md) | Dual prohibition (banned method and banned structural invariant), at most one OR-target, minute-1 restatement audit for six escape hatches, 60-minute dead-end sweep, orthogonal fan-out, hour-2 cost gate (`tools/goal_lint.py`). | Ask for a discrete-log algorithm that uses no smoothness-based relation collection and no smooth-number factor base, with a timed baseline by hour 2. |
| [relax-then-ratchet](relax-then-ratchet/SKILL.md) | Mechanism first under explicit grants, immutable anchor tag, hidden-floor binding check, partial-ratchet sweep, exact break-even on the score (`tools/cost_ledger.py`). | Allow GRH in stage 1, tag the result, then remove the assumption and tighten space one constraint at a time. |
| [special-case-ladder](special-case-ladder/SKILL.md) | Rungs from weakest to general with thresholds fixed first, parallel climb, three-way transfer audit, 15-minute obstruction-inversion probe, frozen prior version as differential oracle, labelled restrictions. | Characteristic 2, then characteristic 3, then a general field; the new proof is checked against the old one on 5,202 sections before the old one is retired. |
| [baseline-before-claim](baseline-before-claim/SKILL.md) | Hour-2 cold check against the simplest working solver on the same machine and inputs, paired metrics, static and executed counts kept apart, step-by-step cost breakdown, branch named (`tools/scope_audit.py`). | A Python prototype takes 468 s on 2^x = 12 mod 23 where baby-step giant-step takes 0.6 microseconds; the result is reclassified as theoretical. |
| [negative-control-suite](negative-control-suite/SKILL.md) | Four axes. A permanent failing mutant per verifier, first-degeneracy and structured stress, tests above the shortcut threshold, per-input XOR diffs with fail-closed oracles (`tools/scope_audit.py`). | A lowered precision makes the interval verifier refuse to round; a flipped table entry is rejected; 24 out-of-subgroup targets are rejected. |
| [standalone-spec-audit](standalone-spec-audit/SKILL.md) | Three decoupled layers (correctness, resources, a short standalone spec whose export is a byte prefix of the full export) plus an automated forbidden-symbol scan (`tools/scope_audit.py --dep-scan`). | Lean proves the solver correct; a separate proof bounds loop counts in a fixed machine model; 27 forbidden definitions are scanned for. |
| [verification-scope-ledger](verification-scope-ledger/SKILL.md) | Every number carries (instrument, scope, branch, status), correctness kept apart from cost, weakest link named, suspension propagated to dependants, review status disclosed (`tools/scope_audit.py`). | "This test checks only the interval expansion" and "small primes take the direct search path, so the two paths are timed separately". |
| [leading-constant-ledger](leading-constant-ledger/SKILL.md) | Exact parametric optimum, three-column floor ledger (measured, formula, certified floor), what-if table with stop lines, marginal return ranking under a budget cap (`tools/cost_ledger.py`). | C(c) = max(6/c + 3c/4, 12/c) is minimal at c = sqrt(8), so tuning is exhausted; a what-if table prices each structural change. |
| [checkpoint-before-pivot](checkpoint-before-pivot/SKILL.md) | One-command deterministic archive, fresh-directory extract, per-file SHA-256 check, byte cap, append-only tags, pinned legacy scripts, second reader (`tools/checkpoint_gate.py checkpoint`). | "Back up the current results" answered with a zip, a checksum file and a read-back check of 146 files before the next proof pass. |
| [clean-clone-release-gate](clean-clone-release-gate/SKILL.md) | Two builds compared byte for byte, independent checkers replayed, fresh anonymous clone rebuilt with the documented commands, link audit, post-upload checksums, append-only tags (`tools/checkpoint_gate.py`). | Two 696 MB proof exports differ by 3 bytes; the cause is traced to auto-named locals before release; six checkers accept the export; 290 links verified. |

## Tools

| Tool | Used by | What it checks |
|---|---|---|
| [`tools/goal_lint.py`](tools/goal_lint.py) | `dead-end-prohibition-goal`, `relax-then-ratchet` | Rejects result-only prohibitions, missing structural invariants, candidate-menu anchoring, late cost gates (over 2 h) and six silent escape hatches in the minute-1 restatement. |
| [`tools/cost_ledger.py`](tools/cost_ledger.py) | `leading-constant-ledger`, `relax-then-ratchet`, `baseline-before-claim` | Solves one-parameter minima (`sum` or `max`), reports the three-column floor gap, prices product-score trades and stop lines, detects hidden external floors, sweeps partial ratchets and ranks levers by marginal return under a budget cap. |
| [`tools/scope_audit.py`](tools/scope_audit.py) | `verification-scope-ledger`, `negative-control-suite`, `standalone-spec-audit`, `baseline-before-claim` | Fails on static-in-measured mixing, partial-as-whole overstatement, unbaselined `progress`, vacuous verifiers (no rejected mutant), missing per-input XOR diffs, dependence on `SUSPENDED` claims and non-whitelisted forbidden symbols (`--dep-scan`). |
| [`tools/checkpoint_gate.py`](tools/checkpoint_gate.py) | `checkpoint-before-pivot`, `clean-clone-release-gate` | Deterministic `.tar.gz`, fresh-directory extraction with per-file SHA-256 verification and byte cap (`checkpoint`), byte-for-byte build diff with exact offset (`compare-builds`), local Markdown link check (`check-links`). |

## Sources

1. Kaiyi Zhang, "Some Progress on the Discrete Logarithm Problem", https://www.kaiyizhang.com/articles/discrete-logarithms.html
2. Redacted English transcripts of the three Codex research sessions, https://github.com/kzoacn/math/tree/main/transcripts/en (README, `01-lattice-gaussian-sums.md`, `02-polytime-bin.md`, `03-ecdlp.md`)

## Provenance and licence

Text is licensed CC BY 4.0 and code MIT; see [LICENSE](LICENSE). Kaiyi Zhang is credited as the source of the method. Nothing of his mathematics is claimed or redistributed here. His mathematical claims (an L[1/2] discrete-log algorithm without smoothness, polynomial time in F_{2^n}^x, L[1/2] for the ECDLP) are unreviewed preprints and were not checked here.
