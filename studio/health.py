"""Check a Primavera P6 schedule against the DCMA 14 points and score it with a review rubric.

The 14 points come from the file. The rubric adds the questions a file cannot answer, such as whether
the sequence can be built. Limits start a question. They never approve or reject a schedule.
"""
import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys

try:
    from . import programme
except ImportError:
    import programme

OK, FLAG, SKIP = "Within limit", "Flag", "Not tested"
MET, PARTLY, MISSED, NA = "Met", "Partly", "Not met", "Not applicable"
POINTS = {MET: 2, PARTLY: 1, MISSED: 0}
# DCMA counts any constraint that stops a date from moving later as hard.
HARD = {"CS_MSO", "CS_MEO", "CS_MSOB", "CS_MEOB", "CS_MANDSTART", "CS_MANDFIN"}
SUPPORT = ("Level of effort", "WBS summary")
LONG, DELAY = 44, 600
SOURCE = "DCMA-EA PAM 200.1, Earned Value Management System Program Analysis Pamphlet, October 2012, section 4"

MEANING = {
    "DCMA 14 points": "Fourteen schedule checks used by the United States Defense Contract Management Agency to start a schedule review.",
    "Baseline": "The approved schedule, kept unchanged so progress can be compared with it.",
    "CPLI": "Critical path length index. The time left plus its float, divided by the time left. Below 1.00 the target date is ahead of the forecast.",
    "BEI": "Baseline execution index. Activities completed, divided by activities that should be complete.",
    "Rubric": "A fixed list of questions with agreed levels, so two reviewers judge a schedule the same way.",
}
AREAS = {
    "WBS": 10, "Activity structure": 10, "Logic and network": 20, "Critical path and float": 20, "Durations and sequence": 10,
    "Procurement and approvals": 10, "Constraints and calendars": 10, "Resources, cost and progress": 10,
}
# number, question, must be met, words that hint where to look
RUBRIC = {
    "WBS": [
        ("1.1", "Can a new reader follow how the WBS divides the project?", "", ""),
        ("1.2", "Does every part of the contract scope have a place in the WBS?", "Yes", ""),
        ("1.3", "Is each branch detailed enough to control, without needless levels?", "", ""),
        ("1.4", "Does each part sit under the right parent?", "", ""),
        ("1.5", "Can the required reports be produced from the WBS as it stands?", "", ""),
        ("1.6", "Does the WBS match the way the work will be let and built?", "", ""),
    ],
    "Activity structure": [
        ("2.1", "Is each activity ID used once, in one numbering pattern?", "", ""),
        ("2.2", "Does each name state the work, the element and the location?", "", ""),
        ("2.3", "Do activity codes let the team filter by trade, area and responsibility?", "", ""),
        ("2.4", "Can progress on each activity be measured on site?", "", ""),
        ("2.5", "Are long activities divided into measurable parts?", "", ""),
        ("2.6", "Do most activities start or finish within one or two reporting periods?", "", ""),
        ("2.7", "Do the activities describe the real scope, with nothing missing or invented?", "", ""),
    ],
    "Logic and network": [
        ("3.1", "Are the open activities linked at both ends?", "", ""),
        ("3.2", "Are the dates calculated from logic and durations?", "", ""),
        ("3.3", "Does a relevant link control each start and each finish?", "", ""),
        ("3.4", "Are the project start and finish the only open ends?", "Yes", ""),
        ("3.5", "Is the network free of loops?", "Yes", ""),
        ("3.6", "Does recorded progress follow the logic?", "", ""),
        ("3.7", "Would the site team recognise the logic as the way they will build?", "", ""),
        ("3.8", "Do design, approval, purchase and site work connect in one network?", "", r"design|approv|submi|procure|deliver|order"),
        ("3.9", "Are handoffs between trades, contractors and authorities linked?", "", r"interface|handoff|hand over|access|authority|utility|tie.in"),
        ("3.10", "Are lags few, short and explained?", "", ""),
        ("3.11", "Are negative lags avoided?", "", ""),
        ("3.12", "Do waiting times such as curing or delivery appear as activities?", "", r"cur(?:e|ing)|deliver|dry(?:ing)?|strik|lead time"),
    ],
    "Critical path and float": [
        ("4.1", "Does one unbroken path run from the data date to completion?", "Yes", ""),
        ("4.2", "Is that path made of real work, not support tasks or date limits?", "", ""),
        ("4.3", "Was the longest path checked as well as total float?", "", ""),
        ("4.4", "Does the site team accept the path as achievable?", "", ""),
        ("4.5", "Are the paths close to critical listed and watched?", "", ""),
        ("4.6", "Do float values make sense for the work they belong to?", "", ""),
        ("4.7", "Is high float explained?", "", ""),
        ("4.8", "Is negative float absent, or explained with a recovery plan?", "Yes", ""),
        ("4.9", "Is the path driven by work and not by imposed dates?", "", ""),
    ],
    "Durations and sequence": [
        ("5.1", "Can the planned crews and plant achieve the durations?", "", ""),
        ("5.2", "Do durations agree with quantity divided by expected output?", "", ""),
        ("5.3", "Does the order of work follow the approved method?", "", ""),
        ("5.4", "Is each work front free when the next crew needs it?", "", ""),
        ("5.5", "Is the work sequenced by area, zone or floor?", "", r"zone|area|level|floor|block|phase|grid"),
        ("5.6", "Are temporary works included where the method needs them?", "", r"temporary|scaffold|shor(?:e|ing)|formwork|falsework|prop|crane"),
        ("5.7", "Are testing and commissioning linked to the systems they prove?", "", r"test|commission|inspect"),
    ],
    "Procurement and approvals": [
        ("6.1", "Are material submittals scheduled?", "", r"submi|material approv|sample"),
        ("6.2", "Are shop drawings scheduled?", "", r"shop drawing|drawing"),
        ("6.3", "Does each purchase lead to the work that installs it?", "", r"procure|purchase|order"),
        ("6.4", "Are lead times supported by supplier information?", "", ""),
        ("6.5", "Are manufacture and delivery shown with their own durations?", "", r"manufactur|fabricat|deliver|ship"),
        ("6.6", "Are long-lead items identified and tracked?", "", r"long.lead|elevator|lift|chiller|switchgear|transformer|generator|curtain wall"),
        ("6.7", "Are permits and authority approvals included?", "", r"permit|licen[cs]e|authority|municipal|civil defen[cs]e|noc"),
        ("6.8", "Do approval steps show review, comment and resubmission time?", "", r"review|resubmi|approv|comment"),
        ("6.9", "Do approvals and deliveries arrive before the site needs them?", "", ""),
    ],
    "Constraints and calendars": [
        ("7.1", "Does each imposed date have a recorded reason?", "", ""),
        ("7.2", "Are hard constraints limited to dates the contract requires?", "", ""),
        ("7.3", "Are all actual and forecast dates valid against the data date?", "Yes", ""),
        ("7.4", "Is the right calendar assigned to each activity?", "", ""),
        ("7.5", "Do calendars match real shifts and working days?", "", ""),
        ("7.6", "Are holidays, shutdowns and seasonal limits entered?", "", ""),
        ("7.7", "Are the calculation settings recorded and suitable?", "", ""),
    ],
    "Resources, cost and progress": [
        ("8.1", "Are labour, plant and material assigned?", "", ""),
        ("8.2", "Is the assigned level available and reasonable?", "", ""),
        ("8.3", "Were the resource histograms reviewed for peaks?", "", ""),
        ("8.4", "Is cost assigned and reconciled to the approved budget?", "", ""),
        ("8.5", "Do activities carry the weights used to report progress?", "", ""),
        ("8.6", "Is the rule for measuring progress written and agreed?", "", ""),
    ],
}
LEVELS = {
    MET: "2 points. The evidence supports it across the whole schedule.",
    PARTLY: "1 point. True for most of the schedule, with the exceptions named.",
    MISSED: "0 points. Absent, or the exceptions affect a milestone or the critical path.",
    NA: "Left out of the score. Give the reason.",
    "Blank": "Not reviewed yet. It never counts as met.",
}


