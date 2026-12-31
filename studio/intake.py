"""Identify complete register layouts without guessing ambiguous columns."""
import csv
from datetime import datetime
from itertools import islice
import re
from zipfile import ZipFile

from icpp import DEMO, PLUGINS

ALIASES = {
    "id": ("record id", "reference id", "rfi no", "rfi number", "drawing no", "drawing number",
           "activity id", "cost code", "decision id", "document id", "asset id"),
    "subject": ("rfi subject", "title", "issue"),
    "owner": ("responsible", "assignee", "assigned to", "responsible party"),
    "due": ("due date", "response due", "required by"),
    "status": ("state",),
    "evidence": ("closure reference", "closure ref", "evidence ref", "acceptance reference"),
    "authorised": ("authorized","approved revision","authorized revision","authorised revision"),
    "held": ("site revision","site copy","held revision"),
    "area": ("location","zone"),
    "purpose": ("issue purpose",),
    "task": ("activity", "activity name", "task name"),
    "days": ("duration days", "remaining days"),
    "after": ("predecessors","predecessor ids"),
    "decision": ("decision required",),
    "affected": ("affected area",),
    "document": ("deliverable",),
    "package": ("work package",),
    "currency": ("currency code",),
    "budget": ("baseline budget","original budget"),
    "changes": ("approved changes",),
    "incurred": ("actual costs","cost incurred"),
    "remaining": ("remaining cost","cost to complete"),
    "pending": ("pending changes","pending exposure"),
}
SCHEMA = {key: (DEMO/name).read_text("utf-8").splitlines()[0].split(",")
          for key, (_,name) in PLUGINS.items()}


def match(headers):
    norm = [re.sub(r"[^a-z0-9]+"," ",s.lower()).strip() for s in headers]
    for group, fields in SCHEMA.items():
        positions = []
        for key in fields:
            opts = (key, *ALIASES.get(key, ()))
            indices = [i for i,n in enumerate(norm) if n in opts]
            if len(indices) != 1:
                break
            positions.append(indices[0])
        if len(positions)==len(fields):
            yield group, dict(zip(fields,positions))


def sheets(path):
    if path.suffix.lower()==".csv":
        with path.open(encoding="utf-8-sig",newline="") as f:
            data = [list(map(str.strip,r)) for r in islice(csv.reader(f,strict=True),5002)]
        if len(data)>5001:
            raise ValueError("Split CSVs over 5,000 records.")
        yield "Record", data
        return
    import openpyxl
    with ZipFile(path) as z:
        if sum(item.file_size for item in z.infolist())>60*1024*1024:
            raise ValueError("Expanded workbook exceeds 60 MiB.")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
    try:
        if len(wb.sheetnames)>30:
            raise ValueError("Split workbooks over 30 sheets.")
        for ws in wb.worksheets:
            title=f"{ws.title} / row"
            if ws.sheet_state != "visible":
                yield title, "Hidden sheet skipped."
                continue
            if (ws.max_column or 0)>120 or (ws.max_row or 0)>5001:
                yield title, "Split sheets over 120 columns or 5,000 data rows."
                continue
            data = []
            for row in islice(ws.iter_rows(),5002):
                cells = []
                for c in row:
                    v = c.value
                    if c.data_type in ("f","e"):
                        v = "[unresolved cell]"
                    if isinstance(v,datetime):
                        v = v.date() if not v.time().isoformat().strip("0:") else v
                    cells.append("" if v is None else str(v).strip())
                data.append(cells)
            if len(data)>5001 or any(len(r)>120 for r in data):
                yield title, "Split sheets over 120 columns or 5,000 data rows."
                continue
            yield title, data
    finally:
        wb.close()


def prepare(folder, files, stage, gap):
    chosen, extras, blocked = {}, [], set()
    fixed = {v[1]:k for k,v in PLUGINS.items()}
    for name in files:
        if name in ("links.csv","observations.csv","drafts.csv") or not name.lower().endswith((".csv",".xlsx")):
            continue
        try:
            for label,data in sheets(folder/name):
                if isinstance(data,str):
                    gap(name,label+". "+data)
                    continue
                headers = [(i,g,m) for i,r in enumerate(data[:12]) for g,m in match(r)]
                if not headers or len(headers)>1 or (name in fixed and headers[0][1]!=fixed[name]):
                    if name in fixed or len(headers)>1:
                        gap(name, label+". Incomplete, conflicting or ambiguous register headings.")
                    for i,r in enumerate(data,1):
                        if any(r):
                            extras.append((name,f"{label} {i}"," | ".join(r)))
                    continue
                offset,group,columns=headers[0]
                if group in chosen or group in blocked:
                    prev = chosen.pop(group, (group,))[0]
                    blocked.add(group)
                    gap(name, f"Two possible {group} registers including {prev}. Supply one authoritative register.")
                    continue
                rows=[]
                for i,r in enumerate(data[offset+1:],offset+2):
                    if not any(r):
                        continue
                    if label != "Record" and len(r) < len(data[offset]):
                        r = r + [""] * (len(data[offset]) - len(r))
                    if (label == "Record" and len(r)!=len(data[offset])) or any(r[len(data[offset]):]):
                        raise ValueError(f"{label} {i}. Column count differs from header.")
                    record = {key:r[pos] for key,pos in columns.items()}
                    if "[unresolved cell]" in record.values():
                        raise ValueError(f"{label} {i}. Export values for formula or error cells.")
                    rows.append((f"{label} {i}",record))
                chosen[group]=(name,rows)
        except (MemoryError,KeyboardInterrupt):
            raise
        except Exception as error:
            gap(name, f"Register needs attention. {error}")
    for group,(_,rows) in chosen.items():
        with (stage/PLUGINS[group][1]).open("w",newline="",encoding="utf-8") as f:
            out = csv.DictWriter(f, fieldnames=SCHEMA[group])
            out.writeheader()
            out.writerows(r for _,r in rows)
    return chosen,extras
