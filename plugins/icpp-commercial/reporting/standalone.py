"""Excel adapter for a single register check."""
import csv
from hashlib import sha256
from pathlib import Path
from .standard import CHECKS, VERSION, report_tools

ROOT = Path(__file__).resolve().parent
AUTO = set(CHECKS)
ROLES = {role: reason for role, reason, _ in CHECKS.values()}


def catalog():
    with (ROOT/"workflows.csv").open(encoding="utf-8",newline="") as source:
        return {r["skill"]: r for r in csv.DictReader(source)}


def export(path, source, skill, day, rows, result):
    from .workbook import write_report
    signature = sha256(source.read_bytes()).hexdigest()
    role = CHECKS[skill][0]
    evidence=[dict(eid=f"E{i:04d}",node=r["id"],file=source.name,place=f"Record {i+1}",
                   text=" | ".join(f"{k}={v}" for k,v in r.items())) for i,r in enumerate(rows,1)]
    byid = {e["node"]:e["eid"] for e in evidence}
    result["sources"] = list(byid.values())
    findings = [x["finding"] for x in result["items"]]
    data = dict(run=sha256((signature+skill+day).encode()).hexdigest()[:16],
                product="org.wbare36.icpp",version="0.4.0",standard=VERSION,maintainer="Wahid Billah",
                project=source.stem,day=day,files={source.name:signature},draft=True,role=role,
                route=dict(request=skill,skills=[skill],roles=[role]),reviews={role:result},
                evidence=evidence,findings=findings,hits=[],pages=0,gaps=[],marks=[],edges=[],
                model="Single register only")
    if role=="controls":
        for r in rows:
            for predecessor in r["after"].split():
                data["edges"].append(dict(start=predecessor,end=r["id"],relation="precedes",eid=byid[r["id"]]))
    data['tools'] = report_tools(data)
    write_report(data,path)
