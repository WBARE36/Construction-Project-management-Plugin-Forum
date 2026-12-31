"""Read a single, explicit project and retain evidence for every supported item."""
import csv
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from icpp import PLUGINS, review
from .intake import prepare
from . import PRODUCT, VERSION, MAINTAINER
from . import clauses, health, programme, rates, sheets, standard
from .routes import SKILLS, plan, tokens
from .retrieve import search
from .vision import IMAGE, pages
from .markup import Proof

ACTIONS = {
    "lead": "Check the owner's response and confirm the next decision date.",
    "design": "Confirm issue status with document control before relying on this copy.",
    "commercial": "Reconcile the forecast and keep pending amounts separate.",
    "controls": "Review sequencing and constraints. Zero float alone does not prove delay.",
    "field": "Request the response or closure reference from the record owner.",
    "handover": "Obtain the missing acceptance or evidence reference.",
}
MAX_FILE = 50 * 1024 * 1024


def digest(path):
    h = sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sources(folder):
    if not folder.is_dir():
        raise ValueError("Select one existing project folder.")
    files = {}
    for p in sorted(folder.iterdir()):
        if p.name.startswith("."):
            continue
        if p.is_symlink():
            raise ValueError(f"Remove linked entries before review ({p.name}).")
        if p.is_file():
            if p.stat().st_size > MAX_FILE or len(files) >= 120:
                raise ValueError("Split this review. Maximum 120 files, 50 MiB each.")
            files[p.name] = digest(p)
    if not files:
        raise ValueError("No files found. Place inputs directly inside the project folder.")
    return files


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f, strict=True)
        if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames):
            raise ValueError("Missing or duplicate CSV headers.")
        for i, r in enumerate(rows, 2):
            if None in r or None in r.values() or i > 5001:
                raise ValueError(f"Invalid row or 5,000-record limit exceeded at row {i}.")
            yield i, {k: v.strip() for k, v in r.items()}


def document(path):
    if path.suffix.lower() == ".docx":
        from docx import Document
        with ZipFile(path) as z:
            if sum(i.file_size for i in z.infolist()) > 60*1024*1024:
                raise ValueError("Uncompressed document exceeds 60 MiB.")
        doc = Document(path)
        for i, p in enumerate(doc.paragraphs, 1):
            if p.text.strip():
                yield f"Paragraph {i}", p.text.strip()
        for n, table in enumerate(doc.tables, 1):
            for i, row in enumerate(table.rows, 1):
                yield f"Table {n}, row {i}", " / ".join(c.text for c in row.cells)
    elif path.suffix.lower() == ".csv":
        for i, row in read_csv(path):
            yield f"Record {i}", fields(row)
    else:
        for i, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if line.strip():
                yield f"Line {i}", line.strip()


def fields(r):
    return " | ".join(f"{k}={v}" for k, v in r.items())


def standard_text(value):
    """Keep spreadsheet programs from reading sheet text as a formula."""
    value = str(value)
    return "'"+value if value.startswith(tuple("=+-@\t\r")) else value


def sheet_marks(page, size, reading):
    method = "PDF text" if reading == "PDF text" else "Tesseract"
    def mark(box, label, kind, note):
        coords = [max(0.0, min(1.0, float(a)/b)) for a, b in zip(box, size*2)]
        if coords[0] < coords[2] and coords[1] < coords[3]:
            yield dict(box=coords, label=label[:80], kind=kind, method=method, score=None, note=note, ref="")
    out = []
    for block in page["blocks"]:
        out += mark(block["box"], block["number"], "Title block", "Sheet number read from the title block.")
    for note in page["notes"][:12]:
        out += mark(note["box"], note["text"], "Open note", "Ask the design lead to close this note or issue the missing information.")
    return out


def collect(folder, out, prompt, day, title):
    with TemporaryDirectory(dir=out) as stage:
        return _collect(folder, out, prompt, day, title, Path(stage))


