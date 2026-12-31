"""Search approved project files locally and return cited passages (retrieval for this plugin).

python search.py "late RFI duct conflict" field.csv drawings.pdf --top 8

Each file is read with evidence.py, split into passages with their location, and ranked with
BM25 plus construction synonym groups and exact record IDs. Standard library only for CSV, TXT and MD.
Results are JSON: file, location, SHA-256, score, why it matched and the passage. Nothing leaves the computer.
"""
import argparse
from collections import Counter
import json
from math import log
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import read_source  # noqa: E402

GROUPS = [
    "danger hazard safety hse caution warning unsafe risk fall edge",
    "overdue late delayed delay slippage outstanding open",
    "drawing drawings sheet revision authorised held superseded",
    "mechanical hvac duct ductwork mep ventilation air ahu",
    "clash conflict interference coordination",
    "inspection itp witness test commissioning",
    "acceptance accepted handover turnover closeout",
    "forecast budget spend exposure cost costs remaining incurred",
    "schedule task activity programme duration predecessor float",
    "query clarification question rfi answer",
    "snag defect quality nonconformance ncr",
    "decision approval client owner",
    "procurement vendor supplier delivery leadtime",
]
CONCEPT = {w: i for i, g in enumerate(GROUPS) for w in g.split()}
STOP = set("a an the of for to in on at and or is are was be with by this that what which who how show me my find".split())
ID = re.compile(r"[a-z]{1,5}-?\d{1,4}[a-z]?", re.I)


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()) if w not in STOP]


def search(query, files, top=10):
    passages, sources = [], []
    for path in files:
        report = read_source(Path(path))
        sources.append({"file": report["source"], "sha256": report["sha256"], "gaps": report["gaps"]})
        for item in report["evidence"]:
            passages.append({"file": report["source"], "sha256": report["sha256"],
                             "location": item["location"], "text": item["text"]})
    if not passages:
        return {"query": query, "results": [], "sources": sources}
    q = words(query)
    ids = {w for w in q if ID.fullmatch(w)}
    q_concepts = {CONCEPT[w] for w in q if w in CONCEPT}
    docs = [Counter(words(p["text"])) for p in passages]
    n, avg = len(docs), max(1.0, sum(sum(d.values()) for d in docs) / len(docs))
    df = Counter(w for d in docs for w in d)
    results = []
    for p, d in zip(passages, docs):
        length = sum(d.values())
        bm25 = sum(log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) * d[w] * 2.2 / (d[w] + 1.2 * (0.25 + 0.75 * length / avg))
                   for w in set(q) if d[w])
        concepts = len(q_concepts & {CONCEPT[w] for w in d if w in CONCEPT})
        exact = len(ids & set(d))
        score = bm25 + 0.6 * concepts + 5.0 * exact
        if score > 0:
            why = [label for label, hit in (("exact ID", exact), ("keywords", bm25), ("related terms", concepts)) if hit]
            results.append({**p, "text": p["text"][:400], "score": round(score, 4), "why": ", ".join(why)})
    results.sort(key=lambda r: (-r["score"], r["file"], r["location"]))
    return {"query": query, "method": "BM25 + construction synonym groups + exact IDs",
            "results": results[:top], "sources": sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("query")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--top", type=int, default=10)
    a = parser.parse_args()
    try:
        print(json.dumps(search(a.query, a.files, a.top), ensure_ascii=False, indent=1))
    except (ValueError, OSError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