def percent(n, d):
    return 100 * n / d if d else 0


def end(task):
    return task["planned_finish"] or task["finish"]


def scope(plan):
    """Split the schedule the way the DCMA pamphlet does."""
    real = {k: t for k, t in plan["tasks"].items() if t["kind"] not in SUPPORT}
    work = {k: t for k, t in real.items() if "milestone" not in t["kind"]}
    return real, work, {k: t for k, t in work.items() if t["status"] != "Completed"}


def network(plan, real):
    """Order the activities and work out the spare days on each link from the stored dates."""
    graph, into = {k: set() for k in real}, {k: [] for k in real}
    for r in plan["links"]:
        if r["before"] not in real or r["after"] not in real:
            continue
        graph[r["after"]].add(r["before"])
        prior, t, kind = real[r["before"]], real[r["after"]], r["kind"]
        a = prior["finish"] if kind in ("FS", "FF") else prior["start"]
        b = t["start"] if kind in ("FS", "SS") else t["finish"]
        if a and b and "Completed" not in (prior["status"], t["status"]):
            into[r["after"]].append((r["before"], kind, max(0, (prior["calendar"].between(a, b) - r["lag"]) / prior["calendar"].hours)))
    return list(TopologicalSorter(graph).static_order()), into


def slip(real, order, into, key):
    """Add a long delay to one activity and follow it through the links. Return days of movement for each activity."""
    first, last = {}, {}
    for k in order:
        t = real[k]
        begin = finish = 0
        if t["status"] != "Completed":
            for prior, kind, spare in into[k]:
                push = max(0, (last if kind in ("FS", "FF") else first)[prior] - spare)
                if kind in ("FS", "SS") and t["status"] == "Not started":
                    begin = max(begin, push)
                else:
                    finish = max(finish, push)
            kinds = {c for c, _ in t["limits"]}
            begin = 0 if "CS_MANDSTART" in kinds else begin
            finish = max(begin, finish) + (DELAY if k == key else 0)
            finish = 0 if "CS_MANDFIN" in kinds else finish
        first[k], last[k] = begin, finish
    return last


