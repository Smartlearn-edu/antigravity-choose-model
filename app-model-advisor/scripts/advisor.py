#!/usr/bin/env python3
"""Antigravity model advisor. Stdlib only. Settings come from ../config.json."""
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text(encoding="utf-8"))
LADDER = CONFIG["ladder"]
NAMES = [m["model"] for m in LADDER]
TOP = len(NAMES) - 1
LOG_PATH = Path.home() / ".gemini/config/model-advisor" / CONFIG["log_file"]
WINDOW, MIN_N, PROBE_N = 10, 3, 5

# touch -> (blast radius, minimum tier, gate name)
TOUCHES = {
    "data_backfill": (3, 4, "db_migration"), "payments": (3, 4, "security"),
    "db_schema": (2, 3, "db_migration"), "auth": (2, 3, "security"),
    "concurrency": (2, 3, "concurrency"), "untrusted_input": (1, 2, "security"),
    "public_api": (1, 2, "public_api"), "memory_perf": (1, 2, "memory_perf"),
    "n_plus_one": (1, 2, "n_plus_one"), "privacy_backup": (2, 2, "privacy_or_backup"),
    "core_compat": (1, 2, "core_compat"),
}
KINDS = {"cosmetic": 0, "internal": 1, "feature": 2}
PRECEDENT = {"exact": 0, "similar": 1, "none": 2}
FACTS = ("phase_type", "kind", "files", "layers", "precedent", "requirements_clear",
         "static_types", "tests_cover", "touches")


