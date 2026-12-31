"""Intelligent Construction Project Plugins (ICPP). Local project reviews with Python 3.10+."""

import argparse
import csv
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
DEMO = ROOT / "examples" / "cedar-quay"
PLUGINS = {
    "lead": ("decision-review", "decisions.csv"),
    "design": ("revision-check", "drawings.csv"),
    "commercial": ("cost-forecast", "costs.csv"),
    "controls": ("critical-path", "activities.csv"),
    "field": ("field-queue", "field.csv"),
    "handover": ("handover-gaps", "handover.csv"),
}


def review(folder, as_of, title, only=None):
    result = {"title": title, "as_of": as_of, "reviews": {}}
    for name, (skill, filename) in PLUGINS.items():
        if only and name != only:
            continue
        script = ROOT / "plugins" / f"icpp-{name}" / "skills" / skill / "scripts" / "check.py"
        if not script.is_file():
            script = ROOT / "skills" / skill / "scripts" / "check.py"
        proc = subprocess.run(
            [sys.executable, "-B", "-E", "-s", str(script),
             str((folder / filename).resolve()), "--as-of", as_of],
            cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace",
        )
        if proc.returncode:
            message = proc.stderr.strip().splitlines()
            raise ValueError(f"{name}: {message[-1] if message else 'check failed'}")
        result["reviews"][name] = json.loads(proc.stdout)
    return result


def clean(value):
    return "".join(" " if ord(c) < 32 or 127 <= ord(c) <= 159 else c for c in str(value))


def markdown(value):
    return re.sub(r"([\\|\x60*_\[\]<>#!])", r"\\\1", clean(value))


def render_text(data, md=False):
    fmt = markdown if md else clean
    lines = [
        ("# " if md else "") + fmt(data["title"]),
        "", f"Review date {data['as_of']} · Draft for human review", "",
    ]
    for name, r in data["reviews"].items():
        prefix = "## " if md else ""
        lines.extend([
            f"{prefix}{r['label']}  /  {r['metric']}",
            "", r["summary"], "",
        ])
        for row in r["items"]:
            f = row["finding"]
            lines.append(f"- {f['status']} · {fmt(row['id'])} · {fmt(row['detail'])} · {fmt(row['owner'])}")
            lines.append(f"  Evidence {f['confidence']}/3. {f['reason']} Assumption / {f['assumption']}")
            lines.append(f"  Verify with {f['verify_with']}. Next step / {f['action']}")
        lines.extend(["", f"Source: {PLUGINS[name][1]}", ""])
    lines.append("Based on supplied rows only. Check underlying documents before any decision.")
    return "\n".join(lines)


def render_html(data):
    def h(value):
        return escape(clean(value))

    cards, panels = [], []
    for name, result in data["reviews"].items():
        cards.append(
            f'<a href="#{name}"><small>{h(result["label"])}</small>'
            f'<strong>{h(result["metric"])}</strong></a>'
        )
        rows = []
        for row in result["items"]:
            style = "flag" if row["flag"] else "info"
            text = "Review" if row["flag"] else "Info"
            f = row["finding"]
            rows.append(
                f'<tr class="{style}"><td><span>{text}</span></td>'
                f'<th scope="row">{h(row["id"])}</th><td>{h(row["detail"])}</td>'
                f'<td>{h(row["owner"])}</td><td>{f["confidence"]}/3. {h(f["reason"])} '
                f'Assumption / {h(f["assumption"])} Check {h(f["verify_with"])}.</td></tr>'
            )
        panels.append(
            f'<section id="{name}"><small>{name.upper()} &nbsp; / &nbsp; {PLUGINS[name][1]}</small>'
            f'<h2>{h(result["label"])} &nbsp;·&nbsp; {h(result["metric"])}</h2>'
            f'<p>{h(result["summary"])}</p><table><thead><tr>'
            '<th>Status</th><th>Record</th><th>Observation</th><th>Lead</th><th>Evidence and assumptions</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></section>'
        )
    css = (ROOT / "assets" / "report.css").read_text(encoding="utf-8")
    title = h(data["title"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{title} · ICPP</title><style>{css}</style></head><body>
<header><div><small>ICPP &nbsp; / &nbsp; PROJECT REPORT</small>
<h1>{title}</h1><p>{h(data['as_of'])} &nbsp; · &nbsp; Draft for review</p></div></header>
<main><nav>{''.join(cards)}</nav>
<input id="focus" type="checkbox"><label for="focus"> Show review items only</label>
{''.join(panels)}
<footer>Based on supplied rows only. Verify source documents, contract dates and approval
authority before acting. Zero float describes schedule logic, not a defect.</footer>
</main></body></html>"""


def initialise(folder):
    folder.mkdir(parents=True, exist_ok=False)
    for _, filename in PLUGINS.values():
        first_line = (DEMO / filename).read_text(encoding="utf-8").splitlines()[0]
        (folder / filename).write_text(first_line + "\n", encoding="utf-8")


def find(query):
    choices = {
        "docs/workflows.csv": ("skill", "description", "plugin"),
        "docs/sources.csv": ("id", "title", "url"),
        "templates/records.csv": ("id", "record", "workflows"),
        "templates/competencies.csv": ("id", "skill", "assessment"),
    }
    for path, columns in choices.items():
        with (ROOT / path).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                haystack = " ".join(row.values()).casefold()
                if all(term in haystack for term in query.casefold().split()):
                    yield "  ·  ".join(row[k] for k in columns)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create six empty CSV inputs in a new folder")
    init.add_argument("folder", type=Path)
    search = commands.add_parser("find", help="Search skills, records, competencies and resources")
    search.add_argument("query")
    for command in ("demo", "report"):
        sub = commands.add_parser(command)
        if command == "report":
            sub.add_argument("folder", type=Path)
            sub.add_argument("--as-of", required=True, help="YYYY-MM-DD")
            sub.add_argument("--title", default="Project review")
        else:
            sub.set_defaults(folder=DEMO, as_of="2026-06-15", title="Cedar Quay Clinic")
        sub.add_argument("--only", choices=PLUGINS, help="Check just one register")
        sub.add_argument("--format", choices=("text", "md", "html", "json"), default="text")
        sub.add_argument("--out", type=Path, help="Write to a new file")
    args = parser.parse_args()
    try:
        if args.command == "init":
            initialise(args.folder)
            print(f"Created CSV headers in {args.folder}")
            return
        if args.command == "find":
            print("\n".join(find(args.query)) or "No matches")
            return
        data = review(args.folder, args.as_of, args.title, args.only)
        if args.format == "html":
            content = render_html(data)
        elif args.format == "json":
            content = json.dumps(data, indent=2, ensure_ascii=False)
        else:
            content = render_text(data, args.format == "md")
        if args.out:
            with args.out.open("x", encoding="utf-8") as output:
                output.write(content + "\n")
            print(f"Saved {args.out}")
        else:
            print(content)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
