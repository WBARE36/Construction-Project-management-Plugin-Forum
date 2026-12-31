"""Populate the packaged Excel template without evaluating project text as formulas."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
from textwrap import wrap
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import csv

if __package__ == "studio":
    from .routes import SKILLS, ROLES, AUTO
else:
    from .standalone import catalog, ROLES, AUTO
    SKILLS = catalog()


def guidance(d):
    root = Path(__file__).resolve().parent
    def read(filename):
        with (root/filename).open(encoding="utf-8",newline="") as f:
            return list(csv.DictReader(f))
    records = {key for skill in d["route"]["skills"] if skill in SKILLS
               for key in SKILLS[skill]["records"].split()}
    rows = []
    if __package__ == "studio":
        refs = {s["id"]:s for s in read("../docs/sources.csv")}
        for doc in read("../templates/records.csv"):
            if doc["id"] in records:
                for k in doc["source_ids"].split():
                    rows.append({**doc, **refs[k], "docid":doc["id"]})
    else:
        rows = [r for r in read("guidance.csv") if r["docid"] in records]
    return [[r["docid"],r["record"],r["review"],r["id"],r["title"],r["access"],
             Jump("Open reference",r["url"])] for r in rows]

X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ET.register_namespace("x", X[1:-1])
ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")


@dataclass
class Jump:
    value: str
    target: str


@dataclass
class Count:
    expr: str
    value: int


def excerpt(text, n=720):
    return text if len(text) <= n else text[:n-28]+" [full text in review.json]"


def tables(d):
    byid = {e["eid"]: e for e in d["evidence"]}
    def anchor(eid):
        return Jump(eid, "Evidence!B"+str(5+int(eid[1:])))
    def jump(tab):
        return Jump(tab, tab+"!B5")

    route = d["route"]
    findings = sorted(d["findings"], key=lambda r: ["Verify", "Review", "Zero float", "Info"].index(r["status"]))
    summary = [
        ["Project", d["project"], "Draft for human review as of " + d["day"], jump("Run")],
        ["Request", route["request"], ", ".join(route["skills"]) or "Search only. Confirm a workflow for analysis.", jump("Skills")],
    ]
    if findings:
        n = len(findings)+5
        count = sum(r["status"] in ("Verify", "Review") for r in findings)
        expr = f'COUNTIF(Findings!C6:C{n},"Review")+COUNTIF(Findings!C6:C{n},"Verify")'
        summary.append(["Items to verify", Count(expr, count), "Includes review flags and visual cues. Zero float is listed separately.", jump("Findings")])
    if d["gaps"]:
        summary.append(["Incomplete scope", len(d["gaps"]), "Read the missing inputs before relying on these results.", jump("Gaps")])
    for name, r in d["reviews"].items():
        note=r["summary"] + f" Support {r['confidence']}/3."
        if r["assumption"]!="None used":
            note+=" Assumption / "+r["assumption"]
        summary.append([r["label"],r["metric"],note,anchor(r["sources"][0])])
    if d["pages"]:
        summary.append(["Visual anchors",len(d["marks"]), "Open ICPP-Markups.pdf and match each ID. A sign cannot confirm actual conditions.", jump("Marks")])
    summary.extend([
        ["Relevant passages",len(d["hits"]), "Rank reflects relevance to this request. Verify each excerpt against the source.", jump("Search")],
        ["Relationships", len(d["edges"]), "Links describe records. They cannot establish cause or entitlement.", jump("Network")],
        ["Source files", len(d["files"]), "Match each reference to the original file and its SHA-256 fingerprint.", jump("Sources")],
        ["Confidence","0 to 3","0 unresolved, 1 provisional, 2 conditional or interpreted, 3 direct check. See each reason in Findings.",jump("Run")],
        ["Assumptions",sum(r["assumption"]!="None used" for r in findings),"Number of rows using an assumption. Check the consequence and required evidence.",jump("Findings")],
        ["Reference material","Background only","Review prompts and reference links are separate from the supplied project evidence.",jump("Guidance")],
        ["Responsibility","Human review","Confirm the source, decision authority and site conditions before taking action.",jump("Roles")],
    ])
    yield summary
    yield [[r["id"],r["status"],r["node"],excerpt(r["detail"],360),r["confidence"],r["reason"],anchor(r["eid"]),
            Jump(r["mark"],"Marks!B"+str(5+int(r["mark"].split()[0][1:]))) if r["mark"] else "",
            r["assumption"],r["impact"],r["verify_with"],r["owner"],r["action"],r["skill"],r["origin"],""]
           for r in findings]
    yield [[m["id"],m["pdf_page"],anchor(m["eid"]),excerpt(m["label"],250),m["note"],m["method"],
            m["score"],", ".join(f"{x*100:.2f}" for x in m["box"]),m["confidence"],m["reason"]] for m in d["marks"]]
    yield [[anchor(r["eid"]),r["node"],r["quote"],r["why"],r["score"]] for r in d["hits"]]
    yield [[r["start"],r["relation"],r["end"],anchor(r["eid"]),byid[r["eid"]]["file"],byid[r["eid"]]["place"]]
           for r in d["edges"]]
    counts = Counter(e["file"] for e in byid.values())
    source = {f: i for i,f in enumerate(d["files"],6)}
    yield [[e["eid"],e["node"],Jump(e["file"],"Sources!B"+str(source[e["file"]])),e["place"],excerpt(e["text"])] for e in byid.values()]
    yield [[f, counts[f], sha] for f, sha in d["files"].items()]
    yield [[r["file"],r["message"],r["confidence"],r["reason"],r["action"],""] for r in d["gaps"]] or [["No gaps logged","Limited to the supplied inputs and checks in this run.","","","",""]]
    yield [[k.title(), sum(s["plugin"]=="icpp-"+k for s in SKILLS.values()) or "Shared",
            "In scope" if k in route["roles"] else "Available",v] for k,v in ROLES.items()]
    yield [[k,r["plugin"][5:].title(),r["description"],
            ("Local + guided" if k in AUTO else "Guided"),r["records"]] for k,r in SKILLS.items()]
    yield guidance(d)
    yield [
        ["Format",d["standard"],"Confidence measures the available support for each finding. Scores are ordinal and are independent of hazard severity."],
        ["Scale","0 / 1 / 2 / 3","0 unresolved. 1 cue or assumption. 2 conditional or cited. 3 register check. Read Basis before acting."],
        ["Run ID",d["run"],"Use the same ID in the PDF. IDs starting with @ represent source passages."],
        ["Software",d["product"]+" "+d["version"],"ICPP maintained by "+d["maintainer"]+". This record carries no professional signature."],
        ["Method","Local processing","Python checks and evidence retrieval. Any model suggestions are labelled for human review."],
        ["Search",d["model"],"Evidence search is separate from confidence. Background material is listed in Guidance."],
        ["Evidence",len(byid),"CSV records include the header as record 1. Use the original record to confirm context."],
        ["Visual scale","Left, top, right, bottom","Percentages from the top left after image orientation. OCR scores range from 0 to 100 and refer only to text."],
        ["Safety","Unverified","Follow the site emergency plan immediately for urgent concerns. Never wait for this report."],
        ["Source checks","verify.py","Keep the original output unchanged. Enter reviewer notes in a separate working copy."],
        ["Ownership","Wahid Billah","General-purpose plugins. Use the contact details in the project README for custom workflows."],
    ] + [[name, value, task] for name,(value,task) in d["tools"].items()]


def xml(node):
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def populate(data, records, number, run):
    root = ET.fromstring(data)
    sheet = root.find(X+"sheetData")
    sheet.find(".//"+X+"c[@r='C3']/"+X+"v").text = "ICPP"
    seeds = [r for r in sheet if int(r.get("r")) >= 6]
    styles = [r[0].get("s") for r in seeds]
    for r in seeds:
        sheet.remove(r)
    widths = [float(c.get("width")) for c in root.find(X+"cols")][1:]
    links = ET.Element(X+"hyperlinks")
    rels = ET.Element("Relationships",xmlns="http://schemas.openxmlformats.org/package/2006/relationships")
    if not records:
        records = [["No entries", "See Gaps"]]
    for i, record in enumerate(records, 6):
        row = ET.SubElement(sheet,X+"row",r=str(i),customHeight="1")
        lines = 1
        for j, value in enumerate(record):
            addr = chr(66+j)+str(i)
            style = styles[i%2]
            formula = None
            if isinstance(value,Jump):
                if value.target.startswith(("https://","http://")):
                    rid = "rId"+str(len(rels)+1)
                    ET.SubElement(rels,"Relationship", Id=rid, Target=value.target, TargetMode="External",
                                  Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink")
                    attr={"{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id":rid}
                    ET.SubElement(links,X+"hyperlink",ref=addr,display=value.value[:240],**attr)
                else:
                    ET.SubElement(links,X+"hyperlink",ref=addr,location=value.target,display=value.value[:240])
                value,style = value.value,styles[2]
            elif isinstance(value,Count):
                value,formula = value.value,value.expr
            elif number == 2 and j == 1 and value in ("Review","Verify"):
                style = styles[3]
            elif (number,j) in ((2,15),(8,5)):
                style = styles[4]
            cell = ET.SubElement(row, X+"c", r=addr,s=style)
            if value is None or value=="":
                continue
            if isinstance(value, (int,float)):
                if formula:
                    ET.SubElement(cell, X+"f").text = formula
                ET.SubElement(cell,X+"v").text = str(value)
            else:
                value = re.sub(r"[\x00-\x1f\x7f-\x9f\ufffe\uffff]", " ", str(value))
                value = excerpt(value, min(1400, int(widths[j]*16)))
                cell.set("t","inlineStr")
                ET.SubElement(ET.SubElement(cell,X+"is"),X+"t").text = value
                lines = max(lines,len(wrap(value, width=max(8,int(widths[j]*0.83)), break_on_hyphens=False)))
        row.set("ht",str(min(400,14*lines)))
    pos = list(root).index(sheet)+1
    if number != 1 and len(records) > 1:
        root.insert(pos,ET.Element(X+"autoFilter",ref=f"B5:{chr(65+len(widths))}{len(records)+5}"))
        pos += 1
    if len(links):
        root.insert(pos,links)
    return xml(root), xml(rels) if len(rels) else None


def write_report(d, path):
    with ZipFile(Path(__file__).with_name("report.xlsx")) as template, ZipFile(path,"x",ZIP_DEFLATED) as out:
        sheets = list(tables(d))
        for name in template.namelist():
            data = template.read(name)
            m = re.fullmatch(r"xl/worksheets/sheet(\d+).xml", name)
            if m:
                number = int(m[1])
                data, rels = populate(data,sheets[number-1],number,d["run"])
                if rels:
                    out.writestr("xl/worksheets/_rels/sheet"+str(number)+".xml.rels",rels)
            if name == "[Content_Types].xml":
                part = '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
                data = data.replace(b"</Types>",part.encode()+b"</Types>")
            if name == "_rels/.rels":
                part = '<Relationship Id="icppMeta" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                data = data.replace(b"</Relationships>",part.encode()+b"</Relationships>")
            out.writestr(name,data)
        meta = ET.Element("{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}coreProperties")
        for tag, value in [("creator",d["maintainer"]+" / ICPP software"),("identifier",d["product"]+"/"+d["run"]),
                           ("title","ICPP construction review")]:
            ET.SubElement(meta,"{http://purl.org/dc/elements/1.1/}"+tag).text=value
        out.writestr("docProps/core.xml",xml(meta))
