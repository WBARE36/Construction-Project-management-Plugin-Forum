import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from icpp import ROOT, PLUGINS, DEMO
from tools.package import package


def load_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_csv(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class DistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dirs = sorted((ROOT / "plugins").glob("icpp-*"))
        cls.skills = list((ROOT / "plugins").glob("*/skills/*/SKILL.md"))
        cls.names = {p.parent.name for p in cls.skills}
        cls.workflows = load_csv("docs/workflows.csv")

    def test_marketplaces(self):
        a = load_json(".agents/plugins/marketplace.json")
        b = load_json(".claude-plugin/marketplace.json")
        self.assertEqual(a["name"], b["name"])
        self.assertEqual(len(self.dirs), 6)
        for marketplace in (a, b):
            self.assertEqual(len(marketplace["plugins"]), 6)
            self.assertEqual({r["name"] for r in marketplace["plugins"]}, {p.name for p in self.dirs})
            for item in marketplace["plugins"]:
                ref = item["source"]
                if isinstance(ref, dict):
                    self.assertEqual(ref["source"], "local")
                    ref = ref["path"]
                self.assertEqual(ref, "./plugins/" + item["name"])

    def test_manifests(self):
        for folder in self.dirs:
            manifest = load_json(folder / "plugin.json")
            self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
            self.assertEqual(manifest["name"], folder.name)
            self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
            ui = manifest["extensions"]["com.openai"]["interface"]
            self.assertLessEqual(len(ui["shortDescription"]), 30)
            for field in ["logo", "composerIcon"]:
                self.assertTrue((folder / ui[field]).is_file())
            for host in ("codex", "claude"):
                alt = load_json(folder / f".{host}-plugin/plugin.json")
                for key in ["name", "description", "version", "license", "author"]:
                    self.assertEqual(alt[key], manifest[key])
                if host == "codex":
                    self.assertEqual(alt["interface"], ui)

    def test_skill_files(self):
        self.assertEqual(len(self.names), 85)
        self.assertEqual(len(self.names), len(self.skills))
        self.assertEqual(self.names, {r["skill"] for r in self.workflows})
        for file in self.skills:
            lines = file.read_text(encoding="utf-8").splitlines()
            self.assertEqual((lines[0], lines[3]), ("---", "---"))
            self.assertEqual(lines[1], "name: " + file.parent.name)
            self.assertRegex(file.parent.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(file.parent.name), 64)
            description = json.loads(lines[2].removeprefix("description: "))
            self.assertTrue(30 <= len(description) <= 1024)
            self.assertIn("## Deliverable", lines)

    def test_reference_scope(self):
        sources = load_csv("docs/sources.csv")
        self.assertEqual(len(sources), 223)
        self.assertEqual(len({r["url"] for r in sources}), 223)
        refs = {r["id"] for r in sources}
        crosswalk = load_csv("docs/crosswalk.csv")
        self.assertEqual(len(crosswalk), 76)
        self.assertEqual(len({r["skill"] for r in crosswalk}), 76)
        self.assertTrue({r["skill"] for r in crosswalk} <= self.names)
        for path, size in [("templates/records.csv", 156), ("templates/competencies.csv", 36)]:
            rows = load_csv(path)
            self.assertEqual(len({r["id"] for r in rows}), size)
            for row in rows:
                self.assertTrue(set(row["source_ids"].split()) <= refs, row["id"])
        self.assertEqual(len(list((ROOT / "templates/logs").glob("*.csv"))), 22)

    def test_record_coverage(self):
        records = load_csv("templates/records.csv")
        self.assertEqual(len({row["stage"] for row in records}), 12)
        links = {(r["id"], path) for r in records for path in r["workflows"].split()}
        expected = {(record, row["plugin"].removeprefix("icpp-") + "/" + row["skill"])
                    for row in self.workflows for record in row["records"].split()}
        self.assertEqual(links, expected)
        self.assertTrue(all(r["workflows"] for r in records))

    def test_local_links(self):
        for path in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if link.startswith(("https://", "#", "mailto:")):
                    continue
                target = (path.parent / link.split("#")[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), (path, link))
                if path in self.skills:
                    self.assertTrue(target.is_relative_to(path.parent), link)

    def test_standalone_tools(self):
        adapters = set()
        for key, (name, filename) in PLUGINS.items():
            path = ROOT / "plugins" / f"icpp-{key}" / "skills" / name
            adapters.add((path / "scripts/runner.py").read_bytes())
            self.assertEqual((path / "examples" / filename).read_bytes(), (DEMO / filename).read_bytes())
        self.assertEqual(len(adapters), 1)

    def test_release(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(package(root / "a"), package(root / "b"))
            archives = list((root / "a").glob("*.zip"))
            self.assertEqual(len(archives), 6)
            for filename in archives:
                with ZipFile(filename) as archive:
                    names = archive.namelist()
                    roots = {Path(s).parts[0] for s in names}
                    self.assertEqual(len(roots), 1)
                    name = roots.pop()
                    self.assertIn(f"{name}/plugin.json", names)
                    self.assertFalse(any("marketplace.json" in s or ".." in Path(s).parts for s in names))
                    self.assertEqual(len([s for s in names if s.endswith("SKILL.md")]),
                                     len(list((ROOT / "plugins" / name).glob("skills/*/SKILL.md"))))
                    archive.extractall(root / "extracted")
                folder = root / "extracted" / name
                script, = folder.glob("skills/*/scripts/check.py")
                sample, = folder.glob("skills/*/examples/*.csv")
                result = subprocess.check_output([sys.executable, "-B", str(script), str(sample),
                                                  "--as-of", "2026-06-15"], cwd=root)
                self.assertTrue(json.loads(result)["count"])


if __name__ == "__main__":
    unittest.main()


class StandardsAndMapTests(unittest.TestCase):
    def test_every_skill_has_standards_gate(self):
        skills = list((ROOT / "plugins").glob("*/skills/*/SKILL.md"))
        self.assertEqual(len(skills), 85)
        for path in skills:
            text = path.read_text(encoding="utf-8")
            self.assertIn("## Standards", text, path)
            self.assertIn("STANDARDS.md", text, path)
            self.assertLess(text.index("## Standards"), text.index("## Required report"), path)

    def test_trades_cover_every_division_and_real_workflows(self):
        import re as _re
        text = (ROOT / "TRADES.md").read_text(encoding="utf-8")
        found = _re.findall(r"^\| (\d\d) ", text, _re.M)
        expected = ["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14",
                    "21", "22", "23", "25", "26", "27", "28", "31", "32", "33", "34", "35",
                    "40", "41", "42", "43", "44", "45", "46", "48"]
        self.assertEqual(found, expected)
        names = {p.parent.name for p in (ROOT / "plugins").glob("*/skills/*/SKILL.md")}
        for line in text.splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) == 6 and _re.match(r"\d\d ", cells[0]):
                for name in cells[5].split(","):
                    self.assertIn(name.strip(), names, line)

    def test_workflow_map_is_current_and_complete(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import workflow_map
        stages, items = workflow_map.build()
        self.assertEqual(len({i["skill"] for i in items}), 85)
        self.assertTrue(all(i["stages"] for i in items))
        self.assertEqual((ROOT / "docs/WORKFLOWS.md").read_text(encoding="utf-8"), workflow_map.markdown(stages, items))
        self.assertEqual((ROOT / "docs/site/workflow-breakdown.svg").read_text(encoding="utf-8"), workflow_map.figure(items))
        self.assertEqual((ROOT / "docs/workflows.html").read_text(encoding="utf-8"), workflow_map.page(stages, items))
        for item in items:
            self.assertIn(f"`{item['skill']}`", (ROOT / "docs/WORKFLOWS.md").read_text(encoding="utf-8"))


class WordingTests(unittest.TestCase):
    def test_every_workflow_has_a_practice_term(self):
        terms = load_csv("docs/terms.csv")
        skills = {r["skill"] for r in load_csv("docs/workflows.csv")}
        self.assertEqual({r["skill"] for r in terms}, skills)
        for row in terms:
            for key in ("label", "term", "definition", "why"):
                self.assertTrue(row[key].strip(), (row["skill"], key))
            self.assertLessEqual(len(row["label"]), 32, row["skill"])

    def test_no_em_dashes_in_published_text(self):
        suffixes = {".md", ".html", ".svg", ".csv", ".json", ".py", ".txt", ".toml", ".cff", ".yml", ".css", ".js"}
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in suffixes and ".git" not in path.parts:
                self.assertNotIn("\u2014", path.read_text(encoding="utf-8", errors="ignore"), path)
