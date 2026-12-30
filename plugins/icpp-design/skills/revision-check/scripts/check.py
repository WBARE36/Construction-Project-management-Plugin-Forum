from runner import choice, require, run


def check(rows, on):
    """Check exact issue labels and authorised purpose for each drawing."""
    items = []
    for row in rows:
        require(row, "owner", "area")
        problems = []
        status = choice(row, "purpose", ["construction", "review", "withdrawn"])
        if status != "construction":
            problems.append(f"issue marked {status}")
        if not row["authorised"] or not row["held"]:
            problems.append("revision missing")
        elif row["authorised"] != row["held"]:
            problems.append(f"site {row['held']} vs authorised {row['authorised']}")
        items.append({
            "id": row["id"], "owner": row["owner"],
            "flag": bool(problems), "issues": problems,
            "detail": row["area"] + " · " + (", ".join(problems) or "labels match"),
        })
    count = sum(item["flag"] for item in items)
    return {
        "label": "Drawing exceptions", "metric": str(count),
        "summary": f"{len(rows)} site copies compared with the supplied issue register.",
        "items": items,
    }


if __name__ == "__main__":
    run("id area authorised held purpose owner", check)
