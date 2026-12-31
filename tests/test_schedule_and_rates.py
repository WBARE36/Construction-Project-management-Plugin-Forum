from datetime import datetime
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from icpp import DEMO, ROOT
from studio import health, programme, rates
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


class HealthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = programme.load(SAMPLES / "Schedule-baseline.xer")
        cls.new = programme.load(SAMPLES / "Schedule-update.xer")
        cls.points = {p["no"]: p for p in health.dcma(cls.new, cls.old)}

    def change(self):
        """Copy the baseline and edit it, so each point can be tested alone."""
        plan = programme.load(SAMPLES / "Schedule-baseline.xer")
        return plan, {t["id"]: t for t in plan["tasks"].values()}

    def test_fourteen_points_in_order(self):
        self.assertEqual(list(self.points), list(range(1, 15)))
        flagged = {n for n, p in self.points.items() if p["result"] == health.FLAG}
        self.assertEqual(flagged, {1, 6, 7, 8, 11, 13, 14})
        self.assertEqual((self.points[13]["value"], self.points[14]["value"], self.points[11]["value"]), ("0.88", "0.00", "100.0%"))
        self.assertEqual(self.points[10]["result"], health.SKIP)

    def test_points_without_evidence_stay_untested(self):
        points = {p["no"]: p for p in health.dcma(self.old)}
        self.assertEqual({n for n, p in points.items() if p["result"] == health.SKIP}, {10, 11, 13, 14})
        self.assertFalse([p for p in points.values() if p["result"] == health.FLAG])

    def test_each_link_and_date_rule(self):
        plan, _ = self.change()
        plan["links"][3].update(lag=-8)
        plan["links"][4].update(lag=16)
        plan["links"][5].update(kind="SS")
        points = {p["no"]: p for p in health.dcma(plan)}
        self.assertEqual([points[n]["value"] for n in (2, 3, 4)], ["12.5%", "12.5%", "87.5%"])
        self.assertEqual({points[n]["result"] for n in (2, 3, 4)}, {health.FLAG})
        plan, tasks = self.change()
        tasks["HR200"]["limits"] = [("CS_MSOB", datetime(2026, 4, 6))]
        tasks["HR210"]["limits"] = [("CS_MSOA", datetime(2026, 4, 20))]
        tasks["HR110"]["actual_start"] = datetime(2026, 5, 1)
        points = {p["no"]: p for p in health.dcma(plan)}
        self.assertEqual([t["id"] for t in points[5]["items"]], ["HR200"])
        self.assertEqual([t["id"] for t in points[9]["items"]], ["HR110"])

    def test_path_test_finds_blocked_delay_and_loops(self):
        plan, tasks = self.change()
        tasks["HR210"]["limits"] = [("CS_MANDSTART", datetime(2026, 4, 20)), ("CS_MANDFIN", datetime(2026, 5, 8))]
        point = health.dcma(plan)[11]
        self.assertEqual((point["result"], point["value"]), (health.FLAG, "1 of 6"))
        plan, tasks = self.change()
        plan["links"].append(dict(before=tasks["HR210"]["key"], after=tasks["HR100"]["key"], kind="FS", lag=0))
        points = health.dcma(plan)
        self.assertEqual(points[11]["value"], "Loop")
        self.assertEqual({i["id"]: i["level"] for i in health.prefill(plan, points)}["3.5"], health.MISSED)

    def test_rubric_score(self):
        self.assertEqual(sum(health.AREAS.values()), 100)
        items = health.blank()
        self.assertEqual(len(items), 63)
        self.assertIsNone(health.score(items)["score"])
        for i in items:
            i["level"] = health.MET
        self.assertEqual(health.score(items)["result"], "Ready for the approver to consider")
        items[0]["level"] = ""
        self.assertIn("Provisional", health.score(items)["result"])
        next(i for i in items if i["id"] == "3.5")["level"] = health.MISSED
        self.assertIn("Return for correction. Must-meet questions not met: 3.5", health.score(items)["result"])
        for i in items:
            i["level"] = health.PARTLY
        self.assertEqual((health.score(items)["score"], health.score(items)["result"]), (50.0, "Return for correction"))

    def test_judgement_stays_with_the_reviewer(self):
        items = {i["id"]: i for i in health.prefill(self.new, list(self.points.values()))}
        for number in ("1.2", "3.7", "4.4", "5.1", "6.4", "8.6"):
            self.assertEqual((items[number]["level"], items[number]["set_by"]), ("", "Reviewer"))
        self.assertTrue(items["6.1"]["evidence"].startswith("To confirm."))

    def test_rubric_text_agrees_everywhere(self):
        questions = {n: q for rows in health.RUBRIC.values() for n, q, _, _ in rows}
        folder = ROOT / "plugins/icpp-controls/skills/schedule-health/references"
        self.assertEqual((folder / "schedule-rubric.md").read_text(encoding="utf-8"), health.guide())
        used = 0
        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            text = path.read_text(encoding="utf-8")
            if "## Schedule questions" in text:
                for line in text.split("## Schedule questions")[1].split("\n## ")[0].splitlines():
                    if line.startswith("- "):
                        number, question = line[2:].split(" ", 1)
                        self.assertEqual(questions[number], question, path)
                        used += 1
        self.assertGreater(used, 40)

    @unittest.skipUnless(READY, "Install requirements.txt")
    def test_workbook_round_trip(self):
        import openpyxl
        with TemporaryDirectory() as temp:
            path = Path(temp) / "Schedule-Health.xlsx"
            points, items, _ = health.run(self.new, self.old)
            health.write_xlsx(path, self.new, points, items)
            book = openpyxl.load_workbook(path)
            self.assertEqual(book.sheetnames, ["Score", "DCMA 14 points", "Rubric"])
            sheet = book["Rubric"]
            for r in sheet.iter_rows(min_row=5):
                if r[0].value == "1.1":
                    r[4].value, r[7].value = health.MET, "Read with the planner"
                if r[0].value == "2.5":
                    r[4].value = health.MET
                if r[1].value == "WBS":
                    r[8].value = 30
            book.save(path)
            _, again, grade = health.run(self.new, self.old, health.read_rubric(path))
            by = {i["id"]: i for i in again}
            self.assertEqual((by["1.1"]["level"], by["1.1"]["note"], by["1.1"]["weight"]), (health.MET, "Read with the planner", 30))
            self.assertEqual(by["2.5"]["level"], health.MISSED)
            self.assertEqual(grade["areas"][0]["reviewed"], 1)
            sheet["E5"].value = "Excellent"
            book.save(path)
            with self.assertRaisesRegex(ValueError, "Use Met"):
                health.read_rubric(path)

    @unittest.skipUnless(READY, "Install requirements.txt")
    def test_formula_text_is_never_run(self):
        import openpyxl
        plan, tasks = self.change()
        tasks["HR200"]["name"] = "=HYPERLINK(1)"
        tasks["HR200"]["id"] = "=1+1"
        tasks["HR200"]["duration"] = 90
        with TemporaryDirectory() as temp:
            path = Path(temp) / "a.xlsx"
            points, items, _ = health.run(plan)
            health.write_xlsx(path, plan, points, items)
            for sheet in openpyxl.load_workbook(path).worksheets[1:]:
                self.assertFalse([c.coordinate for r in sheet.iter_rows() for c in r if c.data_type == "f"])

    @unittest.skipUnless(READY, "Install requirements.txt")
    def test_studio_builds_the_report_for_the_task(self):
        import openpyxl
        from review import run
        from verify import verify
        with TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "project"
            project.mkdir()
            for name in ("Schedule-baseline.xer", "Schedule-update.xer"):
                shutil.copy(SAMPLES / name, project / name)
            (project / "Site-notes.txt").write_text("The kitchen colour was discussed.", encoding="utf-8")
            dest, d = run(project, "schedule health", "2026-04-06", "Harbour Row", root / "one")
            self.assertIn("schedule-health", {f["skill"] for f in d["findings"]})
            book = openpyxl.load_workbook(dest / "ICPP-Review.xlsx")
            self.assertFalse({"Roles", "Skills", "Guidance", "Marks"} & set(book.sheetnames))
            self.assertEqual({r[0].value for r in book["Sources"].iter_rows(min_row=6, min_col=2)}, {"Schedule-baseline.xer", "Schedule-update.xer"} | {g["file"] for g in d["gaps"]})
            self.assertIn("Schedule review score", {c.value for c in book["Overview"]["B"]})
            cost, d = run(DEMO, "cost", "2026-06-15", "Cedar Quay Clinic", root / "cost")
            self.assertEqual(openpyxl.load_workbook(cost / "ICPP-Review.xlsx").sheetnames, ["Overview", "Findings", "Network", "Evidence", "Sources", "Run"])
            self.assertFalse((cost / "ICPP-Markups.pdf").exists())
            self.assertIn("Search", openpyxl.load_workbook(run(DEMO, "RFI-17", "2026-06-15", "Cedar Quay Clinic", root / "rfi")[0] / "ICPP-Review.xlsx").sheetnames)
            shutil.copy(dest / "Schedule-Health.xlsx", project / "Schedule-Health.xlsx")
            again, d = run(project, "schedule", "2026-04-06", "Harbour Row", root / "two")
            self.assertTrue(verify(again, project))
            self.assertFalse([g for g in d["gaps"] if "Schedule-Health" in g["file"]])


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
        for script, sample in (("icpp-controls/programme.py", "Schedule-update.xer"), ("icpp-controls/health.py", "Schedule-update.xer"), ("icpp-commercial/rates.py", "Rates-sample.csv")):
            out = subprocess.check_output([sys.executable, "-B", str(ROOT / "plugins" / script), str(SAMPLES / sample)], text=True, encoding="utf-8")
            self.assertIn("meaning", json.loads(out))


if __name__ == "__main__":
    unittest.main()
