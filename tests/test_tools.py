import unittest
import xml.etree.ElementTree as ET

import pourframe as pf
from tools.schedule_chart import chart


class ToolTests(unittest.TestCase):
    def test_generated_schedule(self):
        data = pf.review(pf.DEMO, "2026-06-15", "Sample", "controls")
        self.assertEqual(chart(data), (pf.ROOT / "examples/sequence.svg").read_text(encoding="utf-8"))
        data["reviews"]["controls"]["items"][0]["detail"] = "<script> & test"
        drawing = chart(data)
        ET.fromstring(drawing)
        self.assertNotIn("<script>", drawing)
