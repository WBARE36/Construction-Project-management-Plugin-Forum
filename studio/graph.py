"""Project graph analysis: impact chains, work fronts and priorities.

Pure standard library. Reads the review dictionary built by studio.project and writes a short
brief that an agent can read instead of the whole review, which keeps token use low.
"""
from collections import defaultdict, deque

RANK = {"Review": 3, "Verify": 2, "Zero float": 2, "Gap": 2, "Info": 0, "OK": 0}
QUIET = {"Info", "OK"}
# "X requires Y" means a problem with Y holds up X, so impact flows from Y to X.
REVERSED = ("requires",)


def network(edges):
    out, inn = defaultdict(list), defaultdict(list)
    for e in edges:
        a, b = e["start"], e["end"]
        if a.startswith("@") or b.startswith("@"):
            continue
        if e["relation"].startswith(REVERSED):
            a, b = b, a
        out[a].append((b, e["relation"], e["eid"]))
        inn[b].append((a, e["relation"], e["eid"]))
    return out, inn


def reach(start, links):
    """Breadth-first walk. Returns {node: (hops, path of (from, relation, to, eid))}."""
    seen, queue = {start: (0, [])}, deque([start])
    while queue:
        node = queue.popleft()
        hops, path = seen[node]
        for nxt, relation, eid in links.get(node, []):
            if nxt not in seen:
                seen[nxt] = (hops + 1, path + [(node, relation, nxt, eid)])
                queue.append(nxt)
    seen.pop(start)
    return seen


def fronts(edges):
    """Weakly connected groups of linked records: each is one work front for one agent team."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in edges:
        if not (e["start"].startswith("@") or e["end"].startswith("@")):
            parent[find(e["start"])] = find(e["end"])
    groups = defaultdict(set)
    for node in list(parent):
        groups[find(node)].add(node)
    return sorted((sorted(g) for g in groups.values()), key=lambda g: (-len(g), g))


def loops(edges):
    """Strongly connected components with more than one record (Tarjan): coupled work to resolve together."""
    out, _ = network(edges)
    nodes = sorted(set(out) | {b for v in out.values() for b, _, _ in v})
    index, low, stack, on, found, counter = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w, _, _ in out.get(v, []):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                found.append(sorted(comp))

    for v in nodes:
        if v not in index:
            visit(v)
    return found


def critical(d):
    controls = d.get("reviews", {}).get("controls") or {}
    return set(controls.get("critical", []))


def analyse(d, limit=8):
    out, inn = network(d["edges"])
    crit = critical(d)
    ranked = []
    for f in d["findings"]:
        down = reach(f["node"], out)
        hits_critical = sorted(n for n in down if n in crit) + ([f["node"]] if f["node"] in crit else [])
        score = RANK.get(f["status"], 1) * 10 + 5 * bool(hits_critical) + len(down) + f.get("confidence", 0)
        chain = max(down.values(), key=lambda v: v[0])[1] if down else []
        ranked.append({
            "id": f["id"], "node": f["node"], "status": f["status"], "skill": f.get("skill", ""),
            "owner": f["owner"], "detail": f["detail"], "confidence": f.get("confidence"),
            "affects": sorted(down), "critical_path": hits_critical,
            "chain": " > ".join([chain[0][0]] + [b for _, _, b, _ in chain]) if chain else "",
            "evidence": sorted({f["eid"]} | {eid for _, _, _, eid in chain}), "score": score,
        })
    ranked.sort(key=lambda r: (-r["score"], r["id"]))
    return {
        "project": d["project"], "day": d["day"], "run": d["run"],
        "summary": {"findings": len(d["findings"]), "open": sum(f["status"] not in QUIET for f in d["findings"]),
                    "gaps": len(d["gaps"]), "links": len(d["edges"]), "critical": sorted(crit)},
        "priorities": [r for r in ranked if r["status"] not in QUIET][:limit],
        "work_fronts": fronts(d["edges"]),
        "coupled": loops(d["edges"]),
        **({"terms": d["terms"]} if d.get("terms") else {}),
    }


def impact(d, node):
    out, inn = network(d["edges"])
    down, up = reach(node, out), reach(node, inn)
    def fmt(found, upstream):
        rows = []
        for n, (h, p) in sorted(found.items(), key=lambda x: (x[1][0], x[0])):
            pairs = [(f"{b} > {a}" if upstream else f"{a} > {b}", r) for a, r, b, _ in p]
            if upstream:
                pairs.reverse()
            rows.append({"record": n, "hops": h, "via": "; ".join(f"{s} ({r})" for s, r in pairs),
                         "evidence": [e for *_, e in (reversed(p) if upstream else p)]})
        return rows
    return {"record": node, "affects": fmt(down, False), "held_up_by": fmt(up, True),
            "critical": sorted(set(down) & critical(d))}


def markdown(b):
    s = b["summary"]
    lines = [f"# ICPP brief: {b['project']} ({b['day']})", "",
             f"{s['open']} of {s['findings']} findings need action. {s['gaps']} gaps. {s['links']} links between records. "
             f"Critical path: {', '.join(s['critical']) or 'not supplied'}.", "",
             "## Priorities", "", "| # | Record | Status | Why it ranks here | Owner | Evidence |", "| --- | --- | --- | --- | --- | --- |"]
    for n, p in enumerate(b["priorities"], 1):
        why = p["detail"]
        if p["critical_path"]:
            why += f". Reaches critical activity {', '.join(p['critical_path'])}"
        if p["chain"]:
            why += f". Chain: {p['chain']}"
        lines.append(f"| {n} | {p['node']} | {p['status']} | {why} | {p['owner']} | {', '.join(p['evidence'])} |")
    lines += ["", "## Work fronts", "", "Records linked to each other. Review each group together.", ""]
    lines += [f"- {', '.join(g)}" for g in b["work_fronts"]] or ["- None linked"]
    if b["coupled"]:
        lines += ["", "## Coupled records", "", "These depend on each other in a loop. Resolve them as one decision.", ""]
        lines += [f"- {', '.join(g)}" for g in b["coupled"]]
    if b.get("terms"):
        lines += ["", "## Words used here", ""]
        lines += [f"- **{k}.** {v}" for k, v in b["terms"].items()]
    lines += ["", "Draft for professional review. Open the cited evidence before acting."]
    return "\n".join(lines) + "\n"
