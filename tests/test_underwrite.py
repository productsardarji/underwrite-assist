"""Tests the demo's own SQL (read from index.html) with DuckDB in Python.
Run: python tests/test_underwrite.py   (needs: pip install duckdb)"""
import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from underwrite import Lender

class Intake(unittest.TestCase):
    def test_missing_documents(self):
        r = Lender().intake()["APP-1043"]; self.assertEqual((r["missing_n"], r["status"]), (2, "missing documents"))
    def test_low_confidence_holds_file(self):
        self.assertEqual(Lender().intake()["APP-1044"]["status"], "needs a check")
    def test_correction_releases_file(self):
        u = Lender(); u.do("confirm", DOC="D030", FIELD="annual_income", VALUE=117200, WHO="Mei")
        self.assertEqual(u.intake()["APP-1044"]["status"], "ready")
        self.assertAlmostEqual([i for i in u.income() if i["app_id"] == "APP-1044"][0]["documented_income"], 116000)
    def test_upload_completes_file(self):
        u = Lender()
        for t in ("bank_statement", "employment_letter"): u.do("upload", APP="APP-1043", TYPE=t)
        self.assertEqual(u.intake()["APP-1043"]["status"], "ready")

class Affordability(unittest.TestCase):
    def setUp(self): self.u = Lender(); self.r = self.u.ratios()
    def test_stress_test(self):
        for r in self.r.values(): self.assertAlmostEqual(r["qualifying_rate"], max(r["contract_rate"] + 2, 5.25))
    def test_insurance_premium(self):
        self.assertAlmostEqual(self.r["APP-1042"]["insurance_premium"], 0.031); self.assertEqual(self.r["APP-1045"]["insurance_premium"], 0)
    def test_semi_annual_compounding(self):
        r = self.r["APP-1042"]; rm = (1 + r["qualifying_rate"] / 200) ** (1 / 6) - 1; n = r["amort_years"] * 12
        self.assertAlmostEqual(r["payment_m"], r["loan"] * rm / (1 - (1 + rm) ** -n), places=6)
    def test_mismatch_and_breach(self):
        r = self.r["APP-1042"]; self.assertGreater(r["worst_mismatch"], 0.05); self.assertIn("TDS over 44%", r["breaches"])
    def test_stated_income_hides_breach(self):
        self.u.do("set_basis", APP="APP-1042", BASIS="stated", WHO="t"); self.assertEqual(self.u.ratios()["APP-1042"]["breaches"], "")
    def test_routing(self):
        self.assertEqual(self.u.routing()["APP-1042"]["approval_level"], "Senior underwriter")
        self.assertEqual(Lender(TDS_MAX=0.42).routing()["APP-1042"]["approval_level"], "Credit committee")
    def test_condition_fixes_tds(self):
        self.u.do("pay_off", APP="APP-1042", DEBT="Car loan"); self.assertEqual(self.u.ratios()["APP-1042"]["breaches"], "")

class Value(unittest.TestCase):
    def test_touch_time_and_guardrail(self):
        v = Lender().value(); p, c = v["pilot"], v["control"]
        se = math.sqrt(p["touch_sd"] ** 2 / p["files"] + c["touch_sd"] ** 2 / c["files"])
        self.assertLess(p["touch_min"] - c["touch_min"] + 1.96 * se, 0)
        self.assertLessEqual(p["qa_defect_rate"], c["qa_defect_rate"]); self.assertEqual(p["exceptions_outside_policy"], 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
