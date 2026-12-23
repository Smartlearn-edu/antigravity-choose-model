#!/usr/bin/env python3
"""
Deterministic, calibration-backed Antigravity model advisor for Moodle plugin development.
Uses Python 3 stdlib only.
"""

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

LOG_PATH = Path.home() / ".gemini" / "config" / "model-advisor" / "moodle-plugin-outcomes.jsonl"

# Ordered ladder of Antigravity models & thinking levels (index = capability/cost tier)
MODEL_LADDER: List[str] = [
    "Gemini Helium (Medium)",          # 0 - ultra-fast mechanical
    "Gemini 4 Hydrogen (Medium)",      # 1 - fast routine
    "Gemini 4 Hydrogen (High)",        # 2 - fast structured / tool-gated
    "Gemini 4 Neon (Medium)",          # 3 - sweet-spot feature engineering
    "Gemini 4 Neon (High)",            # 4 - complex multi-layer / audit
    "Gemini 4 Carbon (Medium)",        # 5 - frontier architecture / critical risk
    "Gemini 4 Carbon (High)",          # 6 - maximum depth frontier
]

PHASE_BASE_TIER: Dict[str, int] = {
    "boilerplate_lang": 0,
    "forms_settings_crud": 1,
    "verification_tests": 2,
    "frontend_amd_mustache": 3,
    "core_backend_api": 3,
    "mobile_app": 3,
    "privacy_backup_api": 4,
    "security_capabilities": 4,
    "verification_audit": 4,
    "db_schema_upgrade": 5,
    "architecture": 5,
}

# Moodle-specific hard escalation gates: flag -> (min_tier, reason)
HARD_GATES: Dict[str, Tuple[int, str]] = {
    "db_migration": (5, "Irreversible XMLDB install.xml / upgrade.php schema migration"),
    "security_auth": (4, "Capabilities, context checks, sesskey, or raw SQL security surface"),
    "n_plus_one_risk": (4, "Bulk DB query / zero-N+1 loop invariant"),
    "privacy_or_backup": (4, "Strict Moodle Privacy API or Backup2/Restore2 contract"),
    "moodle_core_compat": (4, "Moodle 5.x / Bootstrap 5.3 / modern hooks compatibility"),
    "cross_model_audit": (4, "Independent higher-tier audit to break confirmation bias"),
}


def load_outcomes(log_path: Path = LOG_PATH) -> List[Dict[str, Any]]:
    if not log_path.exists():
        return []
    records: List[Dict[str, Any]] = []
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def compute_calibration_stats(records: List[Dict[str, Any]]) -> Dict[Tuple[str, str], Dict[str, Any]]:
    buckets: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for r in records:
        pt = r.get("phase_type", "unknown")
        model = r.get("actual_model") or r.get("recommended_model", "unknown")
        buckets[(pt, model)].append(r)

    stats: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for key, items in buckets.items():
        n = len(items)
        passes = sum(1 for x in items if x.get("first_try_pass") is True)
        rework_total = sum(float(x.get("rework_rounds", 0)) for x in items)
        stats[key] = {
            "n": n,
            "pass_rate": round((passes / n) * 100, 1),
            "avg_rework": round(rework_total / n, 2),
        }
    return stats


def clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))


def evaluate_phase(
    phase: Dict[str, Any],
    cal_stats: Dict[Tuple[str, str], Dict[str, Any]],
) -> Dict[str, Any]:
    name = phase.get("name", "Unnamed phase")
    phase_type = phase.get("phase_type", "core_backend_api")
    blast = clamp(int(phase.get("blast_radius", 1)), 0, 3)
    coupling = clamp(int(phase.get("coupling", 1)), 0, 3)
    novelty = clamp(int(phase.get("novelty", 1)), 0, 3)
    verification = clamp(int(phase.get("verification_strength", 2)), 0, 3)
    flags: List[str] = list(phase.get("moodle_risk_flags", []))

    # Observable risk index (range -3 to +12):
    # Blast radius is weighted 2x because rework/damage cost scales nonlinearly with irreversibility.
    risk_index = (2 * blast) + coupling + novelty - verification

    if risk_index <= 0:
        score_tier = 0
    elif risk_index <= 2:
        score_tier = 1
    elif risk_index <= 4:
        score_tier = 2
    elif risk_index <= 6:
        score_tier = 3
    elif risk_index <= 8:
        score_tier = 4
    elif risk_index <= 10:
        score_tier = 5
    else:
        score_tier = 6

    base_tier = PHASE_BASE_TIER.get(phase_type, 3)
    tier = max(score_tier, base_tier)
    reasons: List[str] = [
        f"Risk index={risk_index} (blast={blast}, coupling={coupling}, novelty={novelty}, oracle={verification})"
    ]

    # Apply Moodle hard escalation gates
    for flag in flags:
        if flag in HARD_GATES:
            gate_tier, gate_reason = HARD_GATES[flag]
            # Upgrade security_auth to Carbon Medium if blast_radius == 3
            if flag == "security_auth" and blast == 3:
                gate_tier = max(gate_tier, 5)
            # Verification audit on blast_radius == 3 escalates to Carbon Medium
            if flag == "cross_model_audit" and blast == 3:
                gate_tier = max(gate_tier, 5)
            if gate_tier > tier:
                tier = gate_tier
            reasons.append(f"Gate [{flag}]: {gate_reason}")

    # Verification audit on high blast radius always gets at least Carbon Medium
    if phase_type == "verification_audit" and blast == 3 and tier < 5:
        tier = 5
        reasons.append("Critical blast-radius audit requires Carbon-level adversarial review")

    # Apply empirical calibration if available for (phase_type, chosen_model)
    chosen_model = MODEL_LADDER[clamp(tier, 0, len(MODEL_LADDER) - 1)]
    stat = cal_stats.get((phase_type, chosen_model))
    evidence_basis = "Prior (uncalibrated, n=0)"

    if stat:
        n = stat["n"]
        pr = stat["pass_rate"]
        rw = stat["avg_rework"]
        if n < 3:
            evidence_basis = f"Prior (low sample, n={n}, pass={pr}%, avg_rework={rw})"
        else:
            if pr < 65.0 or rw >= 1.5:
                new_tier = clamp(tier + 1, 0, len(MODEL_LADDER) - 1)
                old_model = chosen_model
                tier = new_tier
                chosen_model = MODEL_LADDER[tier]
                evidence_basis = (
                    f"Calibrated ESCALATION from {old_model} "
                    f"(n={n}, pass={pr}%, avg_rework={rw})"
                )
                reasons.append(f"Empirical failure rate on {old_model} triggered +1 tier escalation")
            else:
                evidence_basis = f"Calibrated (n={n}, pass={pr}%, avg_rework={rw})"

    return {
        "name": name,
        "phase_type": phase_type,
        "risk_index": risk_index,
        "tier": tier,
        "recommended_model": chosen_model,
        "evidence_basis": evidence_basis,
        "reasons": reasons,
    }


