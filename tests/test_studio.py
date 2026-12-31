from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import shutil
import posixpath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from icpp import ROOT, DEMO, PLUGINS
from review import run
from studio.routes import ROLES, SKILLS, plan
from tools.studio_bundle import build_studio
from verify import verify, audit

DAY = "2026-06-15"
READY = all(importlib.util.find_spec(m) for m in ("numpy","scipy","pdfplumber","reportlab","openpyxl","PIL"))


class Routing(unittest.TestCase):
    def test_single_word(self):
        for prompt, skill in {"safety":"safety-observations", "drawing":"revision-check",
                              "cost":"cost-forecast","delay":"critical-path","rfi":"field-queue",
                              "handover":"handover-gaps"}.items():
            self.assertEqual(plan(prompt)["skills"], [skill])
        self.assertEqual(set(plan("all")["checks"]),set(PLUGINS))
        self.assertEqual(plan("unclear")["checks"],[])
        self.assertEqual(plan("M-204",{"M-204":"design"})["checks"],["design"])

    def test_every_guided_skill(self):
        self.assertEqual(len(SKILLS),84)
        for k in SKILLS:
            r=plan(k)
            if k!="route-work":
                self.assertEqual(r["skills"],[k])
        self.assertEqual(set(plan("all")["roles"]),set(ROLES))

    def test_hosts_and_tools(self):
        self.assertEqual(len(list(ROOT.glob(".opencode/agents/*.md"))),8)
        toml=(ROOT/".gemini/commands/icpp.toml").read_text("utf-8")
        self.assertIn("{{args}}",toml)
        self.assertNotIn("!{",toml)
        if sys.version_info >= (3,11):
            import tomllib
            self.assertIn("prompt", tomllib.loads(toml))
        self.assertIn("$ARGUMENTS",(ROOT/".opencode/commands/icpp.md").read_text("utf-8"))
        for skill in (ROOT/"plugins").glob("*/skills/*/SKILL.md"):
            body=skill.read_text("utf-8")
            for phrase in ("Run Python for every workflow","model-only","computer vision","Excel","mark verified","missing tool","ICPP-1","assumption","evidence score"):
                self.assertIn(phrase, body)

    def test_distributable(self):
        with TemporaryDirectory() as temp:
            archive=Path(temp)/"plugin.zip"
            build_studio(archive)
            with ZipFile(archive) as z:
                names=z.namelist()
                self.assertEqual(len([n for n in names if n.endswith("/SKILL.md")]),84)
                self.assertFalse(any(".." in Path(n).parts or n.startswith("/") or ".venv" in n for n in names))
                for row in z.read("SHA256SUMS").decode().splitlines():
                    expected,name=row.split("  ",1)
                    self.assertEqual(sha256(z.read(name)).hexdigest(), expected)
                for f in ("plugin.json",".claude-plugin/plugin.json",".codex-plugin/plugin.json","gemini-extension.json"):
                    self.assertEqual(json.loads(z.read(f))["name"],"icpp-studio")
                self.assertIn("studio/report.xlsx",names)
                self.assertIn("LICENSE",names)
                self.assertIn("NOTICE.md",names)
                for name in names:
                    if not name.endswith(".md"):
                        continue
                    for link in re.findall(r"\]\(([^)]+)\)",z.read(name).decode()):
                        if not link.startswith(("https:", "#", "mailto:")):
                            dst = posixpath.normpath(posixpath.join(posixpath.dirname(name),link.split("#")[0]))
                            self.assertIn(dst, names, name)


