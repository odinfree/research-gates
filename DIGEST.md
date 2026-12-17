# Digest: how Kaiyi Zhang (kzoacn) drove an AI through discrete-log research, December 2026

Written 16 Dec 2026 from two sources, both read in full the same day:

1. The article "Some Progress on the Discrete Logarithm Problem", https://www.kaiyizhang.com/articles/discrete-logarithms.html
2. The English transcripts in https://github.com/kzoacn/math/tree/main/transcripts/en (README plus three transcripts:
   `01-lattice-gaussian-sums.md`, `02-polytime-bin.md`, `03-ecdlp.md`; raw files taken from the GitHub directory
   listing, 275 KB in all)

**What was not read:** the three Hexagon preprints, the Lean projects, the Chinese originals, the Zhihu posts, the
experiments. The transcripts omit the subagent conversations and tool output by the editor's own note. So every
mathematical claim below is relayed from the author's or Codex's own words and is marked **[unverified]**; the
workflow observations are what the transcripts show and are marked **[observed]**.

## Source 1: the article

**What it claims [unverified].** In four days (11 to 15 Dec 2026, until the account was banned) the author, with
GPT-6.3 Astra in Codex persistent mode, 32 subagents, a 500k-token context and no custom skills, obtained three
results: (a) a deterministic L[1/2] algorithm for discrete logs in finite fields that uses no smoothness (lattice
Gaussian sums), slower than index calculus but "entirely new"; (b) a deterministic polynomial-time algorithm for
discrete logs in F_{2^n}^x (humans had quasipolynomial, BGJT 2014 and successors); (c) an L[1/2] algorithm for
the elliptic-curve discrete log over general finite fields, stated as the first publicly disclosed L[1/2] ECDLP
algorithm, with L[1/2,12] giving roughly 2^151 operations for a 256-bit curve, so still worse than Pollard rho at
2^128. All three are unreviewed preprints on Hexagon; the author invites readers to check the Lean proofs. The
article also speculates that frontier labs have stronger unpublished attacks and recommends moving to P-384 or
RSA-3072 now and to post-quantum schemes later. That speculation is the author's opinion, not evidence.

