#!/usr/bin/env python3
"""Self-check and negative-control suite for `research-gates`.

Applies `negative-control-suite`, `standalone-spec-audit` and `clean-clone-release-gate`
to the collection itself:
  1. Verifies the exact ten-skill inventory, YAML frontmatter, README and WORKFLOW coverage, and local links.
  2. Runs positive ground-truth checks and failing negative controls on every tool in `tools/`.
  3. No external dependencies (Python 3.9+ stdlib only). Exit 0 iff every check passes.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / "tools"

EXPECTED_SKILLS = [
    "baseline-before-claim",
    "checkpoint-before-pivot",
    "clean-clone-release-gate",
    "dead-end-prohibition-goal",
    "leading-constant-ledger",
    "negative-control-suite",
    "relax-then-ratchet",
    "special-case-ladder",
    "standalone-spec-audit",
    "verification-scope-ledger",
]


def run_tool(script: str, args: list[str], stdin_obj: object | None = None) -> tuple[int, dict]:
    cmd = [sys.executable, str(TOOLS / script), *args]
    inp = json.dumps(stdin_obj) if stdin_obj is not None else None
    proc = subprocess.run(cmd, input=inp, text=True, capture_output=True, check=False)
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"{script} {args} produced non-JSON stdout={proc.stdout!r} stderr={proc.stderr!r}") from exc
    return proc.returncode, payload


def check_structure() -> None:
    actual = sorted(p.parent.name for p in ROOT.glob("*/SKILL.md"))
    assert actual == EXPECTED_SKILLS, f"Skill mismatch: got {actual}, want {EXPECTED_SKILLS}"

    for name in EXPECTED_SKILLS:
        text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        assert m, f"{name}/SKILL.md missing YAML frontmatter"
        fm = m.group(1)
        nm = re.search(r"^name:\s*(.+)$", fm, re.M)
        dm = re.search(r"^description:\s*(.+)$", fm, re.M)
        assert nm and nm.group(1).strip().strip('"\'') == name, f"{name}/SKILL.md frontmatter name mismatch"
        assert dm and len(dm.group(1).strip()) >= 30, f"{name}/SKILL.md description too short"

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    workflow = (ROOT / "WORKFLOW.md").read_text(encoding="utf-8")
    for name in EXPECTED_SKILLS:
        assert name in readme, f"README.md missing skill {name}"
        assert name in workflow, f"WORKFLOW.md missing skill {name}"
    assert "nine skills" not in readme.lower(), "README.md miscounts 'nine skills'; there are ten."
    assert "nine skills" not in workflow.lower(), "WORKFLOW.md miscounts 'nine skills'; there are ten."

    rc, res = run_tool("checkpoint_gate.py", ["check-links", str(ROOT)])
    assert rc == 0 and res["verdict"] == "LINKS_OK", f"Broken links: {res}"
    print(f"[PASS] structure: 10/10 skills, frontmatter, README/WORKFLOW, {res['links_checked']} local links OK")


def check_goal_lint() -> None:
    rc, tmpl = run_tool("goal_lint.py", ["--print-template"])
    assert rc == 0

    # Positive control
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=tmpl)
    assert rc == 0 and res["verdict"] == "RUN", f"Valid template rejected: {res}"

    # Neg-1: Result-only prohibition
    bad1 = dict(tmpl, prohibited_method="faster than index calculus")
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=bad1)
    assert rc == 1 and any("RESULT-ONLY" in e for e in res["errors"]), f"Neg-1 missed: {res}"

    # Neg-2: Candidate-menu anchoring
    bad2 = dict(tmpl, target="beat the constant 4, try elliptic nets or option 1")
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=bad2)
    assert rc == 1 and any("ANCHORING" in e for e in res["errors"]), f"Neg-2 missed: {res}"

    # Neg-3: Minute-1 restatement escape hatch (classical -> quantum, exact -> approximate)
    bad3 = dict(
        tmpl,
        restatement="Find an approximate heuristic quantum algorithm without smoothness-based relation collection.",
    )
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=bad3)
    assert rc == 1 and any("ESCAPE HATCH" in e for e in res["errors"]), f"Neg-3 missed: {res}"

    # Neg-4: Finite-size benchmark with hour-16 cost gate
    bad4 = dict(tmpl, finite_size_benchmark=True, cost_gate_hours=16.0)
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=bad4)
    assert rc == 1 and any("COST GATE" in e for e in res["errors"]), f"Neg-4 missed: {res}"

    # Neg-5: Missing structural invariant
    bad5 = dict(tmpl, prohibited_invariant="")
    rc, res = run_tool("goal_lint.py", ["-"], stdin_obj=bad5)
    assert rc == 1 and any("prohibited_invariant" in e for e in res["errors"]), f"Neg-5 missed: {res}"

    print("[PASS] goal_lint.py: 1 positive + 5 negative controls caught")


def check_cost_ledger() -> None:
    # 1. Transcript-03 formula C(c) = max(6/c + 3c/4, 12/c) -> c = sqrt(8), C = 3*sqrt(2)
    opt_spec = {
        "mode": "optimize",
        "combine": "max",
        "param_range": [0.5, 10.0],
        "current_c": math.sqrt(8.0),
        "certified_floor": 3.464102,
        "terms": {"quadrature_plus_enum": "6.0/c + 0.75*c", "frequency": "12.0/c"},
        "what_if": [
            {"name": "quadrature_3_4_to_2_3", "override_terms": {"quadrature_plus_enum": "6.0/c + (2.0/3.0)*c"}},
            {"name": "freq_12_to_9", "override_terms": {"frequency": "9.0/c"}},
        ],
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=opt_spec)
    assert rc == 0
    assert abs(res["c_opt"] - math.sqrt(8.0)) < 1e-4, f"Wrong c_opt: {res}"
    assert abs(res["value_opt"] - 3.0 * math.sqrt(2.0)) < 1e-4, f"Wrong value_opt: {res}"
    assert res["verdict"] == "CHANGE_OR_PIVOT"

    # 2. Hidden-floor trap: narrowing the 'output' stage to 800 while 'main_loop' stays at 1000
    #    saves no peak, pays extra time -> DROP with a hidden-floor warning
    hf_spec = {
        "mode": "exchange",
        "incumbent": {
            "Q_components": {"setup": 900, "main_loop": 1000, "output": 1000},
            "T_components": {"setup": 300000, "main_loop": 800000, "output": 100000},
        },
        "candidate": {
            "narrowed_component": "output",
            "Q_components": {"setup": 900, "main_loop": 1000, "output": 800},
            "T_components": {"setup": 300000, "main_loop": 840000, "output": 100000},
        },
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=hf_spec)
    assert rc == 0 and res["verdict"] == "DROP" and res["hidden_floor_warning"], f"Hidden-floor trap missed: {res}"

    # 3. Product-score win despite a time regression (peak 1000 -> 800 pays for +170,000 time units)
    win_spec = {
        "mode": "exchange",
        "incumbent": {"Q_components": {"setup": 900, "main_loop": 1000}, "T_components": {"setup": 300000, "main_loop": 800000, "output": 100000}},
        "candidate": {"Q_components": {"setup": 700, "main_loop": 800}, "T_components": {"setup": 320000, "main_loop": 950000, "output": 100000}},
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=win_spec)
    assert rc == 0 and res["verdict"] == "WIN" and res["delta_score"] < -1e8, f"Product win missed: {res}"

    # 4. Nonlinear sweep (partial optimum vs exhaustion)
    sw_win = {
        "mode": "sweep",
        "base_Q": 1000,
        "base_T": 1200000,
        "external_Q_floor": 990,
        "points": [{"dQ": 12, "dT": 6000.0}, {"dQ": 26, "dT": 20000.0}],
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=sw_win)
    assert rc == 0 and res["verdict"] == "PARTIAL_OPTIMUM" and res["best_point"]["dQ"] == 12, f"Sweep optimum missed: {res}"

    sw_dead = {
        "mode": "sweep",
        "base_Q": 1000,
        "base_T": 1200000,
        "points": [{"dQ": 1, "dT": 1300.0}, {"dQ": 2, "dT": 2800.0}, {"dQ": 12, "dT": 28000.0}],
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=sw_dead)
    assert rc == 0 and res["verdict"] == "AXIS_CLOSED_BY_EXHAUSTION", f"Axis closure missed: {res}"

    # 5. Marginal return knapsack under a 15,000,000-unit budget cap
    kn_spec = {
        "mode": "knapsack",
        "budget_cap": 15_000_000,
        "budget_used": 0,
        "levers": [
            {"name": "low_return_scan", "gain": 6_500_000, "cost": 10_000_000},
            {"name": "small_table_merge", "gain": 1_200_000, "cost": 400_000},
            {"name": "loop_fusion", "gain": 15_000_000, "cost": 10_000_000},
        ],
    }
    rc, res = run_tool("cost_ledger.py", ["-"], stdin_obj=kn_spec)
    assert rc == 0
    sel = [r["name"] for r in res["ranked_levers"] if r["selected"]]
    assert sel == ["small_table_merge", "loop_fusion"], f"Return knapsack mis-ranked: {res}"

    print("[PASS] cost_ledger.py: optimize (exact sqrt(8)), hidden floor, time-regression win, nonlinear sweep, return knapsack")


def check_scope_audit() -> None:
    good = {
        "weakest_link": "interpolation node count in the coefficient recovery step",
        "human_review_status": "none yet; machine-checked only",
        "verifiers": [
            {
                "name": "interval_verifier",
                "negative_controls": [
                    {"name": "lowered_precision_mutant", "rejected_as_expected": True},
                    {"name": "flipped_table_entry_mutant", "rejected_as_expected": True},
                ],
                "shortcut_threshold_documented": True,
                "tested_above_shortcut": True,
                "degeneracy_or_skew_stress": ["rank_4_sign_ambiguity", "128_way_cvp_tie", "p=7_640_bit_interval"],
            }
        ],
        "claims": [
            {
                "id": "C1",
                "kind": "cost",
                "instrument": "same_host_timer_vs_bsgs",
                "scope": "whole solve of 2^x = 12 mod 23",
                "status": "executed",
                "branch": "general (long-interval path)",
                "verdict_claim": "progress",
                "reported_as_measured": True,
                "reported_as_whole": True,
                "baseline": {"same_machine": True, "same_inputs": True, "paired_metrics": True},
                "compares_failure_counts": True,
                "xor_diff_inputs": 0,
            }
        ],
    }
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=good)
    assert rc == 0 and res["verdict"] == "ESTABLISHED", f"Valid ledger rejected: {res}"

    # Neg-1: Vacuous verifier
    b1 = json.loads(json.dumps(good))
    b1["verifiers"][0]["negative_controls"] = []
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=b1)
    assert rc == 1 and any("VACUOUS" in e for e in res["errors"]), f"Neg-1 missed: {res}"

    # Neg-2: Static estimate mixed into measured table
    b2 = json.loads(json.dumps(good))
    b2["claims"][0]["status"] = "static"
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=b2)
    assert rc == 1 and any("static estimate reported" in e for e in res["errors"]), f"Neg-2 missed: {res}"

    # Neg-3: Propagation of SUSPENDED dependency
    b3 = json.loads(json.dumps(good))
    b3["claims"].append(
        {
            "id": "C0_prelim",
            "instrument": "script",
            "scope": "preliminary sweep",
            "status": "executed",
            "branch": "general",
            "suspended": True,
        }
    )
    b3["claims"][0]["depends_on"] = ["C0_prelim"]
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=b3)
    assert rc == 1 and any("SUSPENDED" in e for e in res["errors"]), f"Neg-3 missed: {res}"

    # Neg-4: Net failure-count comparison without XOR diff
    b4 = json.loads(json.dumps(good))
    del b4["claims"][0]["xor_diff_inputs"]
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=b4)
    assert rc == 1 and any("REDISTRIBUTION" in e for e in res["errors"]), f"Neg-4 missed: {res}"

    # Neg-5: Progress without paired same-machine baseline
    b5 = json.loads(json.dumps(good))
    b5["claims"][0]["baseline"]["same_machine"] = False
    rc, res = run_tool("scope_audit.py", ["-"], stdin_obj=b5)
    assert rc == 1 and any("UNBASELINE-CHECKED" in e for e in res["errors"]), f"Neg-5 missed: {res}"

    # Neg-6: Dependency scan catches forbidden token and honors whitelist
    with tempfile.TemporaryDirectory(prefix="research-gates-dep-") as tmp:
        tp = Path(tmp)
        (tp / "good.rs").write_text("fn ok() { let x = 1; }\n", encoding="utf-8")
        (tp / "allowed_prim.rs").write_text("fn is_prime() { minFac(7); }\n", encoding="utf-8")
        (tp / "bad.rs").write_text("fn cheat() { native_decide(); }\n", encoding="utf-8")
        rc, res = run_tool(
            "scope_audit.py",
            ["--dep-scan", str(tp), "--forbid", r"\bnative_decide\b", "--forbid", r"\bminFac\b", "--allow", r"allowed_prim\.rs:minFac"],
        )
        assert rc == 1 and res["verdict"] == "FORBIDDEN_DEP" and len(res["hits"]) == 1, f"Dep scan failed: {res}"
        (tp / "bad.rs").unlink()
        rc, res = run_tool(
            "scope_audit.py",
            ["--dep-scan", str(tp), "--forbid", r"\bnative_decide\b", "--forbid", r"\bminFac\b", "--allow", r"allowed_prim\.rs:minFac"],
        )
        assert rc == 0 and res["verdict"] == "CLEAN", f"Dep scan whitelist failed: {res}"

    print("[PASS] scope_audit.py: 1 positive + 5 ledger negative controls + dep-scan forbid/whitelist")


def check_checkpoint_gate() -> None:
    with tempfile.TemporaryDirectory(prefix="research-gates-cktest-") as tmp:
        tp = Path(tmp)
        src = tp / "src"
        src.mkdir()
        (src / "a.txt").write_text("hello world\n", encoding="utf-8")
        (src / "b.bin").write_bytes(b"\x00\x01\x02\x03" * 64)
        tgz = tp / "ckpt.tar.gz"

        # Positive checkpoint + cap pass
        rc, res = run_tool("checkpoint_gate.py", ["checkpoint", str(src), str(tgz), "--cap-bytes", "10000"])
        assert rc == 0 and res["verdict"] == "PIVOT_SAFE" and res["files_verified"] == 2, f"Checkpoint failed: {res}"

        # Neg-1: Cap exceeded -> HOLD
        rc, res = run_tool("checkpoint_gate.py", ["checkpoint", str(src), str(tgz), "--cap-bytes", "10"])
        assert rc == 1 and res["verdict"] == "HOLD", f"Cap-exceeded control missed: {res}"

        # Positive compare-builds (identical)
        f1 = tp / "exp1.bin"
        f2 = tp / "exp2.bin"
        data = b"A" * 1000
        f1.write_bytes(data)
        f2.write_bytes(data)
        rc, res = run_tool("checkpoint_gate.py", ["compare-builds", str(f1), str(f2)])
        assert rc == 0 and res["verdict"] == "MATCH", f"Identical compare failed: {res}"

        # Neg-2: 3-byte drift (as from auto-generated names) -> MISMATCH with exact offset and count
        f2.write_bytes(data[:500] + b"XYZ" + data[503:])
        rc, res = run_tool("checkpoint_gate.py", ["compare-builds", str(f1), str(f2)])
        assert rc == 1 and res["verdict"] == "MISMATCH" and res["diff"]["first_diff_offset"] == 500 and res["diff"]["differing_bytes"] == 3, (
            f"3-byte diff control missed: {res}"
        )

    print("[PASS] checkpoint_gate.py: archive+extract hash verify, cap gate, identical match, 3-byte drift detector")


def main() -> int:
    check_structure()
    check_goal_lint()
    check_cost_ledger()
    check_scope_audit()
    check_checkpoint_gate()
    print("ALL_CHECKS_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
