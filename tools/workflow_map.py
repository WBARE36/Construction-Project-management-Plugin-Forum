"""Generate the workflow breakdown (docs/WORKFLOWS.md and docs/workflows.html) from the catalogues."""
import csv
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = {
    "icpp-lead": ("lead", "Construction Project Management"),
    "icpp-design": ("design", "Drawing, Spec and BIM Review"),
    "icpp-commercial": ("commercial", "Cost Control and Quantity Surveying"),
    "icpp-controls": ("controls", "Scheduling and Critical Path"),
    "icpp-field": ("field", "Site Management, RFIs, Quality and Safety"),
    "icpp-handover": ("handover", "Handover and Closeout"),
}
COLOURS = {"lead": "#123141", "design": "#00665e", "commercial": "#9c471c",
           "controls": "#3d5a80", "field": "#7a5c00", "handover": "#5b4a7a"}


def table(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def standards_asked():
    asks = {}
    for plugin in PLUGINS:
        skill = next((ROOT / "plugins" / plugin / "skills").glob("*/SKILL.md"))
        match = re.search(r"ask the user first: (.*?)\. Use TRADES", skill.read_text(encoding="utf-8"))
        asks[plugin] = match.group(1) if match else ""
    return asks


def divisions():
    found = {}
    for line in (ROOT / "TRADES.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 6 and re.match(r"\d\d ", cells[0]):
            for name in cells[5].split(","):
                found.setdefault(name.strip(), []).append(cells[0])
    return found


def build():
    flows = table("docs/workflows.csv")
    records = {r["id"]: r for r in table("templates/records.csv")}
    stages = []
    for r in records.values():
        if r["stage"] not in stages:
            stages.append(r["stage"])
    asks, divs = standards_asked(), divisions()
    terms = {r["skill"]: r for r in table("docs/terms.csv")}
    items = []
    for f in flows:
        key = PLUGINS[f["plugin"]][0]
        recs = [records[i] for i in f["records"].split() if i in records]
        items.append({
            "skill": f["skill"], "plugin": key, "text": f["description"],
            "label": terms[f["skill"]]["label"], "term": terms[f["skill"]]["term"],
            "definition": terms[f["skill"]]["definition"], "why": terms[f["skill"]]["why"],
            "stages": sorted({r["stage"] for r in recs}),
            "records": [r["id"] + " " + r["record"] for r in recs],
            "standards": asks[f["plugin"]], "divisions": divs.get(f["skill"], []),
        })
    return stages, items


def markdown(stages, items):
    out = ["# ICPP workflow breakdown", "",
           f"All {len(items)} workflows, named with the terms construction and project management teams use on real projects. "
           "Each entry says what the practice is, why a project needs it and what ICPP does. "
           "Generated from `docs/terms.csv` and `docs/workflows.csv` by `tools/workflow_map.py`. "
           "Download the [interactive map](workflows.html) and open it in a browser to search and filter.", "", "![ICPP workflow breakdown structure](site/workflow-breakdown.svg)", ""]
    for plugin, (key, title) in PLUGINS.items():
        mine = [i for i in items if i["plugin"] == key]
        out += [f"## {title} ({len(mine)})", "", "```mermaid", "%%{init: {'theme': 'neutral'}}%%", "flowchart LR",
                f'  {key}["{title}"]']
        for n, i in enumerate(mine):
            out.append(f'  {key} --> {key}{n}["{i["label"]}"]')
        out += ["```", "", "| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |",
                "| --- | --- | --- | --- | --- | --- |"]
        out += [f"| **{i['term']}** | {i['definition']} | {i['why']} | {i['text']} | "
                f"{', '.join(s.split('  ')[0] for s in i['stages'])} | `{i['skill']}` |" for i in mine]
        out.append("")
    out += ["## By project stage", "", "| Stage | Workflows |", "| --- | --- |"]
    for s in stages:
        names = sorted(i["label"] for i in items if s in i["stages"])
        out.append(f"| {s.replace('  ', ' ')} | {'; '.join(names)} |")
    return "\n".join(out) + "\n"


def page(stages, items):
    icons = {k: (ROOT / "docs/site/icons" / f"{k}.svg").read_text(encoding="utf-8")
             for k in [*COLOURS, "standards", "studio"]}
    data = json.dumps({"stages": stages, "items": items, "plugins": {v[0]: v[1] for v in PLUGINS.values()},
                       "colours": COLOURS}, ensure_ascii=False)
    template = (ROOT / "tools/workflow_map.html").read_text(encoding="utf-8")
    return (template.replace("/*DATA*/null", data.replace("</", "<\\/"))
            .replace("<!--ICONS-->", json.dumps(icons).replace("</", "<\\/")))


def pulse(column, step, weight):
    """Shade each box in turn, column by column, without changing the printed figure."""
    start = (column + min(step, 18) / 22) / 6.4 + 0.01
    times = f"0;{start:.3f};{start + 0.012:.3f};{start + 0.07:.3f};{start + 0.1:.3f};1"
    return (f'<animate attributeName="fill" values="#fff;#fff;#cfcfcf;#cfcfcf;#fff;#fff" keyTimes="{times}" dur="18s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-width" values="1;1;{weight};{weight};1;1" keyTimes="{times}" dur="18s" repeatCount="indefinite"/>')


def figure(items):
    """Plain black-and-white breakdown structure in an academic figure style."""
    col, gap, top, row = 228, 12, 150, 27
    width = len(PLUGINS) * (col + gap) + gap
    tallest = max(sum(i["plugin"] == k for i in items) for k, _ in PLUGINS.values())
    height = top + 4 + tallest * row + 46
    e = html.escape
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="ICPP workflow breakdown structure">',
           '<style>text{font-family:"Times New Roman",Times,serif;fill:#000}.b{fill:#fff;stroke:#000;stroke-width:1}.h{font-weight:700}line,path{stroke:#000;stroke-width:1;fill:none}</style>',
           f'<rect width="{width}" height="{height}" fill="#fff"/>',
           f'<rect class="b" x="{width/2-170}" y="20" width="340" height="44"/>',
           f'<text class="h" x="{width/2}" y="40" text-anchor="middle" font-size="17">0  ICPP construction project management</text>',
           f'<text x="{width/2}" y="57" text-anchor="middle" font-size="13">{len(items)} workflows in {len(PLUGINS)} plugins</text>',
           f'<line x1="{width/2}" y1="64" x2="{width/2}" y2="86"/>',
           f'<line x1="{gap+col/2}" y1="86" x2="{width-gap-col/2}" y2="86"/>']
    for n, (plugin, (key, title)) in enumerate(PLUGINS.items(), 1):
        x = gap + (n - 1) * (col + gap)
        mid = x + col / 2
        out += [f'<line x1="{mid}" y1="86" x2="{mid}" y2="100"/>', f'<rect class="b" x="{x}" y="100" width="{col}" height="42">{pulse(n - 1, 0, "4")}</rect>']
        words, lines, line = title.split(), [], ""
        for w in words:
            if len(line + " " + w) > 27:
                lines.append(line); line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for k, text in enumerate(lines[:2]):
            out.append(f'<text class="h" x="{mid}" y="{118 + k*16 - (8 if len(lines) == 1 else 0) + (8 if len(lines)==1 else 0)}" text-anchor="middle" font-size="14">{"" if k else f"{n}  "}{e(text)}</text>')
        mine = [i for i in items if i["plugin"] == key]
        y0 = top + 4
        out.append(f'<line x1="{x+12}" y1="142" x2="{x+12}" y2="{y0 + (len(mine)-1)*row + 11}"/>')
        for m, i in enumerate(mine, 1):
            y = y0 + (m - 1) * row
            out += [f'<line x1="{x+12}" y1="{y+11}" x2="{x+22}" y2="{y+11}"/>',
                    f'<rect class="b" x="{x+22}" y="{y}" width="{col-22}" height="22">{pulse(n - 1, m, "1")}</rect>',
                    f'<text x="{x+28}" y="{y+15.5}" font-size="12">{n}.{m}  {e(i["label"])}</text>']
    out.append(f'<text x="{gap}" y="{height-22}" font-size="14"><tspan font-weight="700">Figure 1.</tspan> ICPP workflow breakdown structure. Numbers follow plugin order; see docs/WORKFLOWS.md for descriptions and project stages.</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write():
    stages, items = build()
    (ROOT / "docs/WORKFLOWS.md").write_text(markdown(stages, items), encoding="utf-8", newline="\n")
    (ROOT / "docs/workflows.html").write_text(page(stages, items), encoding="utf-8", newline="\n")
    (ROOT / "docs/site/workflow-breakdown.svg").write_text(figure(items), encoding="utf-8", newline="\n")
    return len(items)


if __name__ == "__main__":
    print(write(), "workflows mapped")