def recommend_orchestrator(phase_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not phase_results:
        return {"orchestrator": "Gemini 4 Neon (Medium)", "reason": "No phases provided"}
    tiers = [p["tier"] for p in phase_results]
    max_tier = max(tiers)
    min_tier = min(tiers)
    distinct_tiers = len(set(tiers))

    if len(phase_results) >= 2 and distinct_tiers >= 2 and max_tier >= 3:
        if max_tier >= 5:
            return {
                "orchestrator": "Orchestrator (Carbon)",
                "reason": (
                    f"Plan spans mixed tiers ({MODEL_LADDER[min_tier]} to {MODEL_LADDER[max_tier]}) "
                    "with critical architecture/DB/security phases; Carbon plans and audits while fast executor handles routine edits."
                ),
            }
        return {
            "orchestrator": "Orchestrator (Neon)",
            "reason": (
                f"Plan spans mixed tiers ({MODEL_LADDER[min_tier]} to {MODEL_LADDER[max_tier]}); "
                "Neon plans multi-file Moodle integration while fast executor handles boilerplate and routine edits."
            ),
        }
    return {
        "orchestrator": MODEL_LADDER[max_tier],
        "reason": "Uniform complexity across phases; a single model avoids unnecessary orchestration overhead.",
    }


def cmd_evaluate(args: argparse.Namespace) -> int:
    raw = sys.stdin.read() if not args.input else Path(args.input).read_text(encoding="utf-8")
    data = json.loads(raw)
    records = load_outcomes()
    cal_stats = compute_calibration_stats(records)

    phases = data.get("phases", [])
    results = [evaluate_phase(p, cal_stats) for p in phases]

    # Annotate explicit switch transitions
    prev_model: Optional[str] = None
    for r in results:
        if prev_model is None:
            r["transition"] = "START"
        elif r["recommended_model"] == prev_model:
            r["transition"] = "KEEP"
        else:
            prev_idx = MODEL_LADDER.index(prev_model)
            curr_idx = MODEL_LADDER.index(r["recommended_model"])
            direction = "SWITCH UP ↑" if curr_idx > prev_idx else "SWITCH DOWN ↓"
            r["transition"] = f"{direction} (from {prev_model})"
        prev_model = r["recommended_model"]

    output = {
        "domain": "moodle-plugin",
        "task_name": data.get("task_name", "Moodle Plugin Task"),
        "calibration_records_loaded": len(records),
        "single_session_option": recommend_orchestrator(results),
        "phase_recommendations": results,
    }
    print(json.dumps(output, indent=2))
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "domain": "moodle-plugin",
        "phase_type": args.phase_type,
        "recommended_model": args.recommended,
        "actual_model": args.actual or args.recommended,
        "first_try_pass": args.passed.lower() in ("true", "1", "yes", "y"),
        "rework_rounds": args.rework,
        "quota_feel": args.quota_feel,
        "notes": args.notes or "",
    }
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps({"logged": True, "path": str(LOG_PATH), "entry": entry}, indent=2))
    return 0


def cmd_stats(_args: argparse.Namespace) -> int:
    records = load_outcomes()
    stats = compute_calibration_stats(records)
    formatted = [
        {"phase_type": k[0], "model": k[1], **v}
        for k, v in sorted(stats.items())
    ]
    print(json.dumps({
        "domain": "moodle-plugin",
        "log_path": str(LOG_PATH),
        "total_records": len(records),
        "buckets": formatted,
    }, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Moodle Plugin Antigravity Model Advisor")
    sub = parser.add_subparsers(dest="command", required=True)

    p_eval = sub.add_parser("evaluate", help="Evaluate a JSON plan from stdin or --input")
    p_eval.add_argument("--input", help="Optional path to JSON plan file")
    p_eval.set_defaults(func=cmd_evaluate)

    p_log = sub.add_parser("log", help="Log an empirical phase outcome")
    p_log.add_argument("--phase-type", required=True)
    p_log.add_argument("--recommended", required=True)
    p_log.add_argument("--actual", default="")
    p_log.add_argument("--pass", dest="passed", required=True, help="true/false")
    p_log.add_argument("--rework", type=int, default=0)
    p_log.add_argument("--quota-feel", choices=["low", "medium", "high"], default="medium")
    p_log.add_argument("--notes", default="")
    p_log.set_defaults(func=cmd_log)

    p_stats = sub.add_parser("stats", help="Show calibration statistics")
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
