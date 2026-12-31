"""Locate contract terms that decide time, money and risk. Works on any contract form.

The screen finds wording and quotes its place. It does not interpret a contract, state the law
or calculate a legal deadline. The user names the governing law and contract form.
"""
import argparse
import json
from pathlib import Path
import re
import sys

# key, plain name, wording to look for, question for the contract professional
TOPICS = (
    ("documents", "Contract documents and precedence", r"order of preceden|priority of (?:the )?documents|(?:take precedence|prevails?) over|shall (?:take precedence|prevail|control|govern)\b|entire agreement",
     "Which document governs when drawings, specification and conditions disagree?"),
    ("law", "Governing law", r"governed by|governing law|law of the contract|applicable law",
     "Which mandatory rules of this law override the written terms?"),
    ("disputes", "Dispute route", r"arbitrat|adjudicat|dispute (?:board|resolution|avoidance)|mediation|jurisdiction of the courts|competent courts?",
     "What are the steps, time limits and seat, and does work continue during a dispute?"),
    ("scope", "Scope and employer's requirements", r"scope of (?:the )?works?|employer'?s requirements|owner'?s requirements|works information|statement of work",
     "Is every trade interface allocated to one party?"),
    ("design", "Design responsibility", r"design responsib|responsible for (?:the )?design|fit(?:ness)? for (?:its |the |their )?(?:intended )?purpose|reasonable skill and care|professional indemnity",
     "Is the design duty skill and care or fitness for purpose, and is it insurable?"),
    ("time", "Completion and programme", r"time for completion|completion date|date for (?:practical |substantial )?completion|substantial completion|practical completion|commencement date|baseline (?:programme|schedule)",
     "What starts the clock, and what must be true for completion to be accepted?"),
    ("extension", "Extension of time", r"extension of time|extend(?:ed)? the (?:time|completion)|time extension|excusable delay|concurrent delay",
     "Which events give time, which give time and money, and how is concurrency treated?"),
    ("notice", "Notice and time bar", r"notice of (?:claim|delay)|notify .{0,80}within|within .{0,40}days? .{0,120}(?:notice|notify|claim)|notice .{0,120}within|notice .{0,60}condition precedent|time[- ]barred|waive[sd]? .{0,60}claim",
     "Who must be notified, how, by when, and what is lost if the notice is late?"),
    ("damages", "Delay damages", r"liquidated damages|delay damages|penalt(?:y|ies) for delay|delay penalt",
     "What is the rate, is there a cap, and are other delay remedies excluded?"),
    ("variation", "Variations and changes", r"variation|change order|change directive|compensation event|changes? to the works",
     "Who may instruct a change, in what form, and how is it valued before agreement?"),
    ("price", "Price basis and adjustment", r"lump sum|contract (?:price|sum)|remeasur|unit rates?|schedule of rates|guaranteed maximum|cost[- ]plus|price adjustment|fluctuation|escalation",
     "Which quantities and prices are at the contractor's risk?"),
    ("payment", "Payment", r"interim payment|progress payment|payment certificate|application for payment|payable within|pay .{0,60}within|advance payment",
     "What are the valuation date, payment period, set-off rules and remedy for late payment?"),
    ("conditional", "Conditional payment", r"pay[- ](?:when|if)[- ]paid|receipt of payment from .{0,80}condition|(?:upon|after|until|conditional (?:up)?on|condition precedent to) .{0,50}(?:receipt of|receiv\w+|payment) .{0,50}(?:from the (?:employer|owner|client|main contractor))|back[- ]to[- ]back",
     "Is this enforceable under the governing law, and does statute replace it?"),
    ("retention", "Retention", r"retention (?:money|of|percentage)?|retainage",
     "What is withheld, what is the limit and what releases each part?"),
    ("security", "Bonds and guarantees", r"performance (?:bond|security|guarantee)|bank guarantee|bid bond|tender (?:bond|security)|parent company guarantee|on[- ]demand",
     "Is the security on demand, when does it expire and what releases it?"),
    ("insurance", "Insurance", r"insurance|all risks|third party liability|workers'? compensation",
     "Who insures what, with which limits, deductibles and proof before starting?"),
    ("indemnity", "Indemnity", r"indemnif|hold harmless|indemnit",
     "Does the indemnity extend to the other party's own fault, and is it capped?"),
    ("liability", "Limit of liability", r"limit(?:ation)? of liability|aggregate liability|total liability|consequential loss|indirect loss|liability .{0,40}shall not exceed",
     "What is the overall cap and what sits outside it?"),
    ("ground", "Site and ground conditions", r"unforesee\w+|differing site conditions|concealed .{0,20}conditions|subsurface|survey information|ground conditions|physical conditions|site data|site possession|access to (?:the )?site",
     "Who carries unknown ground and utility risk, and what site data may be relied on?"),
    ("force", "Exceptional events", r"force majeure|exceptional event|act of god|beyond the (?:reasonable )?control",
     "Which events qualify, what relief follows and when can either party leave?"),
    ("change_law", "Change in law and permits", r"change in (?:the )?laws?|changes? in legislation|permits? and (?:approvals|licen[cs]es)|building permit",
     "Who obtains each permit, and who pays when the law changes?"),
    ("subcontract", "Subcontracting and assignment", r"sub-?contracting|sub-?contract (?:any|all|the whole|part|portions?)|(?:approved|proposed|nominated) sub-?contractors?|assign(?:ment)? .{0,40}(?:consent|contract)",
     "Which consents and flow-down terms are required?"),
    ("quality", "Defects and warranty", r"defects? (?:liability|notification|correction)|warrant(?:y|ies)|making good|decennial|latent defects?",
     "When does each period start, and what longer liability does the law impose?"),
    ("suspension", "Suspension", r"suspen(?:d|sion)",
     "Who may suspend, with what notice, and who pays for the standstill?"),
    ("termination", "Termination", r"terminat(?:e|ion)",
     "What are the grounds, cure periods and payment on termination?"),
    ("safety", "Health, safety and environment", r"health and safety|safety (?:plan|officer|requirements)|environmental (?:protection|management|requirements)",
     "Who controls the site and holds each statutory safety duty?"),
    ("records", "Records, data and confidentiality", r"confidential|intellectual property|copyright|audit rights?|records? .{0,40}(?:retain|maintain|inspect)|\bBIM\b|common data environment",
     "Who owns the documents and models, and what may be shared with software providers?"),
)
CUES = (
    ("Short notice period", lambda t, k: "notice" in k and shortest(t) and shortest(t) <= 14,
     "Put this period in the project calendar and confirm the trigger, method and addressee."),
    ("Right lost if notice is late", lambda t, k: "notice" in k and re.search(r"notice|notif", t) and re.search(r"condition precedent|time[- ]barred|waive|(?:not be|no) entitle", t),
     "Ask counsel whether the bar is enforceable under the governing law."),
    ("Payment depends on another party", lambda t, k: "conditional" in k,
     "Ask counsel whether statute limits conditional payment here."),
    ("No remedy for delay", lambda t, k: re.search(r"(?:no|not be entitled to) .{0,40}(?:damages|compensation|additional (?:cost|payment)|costs?) .{0,60}delay|sole (?:and exclusive )?remedy .{0,60}(?:extension|delay)", t),
     "Price the delay risk or negotiate cost recovery for the other party's delay."),
    ("Uncapped or absolute wording", lambda t, k: re.search(r"any and all|howsoever (?:caused|arising)|unlimited liability|without (?:any )?limit", t),
     "Check insurance cover and seek a cap or a fault-based limit."),
    ("Fitness for purpose duty", lambda t, k: re.search(r"fit(?:ness)? for (?:its |the |their )?(?:intended )?purpose", t),
     "Check whether professional indemnity insurance covers this duty."),
    ("Termination without cause", lambda t, k: re.search(r"terminat\w+ .{0,80}(?:convenience|at any time|without cause|for any reason)", t),
     "Confirm payment for demobilisation, committed orders and lost overhead."),
    ("Unpaid suspension or acceleration", lambda t, k: re.search(r"(?:suspen|accelerat)\w+ .{0,100}(?:without (?:any )?(?:compensation|additional|extra)|at (?:the )?(?:sub)?contractor'?s (?:own )?(?:cost|expense))", t),
     "Agree who pays and when a long suspension allows termination."),
    ("Site data at contractor's risk", lambda t, k: re.search(r"(?:no|not) .{0,30}(?:warrant|responsib|liab)\w* .{0,80}(?:accuracy|site data|ground|subsurface|information)|deemed to have .{0,60}(?:inspected|satisfied)", t),
     "Request the data, state a baseline and price or qualify the remaining risk."),
    ("Blank or unfinished term", lambda t, k: re.search(r"_{4,}|\[(?:insert|tbc|tbd|to be|amount|date|name|x+)\b|\btb[cd]\b", t),
     "Complete the term before signature."),
)
NUMBERS = dict(zip("one two three four five six seven eight nine ten eleven twelve fourteen fifteen twenty twenty-one twenty-eight thirty".split(),
                   (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 20, 21, 28, 30)))
