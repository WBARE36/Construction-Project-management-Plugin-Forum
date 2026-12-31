"""Check unit rates that the user supplies. No cost data is included with ICPP.

The arithmetic links five things: crew, output, labour hours, cost and price. If one is wrong,
the others stop agreeing. Add a quantity to see labour hours, crew days and cost for the work.
"""
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import re
from statistics import median
import sys

COLUMNS = {
    "id": ("id", "code", "item code", "line number", "csi line number", "rate id", "item no"),
    "item": ("item", "description", "work item", "work"),
    "unit": ("unit", "uom", "unit of measure"),
    "crew": ("crew", "gang", "team"),
    "persons": ("persons", "crew persons", "workers", "gang size", "crew members"),
    "hours": ("hours", "hours per day", "shift hours", "hours/day"),
    "output": ("output", "daily output", "output per day", "production per day"),
    "labour_hours": ("labour hours", "labor hours", "labour-hours / unit", "labor-hours / unit", "manhours", "man hours", "labour hours per unit"),
    "labour": ("labour", "labor", "bare labour", "bare labor", "bare labour $", "bare labor $", "labour cost"),
    "material": ("material", "materials", "bare material", "bare material $", "material cost"),
    "equipment": ("equipment", "plant", "bare equip", "bare equip $", "bare equipment", "equipment cost"),
    "total": ("total", "bare total", "bare total $", "direct cost", "net rate"),
    "price": ("price", "rate", "selling rate", "gross rate", "total incl o&p", "total incl o&p $", "total with overhead and profit"),
    "currency": ("currency",),
    "base_date": ("base date", "price date", "rate date"),
    "location": ("location", "city", "region"),
    "source": ("source", "quotation", "reference"),
    "quantity": ("quantity", "qty"),
}
MONEY = ("labour", "material", "equipment", "total", "price")
UNITS = {
    "m": ("metre", 1, "m"), "m2": ("square metre", 1, "m2"), "m3": ("cubic metre", 1, "m3"), "kg": ("kilogram", 1, "kg"), "t": ("tonne", 1000, "kg"),
    "nr": ("number", 1, "nr"), "ea": ("each", 1, "nr"), "no": ("number", 1, "nr"), "set": ("set", 1, "set"), "ls": ("lump sum", 1, "sum"), "sum": ("lump sum", 1, "sum"),
    "lf": ("linear foot", .3048, "m"), "vlf": ("vertical linear foot", .3048, "m"), "clf": ("100 linear feet", 30.48, "m"), "mlf": ("1,000 linear feet", 304.8, "m"),
    "sf": ("square foot", .09290304, "m2"), "sfca": ("square foot of contact area", .09290304, "m2"), "csf": ("100 square feet", 9.290304, "m2"),
    "msf": ("1,000 square feet", 92.90304, "m2"), "sq": ("roofing square, 100 square feet", 9.290304, "m2"), "sy": ("square yard", .83612736, "m2"),
    "acre": ("acre", 4046.8564224, "m2"), "ha": ("hectare", 10000, "m2"), "cf": ("cubic foot", .028316846592, "m3"), "cy": ("cubic yard", .764554857984, "m3"),
    "bcy": ("bank cubic yard, in the ground", .764554857984, "m3 bank"), "lcy": ("loose cubic yard, in the truck", .764554857984, "m3 loose"),
    "ecy": ("embankment cubic yard, compacted", .764554857984, "m3 compacted"), "lb": ("pound", .45359237, "kg"), "ton": ("short ton", 907.18474, "kg"),
    "bf": ("board foot", .002359737216, "m3"), "mbf": ("1,000 board feet", 2.359737216, "m3"), "c": ("100 pieces", 100, "nr"), "pr": ("pair", 2, "nr"), "opng": ("opening", 1, "nr"), "gal": ("US gallon", .003785411784, "m3"), "flight": ("stair flight", 1, "nr"), "riser": ("stair riser", 1, "nr"),
    "hr": ("hour", 1, "hour"), "day": ("day", 1, "day"), "week": ("week", 1, "week"), "month": ("month", 1, "month"),
}
MEANING = {
    "Cost item": "One priced kind of work, such as laying a block wall. It is not a WBS part and not an activity. One activity can need many cost items.",
    "Unit": "What one rate buys. 100 or 1,000 units can hide inside a short unit name, so check it first.",
    "Crew": "The workers and machines that do the work together.",
    "Daily output": "How many units one crew finishes in one working day.",
    "Labour hours per unit": "Persons in the crew x hours a day / daily output.",
    "Direct cost": "Labour + material + equipment, before overhead and profit. Also called bare cost.",
    "Price": "Direct cost plus overhead, profit and any stated risk.",
    "Crew days": "Quantity / daily output for one crew. This is the start of an activity duration, before access, learning and weather.",
    "Base date and location": "When and where the rate was true. A rate without them cannot be updated or compared.",
}