def dcma(plan, base=None):
    """Return the 14 points. Points without the evidence they need are left untested."""
    real, work, open_ = scope(plan)
    day, total = plan["data_date"], len(open_)
    was = {t["id"]: t for t in scope(base)[1].values()} if base else {}
    out = []

    def add(check, rule, limit, result, value, detail, items=()):
        out.append(dict(no=len(out) + 1, check=check, result=result, value=value, limit=limit, rule=rule, count=len(items),
                        detail=programme.tidy(detail), items=list(items)))

    def share(check, rule, bad, of=None, limit=5, noun="open activities", items=None):
        of = total if of is None else of
        if not of:
            return add(check, rule, f"{limit}% or less" if limit else "None", SKIP, "", f"There are no {noun} to test.")
        rate = percent(len(bad), of)
        add(check, rule, f"{limit}% or less" if limit else "None", FLAG if rate > limit else OK, f"{rate:.1f}%", f"{len(bad)} of {of} {noun}.",
            [plan["tasks"][k] for k in bad] if items is None else items)

    ties = [r for r in plan["links"] if r["before"] in real and r["after"] in real]
    before, after = {r["after"] for r in ties}, {r["before"] for r in ties}
    live = [r for r in ties if r["after"] in open_]
    ends = lambda rows: [plan["tasks"][k] for k in dict.fromkeys(r["after"] for r in rows)]
    share("Logic", "Open activities without a predecessor or successor / open activities", [k for k in open_ if k not in before or k not in after])
    lead = [r for r in live if r["lag"] < 0]
    share("Leads", "Links with a negative lag / links to open activities", lead, len(live), 0, "links", ends(lead))
    lag = [r for r in live if r["lag"] > 0]
    share("Lags", "Links with a positive lag / links to open activities", lag, len(live), 5, "links", ends(lag))
    odd, rule = [r for r in live if r["kind"] != "FS"], "Finish-to-start links / links to open activities"
    if live:
        rate = 100 - percent(len(odd), len(live))
        add("Relationship types", rule, "90% or more", OK if rate >= 90 else FLAG, f"{rate:.1f}%", f"{len(live) - len(odd)} of {len(live)} links are finish-to-start.", ends(odd))
    else:
        add("Relationship types", rule, "90% or more", SKIP, "", "There are no links to test.")
    share("Hard constraints", "Open activities with a constraint that stops a date moving later / open activities",
          [k for k, t in open_.items() if any(c in HARD for c, _ in t["limits"])])
    known = {k: t for k, t in open_.items() if t["float"] is not None}
    share("High float", f"Open activities with more than {LONG} working days of total float / open activities",
          sorted((k for k, t in known.items() if t["float"] > LONG), key=lambda k: -known[k]["float"]), len(known), 5, "open activities with float")
    share("Negative float", "Open activities with total float below zero / open activities",
          sorted((k for k, t in known.items() if t["float"] < -.01), key=lambda k: known[k]["float"]), len(known), 0, "open activities with float")
    first = {k: was[t["id"]]["duration"] if t["id"] in was else t["duration"] for k, t in open_.items()}
    share("High duration", f"Open activities with a {'baseline' if was else 'planned'} duration above {LONG} working days / open activities",
          sorted((k for k in open_ if first[k] > LONG), key=lambda k: -first[k]))

    rule = "Open work forecast before the data date, or actual dates after it"
    if day:
        early = [k for k, t in open_.items() if (t["status"] == "Not started" and t["start"] and t["start"].date() < day.date()) or (t["finish"] and t["finish"].date() < day.date())]
        future = [k for k, t in work.items() if any(d and d > day for d in (t["actual_start"], t["actual_finish"]))]
        bad = list(dict.fromkeys(early + future))
        add("Invalid dates", rule, "None", FLAG if bad else OK, str(len(bad)), f"{len(early)} forecast before the data date and {len(future)} actual after it.", [plan["tasks"][k] for k in bad])
    else:
        add("Invalid dates", rule, "None", SKIP, "", "The file has no data date.")
    rule = "Open activities with duration but no resource / open activities"
    if plan["resources"]:
        share("Resources", rule, [k for k, t in open_.items() if t["duration"] and not t["loaded"]], limit=0)
    else:
        add("Resources", rule, "None", SKIP, "", "The schedule carries no resources. Confirm whether the contract asks for them.")

    rule, due = "Activities finishing later than their baseline finish / activities with a baseline finish up to the data date", []
    if was and day:
        due = [t for t in work.values() if t["id"] in was and end(was[t["id"]]) and end(was[t["id"]]) <= day]
    if due:
        late = [t for t in due if t["finish"] and t["finish"] > end(was[t["id"]])]
        rate = percent(len(late), len(due))
        add("Missed activities", rule, "5% or less", FLAG if rate > 5 else OK, f"{rate:.1f}%", f"{len(late)} of {len(due)} activities due by the data date finished late or are still open.", late)
    else:
        add("Missed activities", rule, "5% or less", SKIP, "", "No baseline activity was due by the data date." if was else "Supply the approved baseline as a second XER file.")

    goal = programme.completion(plan)
    rule = f"Add {DELAY} working days to each critical activity in turn and see whether completion moves by the same amount"
    timed = {k: t for k, t in known.items() if t["remaining"] and t["start"]}
    if goal and timed:
        low = min(t["float"] for t in timed.values())
        tested = sorted((k for k, t in timed.items() if t["float"] - low < .01), key=lambda k: (timed[k]["start"], k))
        try:
            order, into = network(plan, real)
            stuck = [k for k in tested if slip(real, order, into, k)[goal["key"]] < DELAY - 5]
            add("Critical path test", rule, "All move it", FLAG if stuck else OK, f"{len(tested) - len(stuck)} of {len(tested)}",
                f"{len(tested) - len(stuck)} of {len(tested)} activities with the lowest float move {goal['id']} {goal['name']} by the same amount. The delay was traced through the stored links. Repeat the test in the planning software.",
                [timed[k] for k in stuck])
        except CycleError as error:
            loop = [plan["tasks"][k] for k in dict.fromkeys(error.args[1])]
            add("Critical path test", rule, "All move it", FLAG, "Loop", "The links form a loop, so no critical path can be calculated.", loop)
    else:
        add("Critical path test", rule, "All move it", SKIP, "", "No open activity with float and duration was found.")

    rule, target, told = "(Critical path length + total float to the target date) / critical path length", None, ""
    if goal:
        dates = [d for c, d in goal["limits"] if c in HARD and d]
        old = {t["id"]: t for t in base["tasks"].values()}.get(goal["id"]) if base else None
        target, told = ((min(dates), "the date limit on completion") if dates else (plan["deadline"], "the project deadline") if plan["deadline"]
                        else (end(old), "the baseline finish") if old else (None, ""))
    length = goal["calendar"].between(day, goal["finish"]) / goal["calendar"].hours if goal and day else 0
    if target and length > 0:
        spare = goal["calendar"].between(goal["finish"], target) / goal["calendar"].hours
        index = (length + spare) / length
        add("Critical path length index (CPLI)", rule, "0.95 or more", OK if index >= .95 else FLAG, f"{index:.2f}",
            f"{length:.0f} working days remain and completion has {spare:.0f} days of float against {told}, {programme.stamp(target)}.", [goal])
    else:
        add("Critical path length index (CPLI)", rule, "0.95 or more", SKIP, "", "The file has no target date for completion. Supply the baseline or the contract date.")

    rule = "Completed activities / (activities due by the data date in the baseline + activities missing from it)"
    planned = [t for t in was.values() if end(t) and day and end(t) <= day]
    extra = [t for t in work.values() if t["id"] not in was]
    if was and planned:
        done = sum(t["status"] == "Completed" for t in work.values())
        index = done / (len(planned) + len(extra))
        add("Baseline execution index (BEI)", rule, "0.95 or more", OK if index >= .95 else FLAG, f"{index:.2f}",
            f"{done} completed against {len(planned)} due and {len(extra)} not in the baseline.", extra)
    else:
        add("Baseline execution index (BEI)", rule, "0.95 or more", SKIP, "", "No baseline activity was due by the data date." if was else "Supply the approved baseline as a second XER file.")
    return out


