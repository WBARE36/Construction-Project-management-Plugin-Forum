"""Small CSV adapter shipped with each standalone plugin."""

import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys


def day(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"expected YYYY-MM-DD, got {value!r}")
    return date.fromisoformat(value)


def require(row, *fields):
    for field in fields:
        if not row[field]:
            raise ValueError(f"{row['id']}: missing {field}")


def choice(row, field, options):
    value = row[field]
    if value not in options:
        raise ValueError(f"{row['id']}: {field} must be one of {', '.join(options)}")
    return value


def load_csv(path, fields):
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if sorted(header) != sorted(fields):
            raise ValueError("expected columns " + ", ".join(fields))
        for cells in reader:
            if not cells:
                continue
            if len(cells) != len(header):
                raise ValueError(f"line {reader.line_num}: wrong number of cells")
            row = {k: v.strip() for k, v in zip(header, cells)}
            key = row["id"]
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,79}", key):
                raise ValueError(f"line {reader.line_num}: invalid record ID")
            if key.casefold() in seen:
                raise ValueError(f"line {reader.line_num}: duplicate ID {key}")
            seen.add(key.casefold())
            rows.append(row)
    if not rows:
        raise ValueError("no records to review")
    return rows


def run(fields, check):
    parser = argparse.ArgumentParser(description=check.__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--as-of", required=True, help="Review date, YYYY-MM-DD")
    parser.add_argument("--xlsx", type=Path, help="Write the shared Excel review to a new file")
    args = parser.parse_args()
    try:
        on = day(args.as_of)
        rows = load_csv(args.csv, fields.split())
        result = check(rows, on)
        root = Path(__file__).resolve().parents[3]
        sys.path.insert(0, str(root))
        if (root/"reporting").is_dir():
            from reporting.standard import decorate
            from reporting.standalone import export
        else:
            from studio.standard import decorate
            from studio.standalone import export
        skill = Path(__file__).resolve().parents[1].name
        decorate(result, rows, skill, args.as_of)
        if args.xlsx:
            export(args.xlsx,args.csv,skill,args.as_of,rows,result)
    except (OSError, ValueError, csv.Error, OverflowError) as error:
        parser.error(f"{args.csv.name}: {error}")
    print(json.dumps({"as_of": on.isoformat(), "count": len(rows), **result}, indent=2))
