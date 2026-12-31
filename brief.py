"""Read an ICPP result in a few hundred words: priorities, work fronts or the impact of one record.

python brief.py RESULTS                  # ranked priorities and work fronts
python brief.py RESULTS --impact RFI-17  # what the record affects and what holds it up
"""
import argparse
import json
from pathlib import Path

from studio.graph import analyse, impact, markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path, help="A folder written by start.py or review.py")
    parser.add_argument("--impact", metavar="RECORD", help="Record ID such as RFI-17, M-204 or A20")
    parser.add_argument("--top", type=int, default=8, help="Number of priorities to list")
    a = parser.parse_args()
    d = json.loads((a.results / "review.json").read_text(encoding="utf-8"))
    if a.impact:
        known = {e["start"] for e in d["edges"]} | {e["end"] for e in d["edges"]} | {f["node"] for f in d["findings"]}
        if a.impact not in known:
            parser.error(f"{a.impact} is not a record in this review.")
        print(json.dumps(impact(d, a.impact), indent=1, ensure_ascii=False))
    else:
        print(markdown(analyse(d, a.top)), end="")


if __name__ == "__main__":
    main()
