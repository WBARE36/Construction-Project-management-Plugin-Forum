"""Resolve a prompt against the shipped catalogue. Never guess a project."""
import csv
import re

from icpp import PLUGINS, ROOT


def catalogue():
    with (ROOT / "docs/workflows.csv").open(encoding="utf-8", newline="") as file:
        return {r["skill"]: r for r in csv.DictReader(file)}


SKILLS = catalogue()
ROLES = {
    "coordinator": "Identify the task, agree on the project and date, then combine the applicable reviews.",
    "lead": "Trace open decisions, accountable owners and approval boundaries.",
    "design": "Compare drawing issues, coordinate disciplines and anchor technical questions to sheets.",
    "commercial": "Reconcile cost records, quantities, change evidence and pending exposure.",
    "controls": "Check activity logic, dates, progress, dependencies and float.",
    "field": "Separate site observations, requests for information, quality records and urgent safety concerns.",
    "handover": "Match commissioning and acceptance records to outstanding deliverables.",
    "verifier": "Reopen cited locations, challenge unsupported findings and report gaps for human review.",
}
ALIASES = {
    "safety-observations": "safety hse ehs hazard hazards danger fall ppe unsafe photo photos image images inspection signage",
    "field-queue": "field quality rfi rfis ncr ncrs defects submittals",
    "decision-review": "lead decisions decision overdue governance",
    "revision-check": "design revision revisions drawing drawings sheet sheets plan plans blueprint",
    "cost-forecast": "commercial cost costs forecast budget spending exposure",
    "critical-path": "delay delays controls programme schedule scheduling float cpm critical xer primavera p6 baseline wbs",
    "schedule-health": "dcma health rubric checklist 14-point",
    "handover-gaps": "handover closeout acceptance turnover",
    "services-clash": "clash clashes conflict",
    "quantity-review": "takeoff quantities quantity boq",
    "payment-review": "payment invoice",
    "rate-review": "rate rates productivity crew precon preconstruction pre-construction",
    "risk-review": "risk risks precon preconstruction pre-construction",
    "contract-matrix": "contract contracts subcontract clause clauses precon preconstruction pre-construction",
    "sheet-index": "title-block numbering precon preconstruction pre-construction",
    "bid-screen": "bid bids tender precon preconstruction pre-construction",
    "daily-log": "diary",
    "commissioning-review": "commissioning",
    "model-inventory": "bim ifc",
}
FOCUS = {
    "safety-observations": "safety warning danger open edge fall hazard",
    "revision-check": "drawing revision authorised held",
    "critical-path": "activity task predecessor delay",
    "field-queue": "rfi ncr open field",
    "cost-forecast": "budget changes forecast pending",
    "handover-gaps": "evidence accepted handover",
    "decision-review": "decision open due",
}
ALL = set("all everything full review project weekly summary".split())
AUTO = {s for s, _ in PLUGINS.values()} | {"safety-observations", "route-work"}


def tokens(text):
    return re.findall(r"[^\W_]+(?:[-./_][^\W_]+)*", text.casefold())


def plan(prompt, identifiers=()):
    prompt = prompt.strip()
    if not prompt or len(prompt) > 500:
        raise ValueError("Give one word or a short question of up to 500 characters.")
    words = set(tokens(prompt))
    direct = prompt.casefold().replace(" ", "-")
    match = [k for k in identifiers if k.casefold() in words]
    if direct in SKILLS and direct != "route-work":
        skills = [direct]
    else:
        skills = [k for k, v in ALIASES.items() if words.intersection(v.split())]
        skills += [k for k in SKILLS if k in words and k not in skills and k != "route-work"]
    for key in match:
        skill = PLUGINS[identifiers[key]][0]
        if skill not in skills:
            skills.append(skill)
    if direct == "route-work" or (not skills and words <= ALL) or words.intersection({"all", "everything"}):
        skills = [r[0] for r in PLUGINS.values()] + ["safety-observations"]
    groups = list(dict.fromkeys(SKILLS[k]["plugin"][5:] for k in skills))
    checks = [g for g in groups if PLUGINS[g][0] in skills]
    use_vision = "safety-observations" in skills
    query = prompt
    if not match and len(words) == 1:
        query += " " + " ".join(FOCUS.get(k, "") for k in skills)
    return {"request": prompt, "skills": skills, "groups": groups, "checks": checks,
            "vision": use_vision, "query": query, "guided": [k for k in skills if k not in AUTO],
            "roles": ["coordinator", *groups, "verifier"], "matched": match}
