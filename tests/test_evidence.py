import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from icpp import ROOT


class EvidenceTests(unittest.TestCase):
    def test_each_package_runs_with_its_own_sources(self):
        readers = set()
        for package in (ROOT/"docs/downloads").glob("*.zip"):
            with self.subTest(plugin=package.name), tempfile.TemporaryDirectory() as folder:
                with ZipFile(package) as z:
                    z.extractall(folder)
                plugin, = Path(folder).iterdir()
                reader = plugin/"evidence.py"
                readers.add(reader.read_bytes())
                for instruction in plugin.glob("skills/*/SKILL.md"):
                    text = instruction.read_text(encoding="utf-8")
                    for rule in ("Run Python for every review", "../../evidence.py",
                                 "computer vision", "blocked", "Score support", "assumption"):
                        self.assertIn(rule, text)
                sample, = plugin.glob("skills/*/examples/*.csv")
                raw = subprocess.check_output([sys.executable, "-B", str(reader), str(sample)], cwd=folder)
                result = json.loads(raw)
                self.assertEqual(result["status"], "read")
                self.assertEqual(result["sha256"], hashlib.sha256(sample.read_bytes()).hexdigest())
                self.assertIn("csv", result["libraries"])
                self.assertEqual(result["evidence"][0]["location"], "Record 1")
        self.assertEqual(len(readers), 1)

    def test_missing_input_blocks_the_review(self):
        reader = ROOT/"plugins/icpp-design/evidence.py"
        with tempfile.TemporaryDirectory() as folder:
            proc = subprocess.run([sys.executable, "-B", str(reader), "unknown.pdf"], cwd=folder, capture_output=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout)["status"], "blocked")