**Method [observed in the article's own account].**

- The human contribution the author names as the largest: knowing which approach is a dead end (smoothness-based
  relation collection, QS/GNFS/index calculus) and writing the goal as a prohibition: "find an L[1/2]-time algorithm
  for discrete logarithms that makes no use whatsoever of smoothness". He had no idea where else to look and said
  so.
- Parallel lines ordered by expected ease: finite fields of characteristic two first (known to be weak), then
  curves in characteristic two, then general curves. Integer factorisation was tried in parallel and went nowhere.
- Earlier GPT versions were tried on the same problems and gave nothing; the goal statement was reused across model
  versions until one produced results.
- Resource scale stated plainly: two usage resets on a $200 plan, about nine times the weekly limit.

**Specific to his setting:** the prohibition only works because a whole field had spent decades on one method and
the author could name it. **Transfers:** state the goal as a prohibition on the method everyone already uses, keep
the same prompt across model generations, run the easy special case first in parallel with the target case.

## Source 2: the transcripts

### Transcript 01: finite-field discrete logs via lattice Gaussian sums (about 21 hours of session clock)

**Claims [unverified].** A deterministic algorithm with bit time L_q[1/2, sqrt6] and space 2^{O(sqrt log q)}
(v1), then a polynomial-space version at L_q[1/2, 2 sqrt6] (v2), for any finite field, no smoothness, no
factorisation of the group order. Lean: 268 modules, 10,253 theorems, correctness of the solver and the weighted
operation count; bit-time and peak-space bounds stay in the paper. Measured: 2^x = 12 mod 23 took 468 s in the new
Python against 0.6 microseconds for BSGS; a static loop count for a 64-bit input gives about 3.24 x 10^65
integration cells for one digit box at one frequency.

**Workflow [observed].**

- Goal set twice: the first wording ("to which smoothness-based methods are completely inapplicable") was restated
  by Codex as "makes no use whatsoever of smoothness", the user paused, cleared and reset the goal with "classical"
  added. Codex then declared how it would audit for hidden smoothness at every step. The first 80 minutes were a
  literature and dead-end sweep with four rejected approaches recorded in one line each.
- Human messages: about ten over 21 hours. Each one is a steering decision: allow subagents; "where is the Lean
  theorem, did you run experiments, did you compare with Pollard rho or BSGS"; "so this is purely theoretical,
  right"; prepare the paper and repo; change the layout; change the abstract; new goal (polynomial space); accept
  a worse constant; submit. No message asks about mathematics.
- The baseline question at +16:24 is the hinge of the transcript. Before it, every report was a correctness
  claim. After it, Codex measured BSGS and rho on the same machine, found the gap (microseconds against seconds),
  broke the time down (lattice summation 93 %), computed a static loop count for the full method without running
  it, and reclassified the result as "mainly a theoretical breakthrough". The user's one-line summary was accepted
  and then written into the paper.
- Verification is reported in scope statements throughout: "this test checks only the interval expansion", "this
  verifies a single bilinear sum, it gives no basis for estimating a full computation", "small primes take the
  direct search path, so timings for the two paths are reported separately", "Lean proves correctness and the
  weighted count, bit time and space stay in the paper". Static counts are labelled as counts, measured timings as
  measurements, with the branch that ran (short-interval or long-interval) named each time.
- Dependency checks as evidence: Lean entry points were traced to confirm the solution path never calls the
  brute-force reference, the exhaustive change-of-basis fallback, Mathlib's smooth numbers, factorisation or
  order-finding; `minFac` appears only in the primality test for auxiliary primes.
- Negative controls: a lowered precision made the verifier refuse to round; an altered table entry was rejected;
  a no-solution input returned no spurious solution; a run interrupted by the system was excluded from the record
  and rerun with less concurrency.
- Reproduction discipline: strict rebuild from an empty cache, Lake build, kernel replay, source hashes compared
  across two builds, fresh anonymous clone, PDF rebuilt byte for byte, checksums on release assets, every version
  tagged (dlog-v1, v1.1, v2, v2.1, v2.2) with old ones kept.
- Constant accounting: the time constant was written as a sum of terms (auxiliary primes and frequencies 4/c,
  digit windows c, reduction and enumeration c/2), optimised in c, and each structural change reported as the new
  constant it bought (2 sqrt10 -> 2 sqrt6 -> 2 sqrt2 -> sqrt6; polynomial space costs a factor 2).
- Publication disclosure: at submission Codex asked how much a human had checked and understood; the answer "no
  one has checked and understood any of it yet" was entered on the form.

**Specific to the setting:** Lean, Hexagon, LaTeX, exhaustive small-prime tests. **Transfers:** scope statements
per check, baseline before claiming, static count before building, dependency checks that the solution path avoids
the forbidden thing, a constant ledger, release reproduction from a clean clone.

### Transcript 02: polynomial time in F_{2^n}^x (about 8.5 hours)

**Claims [unverified].** A deterministic polynomial-time algorithm for arbitrary F_{2^n}^x without GRH, with
Lean verifying correctness and a polynomial step bound on Mathlib's single-tape Turing machine (945 modules, 23,888
declarations, six external checker configurations including Nanoda and lean4lean). Hand-analysed exponents:
deterministic n^{10+o(1)} later 9.8, randomised n^{8+o(1)}; worked examples at 40, 56, 64, 128, 160 and 256 bits
with reduced parameters, the 256-bit one in 140 s, each checked by Sage. The reading guide warns that the 256-bit
example uses specially chosen parameters and says nothing about elliptic-curve security.

**Workflow [observed].**

- Goal: "classical polynomial-time algorithms for discrete logarithms in finite fields of characteristic 2. You may
  assume GRH and launch multiple subagents. You can also consult [the finite-field draft]." Only two human messages
  follow in eight hours: "Tell me what you've got so far" at +3:31 and "It looks like you've already got a
  polynomial-time algorithm. What are you working on now?" at +6:20. The permission to assume GRH was never used:
  Codex removed the dependence (and the Langlands correspondence) when a shorter proof appeared.
- The result was reached through a chain of proof simplifications, each announced as "a shorter proof", "an
  elementary approach", and each cross-checked against the previous one on the same example (two table
  constructions agree up to a unit; old and new plane-finding agree on 5,202 sections). The earlier proof was kept
  for comparison, not deleted.
- Correctness and running time were separated on purpose: "Lean has proved the algorithm returns the correct
  result. We still need a separate proof that it uses polynomial resources ... to avoid mistaking termination for
  polynomial running time", then a machine model with explicit loop counts and bit lengths so that "a seemingly
  simple single-level loop that actually runs 2^n times" is caught. The time bound was proved in terms of the
  exponent's bit length because exponents like 2^n - 1 appear.
- Parameter-boundary tests: examples below the sufficient bounds carried their own rank certificate; "this example
  uses reduced parameters and has a separate rank certificate. I haven't run the full matrix with the general
  parameters. Its size far exceeds an ordinary computer."
