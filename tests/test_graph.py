import json
import subprocess
import sys
import unittest

from icpp import ROOT
from studio.graph import analyse, impact, fronts, loops

REVIEW = json.loads((ROOT / "examples/review/review.json").read_text(encoding="utf-8"))


class GraphTests(unittest.TestCase):
    def test_root_cause_ranks_first(self):
        brief = analyse(REVIEW)
        self.assertEqual(brief["priorities"][0]["node"], "DEC-04")
        self.assertEqual(brief["priorities"][0]["critical_path"], ["A20", "A40", "A50"])

    def test_requires_runs_from_prerequisite(self):
        result = impact(REVIEW, "HO-02")
        self.assertEqual([r["record"] for r in result["affects"]], ["A40", "A50"])
        self.assertEqual(result["critical"], ["A40", "A50"])

    def test_impact_lists_cited_evidence(self):
        result = impact(REVIEW, "RFI-17")
        cost = next(r for r in result["affects"] if r["record"] == "C-20")
        self.assertEqual(cost["evidence"], ["E0025", "E0026"])
        self.assertIn("M-204", [r["record"] for r in result["held_up_by"]])

    def test_fronts_and_loops(self):
        edges = [dict(start=a, relation="precedes", end=b, eid="E1") for a, b in
                 [("A", "B"), ("B", "C"), ("C", "A"), ("X", "Y")]]
        self.assertEqual(fronts(edges), [["A", "B", "C"], ["X", "Y"]])
        self.assertEqual(loops(edges), [["A", "B", "C"]])

    def test_brief_is_much_smaller_than_review(self):
        self.assertLess(len(json.dumps(analyse(REVIEW))) * 5, len(json.dumps(REVIEW)))

    def test_cli(self):
        out = subprocess.check_output([sys.executable, "-B", str(ROOT / "brief.py"), str(ROOT / "examples/review"),
                                       "--impact", "DEC-04"], cwd=ROOT, encoding="utf-8")
        self.assertIn("A50", out)
        bad = subprocess.run([sys.executable, "-B", str(ROOT / "brief.py"), str(ROOT / "examples/review"),
                              "--impact", "NOPE"], cwd=ROOT, capture_output=True)
        self.assertNotEqual(bad.returncode, 0)