def blank():
    return [dict(id=n, area=area, weight=AREAS[area], must=must, question=q, level="", set_by="Reviewer", evidence="", note="", cue=cue)
            for area, rows in RUBRIC.items() for n, q, must, cue in rows]


def prefill(plan, points):
    """Answer only what the file proves. Leave judgement to a reviewer, with a hint of where to look."""
    by = {p["check"]: p for p in points}
    issues = {i["check"]: i for i in programme.review(plan)}
    _, work, open_ = scope(plan)
    known = {}

    def graded(number, key, soft=True):
        p = by[key]
        if p["result"] == SKIP:
            return
        rate = float(p["value"].rstrip("%")) if p["value"].endswith("%") else None
        rate = 100 - rate if key == "Relationship types" and rate is not None else rate
        near = soft and rate is not None and rate <= (20 if key == "Relationship types" else 10)
        known[number] = (MET if p["result"] == OK else PARTLY if near else MISSED, f"DCMA {p['no']}, {p['check']}: {p['value']}. {p['detail']}")

    def counted(number, names, text):
        n, base = sum(issues[c]["count"] for c in names if c in issues), max(1, len(open_))
        known[number] = (MET if not n else PARTLY if percent(n, base) <= 5 else MISSED, f"{text}: {n}.")

    codes = [t["id"] for t in plan["tasks"].values()]
    twice = len(codes) - len(set(codes))
    known["2.1"] = (MISSED if twice else MET, f"{twice} IDs are repeated. Check the numbering pattern by eye." if twice else "No ID is repeated. Check the numbering pattern by eye.")
    graded("2.5", "High duration")
    graded("3.1", "Logic")
    counted("3.3", ("Start not linked", "Finish not linked"), "Open activities with a start or a finish that no link controls")
    counted("3.4", ("No predecessor", "No successor"), "Open ends beyond the project start and finish")
    loop = by["Critical path test"]["value"] == "Loop"
    if by["Critical path test"]["result"] != SKIP:
        known["3.5"] = (MISSED, by["Critical path test"]["detail"]) if loop else (MET, "The links were sorted from start to finish without a loop.")
    if any(t["actual_start"] for t in work.values()):
        counted("3.6", ("Out of sequence",), "Activities that started before a predecessor ended")
    graded("3.10", "Lags")
    graded("3.11", "Leads", False)
    path = programme.chain(plan)
    if path and by["Critical path test"]["result"] != SKIP:
        origin, day = programme.report(plan)["chain_starts_from"], plan["data_date"]
        opening = min(t["start"] for t in plan["tasks"].values() if t["start"])
        now = path[0]["start"] == opening or bool(day and path[0]["start"] and path[0]["calendar"].between(day, path[0]["start"]) <= path[0]["calendar"].hours)
        whole = not loop and not by["Critical path test"]["value"].startswith("0 ") and (now or origin == "work already in progress")
        known["4.1"] = (MET if whole else MISSED, f"The driving chain has {len(path)} activities and starts from {origin}. Critical path test: {by['Critical path test']['value']} critical activities move completion.")
        fixed = [t for t in path if any(c in HARD for c, _ in t["limits"])]
        known["4.9"] = (PARTLY if fixed else MET, f"Hard dates on the driving chain: {len(fixed)}" + (" (" + ", ".join(t["id"] for t in fixed[:6]) + ")" if fixed else "") + ".")
    graded("4.7", "High float")
    graded("4.8", "Negative float", False)
    graded("7.2", "Hard constraints")
    graded("7.3", "Invalid dates", False)
    graded("8.1", "Resources")
    hints = {}
    near = [t for t in open_.values() if t["float"] is not None and .01 < t["float"] <= 10]
    hints["4.5"] = programme.tidy(f"{len(near)} open activities have up to 10 days of float" + (", first " + ", ".join(t["id"] for t in sorted(near, key=lambda t: t["float"])[:6]) if near else "") + ".")
    for number, check in (("2.2", "Repeated names"), ("7.6", "No holidays"), ("7.4", "Calendar not read"), ("7.7", "Progress override"), ("4.6", "Mostly critical"), ("7.1", "Date limits")):
        if check in issues:
            hints[number] = issues[check]["detail"]
    names = [(t["id"], (t["name"] + " " + t["wbs"]).casefold()) for t in plan["tasks"].values()]
    out = blank()
    for item in out:
        if item["id"] in known:
            item["level"], item["evidence"] = known[item["id"]]
            item["set_by"] = "File check"
        elif item["id"] in hints:
            item["evidence"] = "To confirm. " + hints[item["id"]]
        elif item["cue"]:
            hit = [i for i, text in names if re.search(item["cue"], text)]
            item["evidence"] = "To confirm. " + (programme.tidy(f"{len(hit)} activities have a related name") + ", first " + ", ".join(hit[:4]) + "." if hit else "No activity name suggests this. Another language or short names can explain it.")
    return out