PERIOD = re.compile(r"\b(\d{1,3}|" + "|".join(sorted(NUMBERS, key=len, reverse=True)) + r")\)?(?: \(\d{1,3}\))? (?:calendar |working |business )?(day|week|month|year)s?\b")
PERCENT = re.compile(r"\b\d{1,3}(?:\.\d+)? ?(?:%|per ?cent)")
MONEY = re.compile(r"\b(?:USD|SAR|AED|QAR|BDT|INR|GBP|EUR|US\$|\$|£|€) ?\d[\d,]*(?:\.\d+)?")
LAW = re.compile(r"(?:governed by|laws? of|governing law (?:is|shall be)) (?:and (?:construed|interpreted) in accordance with )?(?:the )?(?:laws? of )?(?:the )?([A-Z][\w'-]*(?: (?:of|and|the)? ?[A-Z][\w'-]*){0,4})")
FORMS = (("FIDIC", r"\bFIDIC\b"), ("NEC", r"\bNEC ?[34]\b"), ("JCT", r"\bJCT\b"), ("AIA", r"\bAIA (?:Document )?[A-G]\d{3}"),
         ("ConsensusDocs", r"ConsensusDocs"), ("EJCDC", r"\bEJCDC\b"), ("CCDC", r"\bCCDC\b"), ("AS 4000", r"\bAS ?4(?:000|902)\b"))