def score(phase):
    """Derive all scores from checkable facts. Missing or unknown facts are errors."""
    missing = [k for k in FACTS if k not in phase]
    if missing:
        raise ValueError(f"{phase.get('name', '?')}: missing facts {missing}")
    for key, allowed in (("phase_type", CONFIG["phase_types"]), ("kind", KINDS), ("precedent", PRECEDENT)):
        if phase[key] not in allowed:
            raise ValueError(f"{key}={phase[key]!r}; allowed: {list(allowed)}")
    for key in ("requirements_clear", "static_types", "tests_cover"):
        if not isinstance(phase[key], bool):
            raise ValueError(f"{key} must be true or false")
    unknown = [t for t in phase["touches"] if t not in TOUCHES]
    if unknown:
        raise ValueError(f"unknown touches {unknown}; allowed: {list(TOUCHES)}")

    hits = [TOUCHES[t] for t in phase["touches"]]
    files, layers = int(phase["files"]), int(phase["layers"])
    blast = max([KINDS[phase["kind"]]] + [h[0] for h in hits])
    coupling = (0 if files <= 1 else 1) if layers <= 1 else (2 if layers <= 3 else 3)
    novelty = min(3, PRECEDENT[phase["precedent"]] + (not phase["requirements_clear"]))
    oracle = 2 * phase["tests_cover"] + phase["static_types"]
    risk = 2 * blast + coupling + novelty - oracle
    tier = max(0, min(TOP, risk // 2))
    floor = max([h[1] for h in hits], default=0)
    return {"risk_index": risk, "blast_radius": blast, "coupling": coupling, "novelty": novelty,
            "verification_strength": oracle, "floor": floor,
            "gates": sorted({h[2] for h in hits}), "tier": max(tier, floor)}


def load(path=None):
    path = path or LOG_PATH
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def stats(records):
    buckets = {}
    for r in records:
        buckets.setdefault((r.get("phase_type"), r.get("actual_model")), []).append(r)
    result = {}
    for key, items in buckets.items():
        items = items[-WINDOW:]  # recent runs only, models change
        n = len(items)
        tokens = [x["tokens"] for x in items if x.get("tokens")]
        result[key] = {
            "n": n,
            "pass_rate": round(100 * sum(x.get("first_try_pass") is True for x in items) / n, 1),
            "avg_rework": round(sum(x.get("rework_rounds", 0) for x in items) / n, 2),
            "avg_tokens": round(sum(tokens) / len(tokens)) if tokens else None,
        }
    return result


def failing(s):
    return bool(s) and s["n"] >= MIN_N and (s["pass_rate"] < 65 or s["avg_rework"] >= 1.5)


def healthy(s):
    return bool(s) and s["n"] >= MIN_N and not failing(s)


def calibrate(phase_type, tier, floor, blast, cal):
    get = lambda t: cal.get((phase_type, NAMES[t]))
    notes, start = [], tier
    while tier < TOP and failing(get(tier)):  # check every tier on the way up
        notes.append(f"{NAMES[tier]} is failing {get(tier)}")
        tier += 1
    if failing(get(tier)):
        notes.append("WARNING: the top tier is failing too; split the phase or review by hand")
    if tier == start:  # your own record beats the estimate; below a gate it needs more runs
        for t in range(tier):
            if healthy(get(t)) and (t >= floor or (phase_type != "verification_audit" and get(t)["n"] >= PROBE_N)):
                tier = t
                notes.append(f"Moved down: {NAMES[t]} has passed here {get(t)}")
                break
    probe = None
    s = get(tier)
    if tier > floor and blast < 3 and healthy(s) and s["n"] >= PROBE_N and (get(tier - 1) or {}).get("n", 0) < MIN_N:
        probe = NAMES[tier - 1]
    basis = f"Calibrated {s}" if s and s["n"] >= MIN_N else f"Prior (uncalibrated, n={s['n'] if s else 0})"
    return tier, notes, basis, probe


PAIRS = CONFIG["pairs"]  # planner -> executor, cheapest first; index 1 is the everyday default
CLASSES = ["trivial", "normal", "risky"]


def orchestrate(plan, records):
    """One Orchestrator pair for the whole task. Only logged failures raise it."""
    scores = [score(p) for p in plan["phases"]
              if p["phase_type"] not in ("verification_audit", "verification_tests")]
    if not scores:
        raise ValueError("plan has no implementation phase")
    gates = sorted({g for s in scores for g in s["gates"]})
    kind = "risky" if gates else "trivial" if max(s["tier"] for s in scores) <= 1 else "normal"
    cal = stats([{**r, "phase_type": r.get("task_class"), "actual_model": r.get("pair")}
                 for r in records if r.get("pair")])
    i, notes = (0 if kind == "trivial" else 1), []
    while i < len(PAIRS) - 1 and failing(cal.get((kind, PAIRS[i]))):
        notes.append(f"{PAIRS[i]} is failing on {kind} tasks: {cal[(kind, PAIRS[i])]}")
        i += 1
    if not notes and i == 1 and healthy(cal.get((kind, PAIRS[0]))):
        i = 0
        notes.append(f"{PAIRS[0]} has passed on {kind} tasks: {cal[(kind, PAIRS[0])]}")
    if failing(cal.get((kind, PAIRS[i]))):
        notes.append("WARNING: the strongest pair is failing too; split the task")
    return {"task_name": plan.get("task_name"), "task_class": kind, "orchestrator": PAIRS[i],
            "review_by_hand": gates, "notes": notes}


def evaluate(plan, records):
    cal, results, built, prev = stats(records), [], 0, None
    for phase in plan["phases"]:
        s = score(phase)
        tier, floor = s["tier"], s["floor"]
        if phase["phase_type"] == "verification_audit":
            floor = max(floor, built, min(built + 1, 4))  # audit goes up a tier, to Neon (High) at most
            tier = max(tier, floor)
        tier, notes, basis, probe = calibrate(phase["phase_type"], tier, floor, s["blast_radius"], cal)
        if phase["phase_type"] not in ("verification_audit", "verification_tests"):
            built = max(built, tier)
        move = ("START" if prev is None else "KEEP" if tier == prev
                else "SWITCH UP ↑" if tier > prev else "SWITCH DOWN ↓")
        prev = tier
        results.append({"name": phase.get("name", phase["phase_type"]), "phase_type": phase["phase_type"],
                        "transition": move, "recommended_model": NAMES[tier],
                        "alternative": LADDER[tier].get("alternative"), "scores": s,
                        "evidence_basis": basis, "notes": notes, "try_cheaper": probe})
    return {"task_name": plan.get("task_name"), "phases": results}


def main(argv=None):
    p = argparse.ArgumentParser(description=CONFIG["title"])
    sub = p.add_subparsers(dest="cmd", required=True)
    ev = sub.add_parser("evaluate")
    ev.add_argument("--input")
    ev.add_argument("--single", action="store_true", help="per-phase single models")
    task = sub.add_parser("log-task", help="log an Orchestrator run")
    task.add_argument("--task-class", required=True, choices=CLASSES)
    task.add_argument("--pair", required=True, choices=PAIRS)
    task.add_argument("--pass", dest="passed", required=True, choices=["true", "false"])
    task.add_argument("--rework", type=int, default=0)
    sub.add_parser("stats")
    log = sub.add_parser("log")
    log.add_argument("--phase-type", required=True, choices=CONFIG["phase_types"])
    log.add_argument("--recommended", required=True)
    log.add_argument("--actual")
    log.add_argument("--pass", dest="passed", required=True, choices=["true", "false"])
    log.add_argument("--rework", type=int, default=0)
    log.add_argument("--tokens", type=int, help="tokens used, if known")
    log.add_argument("--stack", default="unspecified")
    log.add_argument("--notes", default="")
    a = p.parse_args(argv)
    if a.cmd == "evaluate":
        raw = Path(a.input).read_text(encoding="utf-8") if a.input else sys.stdin.read()
        try:
            out = (evaluate if a.single else orchestrate)(json.loads(raw), load())
        except (ValueError, KeyError) as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
    elif a.cmd in ("log", "log-task"):
        if a.cmd == "log-task":
            out = {"task_class": a.task_class, "pair": a.pair,
                   "first_try_pass": a.passed == "true", "rework_rounds": a.rework}
        else:
            out = {"timestamp": datetime.now(timezone.utc).isoformat(), "phase_type": a.phase_type,
                   "recommended_model": a.recommended, "actual_model": a.actual or a.recommended,
                   "first_try_pass": a.passed == "true", "rework_rounds": a.rework,
                   "tokens": a.tokens, "stack": a.stack, "notes": a.notes}
            for m in (out["recommended_model"], out["actual_model"]):
                if m not in NAMES and not m.startswith("Claude "):
                    p.error(f"unknown model {m!r}; use one of {NAMES} or a Claude model")
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(out) + "\n")
    else:
        out = [{"phase_type": k[0], "model": k[1], **v} for k, v in stats(load()).items() if k[1]]
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
