from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from icpp import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import directory_edition  # noqa: E402

ALLOWED = {".md", ".json", ".png", ""}


class DirectoryEditionTests(unittest.TestCase):
    def test_edition_is_current(self):
        with TemporaryDirectory() as temp, mock.patch.object(directory_edition, "OUT", Path(temp) / "directory"):
            directory_edition.build()
            fresh = {p.relative_to(Path(temp)).as_posix(): p.read_bytes() for p in Path(temp).rglob("*") if p.is_file()}
        shipped = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in (ROOT / "directory").rglob("*") if p.is_file()}
        self.assertEqual(fresh, shipped)

    def test_only_instructions_and_icons(self):
        plugins = sorted((ROOT / "directory").iterdir())
        self.assertEqual(len(plugins), 6)
        skills = 0
        for plugin in plugins:
            for path in plugin.rglob("*"):
                if path.is_file():
                    self.assertIn(path.suffix, ALLOWED, path)
                    self.assertNotIn(path.name.upper(), {"AGENTS.MD", "CLAUDE.MD"})
            self.assertTrue((plugin / ".claude-plugin/icon.png").is_file())
            self.assertGreaterEqual(len(re.findall(r"\w+", (plugin / "README.md").read_text(encoding="utf-8"))), 40)
            for skill in plugin.glob("skills/*/SKILL.md"):
                skills += 1
                text = skill.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"\.py\b|scripts/|examples/")
                self.assertIn("## Standards", text)
                self.assertIn("## Tools", text)
        self.assertEqual(skills, 84)
