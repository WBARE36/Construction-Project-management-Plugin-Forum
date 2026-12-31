"""Run ICPP Studio on one project or the built-in fictional example."""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import shutil
from tempfile import mkdtemp

from icpp import DEMO
from verify import audit, verify


def run(folder, prompt, day, title, dest=None):
    from studio.project import collect, digest
    from studio.workbook import write_report
    from studio.explorer import render
    folder = folder.resolve()
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    dest = (dest or Path("results")/stamp).resolve()
    if dest.is_relative_to(folder) or dest.exists():
        raise ValueError("Choose a new results directory outside the source folder.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(mkdtemp(prefix=".icpp-", dir=dest.parent))
    try:
        d = collect(folder,tmp,prompt,day,title)
        audit(d)
        write_report(d,tmp/"ICPP-Review.xlsx")
        render(d,tmp/"Explore.html")
        from studio.graph import analyse, markdown
        brief = analyse(d)
        (tmp/"brief.json").write_text(json.dumps(brief,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        (tmp/"ICPP-Brief.md").write_text(markdown(brief),encoding="utf-8")
        (tmp/"review.json").write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        outputs = {p.name:digest(p) for p in sorted(tmp.iterdir())}
        manifest = dict(run=d["run"], software=d["product"], maintainer=d["maintainer"], outputs=outputs)
        (tmp/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
        verify(tmp,folder)
        tmp.rename(dest)
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise
    return dest, d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", nargs="+", help="Try safety, drawing, cost, RFI-17 or all.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true")
    group.add_argument("--project",type=Path)
    parser.add_argument("--as-of", help="YYYY-MM-DD, required for real projects")
    parser.add_argument("--out",type=Path,help="A new folder outside the source directory")
    a = parser.parse_args()
    if a.demo:
        if a.as_of:
            parser.error("The demo uses a fixed review date. Use --project for a different date.")
        folder, day, title = DEMO, "2026-06-15", "Cedar Quay Clinic"
    else:
        if not a.as_of:
            parser.error("Provide the review date with --as-of YYYY-MM-DD.")
        folder,day,title = a.project, a.as_of, a.project.resolve().name
    try:
        output, report = run(folder, " ".join(a.request), day, title, a.out)
    except ImportError as e:
        parser.error(f"{e}. Run python -m pip install -r requirements.txt in your environment.")
    except (ValueError, OSError, csv.Error) as e:
        parser.error(str(e))
    print("Draft for review:", output/"ICPP-Review.xlsx")
    print("Selected:",", ".join(report["route"]["skills"]) or "evidence search")
    print(len(report["findings"]),"records reviewed,",len(report["marks"]),"visual anchors,",
          len(report["gaps"]),"gaps. Check source evidence before action.")
    if report["pages"]:
        print("Marked copy:",output/"ICPP-Markups.pdf")
    print("Priorities and impact chains:",output/"ICPP-Brief.md")


if __name__ == "__main__":
    main()
