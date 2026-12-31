import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from icpp import ROOT


class SearchTests(unittest.TestCase):
    def test_every_plugin_ships_python_and_local_search(self):
        downloads = sorted((ROOT / "docs/downloads").glob("icpp-*.zip"))
        self.assertEqual(len(downloads), 6)
        for package in downloads:
            with self.subTest(plugin=package.name), TemporaryDirectory() as temp:
                with ZipFile(package) as z:
                    z.extractall(temp)
                plugin, = Path(temp).iterdir()
                self.assertTrue((plugin / "search.py").is_file())
                self.assertTrue((plugin / "evidence.py").is_file())
                sample, = plugin.glob("skills/*/examples/*.csv")
                out = subprocess.check_output([sys.executable, "-B", str(plugin / "search.py"), "open late", str(sample)],
                                              cwd=temp, encoding="utf-8")
                result = json.loads(out)
                self.assertEqual(result["sources"][0]["file"], sample.name)
                for skill in plugin.glob("skills/*/SKILL.md"):
                    self.assertIn("../../search.py", skill.read_text(encoding="utf-8"))

    def test_exact_id_ranks_first(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from search import search
        result = search("what is the status of RFI-17", [ROOT / "examples/cedar-quay/field.csv"])
        self.assertTrue(result["results"][0]["text"].startswith("RFI-17"))
        self.assertIn("exact ID", result["results"][0]["why"])