def tidy(text):
    """Use the singular when a sentence starts with one item."""
    if not re.match(r"1 (?!of)", text):
        return text
    for many, one in (("activities", "activity"), ("links", "link"), ("rows", "row"), ("prices", "price"), ("milestones", "milestone"), ("tasks", "task"),
                      (" have ", " has "), (" lead ", " leads "), (" use ", " uses "), (" run ", " runs "), (" make ", " makes "), (" share ", " shares "),
                      (" record ", " records "), (" are ", " is "), (" sit ", " sits "), (" do not ", " does not "), (" were ", " was "), (" imply ", " implies ")):
        text = text.replace(many, one, 1)
    return text


def heading(text):
    return re.sub(r"\s+", " ", str(text or "").strip().casefold().replace("_", " "))


def match(headers):
    """Map known headings to their position."""
    names = {alias: key for key, aliases in COLUMNS.items() for alias in aliases}
    found = {}
    for i, text in enumerate(headers):
        key = names.get(heading(text))
        if key and key not in found:
            found[key] = i
    return found


def is_rates(headers):
    found = match(headers)
    return "unit" in found and bool({"output", "labour_hours"} & found.keys()) and bool({"labour", "material", "total", "price"} & found.keys())


def number(value):
    text = str("" if value is None else value).strip().replace(",", "")
    if not text:
        return None
    try:
        out = float(text)
    except ValueError:
        return None
    return out if math.isfinite(out) else None


def rows(table):
    """table: iterable of rows, the first being the headings."""
    table = iter(table)
    found = match(next(table))
    for n, raw in enumerate(table, 2):
        item = {k: raw[i] if i < len(raw) else None for k, i in found.items()}
        if not any(str(v).strip() for v in item.values() if v is not None):
            continue
        out = dict(row=n)
        for key in COLUMNS:
            value = item.get(key)
            out[key] = number(value) if key in ("persons", "hours", "output", "labour_hours", "quantity", *MONEY) else str(value or "").strip()
        out["id"] = out["id"] or f"Row {n}"
        yield out


def unit(text):
    """A lone capital M is left undefined, because it means a metre in some files and 1,000 in others."""
    if text.strip() == "M":
        return None
    return UNITS.get(re.sub(r"[^a-z0-9]", "", text.casefold().replace("²", "2").replace("³", "3")))


def near(a, b, share=.02, floor=.02):
    return abs(a - b) <= max(floor, share * max(abs(a), abs(b)))


