"""Build the all-in-one installation from explicitly selected files."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

if __package__:
    from .package import ROOT, PATTERNS
else:
    from package import ROOT, PATTERNS


def encode(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()


def build_studio(dest):
    blobs = {}
    def add(path, name=None):
        p = ROOT / path
        if p.resolve()!=p or not p.is_file():
            raise ValueError("Missing or linked component "+str(p))
        key = name or p.relative_to(ROOT).as_posix()
        if key in blobs:
            raise ValueError("Duplicate "+key)
        blobs[key] = p.read_bytes()
        if key.endswith(".cmd"):
            blobs[key] = blobs[key].replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")

    add("tools/evidence.py","evidence.py")
    add("tools/search.py","search.py")
    add("studio/sheets.py","sheets.py")
    add("studio/clauses.py","clauses.py")
    add("studio/rates.py","rates.py")
    add("studio/programme.py","programme.py")
    add("studio/health.py","health.py")
    for path in ("LICENSE","OUTPUT.md","STANDARDS.md","TRADES.md","PRIVACY.md","GLOSSARY.md","NOTICE.md","AGENTS.md","CLAUDE.md","GEMINI.md",
                 "start.py","review.py","brief.py","icpp.py","verify.py","requirements.txt",
                 "Install-Codex.cmd","Install-Codex.command","Run-ICPP.cmd","Run-ICPP.command","studio/report.xlsx","studio/view.html","assets/report.css",
                 "docs/workflows.csv","docs/studio.md","docs/origins.md","docs/crosswalk.csv",
                 "docs/sources.csv","templates/records.csv","templates/competencies.csv",
                 ".gemini/commands/icpp.toml",".opencode/commands/icpp.md"):
        add(path)
    blobs["docs/origins.md"]=blobs["docs/origins.md"].replace(b"../plugins/icpp-lead/skills/",b"../skills/")
    for glob in ("studio/*.py",".opencode/agents/icpp-*.md","templates/studio/*.csv"):
        for p in ROOT.glob(glob):
            add(p)
    for name in ("activities.csv","costs.csv","field.csv","decisions.csv","drawings.csv",
                 "handover.csv","links.csv","Safety-sign.png","Corridor-C.pdf"):
        add("examples/cedar-quay/"+name)
    lead = ROOT/"plugins/icpp-lead"
    add("assets/logo.png","assets/icon.png")
    add("assets/logo-dark.png","assets/icon-dark.png")
    for folder in sorted((ROOT/"plugins").glob("icpp-*")):
        for pattern in PATTERNS:
            for f in folder.glob(pattern):
                add(f,f.relative_to(folder).as_posix())
    if sum(n.endswith("/SKILL.md") for n in blobs)!=85:
        raise ValueError("Check the skill catalogue.")
    guide = blobs["AGENTS.md"].decode().replace("plugins/<plugin>/skills/","skills/")
    guide = guide.replace("python review.py", "python start.py")
    guide += """
