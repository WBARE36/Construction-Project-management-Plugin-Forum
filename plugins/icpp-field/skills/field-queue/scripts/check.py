from runner import choice, day, require, run


def check(rows, on):
    """Prioritise late field actions and missing closure references."""
    items = []
    for row in rows:
        require(row, "subject", "owner")
        due = day(row["due"])
        status = choice(row, "status", ["open", "closed"])
        late = 0
        if status == "closed":
            state = "closed" if row["evidence"] else "no closure evidence"
        else:
            late = max(0, (on - due).days)
            state = "late" if late else ("due today" if due == on else "upcoming")
        items.append({
            "id": row["id"], "owner": row["owner"], "state": state,
            "flag": state in ("late", "no closure evidence", "due today"),
            "detail": f"{row['subject']} · {state} / due {due}",
            "days_late": late, "due": str(due),
        })
    items.sort(key=lambda r: (not r["flag"], r["due"], r["id"]))
    late_count = sum(r["state"] == "late" for r in items)
    unverified = sum(r["state"] == "no closure evidence" for r in items)
    return {
        "label": "Field actions to review",
        "metric": str(sum(r["flag"] for r in items)),
        "summary": f"{late_count} overdue, {unverified} missing closure evidence. "
                   "Items due today also count.",
        "items": items,
    }


if __name__ == "__main__":
    run("id subject owner due status evidence", check)
