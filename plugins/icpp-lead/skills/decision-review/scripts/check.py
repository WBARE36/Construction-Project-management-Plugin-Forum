from runner import choice, day, require, run


def check(rows, on):
    """Review outstanding decisions against a fixed cut-off."""
    items = []
    for row in rows:
        require(row, "decision", "owner", "affected")
        due = day(row["due"])
        status = choice(row, "status", ["open", "decided"])
        if status == "decided":
            require(row, "evidence")
            continue
        late = (on - due).days
        text = f"{late}d overdue" if late > 0 else f"Due {due}"
        items.append({
            "id": row["id"], "owner": row["owner"], "due": str(due),
            "days_late": max(0, late), "flag": late > 0,
            "detail": f"{text} · {row['decision']} / {row['affected']}",
        })
    items.sort(key=lambda item: (item["due"], item["id"]))
    overdue = sum(item["flag"] for item in items)
    return {
        "label": "Late decisions", "metric": str(overdue),
        "summary": f"{len(items)} open decisions at the review date.",
        "items": items,
    }


if __name__ == "__main__":
    run("id decision owner due affected status evidence", check)