@unittest.skipUnless(READY, "Install requirements.txt to test the review engine.")
class Integration(unittest.TestCase):
    def setUp(self):
        t = TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.folder=self.root/"project"
        self.folder.mkdir()

    def example(self,*names):
        for name in names:
            shutil.copyfile(DEMO/name,self.folder/name)

    def review(self,word,target="out"):
        return run(self.folder,word,DAY,"Example",self.root/target)

    def test_complete_review(self):
        dest,d=run(DEMO,"all",DAY,"Cedar Quay Clinic",self.root/"clinic")
        self.assertEqual(len(d["reviews"]),6)
        self.assertEqual(d["reviews"]["commercial"]["totals"]["variance"],"15000.00")
        self.assertEqual(d["reviews"]["controls"]["duration_days"],9)
        self.assertEqual(len(d["files"]),9)
        self.assertEqual(verify(dest,DEMO),len(d["findings"]))
        rfi=next(f for f in d["findings"] if f["node"]=="RFI-17")
        self.assertIn("M-204",rfi["action"])
        self.assertTrue(rfi["mark"])
        import pdfplumber
        with pdfplumber.open(dest/"ICPP-Markups.pdf") as pdf:
            for m in d["marks"]:
                self.assertIn(m["id"],pdf.pages[m["pdf_page"]-1].extract_text())
        import openpyxl
        w=openpyxl.load_workbook(dest/"ICPP-Review.xlsx",data_only=True)
        self.assertEqual(len(w.sheetnames),12)
        self.assertEqual(w["Skills"].max_row,89)
        expected={"Python","numpy","scipy","Pillow","pdfplumber","Tesseract","reportlab","graphlib","decimal"}
        self.assertTrue(expected <= set(d["tools"]))
        self.assertTrue(expected <= {cell.value for cell in w["Run"]["B"]})
        self.assertEqual(w["Overview"]["C8"].value,sum(f["status"] in ("Review","Verify") for f in d["findings"]))
        for i in range(6,6+len(d["findings"])):
            c=w["Findings"]["H"+str(i)]
            self.assertEqual(w["Evidence"][c.hyperlink.location.split("!")[1]].value,c.value)
        w.close()

    def test_reject_missing_processing_evidence(self):
        self.example("field.csv")
        _,d=self.review("rfi")
        self.assertNotIn("Tesseract",d["tools"])
        self.assertNotIn("pdfplumber",d["tools"])
        del d["tools"]["Python"]
        with self.assertRaisesRegex(ValueError,"tool record"):
            audit(d)

    def test_hash_changes(self):
        self.example("field.csv")
        dest,d = self.review("rfi")
        src = self.folder/"field.csv"
        original=src.read_bytes()
        src.write_bytes(original+b"\n")
        with self.assertRaisesRegex(ValueError,"Changed input"):
            verify(dest,self.folder)
        src.write_bytes(original)
        (dest/"ICPP-Review.xlsx").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"Changed output"):
            verify(dest,self.folder)
        d["findings"][0]["eid"]="absent"
        with self.assertRaisesRegex(ValueError,"lost its source"):
            audit(d)

    def test_drawing_without_issue_register(self):
        self.example("Corridor-C.pdf")
        _,d=self.review("drawing")
        self.assertEqual({m["label"] for m in d["marks"]},{"M-204","RFI-17","C03"})
        self.assertTrue(d["gaps"])
        self.assertFalse(d["reviews"])

    def test_no_ocr_is_a_gap(self):
        self.example("Safety-sign.png")
        with patch("studio.vision.shutil.which",return_value=None):
            _,d=self.review("safety")
        self.assertIn("OCR unavailable",str(d["gaps"]))
        self.assertEqual(d["tools"]["Tesseract"][0],"Unavailable")
        self.assertTrue(d["findings"])
        self.assertTrue(all(m["score"] is None for m in d["marks"]))

    @unittest.skipUnless(shutil.which("tesseract"), "Needs local OCR")
    def test_sign_and_draft(self):
        self.example("Safety-sign.png")
        _,d=self.review("safety")
        self.assertIn("DANGER",[m["label"] for m in d["marks"]])
        self.assertTrue(d["draft"])
        self.assertEqual(d["findings"][0]["status"],"Verify")

    def test_search_and_project_boundary(self):
        self.example("field.csv","drawings.csv","links.csv")
        _,d=self.review("M-204")
        self.assertEqual(d["hits"][0]["node"],"M-204")
        self.assertIn("RFI-17",[r["node"] for r in d["hits"]])
        self.assertTrue(d["gaps"])
        _,d=self.review("ventilation","two")
        self.assertIn("RFI-17",[r["node"] for r in d["hits"]])
        (self.folder/"field.csv").unlink()
        (self.folder/"links.csv").unlink()
        _,d=self.review("RFI-17","three")
        self.assertNotIn("RFI-17",[r["node"] for r in d["hits"]])

    def test_reject_duplicate_and_overwrite(self):
        self.example("drawings.csv")
        self.review("drawing")
        with self.assertRaisesRegex(ValueError,"new results"):
            self.review("drawing")
        src=self.folder/"drawings.csv"
        with src.open("a") as fp:
            fp.write("m-204,North,C04,C04,construction,Lead\n")
        with self.assertRaisesRegex(ValueError,"Ambiguous"):
            self.review("drawing","other")

    def test_multisheet_xlsx(self):
        shutil.copyfile(ROOT/"tests/fixtures/project.xlsx", self.folder/"Combined.xlsx")
        _,d=self.review("drawing rfi")
        self.assertEqual(set(d["reviews"]),{"design","field"})
        self.assertEqual({e["place"] for e in d["evidence"]},{"June RFIs / row 3","Drawing index / row 2"})
        self.assertEqual({r["node"] for r in d["findings"]},{"RFI-101","M-204"})

    def test_headers_and_untrusted_text(self):
        path=self.folder/"June export.csv"
        path.write_text("RFI No,RFI Subject,Assigned To,Due Date,State,Closure Ref\n"
                        "RFI-77,</script><script>oops(),=4+5,2026-06-12,open,\n","utf-8")
        dest,d=self.review("rfi")
        self.assertEqual(d["findings"][0]["node"],"RFI-77")
        with ZipFile(dest/"ICPP-Review.xlsx") as z:
            xml=z.read("xl/worksheets/sheet2.xml")
            self.assertIn(b"=4+5",xml)
            self.assertNotIn(b"<x:f>",xml)
        self.assertNotIn("</script><script>oops()",(dest/"Explore.html").read_text("utf-8"))
        self.example("field.csv")
        _,d=self.review("rfi","two")
        self.assertFalse(d["reviews"])
        self.assertIn("Two possible",str(d["gaps"]))

    def test_observations(self):
        self.example("Corridor-C.pdf")
        (self.folder/"observations.csv").write_text("file,page,left,top,right,bottom,origin,note\n"
            "Corridor-C.pdf,1,0.1,0.2,0.3,0.4,model,Check this location\n"
            "Corridor-C.pdf,1,0.5,0.1,1.2,0.2,human,Invalid\n","utf-8")
        _,d=self.review("safety")
        self.assertEqual(len([m for m in d["marks"] if "source_eid" in m]),1)
        self.assertIn("coordinates",str(d["gaps"]))

    def test_cited_draft_requires_matching_quote_and_hash(self):
        self.example("field.csv")
        src=self.folder/"field.csv"
        sha=sha256(src.read_bytes()).hexdigest()
        (self.folder/"drafts.csv").write_text("skill,eid,sha256,quote,origin,statement,owner,next_step\n"
            f"rfi-draft,E0001,{sha},Beam and duct conflict,model,Confirm route,MEP,Request a sketch\n"
            f"rfi-draft,E0001,{sha},invented,model,False,MEP,Ignore\n","utf-8")
        _,d=self.review("rfi-draft")
        self.assertEqual(len(d["findings"]),1)
        self.assertIn("Confirm route",d["findings"][0]["detail"])
        self.assertIn("Unverified",str(d["gaps"]))

    def test_corrupt_pdf_partial_review(self):
        self.example("costs.csv")
        (self.folder/"broken.pdf").write_text("invalid","utf-8")
        _,d=self.review("cost")
        self.assertIn("commercial",d["reviews"])
        self.assertIn("broken.pdf",str(d["gaps"]))

    def test_attachments_only(self):
        self.example("costs.csv","field.csv")
        subprocess.run([sys.executable, str(ROOT/"start.py"),"rfi","--as-of",DAY,"--out",str(self.root/"pack"),
                        "--files",str(self.folder/"field.csv")],cwd=self.root,capture_output=True,check=True)
        data=json.loads((self.root/"pack/review.json").read_text("utf-8"))
        self.assertEqual(list(data["files"]),["field.csv"])

    def test_options_after_files(self):
        self.example("Safety-sign.png")
        dest=self.root/"photo"
        subprocess.run([sys.executable, str(ROOT/"start.py"),"safety","--files",str(self.folder/"Safety-sign.png"),
                        "--out",str(dest),"--as-of",DAY],cwd=self.root,capture_output=True,check=True)
        d=json.loads((dest/"review.json").read_text("utf-8"))
        self.assertEqual(d["day"],DAY)
        self.assertEqual(list(d["files"]),["Safety-sign.png"])
        self.assertIn("scipy",d["tools"])

    def test_uniform_scores(self):
        _,d=run(DEMO,"all",DAY,"Cedar Quay Clinic",self.root/"rated")
        by_node={f["node"]:f for f in d["findings"]}
        self.assertEqual(by_node["M-204"]["confidence"],3)
        self.assertEqual(by_node["A10"]["confidence"],2)
        self.assertIn("Calendar",by_node["A10"]["assumption"])
        self.assertEqual(d["findings"][-1]["confidence"],1)
        for item in d["findings"]:
            self.assertTrue(item["reason"] and item["verify_with"] and item["impact"])
        d["findings"][-1]["confidence"]=3
        with self.assertRaisesRegex(ValueError,"confidence"):
            audit(d)

    def test_assumptions_are_separate(self):
        self.example("activities.csv")
        sha = sha256((self.folder/"activities.csv").read_bytes()).hexdigest()
        (self.folder/"drafts.csv").write_text(
            "skill,eid,sha256,quote,origin,statement,owner,next_step,assumption,impact,verify_with\n"
            f"sequence-options,E0001,{sha},Coordinate ceiling,model,Consider second crew,Planner,Confirm access,Access after 5,Sequence may move,Permit record\n"
            f"sequence-options,E0001,{sha},Coordinate ceiling,model,Proposed work,Planner,Check,Unverified,,\n"
            f"safety-observations,E0001,{sha},Coordinate ceiling,model,Assume approval,Planner,Check,Ready,Incident,Permit\n","utf-8")
        _,d=self.review("sequence-options safety-observations")
        self.assertEqual(len(d["findings"]),1)
        self.assertEqual(d["findings"][0]["confidence"],1)
        self.assertEqual(d["findings"][0]["impact"],"Sequence may move")
        self.assertEqual(sum("Hold" in g["message"] for g in d["gaps"]),2)
        self.assertTrue(all(g["confidence"]==0 for g in d["gaps"]))
        self.assertFalse(d["reviews"])

    def test_six_extracted_reports(self):
        import openpyxl
        import hashlib
        for path in (ROOT/"docs/downloads").glob("icpp-*.zip"):
            with ZipFile(path) as z:
                z.extractall(self.root)
                folder = self.root / z.namelist()[0].split('/')[0]
            for name in ("OUTPUT.md","STANDARDS.md","TRADES.md"):
                self.assertEqual((folder/name).read_bytes(),(ROOT/name).read_bytes())
            for name in ("workbook.py","standard.py","standalone.py","report.xlsx"):
                self.assertEqual((folder/"reporting"/name).read_bytes(),(ROOT/"studio"/name).read_bytes())
            script,=folder.glob("skills/*/scripts/check.py")
            source,=folder.glob("skills/*/examples/*.csv")
            dest=folder/"ICPP-Review.xlsx"
            out=subprocess.check_output([sys.executable,"-B",str(script),str(source),"--as-of",DAY,"--xlsx",str(dest)],cwd=self.root)
            result=json.loads(out)
            self.assertEqual(result["standard"],"ICPP-1")
            wb=openpyxl.load_workbook(dest)
            self.assertEqual(len(wb.sheetnames),12)
            self.assertIn("Python",result["tools"])
            self.assertIn("Python",{cell.value for cell in wb["Run"]["B"]})
            self.assertTrue((folder/"evidence.py").is_file())
            self.assertEqual(wb["Findings"]["F5"].value,"Confidence /3")
            self.assertEqual(wb["Findings"]["F6"].value,result["confidence"])
            self.assertEqual(wb["Sources"]["D6"].value,hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertGreater(wb["Guidance"].max_row,5)
            self.assertTrue(wb["Guidance"]["H6"].hyperlink.target.startswith("http"))
            wb.close()
