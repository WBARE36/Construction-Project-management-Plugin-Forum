from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from icpp import ROOT
from studio import clauses, sheets
from studio.routes import plan

READY = all(find_spec(m) for m in ("numpy", "scipy", "pdfplumber", "reportlab", "openpyxl", "PIL"))


def word(text, x, y, size=6):
    return (text, (x, y, x + len(text) * size * .55, y + size))


def row(text, x, y, size=6):
    out = []
    for part in text.split():
        out.append(word(part, x, y, size))
        x = out[-1][1][2] + size * .3
    return out


def sheet(number, title, extra=(), style="below"):
    words = row("GROUND FLOOR PLAN SCALE 1:100", 200, 80)
    if style == "below":
        words += row("DRAWING TITLE:", 270, 545) + row(title, 270, 556) + row("DRAWING NO", 746, 545) + row(number, 750, 556, 8)
    elif style == "beside":
        words += row("SHEET NO: " + number, 700, 560) + row("SHEET TITLE:", 400, 545) + row(title, 400, 556)
    else:
        words += row(number, 780, 560, 22)
    for i, line in enumerate(extra):
        words += row(line, 100, 150 + 20 * i)
    return words


def audit(*items):
    pages = [dict(file=f, page=n, **sheets.read(w, 842, 595)) for f, n, w in items]
    return sheets.compare(pages) + (pages,)


class SheetTests(unittest.TestCase):
    def test_title_block_layouts(self):
        for style in ("below", "beside", "corner"):
            block, = sheets.title_blocks(sheet("A-101", "GROUND FLOOR PLAN", style=style), 842, 595)
            self.assertEqual(block["number"], "A-101", style)
            if style != "corner":
                self.assertEqual(block["title"], "GROUND FLOOR PLAN", style)

    def test_two_title_blocks_on_one_page(self):
        words = sheet("S-30", "ROOF LAYOUT") + [(t, (x + 900, y, r + 900, b)) for t, (x, y, r, b) in sheet("S-31", "TANK DETAILS")]
        blocks = sheets.title_blocks(words, 1750, 595)
        self.assertEqual({(b["number"], b["title"]) for b in blocks}, {("S-30", "ROOF LAYOUT"), ("S-31", "TANK DETAILS")})

    def test_number_formats(self):
        for raw, expected in {"S - 16": "S-16", "A101": "A-101", "M-204A": "M-204A", "E 3.01": "E-3.01"}.items():
            self.assertEqual(sheets.number(raw), expected)
        for raw in ("SCALE", "2026", "30 JAN 2023", "12'-6\""):
            self.assertEqual(sheets.number(raw), "")

    def test_stretched_letters_are_joined(self):
        letters = [("P", (0, 0, 4, 6)), ("LAN", (3.8, 0, 15, 6)), ("ROOF", (17, 0, 30, 6))]
        self.assertEqual(sheets.phrase(letters), "PLAN ROOF")

    def test_set_problems(self):
        issues, register, pages = audit(
            ("struct.pdf", 1, sheet("S-01", "FOUNDATION PLAN", ["REV A", "ALL WORK TO ACI 318-05"])),
            ("struct.pdf", 2, sheet("S-02", "COLUMN LAYOUT", ["CONCRETE TO ACI 318-19"])),
            ("struct.pdf", 3, sheet("S-02", "BEAM LAYOUT", ["PLEASE PROVIDE DETAIL 4"])),
            ("struct.pdf", 4, sheet("S-05", "STAIR DETAIL")),
            ("struct.pdf", 5, row("LOOSE DETAIL", 100, 100)))
        found = {i["check"]: i["detail"] for i in issues}
        self.assertIn("S-02 appears 2 times with different titles", found["Repeated sheet number"])
        self.assertIn("without 3 to 4", found["Gap in numbering"])
        self.assertIn("pages 5", found["Page without a sheet number"])
        self.assertIn("pages 2 to 4", found["No revision shown"])
        self.assertIn("ACI 318", found["Mixed editions"])
        self.assertEqual([n["text"] for p in pages for n in p["notes"]], ["PLEASE PROVIDE DETAIL 4"])
        self.assertEqual(len(register), 5)

    def test_overlap_prefix_and_schedule(self):
        items = [("struct.pdf", n, sheet(f"S-0{n}", "BEAM LAYOUT", ["REV 1"])) for n in (1, 2, 3)]
        items += [("arch.pdf", n, sheet(f"S-0{n}", "CEILING PLAN", ["REV 1"])) for n in (1, 2)]
        items += [("arch.pdf", 3, sheet("S-03", "DOOR SIZES", ["REV 1", "DOOR SCHEDULE", "SWING (D1) 900 2100", "DOUBLE (D1) 1200 2100"]))]
        found = {i["check"]: i["detail"] for i in audit(*items)[0]}
        self.assertIn("3 sheet numbers are used in more than one file", found["Overlapping series"])
        self.assertIn("3 sheets numbered S have architectural titles", found["Discipline prefix"])
        self.assertIn("Tag D1", found["Schedule tag defined twice"])

    def test_clean_set_stays_quiet(self):
        issues, _, pages = audit(*[("set.pdf", n, sheet(f"A-10{n}", f"FLOOR PLAN LEVEL {n}", ["REV C", "BAR LAP NOT TO BE PROVIDED AT MIDSPAN"]))
                                   for n in (1, 2, 3)])
        self.assertEqual(issues, [])
        self.assertEqual([p["notes"] for p in pages], [[], [], []])


