"""Compare a saved run to its original local inputs. No package installation required."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from studio import standard
from xml.etree import ElementTree as ET


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(d):
    check(d["standard"]==standard.VERSION, "Unrecognised report format.")
    standard.audit_tools(d)
    for gap in d["gaps"]:
        check(gap["confidence"]==0 and gap["reason"] and gap["action"], "Unsupported gap rating.")
    ev = {e["eid"]: e for e in d["evidence"]}
    marks = {e["id"]: e for e in d["marks"]}
    nodes = {e["node"] for e in ev.values()}
    check(len(ev) == len(nodes) == len(d["evidence"]), "Duplicate evidence key.")
    check(len(marks) == len(d["marks"]), "Duplicate mark ID.")
    for e in ev.values():
        check(e["file"] in d["files"] and e["place"] and e["text"], "Unlocated evidence.")
    for f in d["findings"]:
        standard.validate(f)
        check(f["eid"] in ev and ev[f["eid"]]["node"] == f["node"], "Finding lost its source.")
        if f.get("draft_eid"):
            check(f["draft_eid"] in ev and ev[f["draft_eid"]]["file"] == "drafts.csv", "Missing draft record.")
        for m in f["mark"].split():
            check(m in marks and (marks[m]["eid"] == f["eid"] or marks[m]["ref"] == f["node"]),
                  "Mark points at the wrong finding.")
    for m in marks.values():
        check(m["confidence"]==standard.visual(m)["confidence"], "Mark confidence mismatch.")
        a,b,c,e = m["box"]
        check(m["eid"] in ev and 1 <= m["pdf_page"] <= d["pages"] and 0 <= a < c <= 1 and 0 <= b < e <= 1,
              "Invalid mark coordinates or page.")
        if "source_eid" in m:
            check(m["source_eid"] in ev, "Missing attribution for observation.")
    for edge in d["edges"]:
        check(edge["start"] in nodes and edge["end"] in nodes and edge["eid"] in ev, "Dangling link.")
    for hit in d["hits"]:
        check(hit["eid"] in ev and ev[hit["eid"]]["text"].startswith(hit["quote"]), "Broken excerpt.")
    for r in d["reviews"].values():
        check(len(r["sources"]) == r["count"] and set(r["sources"]) <= ev.keys(), "Missing calculation input.")
    return len(d["findings"])


def verify(report, project=None):
    manifest = json.loads((report / "manifest.json").read_text("utf-8"))
    outputs = manifest["outputs"]
    check({"review.json","ICPP-Review.xlsx"} <= outputs.keys(), "Missing main output.")
    for name, fingerprint in outputs.items():
        p = report / name
        check(p.name == name and p.is_file() and not p.is_symlink(), "Unexpected output path.")
        check(sha256(p.read_bytes()).hexdigest() == fingerprint, "Changed output: "+name)
    d = json.loads((report / "review.json").read_text("utf-8"))
    check(d["run"] == manifest["run"], "Run ID changed.")
    if d["pages"]:
        check("ICPP-Markups.pdf" in outputs, "Missing PDF.")
    with ZipFile(report / "ICPP-Review.xlsx") as z:
        check(z.testzip() is None,"Damaged workbook.")
        for name in z.namelist():
            if name.endswith((".xml", ".rels")):
                ET.fromstring(z.read(name))
        run_sheet = z.read("xl/worksheets/sheet12.xml")
        for tool in d["tools"]:
            check(tool.encode() in run_sheet, "Tool missing from Run worksheet.")
        data = z.read("xl/worksheets/sheet2.xml")
        for f in d["findings"]:
            check(f["id"].encode() in data and f["eid"].encode() in data, "Missing workbook reference.")
    if project:
        names = {p.name for p in project.iterdir() if not p.name.startswith(".") and p.is_file()}
        check(names == d["files"].keys(), "Input list changed.")
        for name, fingerprint in d["files"].items():
            path = project / name
            check(not path.is_symlink() and sha256(path.read_bytes()).hexdigest()==fingerprint,
                  "Changed input: "+name)
    return audit(d)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("--project", type=Path, help="Also verify every original input.")
    a = p.parse_args()
    try:
        n = verify(a.report,a.project)
        print(f"Verified file hashes and references for {n} findings. Inputs "+("verified." if a.project else "not checked."))
        print("This checks consistency. A separate trusted copy is needed to establish provenance.")
    except (OSError,KeyError,ValueError) as err:
        p.error(str(err))