def _collect(folder, out, prompt, day, title, stage):
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Use a review date in YYYY-MM-DD format.")
    files = sources(folder)
    basis = [PRODUCT, VERSION, files, day, title, prompt]
    run = sha256(json.dumps(basis, sort_keys=True).encode()).hexdigest()[:16]
    d = dict(standard=standard.VERSION, run=run, product=PRODUCT, version=VERSION, maintainer=MAINTAINER,
             project=title, day=day, files=files, evidence=[], edges=[], marks=[], findings=[],
             gaps=[], reviews={}, images=[], draft=True)
    proof = Proof(out / "ICPP-Markups.pdf", run, day)
    index, groups, held = {}, {}, {}

    def gap(source, message):
        d["gaps"].append(dict(file=source,message=str(message)[:450],confidence=0,
                            reason="Required evidence is missing, ambiguous or unusable.",
                            action="Resolve the gap with the source owner and repeat the affected check."))

    def cite(file, place, text, node=None):
        if len(d["evidence"]) >= 12000 or len(text) > 50000:
            raise ValueError("Split the input. Limit 12,000 passages and 50,000 characters each.")
        eid = f"E{len(d['evidence'])+1:04d}"
        r = dict(eid=eid, file=file, place=place, text=text, node=node or "@"+eid)
        d["evidence"].append(r)
        index[r["node"]] = r
        return eid

    def connect(a, relation, b, eid):
        if a not in index or b not in index or a == b or not relation:
            gap("links.csv", f"Check {eid}. Missing, identical or unknown endpoint or relation.")
        else:
            d["edges"].append(dict(start=a, relation=relation, end=b, eid=eid))

    def finding(node, group, status, detail, owner, action, mark="", **extra):
        item = index[node]
        extra.setdefault("origin","local")
        if "skill" not in extra:
            extra["skill"]=PLUGINS[group][0]
        if "confidence" not in extra:
            extra.update(standard.checked(extra["skill"]))
        d["findings"].append(dict(id=f"F{len(d['findings'])+1:04d}", role=group,
                                  node=node, status=status, detail=detail.replace(" · ", ". "),
                                  owner=owner, action=action, eid=item["eid"], mark=mark, **extra))

    known = {f for f in files if f.lower().endswith((".csv",".xlsx"))}
    rows = {}
    folded = {}
    priced = {}
    filled = next((f for f in files if f.lower() == "schedule-health.xlsx"), None)
    for name in files:
        if name.lower().endswith((".csv", ".xlsx")) and name != filled and name not in {n for _, n in PLUGINS.values()}:
            try:
                table = rates.read(folder / name)
                head = next(table)
                if rates.is_rates(head):
                    priced[name] = list(rates.rows([head, *table]))
            except (ValueError, OSError, StopIteration, KeyError, BadZipFile):
                pass
    selected, extras = prepare(folder, {k: v for k, v in files.items() if k not in priced and k != filled}, stage, gap)
    for group in PLUGINS:
        if group not in selected:
            continue
        name, records = selected[group]
        rows[group] = records
        for i, row in records:
            node = row.get("id", "")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,79}", node):
                raise ValueError(f"Invalid record ID in {name}, record {i}.")
            if node.casefold() in folded:
                raise ValueError(f"Ambiguous record ID {node}. Separate projects or correct duplicate IDs.")
            folded[node.casefold()] = node
            groups[node] = group
            cite(name, i, fields(row), node)
            if group == "design" and row.get("held"):
                held.setdefault(row["held"].casefold(), []).append(node)
    route = d["route"] = plan(prompt, groups)
    for subdir in folder.iterdir():
        if subdir.is_dir() and not subdir.name.startswith("."):
            gap(subdir.name, "Subfolder skipped. Supply inputs at project root.")
    for group in route["checks"]:
        _, name = PLUGINS[group]
        if group not in rows:
            if group == "controls" and any(f.lower().endswith(".xer") for f in files):
                continue
            gap(name, "A complete, unambiguous register is required for this check.")
            continue
        name = selected[group][0]
        try:
            result = review(stage, day, title, group)["reviews"][group]
        except (ValueError, OSError) as err:
            gap(name, err)
            continue
        result["sources"] = [index[r["id"]]["eid"] for _,r in rows[group]]
        d["reviews"][group] = result
        for r in result["items"]:
            r.pop("finding",None)
            flag = r["flag"]
            state = ("Zero float" if group == "controls" else "Review") if flag else "Info"
            finding(r["id"], group, state, r["detail"], r["owner"],
                    ACTIONS[group] if flag else "Retain the reference.")
    if "controls" in d["reviews"]:
        for _, r in rows["controls"]:
            for prior in r["after"].split():
                connect(prior, "precedes", r["id"], index[r["id"]]["eid"])
    if "links.csv" in files:
        for i,r in read_csv(folder / "links.csv"):
            if set(r) != {"start", "relation", "end", "basis"} or not r["basis"]:
                gap("links.csv", f"Supply start, relation, end and basis on record {i}.")
                continue
            eid = cite("links.csv", f"Record {i}", fields(r))
            connect(r["start"], r["relation"], r["end"], eid)

    for name,place,text in extras:
        eid = cite(name,place,text)
        for word in sorted(set(tokens(text)) & set(folded)):
            connect("@"+eid,"mentions",folded[word],eid)
    set_pages, passages, plans = [], [], []
    visual = route["vision"] or bool({"design", "field"} & set(route["groups"])) or not route["skills"]
    terms = {}
    contract = bool({"contract-matrix","event-notice","subcontract-brief","bid-screen","award-review"} & set(route["skills"])) or len(route["checks"]) == len(PLUGINS)
    observations = {}
    if "observations.csv" in files:
        for i,r in read_csv(folder / "observations.csv"):
            eid = cite("observations.csv", f"Record {i}", fields(r))
            try:
                box = [float(r[k]) for k in ("left", "top", "right", "bottom")]
                if not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1
                        and r["note"] and r["origin"] in ("human", "model")):
                    raise ValueError
                key = (r["file"], int(r["page"]))
                observations.setdefault(key, []).append(dict(box=box, kind="Observation",
                    label=r["note"], method=r["origin"]+" / "+eid, score=None, ref="",
                    note="Unverified. Inspect the original and confirm on site.", source_eid=eid))
            except (ValueError, KeyError):
                gap("observations.csv", f"Check coordinates, origin and source in {eid}.")
    for name, sha in files.items():
        if name in known or name in ("links.csv","observations.csv","drafts.csv"):
            continue
        p = folder / name
        ext = p.suffix.lower()
        try:
            if ext in (".txt",".md",".docx",".csv"):
                if contract and ext != ".csv":
                    passages.append((name, "", "\n".join(text for _, text in document(p))))
                for place, text in document(p):
                    eid = cite(name, place, text)
                    for word in sorted(set(tokens(text)) & set(folded)):
                        connect("@"+eid, "mentions", folded[word], eid)
            elif ext == ".pdf" or ext in IMAGE:
                for pg, (im, text, stats, marks, refs, issue) in enumerate(pages(p, {**{k: v[0] for k,v in held.items() if len(v)==1}, **folded}, route["vision"], "design" in route["groups"] or "field-queue" in route["skills"]), 1):
                    eid = cite(name, f"Page {pg}", text or "[No text recovered]")
                    page_node = "@"+eid
                    mentioned = {m["ref"] for m in marks if m["label"].casefold() in folded and m["ref"]}
                    marks = [m for m in marks if m["label"].casefold() not in held
                             or m["label"].casefold() in folded or m["ref"] in mentioned]
                    for key in sorted(mentioned):
                        connect(page_node, "mentions", key, eid)
                    if issue:
                        gap(name, f"Page {pg}. {issue}")
                    words = [(w, box) for w, box, _ in stats.pop("words")]
                    if contract:
                        passages.append((name, f"Page {pg}", "\n".join(sheets.phrase(r) for r in sheets.lines(words))))
                    if ext == ".pdf" and "design" in route["groups"]:
                        page = dict(file=name, page=pg, node=page_node, marks=[], **sheets.read(words, im.width, im.height))
                        set_pages.append(page)
                        own = {b["number"].casefold() for b in page["blocks"]}
                        marks = [m for m in marks if m["kind"] != "Candidate ID"
                                 or (m["label"].casefold() not in own and sheets.number(m["label"].strip("()[]{}.,:;")))]
                        marks = (sheet_marks(page, im.size, stats["reading"]) + marks)[:30]
                    if stats["low_detail"]:
                        gap(name, f"Page {pg} has low image detail. Inspect the source.")
                    marks.extend(observations.pop((name, pg), []))
                    if not visual and not any(m["kind"] == "Observation" for m in marks):
                        continue
                    d["images"].append(dict(eid=eid, width=im.width, height=im.height, **stats))
                    for m in marks:
                        m.update(eid=eid, id=f"M{len(d['marks'])+1:04d}")
                        d["marks"].append(m)
                        if m["kind"] == "Record" and not m["ref"]:
                            m.update(kind="Candidate ID")
                        location = standard.visual(m)
                        m["confidence"],m["reason"] = location["confidence"],location["reason"]
                        if m["kind"] == "Record":
                            for item in d["findings"]:
                                if item["node"] == m["ref"]:
                                    if item["status"] in ("Review", "Zero float"):
                                        m["note"] = item["detail"]
                                    item["mark"] = (item["mark"]+" "+m["id"]).strip()
                            continue
                        if m["kind"] == "Observation":
                            connect(page_node,"observation from","@"+m["source_eid"],m["source_eid"])
                        if m["kind"] == "Title block":
                            page["marks"].append(m["id"])
                            continue
                        if m["kind"] == "Open note":
                            finding(page_node, "design", "Verify", f"Open note on page {pg}. "+m["label"], "Design lead",
                                    m["note"], m["id"], skill="sheet-index", **location)
                            continue
                        candidate = m["kind"] == "Candidate ID"
                        finding(page_node, "design" if candidate else "field", "Verify", m["kind"]+" / "+m["label"],
                                "Document control" if candidate else "Site reviewer", m["note"], m["id"],
                                origin=m["method"].split(" / ")[0] if m["kind"]=="Observation" else "local",
                                skill="revision-check" if candidate else "safety-observations", **location)
                    if route["vision"] and ext in IMAGE and not any(m["kind"] != "Record" for m in marks):
                        finding(page_node, "field", "Verify", "No warning cue located. Conditions remain unknown.",
                                "Site reviewer", "Inspect the original and verify conditions on site.",
                                skill="safety-observations", **standard.visual(None))
                    proof.draw(im, name, pg, eid, sha, stats, marks, issue)
            elif ext == ".xer":
                if "controls" in route["groups"]:
                    plans.append(programme.load(p))
            else:
                gap(name, "Unsupported input. Export a readable PDF or UTF-8 CSV.")
        except (MemoryError, KeyboardInterrupt):
            raise
        except Exception as error:
            gap(name, f"Review incomplete. {type(error).__name__}. {str(error)[:140]}")
    ran = set()

    def note(file, place, issue, lines, group, skill, owner, basis, need):
        """Cite the records behind one issue, then report it."""
        text = "\n".join([issue["detail"], *lines[:40], *([f"and {len(lines) - 40} more"] if len(lines) > 40 else [])])
        eid = cite(file, place, text)
        named = " First: " + lines[0].split(" | ")[0] + "." if lines else ""
        finding("@"+eid, group, "Verify", f"{issue['check']}. {issue['detail']}{named} {issue['why']}", owner, issue["action"], skill=skill,
                **standard.rating("location", basis, need))

    plans.sort(key=lambda p: p["data_date"] or datetime.min)
    if len(plans) > 2:
        gap("Schedules", "More than two schedules supplied. The earliest and latest were compared.")
    for schedule in plans[-1:]:
        ran.update({"critical-path", "owner-programme"})
        terms.update(programme.MEANING)
        terms.update(health.MEANING)
        need = "The native schedule, its narrative and site records"
        def lines(items):
            return [f"{t['id']} {t['name']} | WBS {t['wbs']} | {t['status']} | {programme.stamp(t['start'])} to {programme.stamp(t['finish'])}"
                    + ("" if t["float"] is None else f" | float {t['float']:.0f} d") for t in items]
        parts = programme.outline(schedule)
        cite(schedule["file"], "WBS outline", "\n".join(f"{p['part']} | {p['activities']} activities, {p['completed']} complete | {p['start']} to {p['finish']}" for p in parts))
        path = programme.chain(schedule)
        if path:
            note(schedule["file"], "Driving chain", dict(check="Driving chain", detail=f"{len(path)} linked activities set the forecast finish of {programme.stamp(path[-1]['finish'])}.",
                 why="A day lost here moves the finish unless the schedule changes.", action="Confirm this chain with the site team before discussing delay."),
                 lines(path), "controls", "critical-path", "Planner", "Traced from the links and dates stored in the schedule file.", need)
        for issue in programme.review(schedule):
            note(schedule["file"], "Check: "+issue["check"], issue, lines(issue["items"]), "controls", "critical-path", "Planner", "Counted from the schedule file with a repeatable rule.", need)
        if len(plans) > 1:
            for issue in programme.compare(plans[0], schedule):
                note(schedule["file"], "Change: "+issue["check"], issue, lines(issue["items"]), "controls", "owner-programme", "Planner", f"Compared with {plans[0]['file']} by activity ID.", need)
        base = plans[0] if len(plans) > 1 and health.untouched(plans[0]) else None
        try:
            answers = health.read_rubric(folder / filled) if filled else None
        except (ValueError, KeyError, OSError, BadZipFile) as error:
            answers = None
            gap(filled, f"The reviewer's rubric was not used. {error}")
        points, questions, grade = health.run(schedule, base, answers)
        ran.add("schedule-health")
        flagged = [p for p in points if p["result"] == health.FLAG]
        note(schedule["file"], "DCMA 14 points", dict(check="DCMA 14-point check", detail=health.summary(points), why="A flag asks the planner for an explanation. It does not reject the schedule.",
             action="Open Schedule-Health.xlsx, explain or correct each flag, then answer the open rubric questions."),
             [f"{p['no']} {p['check']} | {p['value']} against {p['limit']} | {p['detail']}" for p in flagged], "controls", "schedule-health", "Planner",
             "Counted from the schedule file with the published formulas.", "The native schedule, approved baseline and contract limits")
        if not base:
            gap(schedule["file"], "No baseline without progress was supplied, so missed activities and the baseline execution index were not tested.")
        health.write_xlsx(out / "Schedule-Health.xlsx", schedule, points, questions)
        d["used"] = [p["file"] for p in (plans[0], schedule)]
        d["extra"] = [["DCMA 14 points", f"{sum(p['result'] == health.OK for p in points)} within limit, {len(flagged)} flagged", health.summary(points) + " Open Schedule-Health.xlsx."],
                      ["Schedule review score", "Not scored" if grade["score"] is None else f"{grade['score']:.0f}%", f"{grade['result']}. {grade['reviewed']} of {grade['questions']} questions have a level."]]
        with (out / "Schedule-Activities.csv").open("w", encoding="utf-8", newline="") as target:
            table = [programme.row(t) for t in schedule["tasks"].values()]
            writer = csv.DictWriter(target, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows({k: standard_text(v) for k, v in r.items()} for r in table)
    for name, items in priced.items():
        if "commercial" not in route["groups"]:
            continue
        ran.add("rate-review")
        terms.update(rates.MEANING)
        result = rates.check(items)
        if result["shift_hours_assumed"]:
            gap(name, f"Working hours per day are not stated. {result['shift_hours_assumed']:g} hours were used to test labour hours.")
        for issue in result["issues"]:
            note(name, "Check: "+issue["check"], issue, [f"{r['id']} {r['item'][:80]} | row {r['row']} | unit {r['unit'] or 'blank'}"
                 + (f" | found {r.get('found', r['labour_hours'])}, expected {r['expected']}" if "expected" in r else "") for r in issue["items"]],
                 "commercial", "rate-review", "Estimator", "Arithmetic repeated from the supplied rates.", "The rate source, quotation and estimator")
        if result["work"]:
            top = [w for w in result["work"] if w.get("leading")]
            note(name, "Quantities x rates", dict(check="Work demand", detail=f"{len(result['work'])} items carry a quantity." + (f" {len(top)} of them make up about 80% of the cost." if top else ""),
                 why="These items deserve the first check of quantity, output and price.", action="Confirm the leading quantities, then use crew days to test activity durations."),
                 [f"{w['id']} {w['item'][:80]} | {w['quantity']:g} {w['unit']} | labour hours {w['labour_hours']} | crew days {w['crew_days']} | cost {w['cost']} {w['currency']}" for w in result["work"]],
                 "commercial", "rate-review", "Estimator", "Quantity multiplied by the supplied rate.", "Measured quantity and rate source")
    d["terms"] = terms
    if set_pages:
        issues, register = sheets.compare(set_pages)
        where = {(p["file"], p["page"]): p for p in set_pages}
        for item in issues:
            first = where[item["refs"][0]]
            native = all(where[r]["words"] for r in item["refs"])
            finding(first["node"], "design", "Verify", item["check"]+". "+item["detail"], "Document control", item["action"],
                    " ".join(first["marks"]), skill="sheet-index",
                    **standard.rating("location" if native else "visual", "Sheet text read and compared across the supplied set.",
                                      "Original sheets and the controlled issue register"))
        if any(r["number"] for r in register):
            ran.add("sheet-index")
            with (out / "Sheet-Register.csv").open("w", encoding="utf-8", newline="") as target:
                writer = csv.DictWriter(target, fieldnames=list(register[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows({k: standard_text(v) for k, v in r.items()} for r in register)
        elif "design" not in rows:
            gap("Drawing set", "No title block could be read. Supply searchable PDFs or a drawing register.")
    for name in dict.fromkeys(p[0] for p in passages):
        result = clauses.screen([p for p in passages if p[0] == name])
        if not result["contract_like"]:
            continue
        ran.add("contract-matrix")
        own = [e for e in d["evidence"] if e["file"] == name]

        def located(ref):
            return next((e for e in own if (not ref["place"] or e["place"] == ref["place"]) and ref["text"][:24] in e["text"]),
                        next((e for e in own if e["place"] == ref["place"]), own[0]))["node"]

        need = "Executed contract, governing law and a qualified contract professional"
        for cue in result["cues"]:
            at = f"Clause {cue['clause']}. " if cue["clause"] else ""
            finding(located(cue), "commercial", "Verify", f"{cue['cue']}. {at}{cue['text']}", "Contract professional", cue["action"],
                    skill="contract-matrix", **standard.rating("location", "Contract wording located by a repeatable text rule.", need))
        for topic in result["topics"]:
            if topic["found"]:
                ref = topic["refs"][0]
                clause_list = ", ".join(dict.fromkeys(r["clause"] or r["place"] or "unnumbered" for r in topic["refs"]))
                values = "; ".join(dict.fromkeys(v for r in topic["refs"] for v in r["values"]))
                finding(located(ref), "commercial", "Info", f"{topic['topic']}. Located at {clause_list}."+(f" Values shown: {values}." if values else ""),
                        "Contract professional", topic["question"], skill="contract-matrix",
                        **standard.rating("location", "Contract wording located by a repeatable text rule.", need))
        absent = [t["topic"] for t in result["topics"] if not t["found"]]
        if absent:
            gap(name, "Terms not located by the text screen: "+", ".join(absent)+". Check the full contract and its schedules.")
        if not result["governing_law"]:
            gap(name, "Governing law not located. Ask the user and record it in project-standards.md.")
    for key in observations:
        gap("observations.csv", f"No matching page for {key[0]}, page {key[1]}.")
    if route["vision"] and not any(index["@"+r["eid"]]["file"].lower().endswith(tuple(IMAGE))
                                    for r in d["images"]):
        gap("Images", "No readable standalone site image. Request a redacted photo and inspection notes.")
    for item in d["findings"]:
        if item["role"] == "field" and item["node"].upper().startswith("RFI") and item["status"]=="Review":
            sheet_ids = sorted({e["start"] for e in d["edges"] if e["end"] == item["node"]
                                and groups.get(e["start"])=="design"})
            context = " Check "+", ".join(sheet_ids)+"." if sheet_ids else ""
            item["action"] = "Follow up on "+item["node"]+" before opening another RFI."+context+" Request the response reference."
    recorded = set()
    if "drafts.csv" in files:
        evidence = {e["eid"]:e for e in d["evidence"]}
        for i, r in read_csv(folder / "drafts.csv"):
            eid = cite("drafts.csv", f"Record {i}", fields(r))
            skill, source = r.get("skill"), evidence.get(r.get("eid"))
            if not (skill in SKILLS and source and r.get("sha256") == files[source["file"]]
                    and r.get("quote") and r["quote"] in source["text"] and r.get("origin") in ("human","model")
                    and r.get("statement") and r.get("next_step")):
                gap("drafts.csv", f"Unverified draft {eid}. Check the skill, source ID, file hash, quote and origin.")
                continue
            if skill not in route["skills"] and route["request"].casefold() not in ("all", "everything"):
                continue
            role = SKILLS[skill]["plugin"][5:]
            assumption = r.get("assumption","")
            impact = r.get("impact","")
            verify = r.get("verify_with","")
            if assumption or impact:
                permitted = {"sequence-options","owner-programme","make-ready","critical-path",
                             "weekly-review","production-test","supply-tracker","monthly-review"}
                if not (assumption and impact and verify and skill in permitted and assumption!=standard.NONE):
                    gap("drafts.csv", f"Hold {eid}. Only complete, bounded planning assumptions are permitted.")
                    continue
                grade = standard.rating("scenario","Planning scenario only. The quoted record supplies context.",
                                        verify,assumption,impact)
            else:
                grade = standard.rating("cited","Source quote and file hash matched. Interpretation needs review.",
                                        verify or "Responsible person's check against the cited source")
            connect("@"+eid, "draft cites", source["node"], eid)
            finding(source["node"], role, "Verify", f"{r['origin'].title()} draft {eid}. {r['statement']}",
                    r.get("owner") or "Unassigned", r["next_step"], draft_eid=eid, skill=skill, origin=r["origin"], **grade)
            recorded.add(skill)
    for skill in sorted(set(route["guided"]) - recorded - ran):
        gap(skill, "Guided workflow. Send the indexed evidence to an authorised reviewer or use the skill in your host.")
    d["hits"], d["model"] = search(route["query"], d["evidence"], d["edges"])
    if not route["skills"] and not d["hits"]:
        gap("Request", "No supported intent or matching passage. Specify a record ID or a skill.")
    for f in d["findings"]:
        standard.validate(f)
    proof.close()
    d["pages"] = proof.count
    d["tools"] = standard.report_tools(d)
    if files != sources(folder):
        raise ValueError("Source files changed during the run. Run again on a stable folder.")
    return d
