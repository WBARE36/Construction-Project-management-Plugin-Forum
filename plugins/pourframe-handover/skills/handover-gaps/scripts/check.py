from runner import choice, require, run


def check(rows, on):
    """Count accepted requirements with a reference, grouped by system."""
    items, systems = [], {}
    for row in rows:
        require(row, "system", "document", "owner")
        state = choice(row, "status", ["missing", "submitted", "accepted", "returned"])
        if state == "accepted" and not row["evidence"]:
            state = "no acceptance reference"
        tally = systems.setdefault(row["system"], {"total": 0, "documented": 0})
        tally["total"] += 1
        tally["documented"] += int(state == "accepted")
        items.append({
            "id": row["id"], "owner": row["owner"], "flag": state != "accepted",
            "detail": f"{row['system']} / {row['document']} · {state}",
            "state": state,
        })
    ready = sum(s["documented"] for s in systems.values())
    return {
        "label": "Evidence on record", "metric": f"{ready} / {len(rows)}",
        "summary": "Accepted entries with references. File contents still need review.",
        "systems": systems, "items": items,
    }


if __name__ == "__main__":
    run("id system document owner status evidence", check)
