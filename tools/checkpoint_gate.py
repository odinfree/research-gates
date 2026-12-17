#!/usr/bin/env python3
"""One-command checkpoint, extract-and-verify, byte-diff, and link-audit gate
for `checkpoint-before-pivot` and `clean-clone-release-gate`.

Subcommands:
  checkpoint <src_dir> <out_tgz> [--cap-bytes N]
      Archives <src_dir> deterministically (sorted, mtime=0), extracts to a fresh
      temporary directory, verifies EVERY extracted file's SHA-256 against the
      source tree, checks optional archive byte cap, and prints a JSON receipt.
  compare-builds <path_a> <path_b>
      Compares two files or directories byte-for-byte; on mismatch reports exact
      first differing byte offset and differing file list (catches 3-byte drift).
  check-links <dir>
      Verifies every relative Markdown link `[text](target)` in all `.md` files
      under <dir> resolves on disk (ignoring http/https/mailto/anchors).

No external dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import tarfile
import tempfile
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", "__pycache__", "target", "node_modules"}
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_files(root: Path) -> list[Path]:
    out = []
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file() and not p.is_symlink():
            out.append(p)
    return out


def cmd_checkpoint(src_dir: Path, out_tgz: Path, cap_bytes: int | None) -> tuple[dict[str, Any], int]:
    if not src_dir.is_dir():
        raise SystemExit(f"not a directory: {src_dir}")
    files = iter_files(src_dir)
    src_hashes = {str(p.relative_to(src_dir)): sha256_file(p) for p in files}

    # Build deterministic tar.gz (sorted entries, mtime=0, uid/gid=0)
    tar_buf = io.BytesIO()
    with tarfile.open(fileobj=tar_buf, mode="w") as tf:
        for rel, _ in sorted(src_hashes.items()):
            full = src_dir / rel
            ti = tf.gettarinfo(str(full), arcname=rel)
            ti.mtime = 0
            ti.uid = 0
            ti.gid = 0
            ti.uname = ""
            ti.gname = ""
            with full.open("rb") as f:
                tf.addfile(ti, f)
        # Embed SHA256SUMS inside archive
        sums_bytes = "".join(f"{h}  {rel}\n" for rel, h in sorted(src_hashes.items())).encode("utf-8")
        sti = tarfile.TarInfo("SHA256SUMS")
        sti.size = len(sums_bytes)
        sti.mtime = 0
        sti.mode = 0o644
        tf.addfile(sti, io.BytesIO(sums_bytes))

    tar_bytes = tar_buf.getvalue()
    out_tgz.parent.mkdir(parents=True, exist_ok=True)
    with out_tgz.open("wb") as raw_f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_f, mtime=0, compresslevel=9) as gz:
            gz.write(tar_bytes)

    tgz_size = out_tgz.stat().st_size
    tgz_sha = sha256_file(out_tgz)
    tar_sha = hashlib.sha256(tar_bytes).hexdigest()

    # Extract to a fresh directory and verify EVERY file's SHA-256
    mismatches: list[str] = []
    with tempfile.TemporaryDirectory(prefix="research-gates-ckpt-") as tmp:
        tmp_path = Path(tmp)
        with tarfile.open(out_tgz, mode="r:gz") as tf:
            tf.extractall(tmp_path, filter="data")
        for rel, exp_hash in sorted(src_hashes.items()):
            got_path = tmp_path / rel
            if not got_path.is_file():
                mismatches.append(f"MISSING:{rel}")
                continue
            got_hash = sha256_file(got_path)
            if got_hash != exp_hash:
                mismatches.append(f"HASH_MISMATCH:{rel}")
        # Confirm working tree untouched
        for rel, exp_hash in sorted(src_hashes.items()):
            if sha256_file(src_dir / rel) != exp_hash:
                mismatches.append(f"SOURCE_MUTATED:{rel}")

    cap_ok = cap_bytes is None or tgz_size <= cap_bytes
    ok = (not mismatches) and cap_ok
    receipt = {
        "verdict": "PIVOT_SAFE" if ok else "HOLD",
        "source_dir": str(src_dir),
        "archive": str(out_tgz),
        "files_verified": len(src_hashes),
        "archive_bytes": tgz_size,
        "cap_bytes": cap_bytes,
        "slack_bytes": (cap_bytes - tgz_size) if cap_bytes is not None else None,
        "archive_tgz_sha256": tgz_sha,
        "archive_tar_sha256": tar_sha,
        "mismatches": mismatches,
    }
    return receipt, (0 if ok else 1)


def diff_files(a: Path, b: Path) -> dict[str, Any] | None:
    ba, bb = a.read_bytes(), b.read_bytes()
    if ba == bb:
        return None
    min_len = min(len(ba), len(bb))
    first = next((i for i in range(min_len) if ba[i] != bb[i]), min_len)
    diff_count = sum(1 for i in range(min_len) if ba[i] != bb[i]) + abs(len(ba) - len(bb))
    return {
        "len_a": len(ba),
        "len_b": len(bb),
        "first_diff_offset": first,
        "differing_bytes": diff_count,
        "sha256_a": hashlib.sha256(ba).hexdigest(),
        "sha256_b": hashlib.sha256(bb).hexdigest(),
    }


def cmd_compare(path_a: Path, path_b: Path) -> tuple[dict[str, Any], int]:
    if path_a.is_file() and path_b.is_file():
        d = diff_files(path_a, path_b)
        ok = d is None
        return {"verdict": "MATCH" if ok else "MISMATCH", "diff": d}, (0 if ok else 1)

    if not (path_a.is_dir() and path_b.is_dir()):
        raise SystemExit("compare-builds requires both paths to be files or both directories")

    fa = {str(p.relative_to(path_a)): p for p in iter_files(path_a)}
    fb = {str(p.relative_to(path_b)): p for p in iter_files(path_b)}
    only_a = sorted(set(fa) - set(fb))
    only_b = sorted(set(fb) - set(fa))
    diffs: dict[str, Any] = {}
    for rel in sorted(set(fa) & set(fb)):
        d = diff_files(fa[rel], fb[rel])
        if d is not None:
            diffs[rel] = d
    ok = not (only_a or only_b or diffs)
    return (
        {
            "verdict": "MATCH" if ok else "MISMATCH",
            "files_compared": len(set(fa) & set(fb)),
            "only_in_a": only_a,
            "only_in_b": only_b,
            "byte_diffs": diffs,
        },
        (0 if ok else 1),
    )


def cmd_check_links(root: Path) -> tuple[dict[str, Any], int]:
    broken: list[dict[str, Any]] = []
    checked = 0
    for md in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in md.relative_to(root).parts):
            continue
        text = md.read_text(encoding="utf-8")
        # Strip fenced code blocks before checking links
        in_fence = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in LINK_RE.finditer(line):
                target = m.group(1).strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                    continue
                target_path = target.split("#", 1)[0].split("?", 1)[0]
                if not target_path:
                    continue
                checked += 1
                resolved = (md.parent / target_path).resolve()
                if not resolved.exists():
                    broken.append(
                        {"file": str(md.relative_to(root)), "line": lineno, "target": target}
                    )
    ok = not broken
    return {"verdict": "LINKS_OK" if ok else "BROKEN_LINKS", "links_checked": checked, "broken": broken}, (
        0 if ok else 1
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Checkpoint, byte-diff, and link-audit gate.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ck = sub.add_parser("checkpoint", help="Archive, extract to fresh dir, and verify every file hash.")
    p_ck.add_argument("src_dir", type=Path)
    p_ck.add_argument("out_tgz", type=Path)
    p_ck.add_argument("--cap-bytes", type=int, default=None)

    p_cmp = sub.add_parser("compare-builds", help="Byte-for-byte comparison of two builds/artifacts.")
    p_cmp.add_argument("path_a", type=Path)
    p_cmp.add_argument("path_b", type=Path)

    p_ln = sub.add_parser("check-links", help="Check all local Markdown links under a directory.")
    p_ln.add_argument("root", type=Path)

    args = ap.parse_args(argv)
    if args.cmd == "checkpoint":
        res, rc = cmd_checkpoint(args.src_dir, args.out_tgz, args.cap_bytes)
    elif args.cmd == "compare-builds":
        res, rc = cmd_compare(args.path_a, args.path_b)
    else:
        res, rc = cmd_check_links(args.root)
    print(json.dumps(res, indent=2))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
