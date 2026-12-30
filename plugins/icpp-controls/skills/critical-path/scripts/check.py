from datetime import timedelta
from graphlib import CycleError, TopologicalSorter
import re

from runner import require, run


def check(rows, on):
    """Compute remaining calendar-day logic with finish-to-start links and no lag."""
    preds, successors, duration, tasks = {}, {}, {}, {}
    for row in rows:
        require(row, "task", "owner")
        key = row["id"]
        tasks[key] = row
        if not re.fullmatch(r"[0-9]{1,5}", row["days"]):
            raise ValueError(f"{key}: expected nonnegative whole calendar days")
        duration[key] = int(row["days"])
        preds[key] = row["after"].split()
        if len(set(preds[key])) != len(preds[key]):
            raise ValueError(f"{key}: repeated link")
        successors[key] = []
    for key, links in preds.items():
        for prior in links:
            if prior not in tasks:
                raise ValueError(f"{key}: unknown predecessor {prior}")
            successors[prior].append(key)
    try:
        order = list(TopologicalSorter(preds).static_order())
    except CycleError as error:
        raise ValueError("dependency cycle " + " -> ".join(error.args[1])) from error

    start, finish, latest = {}, {}, {}
    for key in order:
        start[key] = max((finish[p] for p in preds[key]), default=0)
        finish[key] = start[key] + duration[key]
    span = max(finish.values())
    for key in reversed(order):
        end = min((latest[s] for s in successors[key]), default=span)
        latest[key] = end - duration[key]

    def stamp(offset):
        return (on + timedelta(days=offset)).isoformat()

    items = []
    for key in order:
        slack = latest[key] - start[key]
        items.append({
            "id": key, "owner": tasks[key]["owner"], "flag": slack == 0,
            "detail": f"{tasks[key]['task']} · {stamp(start[key])} to "
                      f"{stamp(finish[key])} / {slack}d float",
            "early_start": stamp(start[key]), "early_finish": stamp(finish[key]),
            "late_start": stamp(latest[key]), "late_finish": stamp(latest[key] + duration[key]),
            "float_days": slack,
        })
    return {
        "label": "Remaining duration", "metric": f"{span} days",
        "summary": f"Finish boundary {stamp(span)}. Zero float is highlighted. "
                   "Calendar days, no resource levelling.",
        "duration_days": span, "finish_boundary": stamp(span),
        "critical": [a["id"] for a in items if a["flag"]], "items": items,
    }


if __name__ == "__main__":
    run("id task owner days after", check)
