from datetime import datetime
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from icpp import ROOT
from studio import programme, rates
from studio.routes import plan

SAMPLES = ROOT / "examples/precon"
READY = all(find_spec(m) for m in ("numpy", "scipy", "pdfplumber", "reportlab", "openpyxl", "PIL"))


class ScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = programme.load(SAMPLES / "Schedule-baseline.xer")
        cls.new = programme.load(SAMPLES / "Schedule-update.xer")

    def test_codes_become_names(self):
        task = next(t for t in self.new["tasks"].values() if t["id"] == "HR110")
        self.assertEqual((task["wbs"], task["wbs_code"]), ("Structure > Foundations", "2.1"))
        self.assertEqual(task["kind"], "Task")

    def test_calendar_hours(self):
        cal = programme.Calendar(dict(clndr_name="x", day_hr_cnt="8", clndr_data=
            "(0||CalendarData()((0||DaysOfWeek()((0||1()())(0||2()((0||0(s|08:00|f|12:00)())(0||1(s|13:00|f|17:00)())))"
            "(0||3()((0||0(s|08:00|f|16:00)())))))(0||Exceptions()((0||0(d|46085)())))))"))
        monday = datetime(2026, 3, 2)
        self.assertEqual(cal.between(monday.replace(hour=8), monday.replace(hour=17)), 8)
        self.assertEqual(cal.between(monday.replace(hour=17), monday.replace(hour=8)), -8)
        self.assertEqual(cal.between(monday.replace(hour=17), datetime(2026, 3, 3, 8)), 0)
        self.assertEqual(cal.holidays, 1)

    def test_durations_agree_with_the_calendar(self):
        for t in self.old["tasks"].values():
            if t["kind"] == "Task":
                self.assertAlmostEqual(t["calendar"].between(t["planned_start"], t["planned_finish"]) / t["calendar"].hours, t["duration"])

    def test_planted_problems(self):
        found = {i["check"]: [t["id"] for t in i["items"]] for i in programme.review(self.new)}
        self.assertEqual(found["No successor"], ["HR320"])
        self.assertEqual(found["Out of sequence"], ["HR100"])
        self.assertEqual(set(found["Negative float"]), {"HR305", "HR310", "HR900"})
        self.assertEqual(found["Long activities"], ["HR305"])
        why = next(i["why"] for i in programme.review(self.new) if i["check"] == "Negative float")
        self.assertIn("a date limit", why)
        self.assertEqual({i["check"] for i in programme.review(self.old)}, {"No holidays", "Date limits", "Mostly critical"})

    def test_driving_chain(self):
        self.assertEqual([t["id"] for t in programme.chain(self.new)], ["HR300", "HR305", "HR310", "HR900"])
        self.assertEqual([t["id"] for t in programme.chain(self.old)][-2:], ["HR310", "HR900"])

    def test_comparison(self):
        found = {i["check"]: i for i in programme.compare(self.old, self.new)}
        self.assertEqual({t["id"] for t in found["Added activities"]["items"]}, {"HR305", "HR320"})
        self.assertIn("Offices ready for use +35", found["Moved milestones"]["detail"])
        self.assertEqual(programme.compare(self.old, self.old), [])

    def test_other_files_are_rejected(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "plan.xer"
            path.write_text("not a schedule", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not a Primavera"):
                programme.load(path)


class RateTests(unittest.TestCase):
    def test_planted_problems(self):
        out = rates.check(list(rates.rows(rates.read(SAMPLES / "Rates-sample.csv"))))
        found = {i["check"]: [r["id"] for r in i["items"]] for i in out["issues"]}
        self.assertEqual(found, {"No source": ["R-09"], "Unit not recognised": ["R-10"], "Total does not add up": ["R-05", "R-07"],
                                 "Labour hours do not agree": ["R-06"], "Price below cost": ["R-04"], "Hourly cost out of line": ["R-05"],
                                 "Margin out of line": ["R-04"]})
        wall = next(w for w in out["work"] if w["id"] == "R-01")
        self.assertEqual((wall["labour_hours"], wall["crew_days"]), (256.0, 8.0))

    def test_units(self):
        self.assertAlmostEqual(rates.unit("C.L.F.")[1], 30.48)
        self.assertAlmostEqual(rates.unit("M.S.F.")[1], 92.90304)
        self.assertEqual(rates.unit("m³")[2], "m3")
        self.assertIsNone(rates.unit("M"))
        self.assertNotEqual(rates.unit("B.C.Y.")[2], rates.unit("L.C.Y.")[2])

    def test_ordinary_registers_are_not_rates(self):
        self.assertFalse(rates.is_rates("id,package,owner,currency,budget,changes,incurred,remaining,pending".split(",")))
        self.assertFalse(rates.is_rates("id,task,owner,days,after".split(",")))


class MeaningTests(unittest.TestCase):
    def test_every_workflow_defines_itself(self):
        import csv
        with (ROOT / "docs/terms.csv").open(encoding="utf-8", newline="") as stream:
            terms = {r["skill"]: r for r in csv.DictReader(stream)}
        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            text = path.read_text(encoding="utf-8")
            row = terms[path.parent.name]
            self.assertIn(f"**{row['term']}.** {row['definition']} {row['why']}", text, path)
            self.assertIn("GLOSSARY.md", text, path)

    def test_glossary_ships_with_every_plugin(self):
        source = (ROOT / "GLOSSARY.md").read_bytes()
        for folder in (ROOT / "plugins").glob("icpp-*"):
            self.assertEqual((folder / "GLOSSARY.md").read_bytes(), source)
        for word in ("WBS name", "Activity", "Cost item", "Total float", "Daily output"):
            self.assertIn(word, source.decode("utf-8"))

    def test_routing(self):
        self.assertEqual(plan("xer")["skills"], ["critical-path"])
        self.assertEqual(plan("rates")["skills"], ["rate-review"])
        self.assertEqual(plan("Pre-Construction")["skills"], plan("preconstruction")["skills"])


@unittest.skipUnless(READY, "Install requirements.txt to test the review engine.")
class StudioTests(unittest.TestCase):
    def run_review(self, names, prompt):
        from review import run
        from verify import verify
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "in"
            folder.mkdir()
            for name in names:
                shutil.copy(SAMPLES / name, folder)
            dest, d = run(folder, prompt, "2026-03-23", "Harbour Row", Path(temp) / "out")
            verify(dest, folder)
            return d, (dest / "ICPP-Brief.md").read_text(encoding="utf-8"), sorted(p.name for p in dest.iterdir())

    def test_schedule_review(self):
        d, brief, files = self.run_review(["Schedule-baseline.xer", "Schedule-update.xer"], "schedule")
        text = " ".join(f["detail"] for f in d["findings"])
        self.assertIn("Driving chain. 4 linked activities", text)
        self.assertIn("Moved milestones", text)
        self.assertIn("Schedule-Activities.csv", files)
        self.assertEqual(d["gaps"], [])
        self.assertIn("**WBS.**", brief)
        self.assertTrue(any("WBS Envelope" in e["text"] for e in d["evidence"]))

    def test_rate_review(self):
        d, brief, _ = self.run_review(["Rates-sample.csv"], "rates")
        text = " ".join(f["detail"] for f in d["findings"])
        self.assertIn("Price below cost", text)
        self.assertIn("**Cost item.**", brief)
        self.assertFalse(any(g["file"] == "rate-review" for g in d["gaps"]))

    def test_plugin_copies_run_alone(self):
        for script, sample in (("icpp-controls/programme.py", "Schedule-update.xer"), ("icpp-commercial/rates.py", "Rates-sample.csv")):
            out = subprocess.check_output([sys.executable, "-B", str(ROOT / "plugins" / script), str(SAMPLES / sample)], text=True, encoding="utf-8")
            self.assertIn("meaning", json.loads(out))


if __name__ == "__main__":
    unittest.main()