def score(items):
    """Weigh the reviewed questions. Unreviewed questions lower the coverage and never raise the score."""
    areas = []
    for area in dict.fromkeys(i["area"] for i in items):
        rows = [i for i in items if i["area"] == area and i["level"] != NA]
        seen = [i for i in rows if i["level"] in POINTS]
        areas.append(dict(area=area, weight=next(i["weight"] for i in items if i["area"] == area), questions=len(rows), reviewed=len(seen),
                          score=round(percent(sum(POINTS[i["level"]] for i in seen), 2 * len(seen)), 2) if seen else None))
    used = [a for a in areas if a["score"] is not None and a["weight"]]
    total = round(sum(a["score"] * a["weight"] for a in used) / sum(a["weight"] for a in used), 2) if used else None
    count, seen = sum(a["questions"] for a in areas), sum(a["reviewed"] for a in areas)
    stops = [i["id"] for i in items if i["must"] and i["level"] == MISSED]
    if stops:
        result = "Return for correction. Must-meet questions not met: " + ", ".join(stops)
    elif seen < count:
        result = f"Provisional. {count - seen} questions still need a reviewer"
    elif total is not None and total >= 85 and min(a["score"] for a in used) >= 70:
        result = "Ready for the approver to consider"
    elif total is not None and total >= 70:
        result = "Correct the named items, then review again"
    else:
        result = "Return for correction"
    return dict(score=total, reviewed=seen, questions=count, result=result, areas=areas)