- Edge-case harvesting from review: a vanishing derivative at the origin, points of order two, repeated roots,
  composite moduli with repeated prime factors, bases generating a proper subfield, the multiplicity q+1 of a
  tangent circle. Each became a test or a theorem hypothesis.
- Checker diversity: a 696 MB proof export differing by three bytes between builds was traced to three auto-named
  local variables before it was accepted.

**Specific to the setting:** characteristic two, trace identities, elliptic-curve tables. **Transfers:** separate
"correct" from "cheap" and prove each with its own instrument; keep the old proof as the cross-check for the new
one; certify small examples that fall below the theorem's bounds; harvest edge cases from reviews into tests.

### Transcript 03: ECDLP over general fields (about 8.4 hours)

**Claims [unverified].** A deterministic L_q[1/2] algorithm for the ECDLP over any finite field without GRH, with
L_q[1/2, 3 sqrt2] at 2^{O(sqrt log q)} space and L_q[1/2, sqrt24 + sqrt80] at polynomial space, later a Phase 1
supplement claiming sqrt12 in general and sqrt6 in characteristics two and three; 64 Lean modules for intermediate
derivations, the end-to-end formalisation incomplete; a polynomial-time result for supersingular curves in
characteristic two. The reading guide says the last result depends on specific conditions.

**Workflow [observed].**

- Same goal shape: target complexity, GRH allowed, subagents allowed, a reference draft attached. Codex first read
  the reference and named the step that does not carry over (the bilinear sum relies on the multiplicative group),
  then looked for the missing object on the curve side (a weight nonzero exactly at solutions) and found it in
  elliptic nets with a common Tate parameter. This is the rosetta pattern run by the model.
- At "Tell me what you've got so far" the user received a table of three time-space pairs and a seven-step guide
  to the shortest proof of the order of growth, separated from the optimisations of the constant.
- The user's steering was a planning conversation: "What should we aim for next? L[1/3]? Quasipolynomial?
  Polynomial?" Codex answered with a cost model (log T = n/d + d log n) and a table mapping each improved cost
  model to the complexity it would give, with the sentence "these cost models would suffice; we have yet to prove
  that algorithms with these costs exist". Then "Do you think we can bring the constant down?" produced a breakdown
  C(c) = max(6/c + 3c/4, 12/c), proof that parameter tuning is exhausted (c = sqrt8 is the minimum), a what-if table
  of structural improvements and the constants each would buy, and an exact-elimination experiment showing the
  shell-weight table is about 0.08 B^2 at four sizes, "a finite sample is too little to prove a limitation". The
  user then fixed the order: constant to 4, then L[1/3], quasipolynomial, polynomial. Codex had the target criteria
  checked in Lean before starting.
- "Back up the current results" was a one-line request answered with a zip, a checksum file and a read-back check.
- Negative controls again: too few interpolation nodes gave wrong coefficients and the failing case was kept in the
  suite; targets annihilated by the base order but outside the subgroup were shown to give false positives if only
  the annihilation relation is checked.
- The transcript ends with the Phase 2 target (L[1/3]) open and the special-case result (supersingular,
  characteristic two) labelled as special.

**Specific to the setting:** elliptic nets, Tate curves, modular-form bounds. **Transfers:** translate a reference
result by naming the step that does not carry over; answer "what next" with a cost model and a table of what each
structural change would buy; prove the target criterion before chasing it; decide constant-chasing against
exponent-changing explicitly.

## What transfers, as skills

