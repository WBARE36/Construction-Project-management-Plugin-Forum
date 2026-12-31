"""Build six reproducible plugin ZIPs from an explicit component list."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    "plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json",
    "assets/icon.png", "assets/icon-dark.png", "evidence.py", "search.py", "LICENSE", "README.md", "NOTICE.md", "OUTPUT.md", "STANDARDS.md", "TRADES.md", "PRIVACY.md", "GLOSSARY.md",
    "reporting/standard.py", "reporting/workbook.py", "reporting/report.xlsx",
    "reporting/standalone.py", "reporting/__init__.py", "reporting/workflows.csv", "reporting/guidance.csv",
}
PATTERNS = (
    "skills/*/SKILL.md", "skills/*/references/*.md",
    "skills/*/scripts/check.py", "skills/*/scripts/runner.py", "skills/*/examples/*.csv",
)


def build(folder, target):
    manifest = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))
    if manifest["name"] != folder.name:
        raise ValueError(f"manifest name mismatch in {folder}")
    filenames = {folder / path for path in ALLOWED}
    filenames.update(folder / name for name in ("sheets.py", "clauses.py", "rates.py", "programme.py") if (folder / name).is_file())
    for pattern in PATTERNS:
        filenames.update(folder.glob(pattern))
    archive = target / f"{folder.name}-{manifest['version']}.zip"
    with ZipFile(archive, "x") as bundle:
        for path in sorted(filenames, key=lambda p: p.relative_to(folder.parent).parts):
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"missing or linked component {path}")
            info = ZipInfo(path.relative_to(folder.parent).as_posix())
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as bundle:
        if bundle.testzip() or f"{folder.name}/plugin.json" not in bundle.namelist():
            raise ValueError(f"invalid archive {archive}")
    return archive


def package(target):
    target.mkdir(exist_ok=False, parents=True)
    digests = []
    for folder in sorted((ROOT / "plugins").glob("icpp-*")):
        archive = build(folder, target)
        digests.append(f"{sha256(archive.read_bytes()).hexdigest()}  {archive.name}")
    (target / "SHA256SUMS").write_text("\n".join(digests) + "\n", encoding="ascii", newline="\n")
    return digests


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, nargs="?", default=ROOT / "dist")
    print("\n".join(package(parser.parse_args().target)))
