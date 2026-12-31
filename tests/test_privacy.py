import ast
from importlib.util import find_spec
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from icpp import ROOT

NETWORK = {"aiohttp", "ftplib", "http", "httpx", "imaplib", "poplib", "requests", "smtplib", "socket",
           "socketserver", "ssl", "telnetlib", "urllib3", "webbrowser", "websockets", "xmlrpc"}
PROCESS = {"start.py", "icpp.py", "vision.py", "standard.py"}
PACKAGES = ("numpy", "scipy", "PIL", "pdfplumber", "reportlab", "openpyxl", "docx")
GUARD = """
import sys
def guard(event, args):
    if event in ("socket.connect", "socket.getaddrinfo", "socket.sendto", "urllib.Request"):
        raise RuntimeError("network access attempted: " + event)
sys.addaudithook(guard)
sys.argv = ["review.py", "all", "--demo", "--out", sys.argv[1]]
import runpy
runpy.run_path("review.py", run_name="__main__")
"""


class PrivacyTests(unittest.TestCase):
    def scripts(self):
        return [p for p in ROOT.rglob("*.py") if "tests" not in p.relative_to(ROOT).parts and ".git" not in p.parts]

    def test_no_network_code(self):
        for path in self.scripts():
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                        [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                for name in names:
                    self.assertNotIn(name.split(".")[0], NETWORK, path)
                    self.assertNotIn(name, {"urllib.request", "urllib"}, path)
                    if name.split(".")[0] == "subprocess":
                        self.assertIn(path.name, PROCESS, path)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, {"eval", "exec"}, path)
                if isinstance(node, ast.keyword) and node.arg == "shell":
                    self.fail(f"shell execution in {path}")

    def test_pages_load_nothing_remote(self):
        remote = re.compile(r"<(?:script|img|iframe|video|audio|source|embed|object)\b[^>]*(?:src|data)=[\"']https?:|"
                            r"<link\b[^>]*rel=[\"'](?:stylesheet|preload|icon)[\"'][^>]*href=[\"']https?:|@import|url\([\"']?https?:", re.I)
        active = re.compile(r"\bfetch\(|XMLHttpRequest|sendBeacon|WebSocket|document\.cookie|localStorage|sessionStorage|gtag\(|google-analytics", re.I)
        for path in ROOT.rglob("*"):
            if path.suffix in {".html", ".js", ".css", ".svg"} and ".git" not in path.parts:
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(remote.search(text), path)
                self.assertIsNone(active.search(text), path)

    @unittest.skipUnless(all(find_spec(p) for p in PACKAGES), "Studio packages are not installed")
    def test_full_demo_runs_without_network(self):
        with TemporaryDirectory() as temp:
            result = subprocess.run([sys.executable, "-B", "-c", GUARD, temp + "/out"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Draft for review", result.stdout)


if __name__ == "__main__":
    unittest.main()