class ClauseTests(unittest.TestCase):
    def result(self, text):
        return clauses.screen([("contract.txt", "Document", text)])

    def test_fictional_subcontract(self):
        d = clauses.screen(list(clauses.read(ROOT / "examples/precon/Subcontract-draft.txt")))
        self.assertEqual(d["governing_law"], ["Exampleland"])
        self.assertTrue(d["contract_like"])
        cues = {(c["cue"], c["clause"]) for c in d["cues"]}
        for expected in [("Short notice period", "3.2"), ("Right lost if notice is late", "3.2"), ("No remedy for delay", "3.4"),
                         ("Payment depends on another party", "5.2"), ("Blank or unfinished term", "5.4"),
                         ("Uncapped or absolute wording", "6.1"), ("Site data at contractor's risk", "6.2"),
                         ("Unpaid suspension or acceleration", "6.3"), ("Termination without cause", "6.4"),
                         ("Fitness for purpose duty", "2.2")]:
            self.assertIn(expected, cues)
        self.assertEqual({t["key"] for t in d["topics"] if not t["found"]},
                         {"insurance", "liability", "force", "change_law", "subcontract", "safety", "records"})

    def test_other_wording(self):
        d = self.result("1.2 This Agreement shall be governed by and construed in accordance with the laws of the State of Northland.\n"
                        "9.1 Claims must be initiated by written notice within twenty-one (21) days; failure to do so waives the claim.\n"
                        "9.2 Contractor shall not be entitled to damages or additional compensation for delay from any cause.\n"
                        "11.1 Receipt of payment from the Owner is a condition precedent to payment of the Subcontractor.")
        self.assertEqual(d["governing_law"], ["State of Northland"])
        self.assertEqual({(c["cue"], c["clause"]) for c in d["cues"]},
                         {("Right lost if notice is late", "9.1"), ("No remedy for delay", "9.2"),
                          ("Payment depends on another party", "11.1")})

    def test_ordinary_text_is_not_a_contract(self):
        d = self.result("The crew poured the slab on Tuesday. Lunch was at noon. The paint is blue and the weather was fair.")
        self.assertFalse(d["contract_like"])
        self.assertEqual(d["cues"], [])


class RoutingTests(unittest.TestCase):
    def test_preconstruction_words(self):
        skills = plan("preconstruction")["skills"]
        for name in ("bid-screen", "contract-matrix", "sheet-index", "risk-review"):
            self.assertIn(name, skills)
        self.assertEqual(plan("contract")["skills"], ["contract-matrix"])


@unittest.skipUnless(READY, "Install requirements.txt to test the review engine.")
class StudioTests(unittest.TestCase):
    def run_review(self, folder, prompt, out):
        from review import run
        from verify import verify
        dest, d = run(folder, prompt, "2026-06-15", "Test", out)
        verify(dest, folder)
        return dest, d

    def test_drawing_pdf_without_register(self):
        from reportlab.pdfgen.canvas import Canvas
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "in"
            folder.mkdir()
            pdf = Canvas(str(folder / "set.pdf"), pagesize=(842, 595))
            for number, title, note in (("S-01", "FOUNDATION PLAN", "PLEASE PROVIDE DETAIL 4"), ("S-01", "BEAM LAYOUT", "REV A")):
                for text, x, y in ((note, 100, 400), ("DRAWING TITLE:", 270, 45), (title, 270, 35), ("DRAWING NO", 746, 45), (number, 750, 34)):
                    pdf.setFont("Helvetica", 6)
                    pdf.drawString(x, y, text)
                pdf.showPage()
            pdf.save()
            dest, d = self.run_review(folder, "drawing", Path(temp) / "out")
            text = " ".join(f["detail"] for f in d["findings"])
            self.assertIn("S-01 appears 2 times", text)
            self.assertIn("PLEASE PROVIDE DETAIL 4", text)
            self.assertIn("S-01,FOUNDATION PLAN", (dest / "Sheet-Register.csv").read_text(encoding="utf-8"))
            repeated = next(f for f in d["findings"] if "appears 2 times" in f["detail"])
            self.assertTrue(repeated["mark"])

    def test_contract_text(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "in"
            folder.mkdir()
            shutil.copy(ROOT / "examples/precon/Subcontract-draft.txt", folder)
            _, d = self.run_review(folder, "contract", Path(temp) / "out")
            self.assertGreaterEqual(len([f for f in d["findings"] if f["status"] == "Verify"]), 10)
            self.assertTrue(any("Terms not located" in g["message"] for g in d["gaps"]))

    def test_plugin_copy_runs_alone(self):
        script = ROOT / "plugins/icpp-commercial/clauses.py"
        out = subprocess.check_output([sys.executable, "-B", str(script), str(ROOT / "examples/precon/Subcontract-draft.txt")], text=True, encoding="utf-8")
        self.assertIn("Not legal advice", json.loads(out)["limit"])


if __name__ == "__main__":
    unittest.main()
