"""Private, offline navigator for the same evidence shown in Excel."""
import json
from pathlib import Path


def render(d, target, example=False):
    payload = {k:d[k] for k in ("project","day","run","edges","marks","findings","gaps","pages","route")}
    payload["evidence"] = [{**r,"text":r["text"][:600]} for r in d["evidence"]]
    payload["example"] = example
    serialized = json.dumps(payload,ensure_ascii=True).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    html = Path(__file__).with_name("view.html").read_text("utf-8")
    target.write_text(html.replace("/*ICPP_DATA*/null",serialized),encoding="utf-8")