HEAD = ("No.", "Area", "Question", "Must meet", "Level", "Set by", "Evidence", "Reviewer note", "Area weight")


def read_rubric(path):
    """Read a rubric that a reviewer has filled in. Reviewers may change weights and add questions."""
    from openpyxl import load_workbook
    sheet = load_workbook(path, data_only=True, read_only=True)["Rubric"]
    rows = [r for r in sheet.iter_rows(values_only=True)]
    start = next((n for n, r in enumerate(rows) if r and r[0] == HEAD[0]), None)
    if start is None or tuple(rows[start][:9]) != HEAD:
        raise ValueError("The Rubric sheet has changed headings. Start from a new copy.")
    out, weights = [], {}
    for r in rows[start + 1:]:
        if not r[0]:
            continue
        number, area, question, must, level, by, evidence, note, weight = (str(v).strip() if v is not None else "" for v in r[:9])
        if level not in ("", *POINTS, NA):
            raise ValueError(f"Question {number} has the level {level!r}. Use {', '.join((*POINTS, NA))} or leave it blank.")
        weights.setdefault(area, programme.amount(weight))
        if weights[area] < 0:
            raise ValueError(f"The weight of {area} is below zero.")
        out.append(dict(id=number, area=area, weight=weights[area], must="Yes" if must.casefold() == "yes" else "", question=question, level=level,
                        set_by=by or "Reviewer", evidence=evidence, note=note, cue=""))
    if len({i["id"] for i in out}) != len(out) or not out:
        raise ValueError("Each question needs its own number.")
    return out


def merge(fresh, filled):
    """Keep the reviewer's answers, weights and added questions. Refresh what the file proves."""
    now = {i["id"]: i for i in fresh}
    out = []
    for item in filled:
        new = now.get(item["id"])
        if new and item["set_by"] == "File check" and new["set_by"] == "File check":
            item = dict(item, level=new["level"], evidence=new["evidence"])
        elif item["set_by"] == "File check":
            item = dict(item, level="", set_by="Reviewer", evidence="To confirm. The file no longer proves this.")
        out.append(item)
    return out


def safe(value):
    value = "" if value is None else value
    return "'" + value if isinstance(value, str) and value[:1] in "=+-@" and value[:1] else value


