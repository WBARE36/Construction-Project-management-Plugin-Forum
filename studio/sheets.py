"""Read title blocks from a drawing set and check the set against itself.

Works on searchable PDFs without a register. Reports what the sheets say and where.
It does not judge design adequacy, scale or compliance.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

NUMBER = re.compile(r"^([A-Z]{1,4})[ ]?[-.]?[ ]?(\d{1,4})(?:\.(\d{1,3}))?([A-Z]?)$")
NUMBER_LABELS = (("DRAWING", "NO"), ("DRAWING", "NUMBER"), ("DWG", "NO"), ("DRG", "NO"),
                 ("SHEET", "NO"), ("SHEET", "NUMBER"))
TITLE_LABELS = (("DRAWING", "TITLE"), ("SHEET", "TITLE"), ("DRG", "TITLE"), ("DWG", "TITLE"))
OPEN = re.compile(
    r"PLEASE PROVIDE|TO BE (?:CONFIRMED|DETERMINED|DECIDED|ADVISED)|\bTB[CDA]\b"
    r"|\bON HOLD\b|NOT FOR CONSTRUCTION|\bPRELIMINARY\b|ACCORDING TO (?:THE )?3D|AS PER SITE"
    r"|VERIFY (?:ON|AT) SITE|\bEXPLODED\b|\?{2,}|MISSING (?:DETAIL|DIMENSION|INFORMATION)")
CODES = re.compile(
    r"\b(?:(BNBC|IBC|NBC)[ -]*\(?((?:19|20)\d{2})\)?|(BNBC|IBC|NBC)\b"
    r"|(ACI|SBC|CSA) ?(\d{3})(?:-((?:19|20)?\d{2}))?|(ASCE) ?(7)(?:-(\d{2}))?|(ASTM) ?([A-G]\d{1,4})(?:-(\d{2}))?"
    r"|(AISC|NFPA) ?(\d{2,4})(?:-(\d{2}))?|(BS EN|BS|BDS|EN|IS|ISO) ?(\d{3,5}(?:-\d+)*)(?: ?[:-] ?((?:19|20)\d{2}))?)\b")
TAG = re.compile(r"^\(?([A-Z]{1,3}-?\d{1,2}[A-Z]?)\)?$")
SIZE = re.compile(r"^(?:\d+'(?:-?\d+(?:/\d+)?\"?)?|\d+\"|\d{3,4}(?:mm)?)$")
WORK = {
    "A": {"DOOR", "WINDOW", "CEILING", "FINISH", "FINISHES", "FURNITURE", "ELEVATION", "INTERIOR"},
    "S": {"BEAM", "COLUMN", "FOUNDATION", "REINFORCEMENT", "FOOTING", "PILE", "REBAR"},
}
TITLES = {"A": "architectural", "S": "structural"}


def clean(text):
    return text.upper().strip(" :;.-")


def lines(words):
    """Group words that share a baseline. Each word is (text, (left, top, right, bottom))."""
    rows = []
    for word in sorted(words, key=lambda w: ((w[1][1] + w[1][3]) / 2, w[1][0])):
        middle, height = (word[1][1] + word[1][3]) / 2, word[1][3] - word[1][1]
        if rows and abs(rows[-1][0] - middle) <= max(1.0, height * .45):
            rows[-1][1].append(word)
        else:
            rows.append([middle, [word]])
    return [sorted(r[1], key=lambda w: w[1][0]) for r in rows]


def phrase(words):
    """Join letters that a stretched CAD font has split into separate words."""
    out, edge = "", None
    for text, (left, top, right, bottom) in words:
        out += ("" if edge is None or left - edge < .12 * (bottom - top) else " ") + text
        edge = right
    return out


def segments(row):
    """Split a line where a wide gap separates two unrelated notes."""
    part = []
    for word in row:
        if part and word[1][0] - part[-1][1][2] > 2 * (word[1][3] - word[1][1]):
            yield part
            part = []
        part.append(word)
    if part:
        yield part


def outline(words):
    boxes = [w[1] for w in words]
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def labels(rows, pairs):
    for row in rows:
        for i, first in enumerate(row[:-1]):
            second = row[i + 1]
            if (clean(first[0]), clean(second[0])) in pairs and second[1][0] - first[1][2] < 3 * (first[1][3] - first[1][1]):
                yield row, i + 1, outline([first, second])


def number(text):
    found = NUMBER.match(re.sub(r"\s+", " ", text.upper()).strip())
    if not found:
        return ""
    prefix, digits, part, suffix = found.groups()
    return f"{prefix}-{digits}" + (f".{part}" if part else "") + suffix


def below(rows, box, right):
    """Text blocks directly under a label, stopping at the first clear gap."""
    height = box[3] - box[1]
    taken, bottom = [], None
    for row in rows:
        part = [w for w in row if box[0] - 3 * height <= w[1][0] and w[1][0] < right]
        if not part:
            continue
        edge = outline(part)
        if edge[1] < box[3] - .1 * height:
            continue
        if edge[1] > (bottom + .9 * height if bottom else box[3] + 4 * height):
            break
        taken.append(part)
        bottom = edge[3]
    return taken


def title_blocks(words, width, height):
    rows, found = lines(words), []
    for row, at, box in labels(rows, NUMBER_LABELS):
        tall = box[3] - box[1]
        beside = [w for w in row[at + 1:] if w[1][0] - box[2] < 8 * tall]
        under = [p for p in below(rows, box, box[2] + 7 * tall)][:1]
        for part in ([beside] if beside else []) + under:
            for size in range(min(len(part), 4), 0, -1):
                value = number(" ".join(w[0] for w in part[:size]).replace(" -", "-").replace("- ", "-"))
                if value:
                    found.append(dict(number=value, title="", box=outline(part[:size]), method="label"))
                    break
            else:
                continue
            break
    names = []
    for row, at, box in labels(rows, TITLE_LABELS):
        tall = box[3] - box[1]
        after = [w for w in row[at + 1:]]
        right = after[0][1][0] - .5 * tall if after else box[2] + 22 * tall
        if after and after[0][1][0] - box[2] < 1.2 * tall:
            names.append((box, phrase(after[:10])))
            continue
        text = " ".join(phrase(part) for part in below(rows, box, right)[:3])
        if text:
            names.append((box, text))
    for item in found:
        close = [n for n in names if abs(n[0][1] - item["box"][1]) < .08 * height]
        if close:
            left = [n for n in close if n[0][0] <= item["box"][0]]
            best = max(left, key=lambda n: n[0][0]) if left else close[0]
            item["title"] = re.sub(r"\s+", " ", best[1]).strip(" .:")[:120]
    if not found:
        corner = [w for w in words if number(w[0]) and re.search(r"\d{2}", w[0]) and not re.fullmatch(r"[A-Z]\d{2}", w[0].upper())
                  and w[1][0] > .72 * width and w[1][1] > .72 * height]
        if corner:
            best = max(corner, key=lambda w: w[1][3] - w[1][1])
            sizes = sorted(w[1][3] - w[1][1] for w in words)
            if best[1][3] - best[1][1] >= 1.5 * sizes[len(sizes) // 2]:
                found.append(dict(number=number(best[0]), title="", box=list(best[1]), method="position"))
    return found


def read(words, width, height):
    """Return what one page states about itself."""
    rows = lines(words)
    text = [(phrase(part), part) for row in rows for part in segments(row)]
    notes = []
    for line, row in text:
        hit = OPEN.search(line.upper())
        if hit:
            notes.append(dict(text=line[:180], cue=hit[0], box=outline(row)))
    joined = "\n".join(line for line, _ in text).upper()
    codes = {}
    for hit in CODES.finditer(joined):
        parts = hit.groups()
        if parts[0] or parts[2]:
            name, edition = parts[0] or parts[2], parts[1] or ""
        else:
            at = next(i for i in range(3, len(parts), 3) if parts[i])
            name, edition = f"{parts[at]} {parts[at + 1]}", parts[at + 2] or ""
        codes.setdefault(name, set()).add(edition)
    tags = defaultdict(set)
    if "SCHEDULE" in joined:
        for row in rows:
            names = [TAG.match(w[0].upper()) for w in row]
            names = [n[1] for n in names if n]
            sizes = tuple(w[0] for w in row if SIZE.match(w[0]))
            if len(names) == 1 and sizes:
                tags[names[0]].add(sizes)
    words_seen = {clean(w[0]) for w in words}
    return dict(blocks=title_blocks(words, width, height), notes=notes, codes=codes, tags=dict(tags),
                revision=bool(words_seen & {"REV", "REVISION", "REVISIONS"}), words=len(words))


def ranges(values):
    values, out = sorted(set(values)), []
    for v in values:
        if out and v == out[-1][1] + 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return ", ".join(str(a) if a == b else f"{a} to {b}" for a, b in out)


def compare(pages):
    """Check a list of page records with file, page and the result of read()."""
    issues, register = [], []

    def add(check, detail, action, refs):
        issues.append(dict(check=check, detail=detail, action=action, refs=refs))

    for p in pages:
        for block in p["blocks"] or [dict(number="", title="", method="none")]:
            register.append(dict(file=p["file"], page=p["page"], number=block["number"],
                                 title=block["title"], method=block["method"]))
        if len(p["blocks"]) > 1:
            add("Two title blocks", "One page carries title blocks for " + ", ".join(b["number"] for b in p["blocks"]) + ".",
                "Ask the design team which sheet number controls this page.", [(p["file"], p["page"])])
    if not any(r["number"] for r in register):
        return issues, register

    groups = defaultdict(list)
    for r in register:
        if r["number"]:
            groups[r["number"]].append(r)
    shared = defaultdict(list)
    for key, rows in groups.items():
        files = tuple(dict.fromkeys(r["file"] for r in rows))
        if len(files) > 1:
            shared[files].append(key)
    for files, keys in shared.items():
        if len(keys) > 2:
            keys.sort(key=order)
            example = "; ".join(f"{r['file']} page {r['page']} ({r['title'] or 'title not read'})" for r in groups[keys[0]])
            add("Overlapping series", f"{len(keys)} sheet numbers are used in more than one file ({', '.join(keys)}). {keys[0]}: {example}.",
                "Give each discipline its own prefix so a reference identifies one sheet.",
                [(r["file"], r["page"]) for k in keys for r in groups[k]])
    for key, rows in sorted(groups.items(), key=lambda g: order(g[0])):
        files = [r["file"] for r in rows]
        if len(rows) < 2 or (len(shared[tuple(dict.fromkeys(files))]) > 2 and len(set(files)) == len(files)):
            continue
        titles = sorted({r["title"] or "title not read" for r in rows})
        places = "; ".join(f"{r['file']} page {r['page']}" for r in rows)
        state = "with different titles (" + " / ".join(titles) + ")" if len(titles) > 1 else f"with the same title ({titles[0]})"
        add("Repeated sheet number", f"{key} appears {len(rows)} times {state}: {places}.",
            "Ask document control for one controlled number per sheet and withdraw the superseded copy.",
            [(r["file"], r["page"]) for r in rows])

    for file in dict.fromkeys(p["file"] for p in pages):
        own = [r for r in register if r["file"] == file]
        blank = [r["page"] for r in own if not r["number"]]
        if blank and len(blank) < len(own):
            add("Page without a sheet number", f"{len(blank)} of {len({r['page'] for r in own})} pages in {file} have no readable sheet number: pages {ranges(blank)}.",
                "Number and title each page or remove it from the issued set.", [(file, n) for n in blank])
        series = defaultdict(dict)
        for r in own:
            hit = NUMBER.match(r["number"].replace("-", " ", 1)) if r["number"] else None
            if hit and not hit[3]:
                series[hit[1]].setdefault(int(hit[2]), r["page"])
        for prefix, seen in series.items():
            gaps = sorted(set(range(min(seen), max(seen) + 1)) - set(seen))
            if len(seen) >= 3 and gaps and len(gaps) <= len(seen):
                add("Gap in numbering", f"The {prefix} series in {file} runs from {min(seen)} to {max(seen)} without {ranges(gaps)}.",
                    "Confirm whether the missing sheets exist, were withdrawn or were never issued.",
                    [(file, seen[k]) for k in sorted(seen)][:1])
        for prefix, other in (("A", "S"), ("S", "A")):
            wrong = [r for r in own if r["number"].startswith(prefix + "-")
                     and WORK[other] & {clean(w) for w in r["title"].split()}
                     and not WORK[prefix] & {clean(w) for w in r["title"].split()}]
            if wrong:
                add("Discipline prefix", f"{len(wrong)} sheets numbered {prefix} have {TITLES[other]} titles in {file}, for example {wrong[0]['number']} {wrong[0]['title']}.",
                    "Confirm the numbering convention before sheets are filed or transmitted.", [(file, r["page"]) for r in wrong])
        numbered = [p for p in pages if p["file"] == file and p["blocks"]]
        bare = [p["page"] for p in numbered if not p["revision"]]
        if bare:
            add("No revision shown", f"{len(bare)} of {len(numbered)} numbered pages in {file} show no revision field: pages {ranges(bare)}.",
                "Obtain the controlled issue register and confirm the current revision before use.", [(file, n) for n in bare])

    known = defaultdict(lambda: defaultdict(list))
    for p in pages:
        for name, editions in p["codes"].items():
            for edition in editions:
                known[name][edition].append((p["file"], p["page"]))
    if known:
        listed = "; ".join(name + (" (" + ", ".join(sorted(e or "no edition" for e in eds)) + ")") for name, eds in sorted(known.items()))
        refs = [r for eds in known.values() for places in eds.values() for r in places]
        add("Standards cited", f"The sheets cite {listed}.",
            "Confirm each edition against the contract and the authority's current requirement.", list(dict.fromkeys(refs)))
        for name, eds in sorted(known.items()):
            dated = sorted(e for e in eds if e)
            if len(dated) > 1:
                add("Mixed editions", f"{name} is cited in more than one edition: {', '.join(dated)}.",
                    "Ask the design lead which edition governs.", list(dict.fromkeys(r for e in dated for r in eds[e])))

    defined = defaultdict(lambda: defaultdict(list))
    for p in pages:
        for tag, sizes in p["tags"].items():
            for size in sizes:
                defined[tag][size].append((p["file"], p["page"]))
    for tag, sizes in sorted(defined.items()):
        if len(sizes) > 1:
            add("Schedule tag defined twice", f"Tag {tag} has different sizes in the schedules: " + " / ".join(" x ".join(s) for s in sorted(sizes)) + ".",
                "Ask the designer to give each type its own tag before quantities or orders are taken.",
                list(dict.fromkeys(r for places in sizes.values() for r in places)))
    return issues, register


def order(value):
    hit = NUMBER.match(value.replace("-", " ", 1))
    return (hit[1], int(hit[2]), hit[3] or "", hit[4]) if hit else (value, 0, "", "")


def extract(page):
    """Read page words, with a finer pass for very small text such as a reduced sheet."""
    fine = [c for c in page.chars if c["bottom"] - c["top"] < 2.6 and c["text"].strip()]
    if len(fine) < 20:
        return page.extract_words()
    large = page.filter(lambda o: o["object_type"] != "char" or o["bottom"] - o["top"] >= 2.6)
    small = page.filter(lambda o: o["object_type"] == "char" and o["bottom"] - o["top"] < 2.6)
    return large.extract_words() + small.extract_words(x_tolerance=.4, y_tolerance=.4)


def scan(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            words = [(w["text"], (w["x0"], w["top"], w["x1"], w["bottom"])) for w in extract(page)]
            yield dict(file=Path(path).name, page=n, **read(words, page.width, page.height))
            page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="+", type=Path, help="Drawing set in one or more searchable PDFs")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    pages = []
    for path in args.pdf:
        if path.suffix.lower() != ".pdf" or not path.is_file():
            parser.error(f"Supply a readable PDF ({path.name}).")
        pages.extend(scan(path))
    issues, register = compare(pages)
    notes = [dict(file=p["file"], page=p["page"], text=n["text"]) for p in pages for n in p["notes"]]
    unread = [dict(file=p["file"], page=p["page"]) for p in pages if not p["words"]]
    print(json.dumps(dict(pages=len(pages), register=register, issues=issues, open_notes=notes,
                          pages_without_text=unread), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
