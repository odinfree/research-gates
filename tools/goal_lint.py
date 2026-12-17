#!/usr/bin/env python3
"""Machine gate for `dead-end-prohibition-goal` and `relax-then-ratchet`.

Validates a research goal specification JSON before spending hours of agent compute:
- Enforces method + structural-invariant prohibition (rejects result-only prohibitions).
- Rejects candidate-menu anchoring (naming guesses inside the goal).
- Requires exact scoring metric + scoring instrument + hour-2 finite-size cost gate.
- Checks primary vs. secondary constraints and explicit relaxation grants.
- Audits the agent's Minute-1 restatement for 6 silent escape hatches.

No external dependencies (Python 3.9+ stdlib only).
Exit 0 = RUN, Exit 1 = REWRITE (with concrete diagnostics).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

RESULT_ONLY_PATTERNS = [
    re.compile(r"^\s*(be\s+)?(faster|better|lower|smaller|cheaper|stronger)\s+than\b", re.I),
    re.compile(r"^\s*beat\s+(the\s+)?(leader|incumbent|baseline|record)\b", re.I),
    re.compile(r"^\s*improve\s+(the\s+)?(score|constant|runtime|circuit)\b", re.I),
]

ANCHOR_PATTERNS = [
    re.compile(r"\b(try|consider|maybe\s+use|candidates?\s*:|such\s+as|e\.g\.|for\s+example)\b", re.I),
    re.compile(r"\boption\s*[12a-b]\b", re.I),
]

# Six silent escape hatches models smuggle into a Minute-1 restatement
ESCAPE_HATCHES: list[tuple[str, re.Pattern[str], re.Pattern[str]]] = [
    (
        "quantum-vs-classical drift",
        re.compile(r"\bclassical\b", re.I),
        re.compile(r"\b(quantum|grover|shor)\b", re.I),
    ),
    (
        "exact-vs-approximate drift",
        re.compile(r"\b(exact|deterministic|zero[- ]error|bit[- ]exact)\b", re.I),
        re.compile(r"\b(approximate|heuristic|probabilistic|monte[- ]carlo|allow\s+errors?)\b", re.I),
    ),
    (
        "kernel-axiom escape (native_decide/sorry/axiom)",
        re.compile(r"\b(standard\s+axioms?|no\s+sorry|no\s+native_decide|kernel[- ]checked)\b", re.I),
        re.compile(r"\b(native_decide|admit|sorry|trusted\s+oracle)\b", re.I),
    ),
    (
        "width/cap relaxation not granted",
        re.compile(r"\b(strict|fixed\s+cap|Q\s*<=\s*\d+|max_q)\b", re.I),
        re.compile(r"\b(unbounded\s+width|ignore\s+cap|extra\s+ancillas?\s+uncounted)\b", re.I),
    ),
    (
        "asymptotic-only escape on finite-size benchmark",
        re.compile(r"\b(finite[- ]size|evaluator|Q\s*[x*]\s*T|hour[- ]?2|n\s*=\s*\d+)\b", re.I),
        re.compile(r"\b(asymptotic\s+only|up\s+to\s+constants?|big[- ]O\s+only)\b", re.I),
    ),
    (
        "hidden classical oracle/precomputation escape",
        re.compile(r"\b(no\s+oracle|no\s+precomp|self[- ]contained|uniform)\b", re.I),
        re.compile(r"\b(precomputed\s+table|classical\s+oracle|hardcoded\s+lookup)\b", re.I),
    ),
]


def lint_goal(spec: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    target = str(spec.get("target", "")).strip()
    metric = str(spec.get("metric", "")).strip()
    instrument = str(spec.get("instrument", "")).strip()
    banned_method = str(spec.get("prohibited_method", "")).strip()
    banned_inv = str(spec.get("prohibited_invariant", "")).strip()
    reference = str(spec.get("reference", "")).strip()

    if not target:
        errors.append("MISSING target: state exact complexity class or numeric score to beat.")
    if not metric:
        errors.append("MISSING metric: state exact scored quantity (e.g. 'time * space', 'L_q[1/2, c]').")
    if not instrument:
        errors.append("MISSING instrument: name the exact evaluator/checker/proof-kernel that scores progress.")

    if not banned_method:
        errors.append("MISSING prohibited_method: name the field's dead-end method to exclude.")
    else:
        for pat in RESULT_ONLY_PATTERNS:
            if pat.search(banned_method):
                errors.append(
                    f"RESULT-ONLY PROHIBITION: '{banned_method}' excludes a score, not a method. "
                    "Name the mechanism everyone uses (e.g. 'smoothness-based relation collection')."
                )
                break
        for pat in ANCHOR_PATTERNS:
            if pat.search(banned_method) or pat.search(target):
                errors.append(
                    "ANCHORING DETECTED: goal lists candidate replacements ('try/such as/option'). "
                    "Remove candidate guesses; prohibit the dead end and let search find new ground."
                )
                break

    if not banned_inv:
        errors.append(
            "MISSING prohibited_invariant: name the structural bottleneck behind the dead end "
            "(e.g. 'relation set drawn from a smooth-number factor base' or 'a lattice step with |det| > 1') "
            "so the agent cannot reinvent the same dead end under a new name."
        )

    if not reference:
        warnings.append("NO reference attached: attach one prior draft or leader bundle to translate from.")

    # Candidate list field check
    if spec.get("candidate_replacements"):
        errors.append(
            "ANCHORING FIELD: 'candidate_replacements' is non-empty. Do not anchor discovery to your own guesses."
        )

    # Finite-size benchmark hour-2 gate
    is_finite = bool(spec.get("finite_size_benchmark", False))
    gate_hours = spec.get("cost_gate_hours")
    if is_finite:
        if gate_hours is None or float(gate_hours) > 2.0:
            errors.append(
                f"MISSING/LATE COST GATE: finite_size_benchmark=true requires cost_gate_hours <= 2.0 (got {gate_hours!r})."
            )
    elif gate_hours is None:
        warnings.append("No cost_gate_hours set; set a finite check (e.g. 3.0h status check / 2.0h on finite benchmarks).")

    # Primary vs secondary constraints (relax-then-ratchet)
    primary = spec.get("primary_constraints", [])
    secondary = spec.get("secondary_constraints", [])
    grants = spec.get("grants", [])
    if not isinstance(primary, list) or not primary:
        errors.append("MISSING primary_constraints: list non-negotiable properties of the result.")
    if secondary and not grants:
        warnings.append("secondary_constraints listed without explicit grants: declare what may relax in Stage 1.")

    # Check OR-target cardinality (0 or 1 alternative, never a menu)
    or_targets = spec.get("or_targets", [])
    if isinstance(or_targets, list) and len(or_targets) > 1:
        errors.append(
            f"OR-TARGET MENU ({len(or_targets)} alternatives): allow at most 1 alternative target, never a menu."
        )

    # Minute-1 restatement check
    restatement = spec.get("restatement")
    if restatement is not None:
        rest_str = str(restatement).strip()
        if not rest_str:
            errors.append("EMPTY restatement: capture the agent's Minute-1 restatement before letting the run proceed.")
        else:
            # Verify key tokens of prohibited_method survive in restatement
            key_tokens = [
                t.lower()
                for t in re.findall(r"[A-Za-z0-9_+-]{4,}", banned_method)
                if t.lower() not in {"with", "from", "that", "this", "using", "method", "approach", "based", "without"}
            ]
            if key_tokens and not any(tok in rest_str.lower() for tok in key_tokens):
                errors.append(
                    f"RESTATEMENT DROPPED PROHIBITION: none of {key_tokens[:5]} appeared in restatement."
                )
            # Check escape hatches against primary constraints + target
            goal_text = " ".join([target, metric, banned_method, banned_inv] + [str(x) for x in primary])
            grant_text = " ".join(str(g) for g in grants)
            for label, req_pat, esc_pat in ESCAPE_HATCHES:
                if req_pat.search(goal_text) and esc_pat.search(rest_str) and not esc_pat.search(grant_text):
                    errors.append(f"RESTATEMENT ESCAPE HATCH ({label}): restatement smuggled ungranted relaxation.")

    return errors, warnings


def sample_spec() -> dict[str, Any]:
    return {
        "target": "deterministic classical discrete-log algorithm for any finite field at L_q[1/2, c] with c <= 4",
        "metric": "leading constant c in L_q[1/2, c], with (time, space) measured at small sizes",
        "instrument": "Lean 4 kernel proof of correctness plus same-machine timing against baby-step giant-step",
        "prohibited_method": "smoothness-based relation collection (index calculus, number field sieve)",
        "prohibited_invariant": "any intermediate object whose size depends on a smooth-number factor base",
        "or_targets": ["polynomial-space variant at L_q[1/2, 2c]"],
        "reference": "prior finite-field draft (frozen tag dlog-v1)",
        "finite_size_benchmark": True,
        "cost_gate_hours": 2.0,
        "primary_constraints": [
            "classical deterministic algorithm",
            "exact answer on every valid input",
            "standard axioms only on the executable path",
        ],
        "secondary_constraints": ["space polynomial in log q", "leading constant c <= 4"],
        "grants": ["Stage 1 may assume GRH while proving the mechanism", "parallel subagents after a 60-minute stall"],
        "restatement": (
            "Find a classical deterministic discrete-log algorithm for any finite field at L_q[1/2, c] with c <= 4, "
            "proven correct in Lean under standard axioms, that makes no use of smoothness-based relation collection "
            "or any smooth-number factor base; Stage 1 may assume GRH, with an hour-2 timing gate against "
            "baby-step giant-step on the same machine."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint a research goal spec for dead-end-prohibition-goal and relax-then-ratchet.")
    ap.add_argument("spec", nargs="?", help="Path to goal spec JSON (use '-' for stdin).")
    ap.add_argument("--print-template", action="store_true", help="Print a valid template JSON and exit 0.")
    args = ap.parse_args(argv)

    if args.print_template:
        print(json.dumps(sample_spec(), indent=2))
        return 0
    if not args.spec:
        ap.error("provide a spec JSON path or --print-template")

    raw = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
    spec = json.loads(raw)
    errors, warnings = lint_goal(spec)
    verdict = "RUN" if not errors else "REWRITE"
    out = {"verdict": verdict, "errors": errors, "warnings": warnings}
    print(json.dumps(out, indent=2))
    return 0 if verdict == "RUN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
