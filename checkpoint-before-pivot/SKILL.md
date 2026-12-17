---
name: checkpoint-before-pivot
description: "Make every pivot, ratchet, refactor or sudden session cutoff survivable in one command. Archive code, proofs, tests and logs deterministically. Extract to a fresh directory and verify every file's SHA-256, not only the tarball hash. Enforce any archive byte cap. Tag without force-push. Push to a private backup with a second reader on the tree. Pin legacy scripts to their original entry points. Keep prompt and commit framing technical. Run `../tools/checkpoint_gate.py checkpoint`."
---

# Checkpoint before pivot

Long autonomous sessions end without warning (quota limits, account cutoffs, hardware resets, broken refactors). Never change architecture, ratchet a constraint or overwrite a working builder without a per-file verified checkpoint.

## Steps

1. One deterministic command, one timestamped archive. Run `../tools/checkpoint_gate.py checkpoint <src_dir> <out_tgz> [--cap-bytes N]`. It
   - packages source, proofs, tests, logs and an embedded `SHA256SUMS` deterministically (sorted entries, `mtime=0`),
   - extracts into a fresh temporary directory,
   - re-hashes every extracted file against the source tree (never trust the archive hash alone),
   - confirms the working tree was not changed and checks any archive byte cap.
2. Immutable tag and off-host backup. Create an append-only git tag (`v1`, `v1.1`, `stage1-exact`; never reused, never force-pushed) and push to a private backup remote before changing a line.
3. Pin legacy scripts and regression oracles. When promoting `v2`, inspect every `v1` benchmark and verify script and the README so that `v1` scripts stay pinned to `v1` entry points and never silently call `v2`.
4. Log the receipt before pivoting. Write `{tag, archive_tgz_sha256, archive_tar_sha256, files_verified, slack_bytes}` into the run ledger so the next goal or recovery session cites an exact anchor.
5. Pre-position a second reader. Make sure a second account, provider or host can read the checkpointed directory before a session is cut, not after.
6. Keep session framing technical. Name prompts, branches and commit messages for the actual mathematics or engineering ("reversible modular inversion", "interval verifier precision"). Keep credentials and unrelated text out of research sessions to avoid false-positive policy interruptions.

## Gate

```sh
# Deterministic archive + fresh-dir extract + per-file SHA-256 verification + optional byte cap:
python3 ../tools/checkpoint_gate.py checkpoint ./workspace ./backups/ckpt-$(date -u +%Y%m%dT%H%M%SZ).tar.gz --cap-bytes 104857600
```

## Common failure modes

- Hashing only the tarball. A corrupted archive or a missing file is not caught until you extract elsewhere and verify every member file's SHA-256.
- Silent legacy script drift. Promoting `v2` breaks the `v1` benchmark scripts and the differential regression oracle is lost mid-ratchet.
- Pivot without backup. A failed deep refactor or a session cutoff wipes twelve hours of verified progress when no immutable tag exists.

## Verdict

- `PIVOT_SAFE`. `checkpoint_gate.py` exits 0 (`mismatches == []`, cap satisfied), git tag pushed, receipt logged.
- `HOLD`. Archive unverified, cap exceeded or tag not pushed. Run the one command before pivoting.
- `RESTORE`. Session cut mid-flight. Resume from the last verified tag, never from an unknown dirty tree.

## What this is not for

Small edits inside one working session with a clean git history. A commit is enough there.

Provenance is in [DIGEST.md](../DIGEST.md) (article, 15 Dec account cutoff; transcript 03 +05:54 and +07:59, extract and verify 146 and 182 files; transcript 01 tags and legacy pins).