Use the installed plugin directory as the base for scripts and the user's working directory for results.
When given attachments, run start.py with the request, --as-of YYYY-MM-DD and --files followed by the selected files.
For an image-only review use the current review date and say so. Never silently assume a baseline or a deadline.
Use --prepare once only when packages are missing and the host permits installing dependencies.
Do the file preparation, execution and validation yourself. Return the artifacts, without asking users to run commands.
"""
    blobs["AGENTS.md"]=guide.encode()
    for path in list(blobs):
        if path.endswith("/SKILL.md"):
            body=blobs[path].decode()
            if path=="skills/route-work/SKILL.md":
                lines=body.splitlines()
                lines[2]='description: "Route one-word construction requests such as safety, cost, drawings, rfi, delay, handover or all. Run ICPP on attached files, compile Excel and mark PDF review copies."'
                body="\n".join(lines)+"\n"
            blobs[path]=(body+"\nRead ../../AGENTS.md for the combined review. Resolve ../../start.py relative to this skill, then execute the absolute path from the user workspace. Use only the selected files.\n").encode()
    for path in list(blobs):
        if path.startswith(".opencode/agents/"):
            import re
            blobs[path]=re.sub(rb"plugins/icpp-\w+/skills",b"skills",blobs[path])
    quick=(ROOT/"docs/install.md").read_text("utf-8").split("## Individual plugins")[0]
    quick=quick.replace("[ICPP-Studio.zip](ICPP-Studio.zip)", "ICPP-Studio.zip").replace("[ICPP-ChatGPT-Plugin.zip](ICPP-ChatGPT-Plugin.zip)", "ICPP-ChatGPT-Plugin.zip").replace("[ICPP-Claude-Plugin.zip](ICPP-Claude-Plugin.zip)", "ICPP-Claude-Plugin.zip").replace("(studio.md)", "(docs/studio.md)")
    blobs["README.md"]=quick.encode()+blobs["docs/studio.md"]
    desc="Construction project management in one plugin: 85 standards-based workflows for safety, drawings, RFIs, cost, schedule and handover. Attach records, confirm your codes and standards, get draft Excel and marked copies."
    for name in ("plugin.json",".codex-plugin/plugin.json",".claude-plugin/plugin.json"):
        obj=json.loads((lead/name).read_text("utf-8"))
        obj.update(name="icpp-studio",description=desc,keywords=["construction","construction-project-management","icpp","safety","rfi","drawing-review","excel","csi-masterformat","cost-estimating","scheduling"])
        ui = obj.get("interface") or obj.get("extensions",{}).get("com.openai",{}).get("interface")
        if ui:
            ui.update(displayName="ICPP Studio",shortDescription="Construction project review",
                      longDescription=desc+" General-purpose plugin by Wahid Billah. Contact the maintainer for custom workflows.",
                      defaultPrompt=["Run the full Cedar Quay demo.","Safety","Check my drawing revisions."],
                      capabilities=["Runs 85 construction project management workflows from one install",
                                    "Asks for the governing codes and standards before every review",
                                    "Reads CSV, Excel, Word, PDF and image records with local Python",
                                    "Ranks open items by their impact on the critical path",
                                    "Returns an evidence-scored Excel report and marked PDF copies"],
                      logoDark="./assets/icon-dark.png",composerIconDark="./assets/icon-dark.png",
                      brandColor="#9a6700",brandColorDark="#ffcb2b")
        blobs[name]=encode(obj)
    blobs["gemini-extension.json"]=encode({"name":"icpp-studio","version":obj["version"],"contextFileName":"GEMINI.md"})
    blobs["commands/icpp.toml"]=blobs[".gemini/commands/icpp.toml"]
    blobs[".agents/plugins/marketplace.json"]=encode({"name":"icpp-local","plugins":[{
        "name":"icpp-studio","source":{"source":"local","path":"./"},
        "category":"Productivity","policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"}}]})
    blobs[".claude-plugin/marketplace.json"]=encode({"name":"icpp-local","owner":{"name":"Wahid Billah"},
        "metadata":{"description":"ICPP Studio: standards-based construction project management workflows."},
        "plugins":[{"name":"icpp-studio","source":"./","description":desc}]})
    if (ROOT/"START-HERE.html").is_file():
        add("START-HERE.html")
        for name in ("ICPP-Review.xlsx","ICPP-Markups.pdf","ICPP-Brief.md","brief.json","manifest.json","review.json","Explore.html"):
            add("examples/review/"+name)
    blobs["SHA256SUMS"]="".join(f"{sha256(data).hexdigest()}  {key}\n" for key,data in sorted(blobs.items())).encode()
    dest.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(dest,"w") as z:
        for key,data in sorted(blobs.items()):
            info=ZipInfo(key)
            info.create_system=3
            info.external_attr=(0o100755 if key.endswith(".command") else 0o100644)<<16
            z.writestr(info,data,compress_type=ZIP_DEFLATED)
    return len(blobs)


if __name__=="__main__":
    target=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"dist/ICPP-Studio.zip"
    print(build_studio(target),"components in",target)