| Skill | Adapted from | One-line use on ecdsa.fail |
|---|---|---|
| `dead-end-prohibition-goal` | Article; user messages in 01, 02, 03 (goal, +00:00:55 reset, +01:24 subagents, +18:43 constant accepted, 03 +06:00 "can we bring the constant down") | Write the lane goal as "beat the leader's Q x T without the walk family every row on the board uses"; measured (Q, T) at small width by hour two. |
| `relax-then-ratchet` | 02 and 03 goals ("you may assume GRH", later removed); 01 +18:26 polynomial-space goal and +18:43 | Wider width first, then Q or T one at a time, stage-one bundle tagged. |
| `special-case-ladder` | Article; 03 +06:16 four phases; 03 +06:24 two references and the forty-minute transfer audit; 02 simplification passes | Narrow rungs first; audit which objects carry to full width; never report a rung's score as the circuit's. |
| `baseline-before-claim` | Transcript 01, +16:24 to +16:55; paired constants and space in 03 | No row is reported before it is scored by the official evaluator next to the current leader's row on the same machine. |
| `negative-control-suite` | 01 +02:06 (precision), +04:31 (refusing oracle), +07:36 (branch threshold); 03 +02:47 (carry separation), +03:11 and +05:12 (rank four) | One failing control per verifier on the same shot batch; stress where carries first wrap. |
| `standalone-spec-audit` | 02 +03:39 (correctness is not cost), +05:30 (export prefix), +07:04 (specification); 01 +19:34 (27 forbidden definitions) | Exactness verdict, executed counts and plain statement of the bundle kept apart. |
| `verification-scope-ledger` | All three transcripts; transcripts' README; 03 +05:38 (riskiest step); 01 +20:45 (review status) | Every number in a note carries its instrument, scope and status, and the branch that ran. |
| `leading-constant-ledger` | 01 (constant terms), 03 +06:06 to +06:20 (C(c), what-if table, exact elimination at four sizes, criterion in Lean) | Write Q x T as a sum of named terms, show the tuned minimum, table the structural changes and what each buys. |
| `checkpoint-before-pivot` | Article (account banned 15 Dec); 03 +05:54 and +07:59 (extract and verify 146 and 182 files); 01 tags and legacy-script check | Bundle, log and notes archived, hash-verified and tagged before the builder changes. |
| `clean-clone-release-gate` | 01 release work (+17:43 to +18:16, openai/math layout, 290 links); 02 +05:35 to +06:10 (six checkers, 3-byte diff) | A submission bundle is rebuilt from a fresh clone, checked by hash, and old versions are kept under tags. |

## Claims this digest could not verify

- Any mathematical claim above, including the three complexity results and the Lean statistics.
- That the Hexagon preprints or Lean repositories exist as described (not fetched).
- The article's statements about labs' unpublished attacks and about the 5 Dec joint statement.
- Anything the subagents did, since their conversations are omitted from the transcripts.

## Appendix: material merged from the two other digests of the same sources (16 Dec 2026)

Two other sessions digested the same article and transcripts on the same day (`reports/kaiyizhang-digest-20261216/`
and the `kaiyi-pilot-lab` README, both retired by the merge). Everything they found that this digest did not already
state is recorded here, checked against the downloaded sources where marked.

**Session statistics [checked against the downloaded transcripts].** Transcript 01: about 20 h 53 min of session
clock through the polynomial-space v2.2 and submission, 18 user turns (goal messages, pauses and decisions counted);
transcript 02: 8 h 22 min, 3 user turns; transcript 03: 8 h 23 min, 7 user turns. Twenty-eight human turns in all.
The article states that the sessions ran in Codex persistent mode with 32 subagents, a 500,000-token context and no
custom skills, and that total usage was about nine times the weekly limit of the Pro plan [checked in the article;
the figures are the author's].

**Dead-end sweep of transcript 01 [checked].** Between +00:04 and +01:12 the model tried and rejected, in order, a
modified number field sieve, a Frobenius extension lift, a short-interval product lattice, a unit-ambiguity
number-field lattice and a binomial smallest-prime criterion, before the lattice Gaussian sums at +01:40, sixteen
minutes after subagents were allowed.

**Specific controls the other digests singled out [checked at the cited times].** 03 +02:47:44: carry-separation
parameter set to 1 gives 2,022 collisions against 0 of 23,350. 03 +04:11:55: 24 targets outside the subgroup all
rejected. 02 +02:44:26 and +05:02:20: one table entry flipped is rejected; a random per-input multiplier leaves the
answer unchanged. 01 +04:31:07: at p = 7 the 640-bit interval refused to round; 16 of 869 integrals needed 1,280
bits. 01: closest-vector ties tested up to seven dimensions with 128-way ties. 03 +03:11:03 and +05:12:37: a sign
ambiguity invisible at rank one and two, caught by an 80-branch rank-four suite.

**Formal audit numbers [checked].** 02 +05:30:05: the standalone statement's export is the first 26,989,268 bytes
of the full export. 02 +05:35:56 to +06:25: six checker configurations (`Lean` kernel, `leanchecker`, `Nanoda`,
`con-ron --verified`, `con-leche`, `lean4lean` for Lean 4.33.1) accept the same export; two 696 MB builds differ by
3 bytes, traced to auto-generated local names. 01 +19:34:43: 27 forbidden definitions audited.

**Simplification arc of transcript 02 [checked in outline].** Automorphic machinery with an O(n^16) auxiliary field;
then elementary circle equations with a weighted pairing, dropping the Langlands input and GRH; then a single-grid
divisor comparison with a five-point quartic vanishing. Each pass was checked against the previous version before
the previous one was retired.

