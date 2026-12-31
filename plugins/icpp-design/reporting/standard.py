"""The same reporting policy is distributed with each ICPP plugin."""
VERSION = "ICPP-1"
RUBRIC = {
    "checked": (3, "Reproducible register check"),
    "conditional": (2, "Calculation with a stated assumption"),
    "cited": (2, "Cited interpretation, awaiting review"),
    "location": (2, "Text location only"),
    "visual": (1, "Unverified visual observation"),
    "scenario": (1, "Provisional assumption"),
    "blocked": (0, "Insufficient or conflicting evidence"),
}
CHECKS = {
    "decision-review": ("lead","Open status and due date compared with the cut-off.","Decision log and response"),
    "revision-check": ("design","Held and authorised labels and issue purpose compared.","Controlled issue register"),
    "cost-forecast": ("commercial","Arithmetic uses the supplied budget, changes and forecast inputs.","Approved cost report and change log"),
    "critical-path": ("controls","Timing calculated from the recorded durations and dependencies.","Approved calendar, logic, constraints and resources"),
    "field-queue": ("field","Status, due date and closure reference checked against the register.","Response or inspection evidence"),
    "handover-gaps": ("handover","Acceptance status and reference checked for this deliverable.","Signed acceptance and supporting file"),
}
DEADLINES = {"decision-review","field-queue"}
FIELDS = ("id","status","node","detail","confidence","reason","eid","mark","assumption",
          "impact","verify_with","owner","action","skill","origin","kind","role")
NONE = "None used"


def rating(kind, reason, verify_with, assumption=NONE, impact="Not applicable"):
    return dict(kind=kind,confidence=RUBRIC[kind][0],reason=reason,assumption=assumption,
                impact=impact,verify_with=verify_with)


def checked(skill):
    _, reason, need = CHECKS[skill]
    if skill == "critical-path":
        return rating("conditional", reason, need,
                      "Calendar days, finish-to-start, zero lag and no resource levelling.",
                      "A different calendar or constraint can change the finish date, path and float.")
    return rating("checked",reason,need)


def visual(mark):
    if mark and mark["method"]=="PDF text" and mark["kind"]=="Record":
        return rating("location","A record identifier occurs at this PDF location.","Original sheet and issue register")
    if mark and mark["method"]=="PDF text" and mark["kind"] in ("Title block","Open note"):
        return rating("location","The quoted text occurs at this PDF location.","Original sheet and issue register")
    if mark:
        return rating("visual","A visual cue or label requires confirmation. It establishes no site condition.",
                      "Original image and a competent person's inspection")
    return rating("blocked","No dependable visual conclusion.","An on-site inspection and clearer evidence")


def validate(item):
    if any(key not in item for key in FIELDS):
        raise ValueError("Incomplete review fields.")
    kind=item.get("kind")
    if kind not in RUBRIC or type(item.get("confidence")) is not int or item["confidence"]!=RUBRIC[kind][0]:
        raise ValueError("Evidence confidence does not match the review method.")
    if any(not str(item[k] or "").strip() for k in FIELDS if k not in {"confidence","mark"}):
        raise ValueError("A required review value is missing.")
    if kind in ("conditional","scenario"):
        if item["assumption"]==NONE or item["impact"]=="Not applicable":
            raise ValueError("State the assumption, impact and verification needed.")
    elif item["assumption"]!=NONE:
        raise ValueError("A stated assumption requires a conditional or scenario rating.")
    if kind in ("checked","conditional"):
        expected = checked(item["skill"])
        if item["origin"]!="local" or any(item[k]!=v for k,v in expected.items()):
            raise ValueError("Only a register calculation can receive this rating.")
    if kind in ("scenario","cited") and item["origin"] not in ("human","model"):
        raise ValueError("Record the author's role for a guided draft.")


