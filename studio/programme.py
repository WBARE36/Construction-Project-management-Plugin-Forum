"""Read a Primavera P6 XER schedule, explain its parts by name and check its quality.

Give one file for a quality review, or two files to see what changed between them.
The checks prompt a planner. They do not prove delay, entitlement or approval.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import statistics
import sys

TYPES = {"TT_Task": "Task", "TT_Rsrc": "Resource dependent task", "TT_LOE": "Level of effort", "TT_WBS": "WBS summary",
         "TT_Mile": "Start milestone", "TT_FinMile": "Finish milestone"}
STATUS = {"TK_NotStart": "Not started", "TK_Active": "In progress", "TK_Complete": "Completed"}
LINKS = {"PR_FS": "FS", "PR_SS": "SS", "PR_FF": "FF", "PR_SF": "SF"}
LIMITS = {"CS_MSO": "Start on", "CS_MSOA": "Start on or after", "CS_MSOB": "Start on or before", "CS_MEO": "Finish on",
          "CS_MEOA": "Finish on or after", "CS_MEOB": "Finish on or before", "CS_ALAP": "As late as possible",
          "CS_MANDSTART": "Mandatory start", "CS_MANDFIN": "Mandatory finish"}
HARD = {"CS_MANDSTART", "CS_MANDFIN", "CS_MSO", "CS_MEO"}
LONG = 44
STAGES = (("approvals", r"approv|submi|review|consent"), ("procurement or delivery", r"procure|purchase|deliver|fabricat|manufactur|supply|order"),
          ("permits or access", r"permit|licen[cs]e|access|possession|mobili"), ("testing", r"test|inspect|commission"), ("handover", r"handover|hand over|completion|snag|punch|taking over|as.built"))
MEANING = {
    "WBS": "Work breakdown structure. The tree that divides the project into parts. The code is the address and the name says what the part is.",
    "Activity": "One piece of work inside a WBS part, with an ID, a name, a duration, dates and links.",
    "Milestone": "A moment with no duration, such as access given or completion.",
    "Level of effort": "Support work, such as supervision, that stretches between other activities and never drives them.",
    "Data date": "The date up to which progress is recorded. Work before it is actual. Work after it is forecast.",
    "Predecessor": "The activity that must reach a point before the next one can.",
    "FS, SS, FF, SF": "Finish to start, start to start, finish to finish and start to finish. They say which ends are linked.",
    "Lag and lead": "Lag is waiting time on a link. A lead is a negative lag, so the next activity overlaps.",
    "Total float": "Working time an activity can slip before it moves the finish or a constraint.",
    "Critical": "An activity with no spare total float.",
    "Driving chain": "The linked activities that set the forecast finish, traced backwards.",
    "Constraint": "A date imposed on an activity in addition to its links.",
    "Calendar": "The working days, hours and holidays used to turn duration into dates.",
    "Out of sequence": "Work that started before its link allowed.",
}


def tidy(text):
    """Use the singular when a sentence starts with one item."""
    if not re.match(r"1 (?!of)", text):
        return text
    for many, one in (("activities", "activity"), ("links", "link"), ("rows", "row"), ("prices", "price"), ("milestones", "milestone"), ("tasks", "task"),
                      (" have ", " has "), (" lead ", " leads "), (" use ", " uses "), (" run ", " runs "), (" make ", " makes "), (" share ", " shares "),
                      (" record ", " records "), (" are ", " is "), (" sit ", " sits "), (" do not ", " does not "), (" were ", " was "), (" imply ", " implies ")):
        text = text.replace(many, one, 1)
    return text


def moment(value):
    value = (value or "").strip()
    for form in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, form)
        except ValueError:
            pass
    return None


def amount(value):
    try:
        return float(value or 0)
    except ValueError:
        return 0.0


class Calendar:
    """Weekly shifts and dated exceptions from the calendar text."""

    def __init__(self, row):
        self.name = row.get("clndr_name", "")
        text = row.get("clndr_data", "")
        self.week, self.dates = {}, {}
        body = text.split("Exceptions", 1)
        for day, part in re.findall(r"\(0\|\|([1-7])\(\)\((.*?)(?=\(0\|\|[1-7]\(\)\(|$)", body[0], re.S):
            self.week[(int(day) + 5) % 7] = self.shifts(part)
        if len(body) > 1:
            for serial, part in re.findall(r"\(d\|(\d+)\)\((.*?)(?=\(d\||$)", body[1], re.S):
                self.dates[(datetime(1899, 12, 30) + timedelta(days=int(serial))).date()] = self.shifts(part)
        if not any(self.week.values()):
            self.week = {d: [(480, 960)] for d in range(5)}
            self.assumed = True
        else:
            self.assumed = False
        lengths = [sum(b - a for a, b in s) / 60 for s in self.week.values() if s]
        self.hours = amount(row.get("day_hr_cnt")) or statistics.mode(lengths)
        self.days = sum(bool(s) for s in self.week.values())
        self.holidays = sum(not s for s in self.dates.values())

    @staticmethod
    def shifts(text):
        out = []
        for a, b in re.findall(r"s\|(\d\d:\d\d)\|f\|(\d\d:\d\d)", text):
            start, end = (int(v[:2]) * 60 + int(v[3:]) for v in (a, b))
            out.append((start, end if end > start else 1440))
        return out

    def between(self, first, last):
        """Working hours from first to last. Negative when last is earlier."""
        if first > last:
            return -self.between(last, first)
        if (last - first).days > 11000:
            return float("inf")
        total, day = 0, first.date()
        while day <= last.date():
            low = (first - datetime.combine(day, datetime.min.time())).total_seconds() / 60 if day == first.date() else 0
            high = (last - datetime.combine(day, datetime.min.time())).total_seconds() / 60 if day == last.date() else 1440
            for a, b in self.dates.get(day, self.week.get(day.weekday(), [])):
                total += max(0, min(b, high) - max(a, low))
            day += timedelta(days=1)
        return total / 60


def tables(path):
    raw = Path(path).read_bytes()
    if not raw.startswith(b"ERMHDR"):
        raise ValueError("This is not a Primavera XER file.")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    out, name, fields = {}, "", []
    for line in text.splitlines():
        cells = line.split("\t")
        if cells[0] == "%T" and len(cells) > 1:
            name = cells[1]
            out[name] = []
        elif cells[0] == "%F":
            fields = cells[1:]
        elif cells[0] == "%R" and name:
            out[name].append(dict(zip(fields, cells[1:] + [""] * (len(fields) - len(cells) + 1))))
    if not out.get("TASK") or not out.get("PROJECT"):
        raise ValueError("The XER file holds no project activities.")
    return out


def load(path):
    """Return the schedule with codes replaced by names."""
    data = tables(path)
    wbs = {w["wbs_id"]: w for w in data.get("PROJWBS", [])}

    def branch(key):
        names, codes, seen = [], [], set()
        while key in wbs and key not in seen:
            seen.add(key)
            names.append(wbs[key].get("wbs_name", ""))
            codes.append(wbs[key].get("wbs_short_name", ""))
            key = wbs[key].get("parent_wbs_id")
        return names[::-1], codes[::-1]

    calendars = {c["clndr_id"]: Calendar(c) for c in data.get("CALENDAR", [])}
    fallback = Calendar({"clndr_name": "Assumed five-day week"})
    used = {t["proj_id"] for t in data["TASK"]}
    projects = [p for p in data["PROJECT"] if p["proj_id"] in used]
    dates = [moment(p.get("last_recalc_date")) for p in projects]
    loaded = {r["task_id"] for r in data.get("TASKRSRC", [])}
    tasks = {}
    for t in data["TASK"]:
        names, codes = branch(t.get("wbs_id"))
        cal = calendars.get(t.get("clndr_id"), fallback)
        start = moment(t.get("act_start_date")) or moment(t.get("early_start_date")) or moment(t.get("target_start_date"))
        end = moment(t.get("act_end_date")) or moment(t.get("early_end_date")) or moment(t.get("target_end_date"))
        floats = t.get("total_float_hr_cnt", "")
        tasks[t["task_id"]] = dict(
            key=t["task_id"], id=t.get("task_code", ""), name=t.get("task_name", ""), wbs=" > ".join(names[1:] or names),
            wbs_code=".".join(codes[1:] or codes), kind=TYPES.get(t.get("task_type"), t.get("task_type", "")),
            status=STATUS.get(t.get("status_code"), t.get("status_code", "")), calendar=cal,
            duration=amount(t.get("target_drtn_hr_cnt")) / cal.hours, remaining=amount(t.get("remain_drtn_hr_cnt")) / cal.hours,
            float=amount(floats) / cal.hours if floats.strip() else None, start=start, finish=end,
            actual_start=moment(t.get("act_start_date")), actual_finish=moment(t.get("act_end_date")),
            planned_start=moment(t.get("target_start_date")), planned_finish=moment(t.get("target_end_date")),
            percent=amount(t.get("phys_complete_pct")) if t.get("complete_pct_type") == "CP_Phys" else None,
            limits=[(t.get(c, ""), moment(t.get(d))) for c, d in (("cstr_type", "cstr_date"), ("cstr_type2", "cstr_date2")) if t.get(c)],
            loaded=t["task_id"] in loaded)
    links, outside = [], 0
    for r in data.get("TASKPRED", []):
        if r["pred_task_id"] in tasks and r["task_id"] in tasks:
            links.append(dict(before=r["pred_task_id"], after=r["task_id"], kind=LINKS.get(r["pred_type"], r["pred_type"]), lag=amount(r.get("lag_hr_cnt"))))
        else:
            outside += 1
    option = (data.get("SCHEDOPTIONS") or [{}])[0]
    return dict(file=Path(path).name, project=(branch(next((w["wbs_id"] for w in wbs.values() if w.get("proj_node_flag") == "Y"), ""))[0] or [""])[0],
                data_date=max((d for d in dates if d), default=None), tasks=tasks, links=links, outside=outside, projects=len(projects),
                resources=len(loaded), override=option.get("sched_progress_override") == "Y",
                deadline=max((d for d in (moment(p.get("plan_end_date")) for p in projects) if d), default=None))


def completion(plan):
    """Return the latest activity. When several share the date, take the one that most other work leads to."""
    work = [t for t in plan["tasks"].values() if t["status"] != "Completed" and t["kind"] not in ("Level of effort", "WBS summary") and t["finish"]]
    if not work:
        return None
    incoming = defaultdict(set)
    for link in plan["links"]:
        incoming[link["after"]].add(link["before"])

    def reach(task):
        seen, queue = set(), [task["key"]]
        while queue:
            for prior in incoming[queue.pop()] - seen:
                seen.add(prior)
                queue.append(prior)
        return len(seen)

    latest = max(t["finish"] for t in work)
    ends = [t for t in work if t["finish"] == latest]
    return max(ends, key=lambda t: (reach(t), "milestone" in t["kind"], t["key"]))


def chain(plan):
    """Trace the links that set the latest forecast finish, using the dates stored in the file."""
    here = completion(plan)
    if not here:
        return []
    incoming = defaultdict(list)
    for link in plan["links"]:
        incoming[link["after"]].append(link)
    path, seen = [], set()
    while here and here["key"] not in seen:
        seen.add(here["key"])
        path.append(here)
        best = None
        for link in incoming[here["key"]]:
            prior = plan["tasks"][link["before"]]
            if prior["status"] == "Completed" or prior["kind"] in ("Level of effort", "WBS summary"):
                continue
            a = prior["finish"] if link["kind"] in ("FS", "FF") else prior["start"]
            b = here["start"] if link["kind"] in ("FS", "SS") else here["finish"]
            if not a or not b:
                continue
            gap = prior["calendar"].between(a, b) - link["lag"]
            if abs(gap) <= 1 and (best is None or (prior["finish"] or a) > best["finish"]):
                best = prior
        here = best
    return path[::-1]


def review(plan):
    """Return issues. Each names its activities so a planner can open them."""
    tasks, links, day = plan["tasks"], plan["links"], plan["data_date"]
    real = {k: t for k, t in tasks.items() if t["kind"] not in ("Level of effort", "WBS summary")}
    open_ = {k: t for k, t in real.items() if t["status"] != "Completed"}
    before, after = defaultdict(list), defaultdict(list)
    for link in links:
        before[link["after"]].append(link)
        after[link["before"]].append(link)
    issues = []

    def add(check, detail, why, action, items=(), base=None):
        items = [tasks[k] if isinstance(k, str) else k for k in items]
        share = f" ({100 * len(items) / base:.0f}% of {base})" if base and items else ""
        issues.append(dict(check=check, count=len(items), detail=tidy(detail + share + "."), why=why, action=action, items=items))

    first = min((t["start"] for t in real.values() if t["start"]), default=None)
    last = max((t["finish"] for t in real.values() if t["finish"]), default=None)
    no_before = [k for k, t in open_.items() if not before[k] and t["start"] != first]
    no_after = [k for k, t in open_.items() if not after[k] and t["finish"] != last]
    if no_before:
        add("No predecessor", f"{len(no_before)} open activities have nothing before them", "They start by default, so a delay upstream will not move them.", "Add the real predecessor or explain the free start.", no_before, len(open_))
    if no_after:
        add("No successor", f"{len(no_after)} open activities lead to nothing", "Their delay cannot reach the finish, and their float looks larger than it is.", "Link each one to the work or milestone that needs it.", no_after, len(open_))
    loose_start = [k for k, t in open_.items() if before[k] and t["duration"] and not any(r["kind"] in ("FS", "SS") for r in before[k])]
    loose_end = [k for k, t in open_.items() if after[k] and t["duration"] and not any(r["kind"] in ("FS", "FF") for r in after[k])]
    if loose_start:
        add("Start not linked", f"{len(loose_start)} activities have only finish links before them", "Nothing controls when they start.", "Add a start or finish-to-start link.", loose_start, len(open_))
    if loose_end:
        add("Finish not linked", f"{len(loose_end)} activities have only start links after them", "They can run longer without moving any other work.", "Add a finish link to the next activity.", loose_end, len(open_))

    live = [r for r in links if r["after"] in open_ and r["before"] in real]
    mix = Counter(r["kind"] for r in live)
    if live:
        lead, lag, odd = [r for r in live if r["lag"] < 0], [r for r in live if r["lag"] > 0], [r for r in live if r["kind"] == "SF"]
        if lead:
            add("Leads", f"{len(lead)} links use a negative lag", "A lead hides overlapping work that should be its own activity.", "Split the activity or use a start link with a stated reason.", dict.fromkeys(r["after"] for r in lead))
        if len(lag) > .05 * len(live):
            add("Lags", f"{len(lag)} of {len(live)} open links carry a lag", "A lag has no owner, resource or progress.", "Replace curing, approval or delivery lags with named activities where they matter.", dict.fromkeys(r["after"] for r in lag))
        if odd:
            add("Start-to-finish links", f"{len(odd)} links run from a start to a finish", "This link is rarely the site logic that was meant.", "Confirm or replace each one.", dict.fromkeys(r["after"] for r in odd))
        if mix["FS"] < .9 * len(live):
            add("Link mix", "Open links are " + ", ".join(f"{100 * n / len(live):.0f}% {k}" for k, n in mix.most_common()), "Many overlapping links make the critical path hard to follow and test.", "Ask the planner to explain the overlap by location or crew.")
    pairs = Counter((r["before"], r["after"], r["kind"]) for r in links)
    if any(n > 1 for n in pairs.values()):
        add("Repeated links", f"{sum(n > 1 for n in pairs.values())} links are entered more than once", "Duplicates confuse later edits.", "Remove the extra link.", dict.fromkeys(k[1] for k, n in pairs.items() if n > 1))
    summary = [r for r in links if tasks[r["before"]]["kind"] == "Level of effort" and r["after"] in real]
    if summary:
        add("Support work driving tasks", f"{len(summary)} links make a level of effort activity a predecessor of real work", "Support work should follow the schedule and never drive it.", "Link the real activities to each other.", dict.fromkeys(r["after"] for r in summary))

    hard = [k for k, t in open_.items() if any(c in HARD for c, _ in t["limits"])]
    soft = [k for k, t in open_.items() if t["limits"] and k not in hard]
    if hard:
        add("Fixed dates", f"{len(hard)} open activities have a date that overrides logic", "A fixed date can hide delay or create false float.", "Keep only contract or access dates and record the reason.", hard, len(open_))
    if soft:
        add("Date limits", f"{len(soft)} open activities have an earliest or latest date", "The date may be right, but logic no longer explains it alone.", "Confirm the source of each date.", soft, len(open_))
    known = {k: t for k, t in open_.items() if t["float"] is not None}
    minus, high = [k for k, t in known.items() if t["float"] < -.01], [k for k, t in known.items() if t["float"] > LONG]
    if minus:
        causes = [text for text, found in (("a date limit", any(t["limits"] for t in open_.values())), ("a project deadline earlier than the forecast", bool(plan["deadline"] and last and plan["deadline"] < last)),
                                           ("different calendars", len({id(t["calendar"]) for t in open_.values()}) > 1), ("links to other projects", bool(plan["outside"]))) if found]
        add("Negative float", f"{len(minus)} open activities have negative float, the lowest is {min(known[k]['float'] for k in minus):.0f} days", "The forecast misses an imposed date." + (" Look first at " + ", ".join(causes) + "." if causes else ""), "Find the driving chain and agree recovery. Do not infer who caused it.", sorted(minus, key=lambda k: known[k]["float"]), len(known))
    if high:
        add("High float", f"{len(high)} open activities have more than {LONG} working days of float", "Large float often means a missing successor.", "Check the logic of the longest ones first.", sorted(high, key=lambda k: -known[k]["float"]), len(known))
    zero = [k for k, t in known.items() if abs(t["float"]) <= .01]
    if known and len(zero) > .5 * len(known):
        add("Mostly critical", f"{len(zero)} open activities have zero float", "When most work is critical, the critical path no longer guides decisions.", "Check fixed dates, support work and open ends that remove float.", zero, len(known))
    long_ = [k for k, t in open_.items() if t["remaining"] > LONG]
    if long_:
        add("Long activities", f"{len(long_)} open activities have more than {LONG} working days left", "Progress on a long bar is an opinion until it ends.", "Divide by location, system or measured quantity.", sorted(long_, key=lambda k: -open_[k]["remaining"]), len(open_))

    if day:
        future = [k for k, t in real.items() if (t["actual_start"] and t["actual_start"] > day) or (t["actual_finish"] and t["actual_finish"] > day)]
        past = [k for k, t in real.items() if t["status"] == "Not started" and t["start"] and t["start"] < day and t["start"].date() != day.date()]
        if future:
            add("Actual date in the future", f"{len(future)} activities record progress after the data date", "Work cannot be complete before it happens.", "Correct the actual date or the data date.", future)
        if past:
            add("Forecast in the past", f"{len(past)} activities not started are forecast before the data date", "The schedule was not recalculated after the update.", "Recalculate and issue again.", past)
    broken = [k for k, t in real.items() if (t["status"] == "Completed" and not t["actual_finish"]) or (t["status"] == "In progress" and not t["actual_start"])
              or (t["percent"] == 100 and t["status"] != "Completed" and t["duration"]) or (t["percent"] not in (None, 100) and t["status"] == "Completed")]
    if broken:
        add("Status does not agree", f"{len(broken)} activities have a status, date and percentage that disagree", "Reported progress cannot be trusted until they match.", "Confirm progress with the site record.", broken, len(real))
    early = [r["after"] for r in links if r["kind"] == "FS" and r["before"] in real and r["after"] in real
             and tasks[r["after"]]["actual_start"] and tasks[r["before"]]["status"] != "Completed" and r["lag"] >= 0]
    if early:
        early = list(dict.fromkeys(early))
        add("Out of sequence", f"{len(early)} activities started before a finish-to-start predecessor ended", "The site is not following the logic, so the forecast may be wrong.", "Update the logic to match the work and record the reason.", early)
    if plan["override"]:
        add("Progress override", "The schedule is calculated with progress override", "Out of sequence work then ignores its unfinished predecessor.", "Confirm the setting required by the contract. Retained logic is the usual choice.")

    if plan["resources"]:
        bare = [k for k, t in open_.items() if t["duration"] and not t["loaded"]]
        if bare:
            add("No resources", f"{len(bare)} open tasks have no labour, plant or material", "Demand and production cannot be tested for them.", "Assign the crew or state that cost and resources are held elsewhere.", bare, len([t for t in open_.values() if t["duration"]]))
    names = defaultdict(list)
    for k, t in open_.items():
        names[(t["name"].casefold().strip(), t["wbs"])].append(k)
    same = [k for ks in names.values() if len(ks) > 1 for k in ks]
    if same:
        add("Repeated names", f"{len(same)} activities share a name inside one WBS part", "A site team cannot tell which one is meant.", "Add the location, level or system to the name.", same, len(open_))
    miles = [k for k, t in real.items() if "milestone" in t["kind"] and t["duration"]]
    if miles:
        add("Milestone with duration", f"{len(miles)} milestones have a duration", "A milestone marks a moment.", "Change the type or the duration.", miles)

    used = {id(t["calendar"]): t["calendar"] for t in open_.values()}.values()
    for cal in used:
        note = f"{cal.name}: {cal.days} working days a week, {cal.hours:g} hours a day, {cal.holidays} holidays entered"
        if cal.assumed:
            add("Calendar not read", f"{cal.name or 'One calendar'} could not be read. A five-day week was assumed", "Durations in days may be wrong.", "Open the calendar in the planning software.")
        elif not cal.holidays:
            add("No holidays", note, "Public holidays, reduced hours, heat, rain or winter stops may be missing.", "Add the project's non-working days or confirm there are none.")
    if len({c.hours for c in used}) > 1:
        add("Different working hours", "Calendars use " + ", ".join(sorted({f'{c.hours:g}' for c in used})) + " hours a day", "Float in days changes meaning along a path that mixes calendars.", "Compare float in hours or on one calendar.")
    if plan["outside"]:
        add("Links to other projects", f"{plan['outside']} links point outside this file", "Their effect cannot be checked here.", "Request the connected schedule.")
    words = " ".join(t["name"] + " " + t["wbs"] for t in tasks.values()).casefold()
    absent = [label for label, cue in STAGES if not re.search(cue, words)]
    if absent and len(real) >= 20:
        add("Stages not named", "No activity or WBS name mentions " + ", ".join(absent), "Work that is not named is often hidden in a lag or forgotten.", "Confirm where this work sits. Another language or short names can also explain it.")
    kinds = Counter(t["kind"] for t in real.values())
    if not kinds["Finish milestone"] and not kinds["Start milestone"]:
        add("No milestones", "The schedule has no milestones", "Contract dates and handovers cannot be tracked.", "Add access, sectional and completion milestones.")
    return issues


def compare(old, new):
    """Match activities by ID and report what moved."""
    a = {t["id"]: t for t in old["tasks"].values()}
    b = {t["id"]: t for t in new["tasks"].values()}
    both = [k for k in b if k in a]
    out = []

    def add(check, items, detail, action):
        if items:
            out.append(dict(check=check, count=len(items), detail=tidy(detail), action=action, items=items, why="A change between versions needs a recorded reason."))

    add("Added activities", [b[k] for k in b if k not in a], f"{sum(k not in a for k in b)} activities were added.", "Confirm the instruction or detail behind each one.")
    add("Removed activities", [a[k] for k in a if k not in b], f"{sum(k not in b for k in a)} activities were removed.", "Confirm the scope was omitted and not lost.")
    longer = [k for k in both if abs(a[k]["duration"] - b[k]["duration"]) > .01]
    add("Changed durations", [b[k] for k in longer], f"{len(longer)} original durations changed.", "Ask for the quantity, output or crew behind the change.")
    slips = [(k, a[k]["calendar"].between(a[k]["finish"], b[k]["finish"]) / a[k]["calendar"].hours) for k in both if a[k]["finish"] and b[k]["finish"] and "milestone" in b[k]["kind"]]
    moved = sorted((s for s in slips if abs(s[1]) >= 1), key=lambda s: -s[1])
    if moved:
        add("Moved milestones", [b[k] for k, _ in moved], "Working days moved: " + "; ".join(f"{b[k]['name']} {n:+.0f}" for k, n in moved[:8]) + ".", "Trace each move through the driving chain.")
    rewritten = [k for k in both if a[k]["actual_start"] and b[k]["actual_start"] and a[k]["actual_start"] != b[k]["actual_start"]
                 or a[k]["actual_finish"] and b[k]["actual_finish"] and a[k]["actual_finish"] != b[k]["actual_finish"]]
    add("Changed history", [b[k] for k in rewritten], f"{len(rewritten)} recorded actual dates changed.", "Check the site record. Past dates should stay fixed.")

    def logic(plan):
        return {(plan["tasks"][r["before"]]["id"], plan["tasks"][r["after"]]["id"], r["kind"], r["lag"]) for r in plan["links"]}

    was, now = logic(old), logic(new)
    touched = [b[k] for k in dict.fromkeys(r[1] for r in (now ^ was)) if k in both]
    add("Changed logic", touched, f"{len(now - was)} links were added or changed and {len(was - now)} were removed or changed.", "Ask the planner to explain changes on or near the driving chain.")
    lost = [k for k in both if a[k]["float"] is not None and b[k]["float"] is not None and b[k]["status"] != "Completed" and a[k]["float"] - b[k]["float"] >= 5]
    add("Lost float", [b[k] for k in sorted(lost, key=lambda k: b[k]["float"])], f"{len(lost)} open activities lost at least five days of float.", "Watch these before they become critical.")
    return out


def stamp(value):
    return value.strftime("%Y-%m-%d") if value else ""


def row(t):
    return dict(id=t["id"], activity=t["name"], wbs=t["wbs"], wbs_code=t["wbs_code"], type=t["kind"], status=t["status"], start=stamp(t["start"]), finish=stamp(t["finish"]),
                duration_days=round(t["duration"], 1), remaining_days=round(t["remaining"], 1), float_days="" if t["float"] is None else round(t["float"], 1), calendar=t["calendar"].name)


def outline(plan, depth=2):
    """WBS parts by name with their dates, so a reader sees the project before its codes."""
    parts = {}
    for t in plan["tasks"].values():
        name = " > ".join(t["wbs"].split(" > ")[:depth]) or "Unassigned"
        p = parts.setdefault(name, dict(part=name, activities=0, completed=0, start=None, finish=None))
        p["activities"] += 1
        p["completed"] += t["status"] == "Completed"
        p["start"] = min((d for d in (p["start"], t["start"]) if d), default=None)
        p["finish"] = max((d for d in (p["finish"], t["finish"]) if d), default=None)
    return [dict(p, start=stamp(p["start"]), finish=stamp(p["finish"])) for p in parts.values()]


def report(plan, limit=15):
    path = chain(plan)
    origin = ""
    if path:
        first, day = path[0], plan["data_date"]
        origin = ("a date limit: " + ", ".join(f"{LIMITS.get(c, c)} {stamp(d)}" for c, d in first["limits"]) if first["limits"]
                  else "work already in progress" if first["status"] == "In progress"
                  else "the data date" if day and first["start"] and first["calendar"].between(day, first["start"]) <= first["calendar"].hours
                  else "a gap that no link in the file explains")
    return dict(file=plan["file"], project=plan["project"], data_date=stamp(plan["data_date"]), activities=len(plan["tasks"]), links=len(plan["links"]),
                types=dict(Counter(t["kind"] for t in plan["tasks"].values())), status=dict(Counter(t["status"] for t in plan["tasks"].values())),
                wbs=outline(plan), driving_chain=[row(t) for t in path], chain_starts_from=origin,
                issues=[dict(i, items=[row(t) for t in i["items"][:limit]]) for i in review(plan)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xer", nargs="+", type=Path, help="One schedule, or an earlier and a later version")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if len(args.xer) > 2:
        parser.error("Give one or two schedules.")
    try:
        plans = sorted((load(p) for p in args.xer), key=lambda p: p["data_date"] or datetime.min)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    out = dict(meaning=MEANING, schedule=report(plans[-1]))
    if len(plans) == 2:
        out["compared_with"] = dict(file=plans[0]["file"], data_date=stamp(plans[0]["data_date"]))
        out["changes"] = [dict(i, items=[row(t) for t in i["items"][:15]]) for i in compare(*plans)]
    out["limit"] = "Screening checks for a planner. They do not prove delay, entitlement or approval."
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
