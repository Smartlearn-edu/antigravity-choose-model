import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import advisor as a

def phase(**kw):
    base = dict(phase_type="architecture", kind="cosmetic", files=1, layers=1, precedent="exact",
                requirements_clear=True, static_types=True, tests_cover=True, touches=[])
    return {**base, **kw}

def runs(model, ok, n=3, pt="core_backend_api"):
    return [dict(phase_type=pt, actual_model=model, first_try_pass=ok, rework_rounds=0)] * n

MID = dict(phase_type="core_backend_api", kind="feature", files=3, layers=2, precedent="similar", tests_cover=False, static_types=False)

def rec(records, **kw):
    return a.evaluate({"phases": [phase(**{**MID, **kw})]}, records)["phases"][0]["recommended_model"]

class T(unittest.TestCase):
    def test_trivial_is_cheapest(self):
        self.assertEqual(a.score(phase())["tier"], 0)
    def test_gate(self):
        self.assertEqual(a.score(phase(touches=["db_schema"]))["tier"], 3)
    def test_missing_fact(self):
        p = phase(); del p["tests_cover"]
        with self.assertRaises(ValueError): a.score(p)
    def test_climbs_past_two_failing_tiers(self):
        base = a.NAMES.index(rec([]))
        bad = runs(a.NAMES[base], False) + runs(a.NAMES[base + 1], False)
        self.assertEqual(rec(bad), a.NAMES[min(a.TOP, base + 2)])
    def test_moves_down_when_proven(self):
        base = a.NAMES.index(rec([]))
        self.assertEqual(rec(runs(a.NAMES[base - 1], True)), a.NAMES[base - 1])
    def test_gate_needs_five_runs(self):
        self.assertNotEqual(rec(runs(a.NAMES[2], True), touches=["auth"]), a.NAMES[2])
        self.assertEqual(rec(runs(a.NAMES[2], True, 5), touches=["auth"]), a.NAMES[2])
    def test_audit_not_weaker_than_builder(self):
        out = a.evaluate({"phases": [phase(touches=["auth"]), phase(phase_type="verification_audit")]}, [])
        self.assertEqual(out["phases"][1]["recommended_model"], a.NAMES[4])

unittest.main()