def write_xlsx(path, plan, points, items):
    """Save the 14 points and a rubric whose score updates in Excel when a level changes."""
    from openpyxl import Workbook
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    dark, line = PatternFill("solid", fgColor="1C2529"), Border(bottom=Side(style="thin", color="D5DADC"))
    face = lambda **k: Font(name="Times New Roman", size=k.pop("size", 11), **k)
    wrap = Alignment(wrap_text=True, vertical="top")
    tone = {OK: "DDEFE3", FLAG: "FBE3C8", SKIP: "ECEFF0", MET: "DDEFE3", PARTLY: "FFF1C2", MISSED: "FBD9D3"}
    book = Workbook()

    def sheet(title, headline, about, head, widths):
        ws = book.create_sheet(title)
        ws.sheet_view.showGridLines = False
        for n, (value, style) in enumerate(((headline, face(size=16, bold=True)), (about, face(color="56666D"))), 1):
            ws.cell(n, 1, value).font = style
        for c, (name, width) in enumerate(zip(head, widths), 1):
            cell = ws.cell(4, c, name)
            cell.font, cell.fill, cell.alignment = face(bold=True, color="FFFFFF"), dark, wrap
            ws.column_dimensions[get_column_letter(c)].width = width
        ws.freeze_panes = "A5"
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "4:4"
        return ws

    def fill(ws, rows, first=5):
        for r, values in enumerate(rows, first):
            for c, value in enumerate(values, 1):
                cell = ws.cell(r, c, value if isinstance(value, str) and value.startswith("=") and ws.title == "Score" else safe(value))
                cell.font, cell.alignment, cell.border = face(), wrap, line

    about = f"{plan['project']} | {plan['file']} | Data date {programme.stamp(plan['data_date']) or 'not stated'}"
    book.remove(book.active)
    live = score(items)
    result = sheet("Score", "Schedule review score", about, ("Area", "Weight", "Questions", "Reviewed", "Score now", "Score when saved"), (34, 10, 12, 12, 14, 18))
    rows, last, end_ = [], 4 + len(live["areas"]), 4 + len(items)
    span = lambda c: f"Rubric!${c}$5:${c}${end_}"
    for r, a in enumerate(live["areas"], 5):
        n = {k: f'COUNTIFS({span("B")},$A{r},{span("E")},"{k}")' for k in (*POINTS, NA)}
        done = f"({n[MET]}+{n[PARTLY]}+{n[MISSED]})"
        rows.append((a["area"], a["weight"], f'=COUNTIFS({span("B")},$A{r})-{n[NA]}', "=" + done, f'=IF({done}=0,"",(2*{n[MET]}+{n[PARTLY]})/(2*{done}))', "" if a["score"] is None else a["score"] / 100))
    fill(result, rows)
    r = last + 1
    weigh = f'SUMPRODUCT(--(D5:D{last}>0),B5:B{last})'
    points_ = "+".join(f"IF(D{n}=0,0,B{n}*N(E{n}))" for n in range(5, last + 1))
    stops = f'COUNTIFS({span("D")},"Yes",{span("E")},"{MISSED}")'
    fill(result, [("Overall", f"=SUM(B5:B{last})", f"=SUM(C5:C{last})", f"=SUM(D5:D{last})", f'=IF({weigh}=0,"",({points_})/{weigh})', "" if live["score"] is None else live["score"] / 100)], r)
    for c in range(1, 7):
        result.cell(r, c).font = face(bold=True)
    fill(result, [("Result now", f'=IF({stops}>0,"Return for correction. A must-meet question is not met",IF(D{r}<C{r},"Provisional. "&(C{r}-D{r})&" questions still need a reviewer",IF(AND(E{r}>=0.85,MIN(E5:E{last})>=0.7),"Ready for the approver to consider",IF(E{r}>=0.7,"Correct the named items, then review again","Return for correction"))))'),
                  ("Result when saved", live["result"])], r + 2)
    for n in (r + 2, r + 3):
        result.merge_cells(start_row=n, start_column=2, end_row=n, end_column=6)
        result.cell(n, 1).font = face(bold=True)
        result.row_dimensions[n].height = 32
    for n in range(5, r + 1):
        for c in "EF":
            result[f"{c}{n}"].number_format = "0%"
    for n, (level, text) in enumerate(LEVELS.items(), r + 6):
        fill(result, [(level, text)], n)
        result.merge_cells(start_row=n, start_column=2, end_row=n, end_column=6)
    result.cell(r + 5, 1, "How to score each question").font = face(bold=True)

    ws = sheet("DCMA 14 points", "DCMA 14-point schedule check", about, ("No.", "Check", "Result", "Found", "Limit", "What it shows", "First activities", "How it is measured"), (6, 26, 14, 12, 16, 46, 40, 46))
    fill(ws, [(p["no"], p["check"], p["result"], p["value"], p["limit"], p["detail"], "; ".join(f"{t['id']} {t['name']}" for t in p["items"][:6]) + (f"; and {len(p['items']) - 6} more" if len(p["items"]) > 6 else ""), p["rule"]) for p in points])
    note = ws.cell(6 + len(points), 1, "The limits are screening points from " + SOURCE + ". A flag asks for an explanation. It does not reject a schedule.")
    note.font = face(italic=True, color="56666D")
    for key in (OK, FLAG, SKIP):
        ws.conditional_formatting.add(f"C5:C{4 + len(points)}", CellIsRule(operator="equal", formula=[f'"{key}"'], fill=PatternFill("solid", bgColor=tone[key])))

    ws = sheet("Rubric", "Schedule review rubric", "Choose a level for each open question. The Score sheet updates in Excel.", HEAD, (7, 24, 48, 9, 15, 12, 56, 36, 9))
    fill(ws, [(i["id"], i["area"], i["question"], i["must"], i["level"], i["set_by"], i["evidence"], i["note"], i["weight"]) for i in items])
    choose = DataValidation(type="list", formula1='"' + ",".join((*POINTS, NA)) + '"', allow_blank=True, showErrorMessage=True, error="Choose a level from the list.")
    ws.add_data_validation(choose)
    choose.add(f"E5:E{end_}")
    ws.auto_filter.ref = f"A4:I{end_}"
    for key in POINTS:
        ws.conditional_formatting.add(f"E5:E{end_}", CellIsRule(operator="equal", formula=[f'"{key}"'], fill=PatternFill("solid", bgColor=tone[key])))
    book.properties.creator, book.properties.title = "ICPP", "Schedule health check"
    book.save(path)


