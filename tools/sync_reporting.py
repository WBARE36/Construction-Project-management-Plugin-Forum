"""Refresh the standalone report resources from the shared implementation."""
from pathlib import Path
from shutil import copyfile
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from studio import health  # noqa: E402

EXTRA={"icpp-design":["sheets.py"],"icpp-commercial":["clauses.py","rates.py"],"icpp-controls":["programme.py","health.py"]}


def sync():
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
    guide=ROOT/"plugins/icpp-controls/skills/schedule-health/references/schedule-rubric.md"
    guide.write_text(health.guide(),encoding="utf-8",newline="\n")


if __name__=="__main__":
    sync()
