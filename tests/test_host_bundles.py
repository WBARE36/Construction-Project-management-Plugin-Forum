from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from icpp import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import host_bundles  # noqa: E402


class HostBundleTests(unittest.TestCase):
    def test_chatgpt_bundle_meets_openai_rules(self):
        self.assertEqual(host_bundles.check_openai(ROOT / "docs/ICPP-ChatGPT-Plugin.zip"), [])

    def test_bundles_are_current_and_host_specific(self):
        with TemporaryDirectory() as temp:
            for host, name in host_bundles.NAMES.items():
                fresh = host_bundles.build(host, Path(temp) / name)
                with ZipFile(fresh) as a, ZipFile(ROOT / "docs" / name) as b:
                    self.assertEqual(a.namelist(), b.namelist(), name)
                    for member in a.namelist():
                        self.assertEqual(a.read(member), b.read(member), (name, member))
        with ZipFile(ROOT / "docs/ICPP-Claude-Plugin.zip") as z:
            names = z.namelist()
            self.assertIn(".claude-plugin/plugin.json", names)
            self.assertFalse(any(n.startswith((".codex-plugin/", ".gemini/", ".opencode/")) for n in names))
            self.assertEqual(sum(n.endswith("/SKILL.md") for n in names), 85)
        with ZipFile(ROOT / "docs/ICPP-ChatGPT-Plugin.zip") as z:
            names = z.namelist()
            self.assertIn("plugin.json", names)
            self.assertFalse(any(n.startswith((".claude-plugin/", ".gemini/", ".opencode/")) for n in names))
            self.assertEqual(sum(n.endswith("/SKILL.md") for n in names), 85)

    def test_plugin_listing_fields(self):
        import json
        for folder in (ROOT / "plugins").glob("icpp-*"):
            ui = json.loads((folder / "plugin.json").read_text(encoding="utf-8"))["extensions"]["com.openai"]["interface"]
            self.assertLessEqual(len(ui["displayName"]), 30, folder.name)
            self.assertTrue(ui["capabilities"])
            for key in ("logo", "logoDark", "composerIcon", "composerIconDark"):
                self.assertTrue((folder / ui[key]).is_file(), (folder.name, key))