def guide():
    """The rubric as a reference page, so the instructions and the check always agree."""
    out = ["# Schedule review rubric", "", "Use it with the DCMA 14 points. The points test the file. These questions test whether the schedule describes the real job.", "",
           "## Levels", "", "| Level | Meaning |", "| --- | --- |", *(f"| {k} | {v} |" for k, v in LEVELS.items()), "",
           "## Result", "", "| Result | When |", "| --- | --- |",
           "| Return for correction | Any must-meet question is not met, or the score is below 70% |",
           "| Provisional | At least one question has no level yet |",
           "| Correct the named items, then review again | Score from 70% to 84%, or one area below 70% |",
           "| Ready for the approver to consider | Score of 85% or more, every area at 70% or more, every question reviewed |", "",
           "These weights and limits are a starting point. Agree them with the project before the first review, then keep them for every update. The result supports a decision. It never approves a schedule.", ""]
    for n, (area, rows) in enumerate(RUBRIC.items(), 1):
        out += [f"## {n}. {area} ({AREAS[area]}%)", "", "| No. | Question | Must meet |", "| --- | --- | --- |", *(f"| {i} | {q} | {m} |" for i, q, m, _ in rows), ""]
    return "\n".join(out)


def run(plan, base=None, filled=None):
    points = dcma(plan, base)
    items = prefill(plan, points)
    if filled:
        items = merge(items, filled)
    return points, items, score(items)


def summary(points):
    names = lambda key: ", ".join(p["check"] for p in points if p["result"] == key)
    count = {k: sum(p["result"] == k for p in points) for k in (OK, FLAG, SKIP)}
    return (f"{count[OK]} of 14 points are within the limit, {count[FLAG]} flagged and {count[SKIP]} not tested." + (f" Flagged: {names(FLAG)}." if count[FLAG] else "")
            + (f" Not tested: {names(SKIP)}." if count[SKIP] else ""))


def untouched(plan):
    """A baseline holds no progress."""
    return all(t["status"] == "Not started" for t in plan["tasks"].values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xer", type=Path, help="The schedule to review")
    parser.add_argument("--baseline", type=Path, help="The approved baseline, needed for points 11 and 14")
    parser.add_argument("--rubric", type=Path, help="A workbook from an earlier run with the reviewer's levels")
    parser.add_argument("--xlsx", type=Path, help="Save a new workbook with the 14 points, the rubric and the score")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.xlsx and args.xlsx.exists():
        parser.error("Choose a new workbook name. Existing files are kept.")
    try:
        plan = programme.load(args.xer)
        base = programme.load(args.baseline) if args.baseline else None
        points, items, result = run(plan, base, read_rubric(args.rubric) if args.rubric else None)
        if args.xlsx:
            write_xlsx(args.xlsx, plan, points, items)
    except ImportError:
        parser.error("Install openpyxl to read or save the workbook.")
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
    out = dict(meaning={**programme.MEANING, **MEANING}, file=plan["file"], baseline=base["file"] if base else "", project=plan["project"], data_date=programme.stamp(plan["data_date"]), summary=summary(points),
               dcma=[dict(p, items=[programme.row(t) for t in p["items"][:15]]) for p in points], score=result,
               rubric=[{k: i[k] for k in ("id", "area", "question", "must", "level", "set_by", "evidence")} for i in items], source=SOURCE,
               limit="Screening for a planner. It does not approve a schedule, prove delay or decide entitlement.")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
