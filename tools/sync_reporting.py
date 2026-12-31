"""Refresh the standalone report resources from the shared implementation."""
import csv
from pathlib import Path
from shutil import copyfile

ROOT=Path(__file__).resolve().parents[1]
EXTRA={"icpp-design":["sheets.py"],"icpp-commercial":["clauses.py","rates.py"],"icpp-controls":["programme.py"]}


def table(path):
    with (ROOT/path).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def save(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sync():
    refs = {r["id"]: r for r in table("docs/sources.csv")}
    records = table("templates/records.csv")
    for folder in ROOT.glob("plugins/icpp-*"):
        out=folder/"reporting"
        out.mkdir(exist_ok=True)
        copyfile(ROOT/"tools/evidence.py",folder/"evidence.py")
        copyfile(ROOT/"tools/search.py",folder/"search.py")
        copyfile(ROOT/"OUTPUT.md",folder/"OUTPUT.md")
        for extra in EXTRA.get(folder.name,[]):
            copyfile(ROOT/"studio"/extra,folder/extra)
        for name in ("STANDARDS.md","TRADES.md","PRIVACY.md","GLOSSARY.md"):
            copyfile(ROOT/name,folder/name)
        for filename in ["standard.py","workbook.py","standalone.py","report.xlsx"]:
            copyfile(ROOT/"studio"/filename,out/filename)
        (out/"__init__.py").write_text('"""ICPP shared reporting."""\n',encoding="utf-8")
        skills=[r for r in table("docs/workflows.csv") if r["plugin"]==folder.name]
        save(out/"workflows.csv",skills)
        selected={key for r in skills for key in r["records"].split()}
        guidance=[dict(docid=r["id"],record=r["record"],review=r["review"],id=k,
                       title=refs[k]["title"],access=refs[k]["access"],url=refs[k]["url"])
                  for r in records if r["id"] in selected for k in r["source_ids"].split()]
        save(out/"guidance.csv",guidance)


if __name__=="__main__":
    sync()
