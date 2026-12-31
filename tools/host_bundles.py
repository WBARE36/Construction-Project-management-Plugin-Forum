"""Build the platform-specific uploads from ICPP-Studio.zip and check them against each platform's rules.

docs/ICPP-Claude-Plugin.zip   Claude: upload in the Claude app, or use for review of the combined plugin
docs/ICPP-ChatGPT-Plugin.zip  OpenAI: Upload plugin on the OpenAI Platform plugins page
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "docs/ICPP-Studio.zip"
OTHER_HOSTS = (".gemini/", "gemini-extension.json", "GEMINI.md", "commands/", ".opencode/")
DROP = {
    "claude": OTHER_HOSTS + (".codex-plugin/", ".agents/", "Install-Codex.cmd", "Install-Codex.command", "CLAUDE.md"),
    "chatgpt": OTHER_HOSTS + (".claude-plugin/", "CLAUDE.md"),
}
NAMES = {"claude": "ICPP-Claude-Plugin.zip", "chatgpt": "ICPP-ChatGPT-Plugin.zip"}


def build(host, target=None):
    target = Path(target or ROOT / "docs" / NAMES[host])
    with ZipFile(STUDIO) as source:
        blobs = {n: source.read(n) for n in source.namelist()
                 if not n.endswith("/") and n != "SHA256SUMS" and not n.startswith(DROP[host])}
    blobs["SHA256SUMS"] = "".join(f"{sha256(b).hexdigest()}  {n}\n" for n, b in sorted(blobs.items())).encode()
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w") as z:
        for name, data in sorted(blobs.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith(".command") else 0o100644) << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED)
    return target


def size(data):
    """Width and height of a PNG or SVG, using the standard library only."""
    import struct
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    box = re.search(rb'viewBox="\s*[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)', data[:2000])
    return (float(box[1]), float(box[2])) if box else (0, 0)


def icon_ok(z, ref):
    name = ref.removeprefix("./")
    if name not in z.namelist():
        return f"missing icon {ref}"
    data = z.read(name)
    if len(data) > 5 * 1024 * 1024:
        return f"icon over 5 MiB {ref}"
    w, h = size(data)
    if w != h or w < 48 or w > 4096:
        return f"icon must be square, 48 to 4096 px: {ref}"
    return None


def check_openai(path):
    """Rules from developers.openai.com/plugins/deploy/submission (checked 31 December 2026)."""
    problems = []
    with ZipFile(path) as z:
        names = z.namelist()
        m = json.loads(z.read("plugin.json"))
        ui = m.get("extensions", {}).get("com.openai", {}).get("interface", {})
        need = lambda ok, msg: ok or problems.append(msg)
        need("$schema" in m, "plugin.json needs $schema")
        need(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m.get("name", "")) and len(m["name"]) <= 64, "invalid name")
        need(re.fullmatch(r"\d+\.\d+\.\d+", m.get("version", "")), "version must be semantic")
        need(m.get("description") and len(m["description"]) <= 4000, "description missing or too long")
        need(m.get("author", {}).get("name"), "author.name required")
        need(len(m.get("keywords", [])) <= 25, "at most 25 keywords")
        for key, limit in (("displayName", 30), ("shortDescription", 30), ("longDescription", 4000), ("developerName", 80)):
            need(ui.get(key) and len(ui[key]) <= limit, f"interface.{key} missing or over {limit} characters")
        need(ui.get("category"), "interface.category required")
        caps = ui.get("capabilities")
        need(isinstance(caps, list) and len(caps) <= 20 and all(len(c) <= 120 for c in caps), "interface.capabilities invalid")
        prompts = ui.get("defaultPrompt", [])
        prompts = [prompts] if isinstance(prompts, str) else prompts
        need(len(prompts) <= 3 and len(set(prompts)) == len(prompts) and all(len(p) <= 128 for p in prompts), "defaultPrompt invalid")
        for key in ("logo", "composerIcon", "logoDark", "composerIconDark"):
            if key in ui or key in ("logo", "composerIcon"):
                err = icon_ok(z, ui.get(key, ""))
                need(err is None, f"{key}: {err}")
        need(not any(n.endswith(".app.json") or n.startswith("apps/") or "/hooks/" in n or n.startswith("hooks/") for n in names),
             "apps and lifecycle hooks cannot be submitted")
        skills = [n for n in names if re.fullmatch(r"skills/[^/]+/SKILL\.md", n)]
        need(skills, "no skills found")
        for n in skills:
            head = z.read(n).decode("utf-8").split("---")[1]
            need(re.search(r"^name: [a-z0-9-]+$", head, re.M) and re.search(r"^description: .+$", head, re.M), f"bad header in {n}")
    return problems


if __name__ == "__main__":
    for host in sys.argv[1:] or NAMES:
        out = build(host)
        issues = check_openai(out) if host == "chatgpt" else []
        print(out.name, "OK" if not issues else "; ".join(issues))