def decorate(result, rows, skill, day):
    lookup={r["id"]:i for i,r in enumerate(rows,1)}
    role=CHECKS[skill][0]
    for i,row in enumerate(result["items"],1):
        status=("Zero float" if role=="controls" else "Review") if row["flag"] else "Info"
        action="Verify with the responsible person." if row["flag"] else "Retain the reference."
        item=dict(id=f"F{i:04d}",node=row["id"],eid=f"E{lookup[row['id']]:04d}",
                  detail=row["detail"],owner=row["owner"],role=role,status=status,skill=skill,
                  mark="",origin="local",action=action,**checked(skill))
        validate(item)
        row["finding"]=item
    result.update(standard=VERSION, tools=register_tools(role), **checked(skill))

def register_tools(role):
    import platform
    modules = {"csv":"Read register records","datetime":"Validate the cut-off date"}
    if role=="controls":
        modules["graphlib"]="Validate the activity dependency graph"
    if role=="commercial":
        modules["decimal"]="Reconcile cost amounts"
    version=platform.python_version()
    return {"Python":[version,"Run the local check"],
            **{k:[version,v] for k,v in modules.items()}}


def tool_plan(data):
    from pathlib import Path
    tools={"Python":"Run the local review","hashlib":"Fingerprint input files",
           "zipfile":"Package the Excel workbook","xml.etree":"Write the report worksheets"}
    for role in data["reviews"]:
        for name,(_,task) in register_tools(role).items():
            tools.setdefault(name,task)
    sources={Path(e["file"]).suffix.lower() for e in data["evidence"]}
    for suffix, name, action in [
        (".csv","csv","Read delimited records"),(".docx","python-docx","Read paragraphs and tables"),
        (".xlsx","openpyxl","Read register sheets"),(".pdf","pdfplumber","Read drawing pages and text"),
        (".txt","pathlib","Read text lines"),(".md","pathlib","Read text lines")]:
        if suffix in sources:
            tools.setdefault(name,action)
    active=[]
    if data["evidence"] and data["model"]!="Single register only":
        active.append("retrieval")
    if data.get("images"):
        active.append("image features")
        tools["Pillow"]="Decode and orient page images"
        if data["pages"]:
            tools["reportlab"]="Write marked copies"
        modes={i["reading"] for i in data["images"]}
        if "OCR" in modes or "Incomplete OCR" in modes:
            tools["Tesseract"]="Incomplete OCR. See Gaps." if "Incomplete OCR" in modes else "Read image text"
    if active:
        tools["numpy"]="Numeric processing for "+" and ".join(active)
        tools["scipy"]="Scientific computing for "+" and ".join(active)
    return tools


def report_tools(data):
    from importlib.metadata import version, PackageNotFoundError
    import platform
    import shutil
    import subprocess
    builtins={"Python","csv","datetime","decimal","graphlib","hashlib","zipfile","xml.etree","pathlib"}
    result={}
    for name,action in tool_plan(data).items():
        if name in builtins:
            value=platform.python_version()
        elif name=="Tesseract":
            exe=shutil.which("tesseract")
            value="Unavailable"
            if exe:
                try:
                    status=subprocess.run([exe,"--version"],capture_output=True,text=True,timeout=5)
                    value=status.stdout.splitlines()[0][:60] if status.stdout else "Version unavailable"
                except (OSError,subprocess.TimeoutExpired,UnicodeError):
                    value="Version unavailable"
        else:
            try:
                value=version(name)
            except PackageNotFoundError:
                value="Version unavailable"
        result[name]=[value,action]
    return result


def audit_tools(data):
    tools=data.get("tools",{})
    if not isinstance(tools,dict) or set(tools)!=set(tool_plan(data)):
        raise ValueError("Missing or unexpected tool record.")
    for name,task in tool_plan(data).items():
        item=tools[name]
        if (not isinstance(item,list) or len(item)!=2 or item[1]!=task or
                not isinstance(item[0],str) or not item[0].strip()):
            raise ValueError("Incomplete tool record for "+name)
    for role,result in data["reviews"].items():
        if set(result.get("tools",{}))!=set(register_tools(role)):
            raise ValueError("Missing register tool record.")
