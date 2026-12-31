"""Draw a calendar-day chart from a ICPP JSON report."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path


def chart(report):
    review = report["reviews"]["controls"]
    rows = review["items"]
    start = date.fromisoformat(report["as_of"])
    duration = review["duration_days"]
    scale = 682 / max(duration, 1)
    height = 154 + len(rows) * 50
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" '
        f'viewBox="0 0 1100 {height}" role="img">',
        '<title>Remaining work and total float</title>',
        '<rect width="100%" height="100%" rx="14" fill="#1c2529"/>'
        f'<rect x="14" y="{height-6}" width="1072" height="6" fill="#ffcb2b"/>',
        '<g font-family="Times New Roman, Times, serif" font-size="16" fill="#ffffff">',
        '<text x="32" y="43" font-weight="bold" font-size="22">Remaining work</text>',
        f'<text x="32" y="74" fill="#c8d0d3">{start} to {escape(review["finish_boundary"])}</text>',
        '<rect x="684" y="30" width="15" height="15" rx="2" fill="#ffcb2b"/>',
        '<text x="711" y="43">Zero float</text>',
        '<rect x="832" y="30" width="15" height="15" rx="2" fill="#c8d0d3"/>',
        '<text x="859" y="43">Positive float</text>',
    ]
    stride = max(1, (duration + 10) // 11)
    for day in range(0, duration + 1, stride):
        x = 362 + scale * day
        elements.append(f'<path d="M{x:.1f} 108 V{height-30}" stroke="#33434a"/>')
        elements.append(f'<text x="{x:.1f}" y="94" fill="#c8d0d3" text-anchor="middle">D{day}</text>')

    for i, row in enumerate(rows):
        y = 130 + i * 50
        offset = (date.fromisoformat(row["early_start"]) - start).days
        end = (date.fromisoformat(row["early_finish"]) - start).days
        x, width = 362 + scale * offset, scale * (end - offset)
        fill = "#ffcb2b" if row["flag"] else "#c8d0d3"
        task = row["detail"].split(" · ")[0]
        label = task[:24] + "…" if len(task) > 25 else task
        elements.append(f'<g><title>{escape(row["id"])} · {escape(row["detail"])}</title>')
        elements.append(f'<text x="32" y="{y+5}" fill="#c8d0d3">{escape(row["id"][:7])}</text>')
        elements.append(f'<text x="119" y="{y+5}">{escape(label)}</text>')
        if width:
            elements.append(f'<rect x="{x:.1f}" y="{y-11}" width="{width:.1f}" height="22" '
                            f'rx="4" fill="{fill}"><animate attributeName="width" values="0;0;{width:.1f};{width:.1f};0" '
                            f'keyTimes="0;{0.02 + 0.5 * offset / duration:.3f};{0.02 + 0.5 * (offset + max(end - offset, 1)) / duration:.3f};0.95;1" '
                            'dur="9s" repeatCount="indefinite"/></rect>')
        else:
            elements.append(f'<path d="M{x:.1f} {y-8}l8 8 -8 8 -8 -8Z" fill="{fill}"/>')
        if row["float_days"]:
            right = x + width + row["float_days"] * scale
            elements.append(f'<path d="M{x+width:.1f} {y} H{right:.1f}" stroke="{fill}" '
                            'stroke-width="2" stroke-dasharray="5 4"/>')
        elements.append('</g>')
    bottom = height - 30
    elements.append(f'<path d="M362 104V{bottom}" stroke="#ffffff" stroke-width="2" opacity="0">'
                    '<animate attributeName="opacity" values="0;0.8;0.8;0;0" keyTimes="0;0.02;0.52;0.56;1" dur="9s" repeatCount="indefinite"/>'
                    '<animateTransform attributeName="transform" type="translate" values="0 0;0 0;682 0;682 0" '
                    'keyTimes="0;0.02;0.52;1" dur="9s" repeatCount="indefinite"/></path>')
    return "\n".join([*elements, "</g>", "</svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.report.read_text(encoding="utf-8"))
    if "controls" not in data["reviews"]:
        parser.error("the report must include the controls review")
    with args.output.open("x", encoding="utf-8") as file:
        file.write(chart(data))