RULES = [(k, n, re.compile(p, re.I | re.S), q) for k, n, p, q in TOPICS]


def shortest(text):
    found = [n * {"day": 1, "week": 7, "month": 30, "year": 365}[unit]
             for value, unit in PERIOD.findall(text) for n in [int(value) if value.isdigit() else NUMBERS[value]]]
    return min(found) if found else None


def statements(text):
    """Split into clause-sized statements and keep the clause number when it is printed."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n(?!\s*(?:(?:clause|article|section) )?\d{1,3}(?:\.\d{1,3})*[.)]?\s+[A-Z])", " ", text, flags=re.I)
    clause = ""
    for block in text.split("\n"):
        head = re.match(r"\s*(?:(?:clause|article|section) )?(\d{1,3}(?:\.\d{1,3})*)[.)]?\s+(?=[A-Z])", block, re.I)
        clause = head[1] if head else clause
        for part in re.split(r"(?<=[.;])\s+(?=[A-Z(])", block[head.end():] if head else block):
            if len(part.strip()) > 12:
                yield clause, part.strip()


def screen(passages):
    """passages: (file, place, text). Return located topics, cues and open questions."""
    found, cues, laws, forms, total = {}, [], [], set(), 0
    for file, place, text in passages:
        forms |= {name for name, rule in FORMS if re.search(rule, text)}
        for clause, line in statements(text):
            total += 1
            keys = {k for k, _, rule, _ in RULES if rule.search(line)}
            low = line.lower()
            ref = dict(file=file, place=place, clause=clause, text=line[:300],
                       values=[" ".join(m.group(0).split()) for m in PERIOD.finditer(low)][:4]
                       + PERCENT.findall(line)[:3] + MONEY.findall(line)[:3])
            for k in keys:
                found.setdefault(k, []).append(ref)
            for name, rule, action in CUES:
                if rule(low, keys):
                    cues.append(dict(cue=name, action=action, **ref))
            if "law" in keys:
                laws += [m.strip() for m in LAW.findall(line)]
    topics = [dict(key=k, topic=n, question=q, found=bool(found.get(k)), refs=found.get(k, [])[:6]) for k, n, _, q in RULES]
    return dict(topics=topics, cues=cues, governing_law=list(dict.fromkeys(laws)), forms=sorted(forms),
                statements=total, contract_like=sum(t["found"] for t in topics) >= 6)


def read(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            for n, page in enumerate(pdf.pages, 1):
                yield path.name, f"Page {n}", page.extract_text() or ""
                page.close()
    elif ext == ".docx":
        from docx import Document
        yield path.name, "Document", "\n".join(p.text for p in Document(path).paragraphs)
    elif ext in (".txt", ".md"):
        yield path.name, "Document", path.read_text(encoding="utf-8-sig")
    else:
        raise ValueError("Supply a contract as PDF, DOCX, TXT or MD.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", nargs="+", type=Path)
    parser.add_argument("--law", default="", help="Governing law confirmed by the user, for example 'Saudi Arabia'")
    parser.add_argument("--form", default="", help="Contract form and edition confirmed by the user")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        result = screen([p for path in args.contract for p in read(path)])
    except (OSError, ValueError) as error:
        parser.error(str(error))
    result["confirmed"] = dict(governing_law=args.law or "Ask the user", contract_form=args.form or "Ask the user")
    result["limit"] = "Located wording only. Not legal advice. A qualified contract professional confirms meaning and deadlines."
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
