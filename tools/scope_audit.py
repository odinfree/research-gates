#!/usr/bin/env python3
"""Auditor for `verification-scope-ledger`, `negative-control-suite`,
`baseline-before-claim` and `standalone-spec-audit`.

Two modes:
  1. Ledger audit (`scope_audit.py ledger.json`):
     - Requires (instrument, scope, status in {mechanised, written, executed, static}, branch) on every entry.
     - Fails on static-in-measured mixing, partial-as-whole overstatement, progress without a paired baseline.
     - Fails on vacuous verifiers (no rejected negative control) or no test above the shortcut threshold.
     - Fails on aggregate error comparisons without per-input XOR redistribution counts.
     - Fails if any active claim depends on a SUSPENDED or WITHDRAWN entry.
  2. Dependency scan (`scope_audit.py --dep-scan DIR --forbid REGEX [--forbid ...] [--allow PATH:REGEX]`):
     - Scans source and proof files for forbidden definitions (`sorry`, `native_decide`, `env::var`,
       smoothness, brute-force or oracle calls), failing on any non-whitelisted hit.

No external dependencies (Python 3.9+ stdlib only).
Exit 0 = ESTABLISHED or CLEAN, Exit 1 = FAIL (OVERSTATED, VACUOUS or FORBIDDEN_DEP).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

VALID_STATUSES = {"mechanised", "written", "executed", "static"}


def audit_ledger(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    claims = data.get("claims", [])
    if not isinstance(claims, list) or not claims:
        errors.append("EMPTY LEDGER: 'claims' must be a non-empty list.")

    suspended_ids: set[str] = set()
    for c in claims:
        if c.get("suspended") or c.get("withdrawn"):
            suspended_ids.add(str(c.get("id", "<unnamed>")))

    verifiers = data.get("verifiers", [])
    verifier_map = {str(v["name"]): v for v in verifiers if isinstance(v, dict) and "name" in v}

    for idx, c in enumerate(claims):
        cid = str(c.get("id", f"claim#{idx}"))
        status = c.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{cid}: invalid status {status!r}; must be one of {sorted(VALID_STATUSES)}.")
        for req in ("instrument", "scope", "branch"):
            if not str(c.get(req, "")).strip():
                errors.append(f"{cid}: missing required column '{req}'.")

        # Dependency on suspended/withdrawn evidence
        for dep in c.get("depends_on", []):
            if str(dep) in suspended_ids and not (c.get("suspended") or c.get("withdrawn")):
                errors.append(
                    f"{cid}: depends on SUSPENDED/WITHDRAWN entry '{dep}': propagate suspension before citing."
                )

        # Static-in-measured mixing
        if c.get("reported_as_measured") and status == "static":
            errors.append(f"{cid}: OVERSTATED: static estimate reported in a measured table.")

        # Partial-as-whole overstatement
        if c.get("reported_as_whole") and str(c.get("scope", "")).lower().startswith("part"):
            errors.append(f"{cid}: OVERSTATED: partial-component measurement reported as whole-system result.")

        # Correctness quoted as cost
        if c.get("kind") == "correctness" and c.get("claims_cost_progress"):
            errors.append(f"{cid}: OVERSTATED: correctness check cannot establish cost/complexity progress.")

        # Progress requires paired same-machine baseline
        if c.get("verdict_claim") == "progress":
            base = c.get("baseline")
            if not isinstance(base, dict) or not base.get("same_machine") or not base.get("same_inputs"):
                errors.append(f"{cid}: UNBASELINE-CHECKED: 'progress' requires same_machine=true & same_inputs=true baseline.")
            if not base or not base.get("paired_metrics"):
                errors.append(f"{cid}: HALF-RESULT: 'progress' must report paired metrics (e.g. Q+T or time+space).")

        # Net failure count comparison without XOR redistribution check
        if c.get("compares_failure_counts") and c.get("xor_diff_inputs") is None:
            errors.append(
                f"{cid}: REDISTRIBUTION BLIND SPOT: comparing failure counts without per-input 'xor_diff_inputs' "
                "can hide newly broken inputs behind net deltas."
            )

        # Standalone spec 3-layer check if formal claim
        if status == "mechanised" and c.get("requires_standalone_spec"):
            if not c.get("resource_layer_proved"):
                errors.append(f"{cid}: CORRECT_ONLY: mechanised correctness without separate resource layer.")
            if not c.get("standalone_prefix_verified"):
                errors.append(f"{cid}: UNREADABLE: standalone specification export prefix not verified.")

    # Verifier non-vacuity + shortcut-threshold + degeneracy-stress audit
    for name, v in verifier_map.items():
        neg = v.get("negative_controls", [])
        if not isinstance(neg, list) or not neg:
            errors.append(f"verifier '{name}': VACUOUS: zero negative controls registered.")
        else:
            caught = [nc for nc in neg if nc.get("rejected_as_expected") is True]
            if not caught:
                errors.append(f"verifier '{name}': VACUOUS: no negative control was actually rejected.")
            for nc in neg:
                if nc.get("rejected_as_expected") is not True:
                    errors.append(
                        f"verifier '{name}': FAILED NEGATIVE CONTROL '{nc.get('name', '?')}' was NOT rejected."
                    )
        if not v.get("shortcut_threshold_documented"):
            errors.append(f"verifier '{name}': shortcut_threshold_documented=false: may only exercise shortcut branch.")
        if not v.get("tested_above_shortcut"):
            errors.append(f"verifier '{name}': tested_above_shortcut=false: general branch untested.")
        if not v.get("degeneracy_or_skew_stress"):
            warnings.append(f"verifier '{name}': no degeneracy/skew adversary stress case listed.")

    if not str(data.get("weakest_link", "")).strip():
        warnings.append("Missing 'weakest_link': name the single riskiest step up front.")
    if not str(data.get("human_review_status", "")).strip():
        errors.append("MISSING 'human_review_status': disclose honestly what a human has checked (even 'none yet').")

    verdict = "ESTABLISHED" if not errors else "FAIL"
    return {"verdict": verdict, "errors": errors, "warnings": warnings}


def dep_scan(root: Path, forbids: list[str], allows: list[str]) -> dict[str, Any]:
    forbid_pats = [(f, re.compile(f)) for f in forbids]
    allow_rules: list[tuple[re.Pattern[str], re.Pattern[str]]] = []
    for a in allows:
        if ":" not in a:
            raise ValueError(f"--allow must be PATH_REGEX:LINE_REGEX, got {a!r}")
        ppat, lpat = a.split(":", 1)
        allow_rules.append((re.compile(ppat), re.compile(lpat)))

    hits: list[dict[str, Any]] = []
    files_scanned = 0
    targets = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
    for p in targets:
        if any(part in {".git", "target", "__pycache__", "node_modules"} for part in p.parts):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue
        files_scanned += 1
        rel = str(p.relative_to(root)) if root.is_dir() else p.name
        for lineno, line in enumerate(text.splitlines(), 1):
            for fname, pat in forbid_pats:
                if pat.search(line):
                    whitelisted = any(ppat.search(rel) and lpat.search(line) for ppat, lpat in allow_rules)
                    if not whitelisted:
                        hits.append({"file": rel, "line": lineno, "pattern": fname, "text": line.strip()[:120]})

    verdict = "CLEAN" if not hits else "FORBIDDEN_DEP"
    return {"verdict": verdict, "files_scanned": files_scanned, "hits": hits}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit verification-scope ledgers and scan forbidden dependencies.")
    ap.add_argument("ledger", nargs="?", help="Path to ledger JSON (use '-' for stdin).")
    ap.add_argument("--dep-scan", dest="dep_dir", help="Directory or file to scan for forbidden symbols.")
    ap.add_argument("--forbid", action="append", default=[], help="Forbidden regex pattern (repeatable).")
    ap.add_argument("--allow", action="append", default=[], help="Whitelist PATH_SUBSTR:REGEX (repeatable).")
    args = ap.parse_args(argv)

    if args.dep_dir:
        if not args.forbid:
            ap.error("--dep-scan requires at least one --forbid REGEX")
        res = dep_scan(Path(args.dep_dir), args.forbid, args.allow)
        print(json.dumps(res, indent=2))
        return 0 if res["verdict"] == "CLEAN" else 1

    if not args.ledger:
        ap.error("provide a ledger JSON path or --dep-scan DIR")

    raw = sys.stdin.read() if args.ledger == "-" else Path(args.ledger).read_text(encoding="utf-8")
    res = audit_ledger(json.loads(raw))
    print(json.dumps(res, indent=2))
    return 0 if res["verdict"] == "ESTABLISHED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
