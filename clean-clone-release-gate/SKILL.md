---
name: clean-clone-release-gate
description: "Ship only reproducible, byte-stable, independently replayed artefacts. Verify that two independent builds match byte for byte and trace any difference to its exact byte offset. Replay exports through every independent checker. Rebuild and verify from a fresh signed-out clone using the exact documented commands. Verify local links and asset checksums. Keep all prior tags and mark old tables historical. Exclude interrupted or out-of-memory runs. Disclose human-review status plainly. Run `../tools/checkpoint_gate.py`."
---

# Clean-clone release gate

Never release from a warm developer checkout. An artefact is releasable only when a fresh signed-out clone rebuilds it byte for byte, independent checkers accept it and every hash and link verifies.

## Steps

1. Two builds, exact byte match (`compare-builds`). Build from an empty cache and with the standard toolchain (or on a second host under `env -i`). Compare source hashes and output artefacts with `../tools/checkpoint_gate.py compare-builds`. Every differing byte, even 3 bytes in a 696 MB export, must be traced to its cause (for example, auto-generated local names) and pinned before release.
2. Independent multi-checker replay. Replay the exported proof or artefact through every checker not built by the generator. For Lean, the kernel plus `leanchecker`, `Nanoda`, `lean4lean`, `con-ron` and `con-leche` matched to the toolchain version. For other artefacts, an independent reference implementation and a reviewer who is not an author, re-deriving every score and digest from the files on disk.
3. Reference repository layout and isolation check. Follow a standard layout (one directory per result, `make list`, `make RESULT=<name> verify`) and verify that results cannot bleed into each other.
4. Fresh signed-out clone verification. Clone the release commit anonymously into a new directory and run the README's exact commands verbatim. No undocumented flags, no local cache.
5. Byte-stable artefact and post-upload checksum re-verification. Confirm the artefact rebuilt from the fresh clone matches the release copy byte for byte (or by canonical-form hash if the format is non-deterministic). Verify all local Markdown links (`check-links`) and re-download uploaded assets to verify `SHA256SUMS`.
6. Append-only tags, historical labels, no patched out-of-memory runs.
   - Keep every prior version tag (`v1`, `v1.1`, `v2`, `v2.1`). Layout and notation fixes get a new tag, never an overwrite.
   - Label all prior timing and score tables `HISTORICAL (<version>)`. Rerun fresh numbers, never copy old rows.
   - Discard any run hit by an out-of-memory condition or a signal. Lower concurrency, rerun clean and log the exclusion.
7. Plain human-review disclosure. Copy the exact `human_review_status` from `verification-scope-ledger` into the release or submission form.

## Gate

```sh
# 1. Byte-for-byte comparison of two builds or exports (reports the exact first differing offset):
python3 ../tools/checkpoint_gate.py compare-builds ./build_a/export.bin ./build_b/export.bin
# 2. Local Markdown link verification:
python3 ../tools/checkpoint_gate.py check-links .
# 3. Deterministic release bundle + fresh-extract per-file hash verification:
python3 ../tools/checkpoint_gate.py checkpoint ./release_tree ./release.tar.gz --cap-bytes 104857600
```

## Common failure modes

- Dirty-checkout mirage. A build passes locally only because of a stray untracked file, a cached artefact or a shell variable. `env -i` plus a fresh clone exposes it.
- Ignoring small build drift. An unexplained 3-byte difference hides nondeterminism or unpinned inputs that break third-party reproduction.
- Silent table recycling. Mixing old-version timings into a new release note hides regressions.

## Verdict

- `RELEASE`. All seven steps pass, `compare-builds` prints `MATCH`, `check-links` prints `LINKS_OK`, fresh clone and independent checkers pass.
- `HOLD`. Any untraced byte difference, broken link, failed fresh-clone command or missing independent replay.
- `RETRACT_AND_RETAG`. Defect found after release. Fix forward under a new tag and keep the old tag intact.

## What this is not for

Internal checkpoints between pivots. Use `checkpoint-before-pivot` for those.

Provenance is in [DIGEST.md](../DIGEST.md) (transcript 01 +17:43 release work and 290 links; transcript 02 +05:35 six checkers and the 3-byte difference).