def loading(group):
    """Fit one add-on each for labour, material and equipment, as estimators usually apply them."""
    parts = [[r[k] or 0 for k in ("labour", "material", "equipment")] for r in group]
    use = [i for i in range(3) if sum(1 for p in parts if p[i]) >= 3]
    left = [[sum(p[i] * p[j] / r["total"] ** 2 for p, r in zip(parts, group)) for j in use] for i in use]
    right = [sum(p[i] * (r["price"] - r["total"]) / r["total"] ** 2 for p, r in zip(parts, group)) for i in use]
    for i in range(len(use)):
        if abs(left[i][i]) < 1e-12:
            return None
        for k in range(len(use)):
            if k != i:
                f = left[k][i] / left[i][i]
                left[k] = [a - f * b for a, b in zip(left[k], left[i])]
                right[k] -= f * right[i]
    add = [0.0] * 3
    for n, i in enumerate(use):
        add[i] = right[n] / left[n][n]
    return add


def check(items, day_hours=8.0):
    items, issues = list(items), []
    priced = [r for r in items if any(r[k] for k in MONEY)]

    def add(name, found, detail, why, action):
        if found:
            issues.append(dict(check=name, count=len(found), detail=tidy(detail), why=why, action=action, items=found))

    for key, label in (("currency", "currency"), ("base_date", "base date"), ("location", "location"), ("source", "source")):
        blank = [r for r in priced if not r[key]]
        add(f"No {label}", blank, f"{len(blank)} of {len(priced)} rates state no {label}.", "A rate without its basis cannot be updated, compared or defended.", f"Record the {label} for each rate before comparing it.")
    strange = [r for r in items if r["unit"] and not unit(r["unit"])]
    add("Unit not recognised", strange, "Units to define: " + ", ".join(sorted({r["unit"] for r in strange})[:12]) + ".", "A misread unit can change a cost by 100 or 1,000 times.", "Write what one unit means in the project standards.")
    blank = [r for r in items if not r["unit"]]
    add("No unit", blank, f"{len(blank)} rows have no unit.", "A rate has no meaning without its unit.", "Add the unit.")

    wrong = [r for r in items if r["total"] is not None and any(r[k] is not None for k in ("labour", "material", "equipment"))
             and not near(sum(r[k] or 0 for k in ("labour", "material", "equipment")), r["total"])]
    add("Total does not add up", wrong, f"{len(wrong)} direct costs differ from labour + material + equipment.", "A typing or formula error is likely.", "Recalculate from the parts.")
    hours = [dict(r, expected=round(r["persons"] * (r["hours"] or day_hours) / r["output"], 4)) for r in items if r["persons"] and r["output"] and r["labour_hours"]]
    off = [r for r in hours if not near(r["expected"], r["labour_hours"], .03, .0015)]
    add("Labour hours do not agree", off, f"{len(off)} rows do not match persons x hours / daily output.", "The crew, output or shift length changed without the others.", "Confirm the crew and output, then recalculate.")
    lower = [r for r in items if r["price"] is not None and r["total"] and r["price"] < r["total"] * .995]
    add("Price below cost", lower, f"{len(lower)} prices are lower than their direct cost.", "Overhead and profit are missing, or the columns are swapped.", "Check the columns and the margin decision.")
    free = [r for r in items if r["labour_hours"] and r["labour"] == 0]
    add("Hours without labour cost", free, f"{len(free)} rows use labour hours but show no labour cost.", "Labour may be missing or included elsewhere.", "Show where the labour is priced.")

    wages, markups = defaultdict(list), [r for r in items if r["price"] and r["total"] and any(r[k] for k in ("labour", "material", "equipment"))]
    for r in items:
        if r["labour"] and r["labour_hours"] and r["labour_hours"] >= .05 and r["crew"]:
            wages[(r["crew"], r["currency"])].append((r["labour"] / r["labour_hours"], r))
    odd = [dict(r, expected=round(median(w for w, _ in group), 2), found=round(w, 2)) for group in wages.values() if len(group) >= 5
           for w, r in group if not near(w, median(v for v, _ in group), .15, 0)]
    add("Hourly cost out of line", odd, f"{len(odd)} rows imply an hourly labour cost more than 15% from the usual cost of the same crew.", "The same crew should cost the same per hour on one date and place.", "Check the labour cost, the hours and the crew name.")
    sound = [r for r in markups if r not in lower and r not in wrong]
    added = None
    for _ in range(3):
        if len(sound) < 6:
            added = None
            break
        added = loading(sound)
        if not added:
            break
        kept = [r for r in sound if near(r["total"] + sum(a * (r[k] or 0) for a, k in zip(added, ("labour", "material", "equipment"))), r["price"], .15, .05)]
        if len(kept) == len(sound):
            break
        sound = kept
    if added and all(-.05 <= a <= 2 for a in added):
        far = []
        for r in markups:
            fair = r["total"] + sum(a * (r[k] or 0) for a, k in zip(added, ("labour", "material", "equipment")))
            if not near(fair, r["price"], .15, .05):
                far.append(dict(r, expected=round(fair, 2), found=r["price"]))
        add("Margin out of line", far, f"{len(far)} prices sit more than 15% from the add-ons used in the rest of the file (labour {100 * added[0]:.0f}%, material {100 * added[1]:.0f}%, equipment {100 * added[2]:.0f}%).",
            "Overhead and profit normally follow one rule for each cost type.", "Confirm overhead, profit and risk for these items.")

    ids, names = defaultdict(list), defaultdict(list)
    for r in items:
        ids[r["id"]].append(r)
        if r["item"]:
            names[(r["item"].casefold(), r["unit"].casefold(), r["location"].casefold(), r["base_date"])].append(r)
    twice = [r for group in ids.values() if len(group) > 1 for r in group]
    add("Repeated code", twice, f"{len(twice)} rows share a code.", "A lookup will return the wrong one.", "Give each rate one code.")
    clash = [r for group in names.values() if len({r["total"] or r["price"] for r in group}) > 1 for r in group]
    add("Same work, different rate", clash, f"{len(clash)} rows describe the same work and unit with different rates.", "The description may miss a size, method or quantity range.", "Add the difference to the description or keep one rate.")

    work = []
    for r in items:
        if r["quantity"]:
            cost = r["price"] if r["price"] is not None else r["total"]
            work.append(dict(id=r["id"], item=r["item"], quantity=r["quantity"], unit=r["unit"],
                             labour_hours=round(r["quantity"] * r["labour_hours"], 1) if r["labour_hours"] else None,
                             crew_days=round(r["quantity"] / r["output"], 1) if r["output"] else None,
                             cost=round(r["quantity"] * cost, 2) if cost is not None else None, currency=r["currency"]))
    whole = sum(w["cost"] or 0 for w in work)
    if len({w["currency"] for w in work}) == 1 and whole:
        work.sort(key=lambda w: -(w["cost"] or 0))
        run = 0
        for w in work:
            w["leading"] = run < .8 * whole
            run += w["cost"] or 0
    return dict(rows=len(items), checked=dict(totals=sum(r["total"] is not None for r in items), labour_hours=len(hours), crews=len(wages)),
                issues=issues, work=work, shift_hours_assumed=day_hours if any(not r["hours"] for r in items) else None)


def read(path):
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from csv.reader(stream)
    elif path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            for sheet in book:
                table = list(sheet.iter_rows(values_only=True))
                if table and is_rates(table[0]):
                    yield from table
                    return
            raise ValueError("No sheet has unit, output or labour hours, and cost headings in its first row.")
        finally:
            book.close()
    else:
        raise ValueError("Supply rates as CSV or XLSX.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rates", type=Path)
    parser.add_argument("--hours", type=float, default=8, help="Working hours in a day when the file does not state them")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        table = list(read(args.rates))
        if not table or not is_rates(table[0]):
            raise ValueError("Include unit, output or labour hours, and at least one cost column.")
        out = check(rows(table), args.hours)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for issue in out["issues"]:
        issue["items"] = [{k: v for k, v in r.items() if v not in (None, "")} for r in issue["items"][:10]]
    out = dict(meaning=MEANING, **out, limit="Arithmetic and consistency only. It does not say that a rate is right for the market or the site.")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
