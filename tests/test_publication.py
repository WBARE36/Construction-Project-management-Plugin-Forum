import csv
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from icpp import ROOT
from tools.site import DOCS, check_archive, verify


def read(filename):
    return (ROOT / filename).read_text(encoding="utf-8")


def load(filename):
    return json.loads(read(filename))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.identifiers = []
        self.targets = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.identifiers.append(attributes["id"])
        for key in ("src", "href"):
            if attributes.get(key):
                self.targets.append(attributes[key])


class PublicationTests(unittest.TestCase):
    def test_ownership_and_discovery(self):
        info = load(".github/discovery.json")
        self.assertEqual(read(".github/CODEOWNERS").strip(), "* @" + info["owner"])
        self.assertIn(f"https://github.com/{info['owner']}", read("README.md"))
        self.assertIn(info["description"], read("README.md"))
        self.assertIn(info["description"], read("docs/index.html"))
        self.assertLessEqual(len(info["description"]), 350)
        topics = info["topics"]
        self.assertEqual(len(topics), len(set(topics)))
        self.assertLessEqual(len(topics), 20)
        for topic in topics:
            self.assertRegex(topic, r"^[a-z0-9-]{1,50}$")

    def test_project_and_plugin_contacts(self):
        info = load(".github/discovery.json")
        owner = "https://github.com/" + info["owner"]
        project = owner + "/" + info["name"]
        author = load(".claude-plugin/marketplace.json")["owner"]
        issue = project + "/issues/new?template=collaboration.yml"
        self.assertTrue((ROOT / ".github/ISSUE_TEMPLATE/collaboration.yml").is_file())
        pages = ["README.md", "COLLABORATE.md", "docs/index.html"]
        for plugin in (ROOT / "plugins").glob("icpp-*"):
            manifest = load(plugin / "plugin.json")
            self.assertEqual(manifest["author"], {**author, "url": owner})
            self.assertEqual(manifest["repository"], project)
            ui = manifest["extensions"]["com.openai"]["interface"]
            self.assertEqual(ui["developerName"], author["name"])
            self.assertEqual(ui["websiteURL"], project + "/blob/main/COLLABORATE.md")
            pages.extend([plugin / "README.md", plugin / "NOTICE.md"])
        for page in pages:
            body = html.unescape(read(page))
            for item in [author["name"], "mailto:" + author["email"], "scholar.google.com/citations?user=", "linkedin.com/in/"]:
                self.assertIn(item, body, page)
            if page != "README.md":
                self.assertIn(issue, body, page)

    def test_public_license_files(self):
        original = read("LICENSE")
        for filename in ["LICENSES/MIT.txt", "templates/LICENSE", "docs/LICENSE", "examples/LICENSE",
                         *ROOT.glob("plugins/*/LICENSE")]:
            self.assertEqual(original, read(filename))
        for manifest in ROOT.glob("plugins/*/plugin.json"):
            self.assertEqual(load(manifest)["license"], "MIT")

    def test_upcoming_releases(self):
        for page in ["README.md", "ROADMAP.md", "docs/index.html"]:
            body = read(page).lower()
            for term in ["quantity takeoff plugin", "full project scheduling framework", "awaiting publication"]:
                self.assertIn(term, body, page)
        downloads = list((DOCS / "downloads").glob("*.zip"))
        self.assertEqual(len(downloads), 6)
        self.assertTrue(all(item.name.startswith("icpp-") for item in downloads))

    def test_site_links(self):
        self.assertTrue((DOCS / ".nojekyll").exists())
        for filename in ["index.html", "demo.html"]:
            links = Links()
            links.feed(read(DOCS / filename))
            self.assertEqual(len(links.identifiers), len(set(links.identifiers)))
            for target in links.targets:
                if target.startswith("#"):
                    self.assertIn(target[1:], links.identifiers)
                elif not target.startswith(("https://", "mailto:")):
                    path = (DOCS / target).resolve()
                    self.assertTrue(path.is_relative_to(DOCS) and path.exists(), target)

    def test_catalogue_matches_website(self):
        page = read("docs/index.html")
        matches = re.findall(r'class="entry" data-group="(\w+)"><b>[^<]+</b><code>([^<]+)</code><p>(.*?)</p>', page)
        actual = [("icpp-" + group, skill, html.unescape(text)) for group, skill, text in matches]
        with (DOCS / "workflows.csv").open(encoding="utf-8", newline="") as stream:
            expected = [(r["plugin"], r["skill"], r["description"]) for r in csv.DictReader(stream)]
        self.assertEqual(actual, expected)

    def test_site_mirrors_and_checksums(self):
        self.assertEqual(verify(), 6)

    def test_reject_edited_archive(self):
        with TemporaryDirectory() as temp:
            a, b = Path(temp) / "a.zip", Path(temp) / "b.zip"
            for path, value in [(a, "original"), (b, "changed")]:
                with ZipFile(path, "w") as archive:
                    archive.writestr("LICENSE", value)
            with self.assertRaisesRegex(ValueError, "stale file"):
                check_archive(a, b)
            with ZipFile(b, "a") as archive:
                archive.writestr("unlisted", "")
            with self.assertRaisesRegex(ValueError, "unexpected file list"):
                check_archive(a, b)
