#!/usr/bin/env python3
"""Bottleneck, exchange-rate, hidden-floor and marginal-return solver for
`leading-constant-ledger`, `baseline-before-claim` and `relax-then-ratchet`.

Four modes:
  1. `optimize`  : Minimise a named one-parameter formula (`sum` or `max` of terms) over c in [lo, hi],
                   showing whether parameter tuning is exhausted and ranking structural what-ifs.
  2. `exchange`  : Exact exchange rate on a product score `peak(Q) * sum(T)` (for example peak space times
                   total time), hidden external floor detection (another component pins the peak, so
                   narrowing this one buys no score), and the exact stop line.
  3. `sweep`     : Marginal sweep across discrete steps (dQ = 1, 2, ..., k) to expose a profitable partial
                   ratchet or to close an axis by exhaustion.
  4. `knapsack`  : Marginal return ranker (`gain / cost`, for example time saved per evaluation second or per
                   archive byte) under a global budget cap.

No external dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SAFE_MATH: dict[str, Any] = {
    "sqrt": math.sqrt,
    "log": math.log,
    "log2": math.log2,
    "exp": math.exp,
    "pow": pow,
    "abs": abs,
    "min": min,
    "max": max,
    "pi": math.pi,
}


def eval_term(expr: str, c: float) -> float:
    return float(eval(expr, {"__builtins__": {}}, {**SAFE_MATH, "c": c}))  # noqa: S307


def eval_formula(terms: dict[str, str], combine: str, c: float) -> tuple[float, dict[str, float]]:
    vals = {name: eval_term(expr, c) for name, expr in terms.items()}
    if combine == "max":
        score = max(vals.values())
    elif combine == "sum":
        score = sum(vals.values())
    else:
        raise ValueError(f"unsupported combine={combine!r}; use 'max' or 'sum'")
    return score, vals


def golden_min(terms: dict[str, str], combine: str, lo: float, hi: float, grid: int = 2000) -> tuple[float, float]:
    # Coarse grid search (handles non-smooth max kinks cleanly) + local golden refinement
    best_c = lo
    best_v = math.inf
    step = (hi - lo) / grid
    for i in range(grid + 1):
        c = lo + i * step
        v, _ = eval_formula(terms, combine, c)
        if v < best_v:
            best_v, best_c = v, c
    a = max(lo, best_c - 2 * step)
    b = min(hi, best_c + 2 * step)
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        x1 = b - phi * (b - a)
        x2 = a + phi * (b - a)
        v1, _ = eval_formula(terms, combine, x1)
        v2, _ = eval_formula(terms, combine, x2)
        if v1 < v2:
            b = x2
        else:
            a = x1
    c_star = 0.5 * (a + b)
    v_star, _ = eval_formula(terms, combine, c_star)
    return c_star, v_star


def cmd_optimize(spec: dict[str, Any]) -> dict[str, Any]:
    terms: dict[str, str] = spec["terms"]
    combine: str = spec.get("combine", "max")
    lo, hi = float(spec["param_range"][0]), float(spec["param_range"][1])
    current_c = spec.get("current_c")
    c_star, v_star = golden_min(terms, combine, lo, hi)
    _, star_terms = eval_formula(terms, combine, c_star)

    tuning_gap = 0.0
    verdict = "CHANGE_OR_PIVOT"
    current_val = None
    if current_c is not None:
        current_val, _ = eval_formula(terms, combine, float(current_c))
        tuning_gap = current_val - v_star
        if tuning_gap > 1e-4 * max(1.0, abs(v_star)):
            verdict = "TUNE_FIRST"

    what_if_rows = []
    for row in spec.get("what_if", []):
        mod_terms = dict(terms)
        mod_terms.update(row["override_terms"])
        wc, wv = golden_min(mod_terms, combine, lo, hi)
        _, wvals = eval_formula(mod_terms, combine, wc)
        what_if_rows.append(
            {
                "change": row["name"],
                "c_opt": round(wc, 6),
                "value": round(wv, 6),
                "delta_vs_opt": round(wv - v_star, 6),
                "binding_terms": {k: round(v, 6) for k, v in wvals.items()},
                "status": "ASSUMPTION_UNPROVED",
            }
        )
    what_if_rows.sort(key=lambda r: r["value"])

    floor_info = None
    if "certified_floor" in spec:
        fl = float(spec["certified_floor"])
        meas = float(spec.get("measured", current_val if current_val is not None else v_star))
        floor_info = {
            "measured": round(meas, 6),
            "formula_opt": round(v_star, 6),
            "certified_floor": round(fl, 6),
            "headroom_above_floor": round(v_star - fl, 6),
            "implementation_gap": round(meas - v_star, 6),
        }

    return {
        "mode": "optimize",
        "combine": combine,
        "c_opt": round(c_star, 6),
        "value_opt": round(v_star, 6),
        "terms_at_opt": {k: round(v, 6) for k, v in star_terms.items()},
        "current_c": current_c,
        "current_value": round(current_val, 6) if current_val is not None else None,
        "tuning_gap": round(tuning_gap, 6),
        "verdict": verdict,
        "three_column_floor": floor_info,
        "what_if_table": what_if_rows,
    }


def cmd_exchange(spec: dict[str, Any]) -> dict[str, Any]:
    # Incumbent: Q_eff = max(components.Q), T_sum = sum(components.T)
    inc = spec["incumbent"]
    cand = spec["candidate"]

    inc_q = max(float(v) for v in inc["Q_components"].values())
    inc_t = sum(float(v) for v in inc["T_components"].values())
    inc_score = inc_q * inc_t

    cand_q_map = {k: float(v) for k, v in cand["Q_components"].items()}
    cand_t_map = {k: float(v) for k, v in cand["T_components"].items()}
    cand_q = max(cand_q_map.values())
    cand_t = sum(cand_t_map.values())
    cand_score = cand_q * cand_t

    binders = [k for k, v in cand_q_map.items() if abs(v - cand_q) < 1e-9]
    hidden_floor_warning = None
    target_block = cand.get("narrowed_component")
    if target_block and target_block in cand_q_map:
        q_target = cand_q_map[target_block]
        other_floor = max((v for k, v in cand_q_map.items() if k != target_block), default=0.0)
        if other_floor > q_target:
            hidden_floor_warning = (
                f"HIDDEN FLOOR ACTIVE: narrowing '{target_block}' to {q_target:g} is masked by external floor "
                f"{other_floor:g} (bound by {binders}). Score gain from extra narrowing below {other_floor:g} is ZERO."
            )

    dq = inc_q - cand_q
    dt = cand_t - inc_t
    # Max total T at cand_q that still matches inc_score:
    stop_line_total_t = inc_score / cand_q
    dt_budget = stop_line_total_t - inc_t
    margin_t = stop_line_total_t - cand_t
    t_per_q_threshold = (dt_budget / dq) if dq > 0 else 0.0
    t_per_q_actual = (dt / dq) if dq > 0 else math.inf

    verdict = "WIN" if cand_score < inc_score else ("TIE" if abs(cand_score - inc_score) < 1e-6 else "DROP")
    return {
        "mode": "exchange",
        "incumbent": {"Q_eff": inc_q, "T_sum": round(inc_t, 3), "score": round(inc_score, 3)},
        "candidate": {
            "Q_eff": cand_q,
            "Q_binders": binders,
            "T_sum": round(cand_t, 3),
            "score": round(cand_score, 3),
        },
        "delta_score": round(cand_score - inc_score, 3),
        "delta_score_pct": round(100.0 * (cand_score - inc_score) / inc_score, 4),
        "dQ_saved": dq,
        "dT_paid": round(dt, 3),
        "stop_line_max_T_sum": round(stop_line_total_t, 3),
        "dT_budget": round(dt_budget, 3),
        "margin_T": round(margin_t, 3),
        "threshold_T_per_Q": round(t_per_q_threshold, 3),
        "actual_T_per_Q": round(t_per_q_actual, 3) if math.isfinite(t_per_q_actual) else None,
        "hidden_floor_warning": hidden_floor_warning,
        "verdict": verdict,
    }


def cmd_sweep(spec: dict[str, Any]) -> dict[str, Any]:
    q0 = float(spec["base_Q"])
    t0 = float(spec["base_T"])
    q_floor = float(spec.get("external_Q_floor", 0.0))
    base_score = max(q0, q_floor) * t0

    rows = []
    best_row = None
    prev_dq = 0.0
    prev_dt = 0.0
    for pt in sorted(spec["points"], key=lambda x: float(x["dQ"])):
        dq = float(pt["dQ"])
        dt = float(pt["dT"])
        q_eff = max(q0 - dq, q_floor)
        score = q_eff * (t0 + dt)
        budget = (base_score / q_eff) - t0
        margin = budget - dt
        marg_rate = (dt - prev_dt) / (dq - prev_dq) if dq > prev_dq else 0.0
        row = {
            "dQ": dq,
            "Q_eff": q_eff,
            "floor_hit": q0 - dq < q_floor,
            "dT": round(dt, 3),
            "dT_budget": round(budget, 3),
            "margin_T": round(margin, 3),
            "avg_T_per_Q": round(dt / dq, 3) if dq > 0 else 0.0,
            "marginal_T_per_Q": round(marg_rate, 3),
            "score": round(score, 3),
            "delta_score": round(score - base_score, 3),
            "profitable": margin > 0,
        }
        rows.append(row)
        if best_row is None or row["score"] < best_row["score"]:
            best_row = row
        prev_dq, prev_dt = dq, dt

    any_win = any(r["profitable"] for r in rows)
    verdict = "PARTIAL_OPTIMUM" if any_win else "AXIS_CLOSED_BY_EXHAUSTION"
    return {
        "mode": "sweep",
        "base_Q_eff": max(q0, q_floor),
        "base_T": t0,
        "base_score": round(base_score, 3),
        "best_point": best_row if any_win else None,
        "verdict": verdict,
        "curve": rows,
    }


def cmd_knapsack(spec: dict[str, Any]) -> dict[str, Any]:
    budget = float(spec["budget_cap"])
    used = float(spec.get("budget_used", 0.0))
    slack = budget - used
    items = []
    for it in spec["levers"]:
        gain = float(it["gain"])
        cost = float(it["cost"])
        roi = math.inf if cost <= 0 and gain > 0 else (gain / cost if cost > 0 else -math.inf)
        items.append({"name": it["name"], "gain": gain, "cost": cost, "roi": roi})
    items.sort(key=lambda x: x["roi"], reverse=True)

    picked = []
    rem = slack
    tot_gain = 0.0
    for it in items:
        take = it["gain"] > 0 and it["cost"] <= rem
        if take:
            rem -= it["cost"]
            tot_gain += it["gain"]
        picked.append(
            {
                "name": it["name"],
                "gain": it["gain"],
                "cost": it["cost"],
                "roi": "INF" if math.isinf(it["roi"]) else round(it["roi"], 4),
                "selected": take,
            }
        )
    return {
        "mode": "knapsack",
        "budget_cap": budget,
        "initial_slack": round(slack, 3),
        "remaining_slack": round(rem, 3),
        "total_gain_selected": round(tot_gain, 3),
        "ranked_levers": picked,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cost-ledger solver for research-gates (optimize, exchange, sweep, knapsack).")
    ap.add_argument("spec", help="Path to JSON spec (use '-' for stdin).")
    args = ap.parse_args(argv)
    raw = sys.stdin.read() if args.spec == "-" else Path(args.spec).read_text(encoding="utf-8")
    spec = json.loads(raw)
    mode = spec.get("mode", "optimize")
    dispatch = {
        "optimize": cmd_optimize,
        "exchange": cmd_exchange,
        "sweep": cmd_sweep,
        "knapsack": cmd_knapsack,
    }
    if mode not in dispatch:
        raise SystemExit(f"unknown mode {mode!r}; choose from {sorted(dispatch)}")
    res = dispatch[mode](spec)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
