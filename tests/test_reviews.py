import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import icpp as pf


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = pf.review(pf.DEMO, "2026-06-15", "Cedar Quay Clinic")
        cls.sample = cls.report["reviews"]

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def custom(self, name, content, on="2026-06-15"):
        filename = pf.PLUGINS[name][1]
        header = (pf.DEMO / filename).read_text().splitlines()[0]
        (self.tmp / filename).write_text(header + "\n" + content, encoding="utf-8-sig")
        return pf.review(self.tmp, on, "Fixture", name)["reviews"][name]

    def test_dollar_equivalent_only_at_fixed_rate(self):
        riyal = self.custom("commercial", "A,Q,X,SAR,100,0,0,475,37.50")
        self.assertEqual(riyal["metric"], "SAR +375.00 (USD +100.00)")
        self.assertIn("pending 37.50 (USD 10.00)", riyal["items"][0]["detail"])
        self.assertNotIn("USD", self.custom("commercial", "A,Q,X,EUR,100,0,0,475,0")["metric"])

    def test_case(self):
        self.assertEqual(list(self.sample), list(pf.PLUGINS))
        self.assertEqual(sum(v["count"] for v in self.sample.values()), 22)

    def test_decisions(self):
        self.assertEqual(self.sample["lead"]["metric"], "1")
        self.assertEqual(self.sample["lead"]["items"][0]["days_late"], 3)

    def test_no_untested_closure(self):
        with self.assertRaisesRegex(ValueError, "missing evidence"):
            self.custom("lead", "AA,Choose,PM,2026-06-14,Zone A,decided,")

    def test_same_day_decision(self):
        self.assertEqual(self.custom("lead", "A,Choose,PM,2026-06-15,X,open,")["metric"], "0")

    def test_drawing_issues(self):
        self.assertEqual(self.sample["design"]["metric"], "1")
        result = self.custom("design", "A,B,03,3,construction,C\nB,C,R,R,withdrawn,D\nD,A,,,review,E")
        self.assertEqual(result["metric"], "3")
        self.assertEqual(len(result["items"][2]["issues"]), 2)

    def test_budget_bridge(self):
        self.assertEqual(self.sample["commercial"]["totals"], {
            "approved": "500000.00", "forecast": "515000.00", "variance": "15000.00",
            "pending": "8000.00", "scenario": "523000.00",
        })

    def test_credit_and_decimals(self):
        r = self.custom("commercial", "X,Package,QS,EUR,0.40,-0.10,0.10,0.20,-0.01")
        self.assertEqual(r["totals"]["variance"], "0.00")
        self.assertEqual(r["totals"]["scenario"], "0.29")

    def test_mixed_currencies(self):
        with self.assertRaisesRegex(ValueError, "mixed currencies"):
            self.custom("commercial", "A,Q,X,EUR,1,0,0,0,0\nB,W,Y,SAR,0,0,0,0,0")

    def test_invalid_money(self):
        for token in ("", "NaN", "Infinity", "1e3", "-5", "0.015", "2 000"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                self.custom("commercial", f"A,Q,X,EUR,1,0,0,{token},0")

    def test_network(self):
        controls = self.sample["controls"]
        self.assertEqual(controls["duration_days"], 9)
        self.assertEqual(controls["finish_boundary"], "2026-06-24")
        self.assertEqual(controls["critical"], ["A10", "A20", "A40", "A50"])
        self.assertEqual(next(x for x in controls["items"] if x["id"] == "A30")["float_days"], 3)

    def test_parallel_milestone(self):
        r = self.custom("controls", "C,Join,PM,0,A B\nB,Work,Team,2,\nA,Other,Team,2,", "2024-02-28")
        self.assertEqual(r["finish_boundary"], "2024-03-01")
        self.assertEqual(set(r["critical"]), {"A", "B", "C"})

    def test_invalid_networks(self):
        for rows, error in [
            ("A,X,Y,1,B\nB,X,Y,1,A", "cycle"),
            ("A,X,Y,1,B", "unknown predecessor"),
            ("A,X,Y,1,A A", "repeated link"),
            ("A,X,Y,-4,", "calendar days"),
            ("A,X,Y,1.5,", "calendar days"),
        ]:
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, error):
                self.custom("controls", rows)

    def test_field_queue(self):
        items = self.sample["field"]["items"]
        self.assertEqual([r["id"] for r in items if r["flag"]], ["RFI-17", "NCR-03"])
        self.assertEqual(items[0]["days_late"], 2)
        self.assertEqual(items[1]["state"], "no closure evidence")

    def test_due_today(self):
        r = self.custom("field", "A,Door,Lead,2026-06-15,open,")
        self.assertEqual(r["metric"], "1")
        self.assertEqual(r["items"][0]["days_late"], 0)

    def test_handover(self):
        r = self.sample["handover"]
        self.assertEqual(r["metric"], "3 / 5")
        self.assertEqual(r["systems"]["Air handling"], {"documented": 1, "total": 3})
        self.assertTrue(r["items"][2]["flag"])

    def test_unknown_status(self):
        with self.assertRaisesRegex(ValueError, "status"):
            self.custom("handover", "A,HVAC,Log,Lead,okay,E1")

    def test_bad_dates(self):
        for value in ["2026-02-30", "20260615", "tomorrow"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.custom("controls", "A,Test,Owner,5,", value)

    def test_invalid_csv(self):
        for content in ["", "A,X,Y,1", "A,X,Y,1,,", "A,X,Y,1,\na,Z,Y,2,", ",X,Y,1,", '"A,X,Y,1,']:
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.custom("controls", content)

    def test_header_drift(self):
        for header in ("id,task,owner,days,days", "id,task,owner,days,wrong"):
            (self.tmp / "activities.csv").write_text(header + "\nA,X,Y,1,")
            with self.assertRaisesRegex(ValueError, "expected columns"):
                pf.review(self.tmp, "2026-01-01", "Fixture", "controls")

    def test_reports_escape_untrusted_text(self):
        probe = "<script>alert(1)</script> [x](file:///private)"
        data = {"title": probe, "as_of": "2026-06-15", "reviews": {}}
        self.assertNotIn("<script>", pf.render_html(data))
        self.assertNotIn("[x](", pf.render_text(data, True))
        self.assertIn("&lt;script&gt;", pf.render_html(data))

    def test_report_snapshots(self):
        for extension, generated in [
            ("html", pf.render_html(self.report)), ("md", pf.render_text(self.report, True))
        ]:
            path = pf.ROOT / "examples" / f"report.{extension}"
            self.assertEqual(path.read_text(encoding="utf-8").strip(), generated.strip())

    def test_initialise(self):
        dest = self.tmp / "new"
        pf.initialise(dest)
        self.assertEqual(len(list(dest.glob("*.csv"))), 6)
        with self.assertRaises(FileExistsError):
            pf.initialise(dest)
        for path in dest.glob("*.csv"):
            with path.open(newline="") as stream:
                self.assertEqual(len(list(csv.reader(stream))), 1)

    def test_cli_only_and_overwrite_protection(self):
        dest = self.tmp / "out.json"
        cmd = [sys.executable, str(pf.ROOT / "icpp.py"), "demo", "--only", "field",
               "--format", "json", "--out", str(dest)]
        result = subprocess.run(cmd, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(json.loads(dest.read_text(encoding="utf-8"))["reviews"]), ["field"])
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_search(self):
        self.assertTrue(any("cost-forecast" in row for row in pf.find("forecast cost")))
        self.assertTrue(any("F01" in row for row in pf.find("EXPRO")))


if __name__ == "__main__":
    unittest.main()
