"""Local evidence retrieval with exact IDs, BM25, latent concepts and cited links."""
from collections import Counter, defaultdict
from math import log

from .routes import tokens

GROUPS = [
    "danger hazard safety hse caution warning unsafe risk fall edge",
    "overdue lateness late delayed slippage delay outstanding open",
    "drawing drawings sheet revision revisions authorised held superseded site",
    "mechanical hvac duct ductwork mep ventilation air ahu",
    "clash collision conflict interference coordination",
    "inspection itp witness test commissioning",
    "acceptance accepted handover turnover closeout",
    "forecast budget spend spending exposure commercial costs cost remaining incurred",
    "schedule task activity programme duration predecessor days after float",
    "evidence proof reference documentation",
    "query clarification question rfi answer",
    "snag defect quality nonconformance ncr",
    "decision approval decisionmaker client owner",
    "procurement vendor leadtime delivery supplier",
]
CONCEPT = {word: "concept" + str(i) for i, group in enumerate(GROUPS) for word in group.split()}
STOP = set("when was a is the who how of for what i need me show my please check in and at with on all to are do an this find".split())


def terms(text):
    raw = [w for w in tokens(text) if w not in STOP and len(w) > 1]
    return raw + [w.split("-")[0] for w in raw if "-" in w]


def vectors(rows, query):
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.linalg import svds

    def expand(t):
        return Counter(t + [CONCEPT[w] for w in t if w in CONCEPT] * 2)
    rows = [expand(r) for r in rows]
    freq = Counter(k for r in rows for k in r)
    vocab = {k: i for i, k in enumerate(freq)}
    if not vocab:
        return [0.0] * len(rows), "empty"
    data, cols, offsets = [], [], [0]
    for row in [*rows, expand(query)]:
        for word, count in row.items():
            if word in vocab:
                cols.append(vocab[word])
                data.append((1 + log(count)) * (1 + log((1 + len(rows)) / (1 + freq[word]))))
        offsets.append(len(cols))
    matrix = csr_matrix((data, cols, offsets), shape=(len(rows) + 1, len(vocab)), dtype=float)
    lengths = np.sqrt(matrix.multiply(matrix).sum(axis=1)).A1
    matrix = matrix.multiply((1 / np.maximum(lengths, 1e-12))[:, None]).tocsr()
    score = (matrix[:-1] @ matrix[-1:].T).toarray().ravel()
    method = "TF-IDF concepts"
    size = min(len(rows), len(vocab))
    if size >= 8 and matrix[-1:].nnz and matrix.nnz < 800000:
        try:
            _, _, vt = svds(matrix[:-1], k=min(40, size // 2), random_state=7)
            z = matrix @ vt.T
            z /= np.maximum(1e-12, np.linalg.norm(z, axis=1))[:, None]
            score = 0.7 * score + 0.3 * (z[:-1] @ z[-1])
            method += " + LSA"
        except (RuntimeError, ValueError, np.linalg.LinAlgError):
            method += " (LSA skipped)"
    return score.tolist(), method


def search(query, evidence, edges, limit=20):
    if not evidence:
        return [], "No evidence"
    words = terms(query)
    corpus = [terms(r["text"]) for r in evidence]
    docs = [Counter(d) for d in corpus]
    n = len(docs)
    freq = Counter(k for r in docs for k in r)
    average = max(1, sum(map(len, corpus)) / n)
    bm = [sum(log(1 + (n - freq[w] + 0.5) / (freq[w] + 0.5)) * row[w] * 2.2 /
              (row[w] + 1.2 * (0.25 + 0.75 * len(corpus[i]) / average))
              for w in set(words) if row[w]) for i, row in enumerate(docs)]
    semantic, method = vectors(corpus, words)
    rank = Counter()
    reasons = defaultdict(list)
    for scores, threshold, label in [(bm, 0, "BM25"), (semantic, 0.085, "concept")]:
        hits = [i for i, v in enumerate(scores) if v > threshold]
        for pos, i in enumerate(sorted(hits, key=lambda i: -scores[i])[:50], 1):
            rank[i] += 1 / (60 + pos)
            reasons[i].append(label)
    for i, row in enumerate(evidence):
        if row["node"].casefold() in words:
            rank[i] += 1.0
            reasons[i].append("exact ID")
    indices = {r["node"]: i for i, r in enumerate(evidence)}
    neighbours = defaultdict(list)
    for e in edges:
        a, b = indices[e["start"]], indices[e["end"]]
        neighbours[a].append((b, e["eid"]))
        neighbours[b].append((a, e["eid"]))
    for i, score in rank.most_common(5):
        for j, origin in neighbours[i]:
            rank[j] += min(score, 0.08) * 0.35
            reasons[j].append("via " + evidence[i]["node"] + " / " + origin)
    results = [{"eid": evidence[i]["eid"], "node": evidence[i]["node"],
                "score": round(val, 6), "bm25": round(bm[i], 4),
                "semantic": round(semantic[i], 4), "why": ", ".join(reasons[i]),
                "quote": evidence[i]["text"][:350]} for i, val in rank.most_common(limit)]
    return results, method
