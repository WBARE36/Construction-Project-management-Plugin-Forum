"""Prepare and validate a static site in a new folder. No network or account actions."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
INFO = json.loads((ROOT/".github/discovery.json").read_text("utf-8"))
HOME = f"https://{INFO['owner'].lower()}.github.io/{INFO['name']}/"


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical=[]
        self.descriptions=[]
        self.keys=[]

    def handle_starttag(self,tag,attrs):
        r=dict(attrs)
        if tag=="link" and r.get("rel")=="canonical":
            self.canonical.append(r.get("href"))
        if tag=="meta" and r.get("name")=="description":
            self.descriptions.append(r.get("content"))
        if tag=="meta" and r.get("name")=="google-site-verification":
            self.keys.append(r.get("content"))


def export(target,site=HOME,verification=None):
    host=urlsplit(site)
    if (not re.fullmatch(r"https://[a-zA-Z0-9.-]+/",site) or not host.hostname
            or "." not in host.hostname):
        raise ValueError("Use a root HTTPS site URL ending in a slash.")
    if verification and not re.fullmatch(r"[A-Za-z0-9_-]{8,256}",verification):
        raise ValueError("Paste just the Search Console HTML verification content value.")
    target.mkdir(parents=True,exist_ok=False)
    src=ROOT/"docs"
    for name in ("site","downloads"):
        shutil.copytree(src/name,target/name)
    for name in ("ICPP-Studio.zip","ICPP-Studio.sha256","workflows.csv","sources.csv","LICENSE",".nojekyll"):
        shutil.copyfile(src/name,target/name)
    for f in [*src.glob("*.html"),src/"sitemap.xml",src/"robots.txt",src/"llms.txt"]:
        text=f.read_text("utf-8").replace(HOME,site)
        if f.name=="index.html" and verification:
            text=text.replace("</head>",f'<meta name="google-site-verification" content="{verification}">\n</head>')
        (target/f.name).write_text(text,encoding="utf-8")
    urls=[v.text for v in ET.parse(target/"sitemap.xml").findall(".//{*}loc")]
    if len(set(urls))!=len(urls) or site not in urls:
        raise ValueError("Sitemap needs unique URLs and a home page.")
    for url in urls:
        if not url.startswith(site):
            raise ValueError("Unexpected sitemap domain.")
        path=target/(url[len(site):] or "index.html")
        meta=Metadata()
        meta.feed(path.read_text("utf-8"))
        if meta.canonical != [url] or len(meta.descriptions)!=1:
            raise ValueError(f"Check canonical and description on {url}")
        if verification and url==site and meta.keys!=[verification]:
            raise ValueError("Verification tag mismatch.")
    if site+"sitemap.xml" not in (target/"robots.txt").read_text("utf-8"):
        raise ValueError("Check robots.txt.")
    return len(urls)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--site",default=HOME)
    parser.add_argument("--verification",help="Public Google verification meta tag content")
    args=parser.parse_args()
    count=export(args.output,args.site,args.verification)
    print(f"Prepared {count} canonical pages. No site or account changed.")
