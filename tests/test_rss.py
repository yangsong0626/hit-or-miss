"""RSS 订阅生成的回归测试：python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import build_rss  # noqa: E402

TODAY = __import__("datetime").date.today().isoformat()

NEWS = [{"id": "n1", "d": TODAY, "t": "Keytruda hits in NSCLC", "u": "https://example.com/1",
         "v": "达到", "co": "MSD", "drug": "Pembrolizumab (MK-3475)", "tg": ["PD-1"], "ph": "3"}]
SETS = {"results": [
    {"nct": "NCT00000001", "results": TODAY, "group": "Acme", "phase": "2", "title": "A trial",
     "tg": ["Menin"], "as": {"verdict": "未达到"},
     "iv": [{"n": "Revumenib", "on": ["ACME-1234"]}, {"n": "Placebo", "r": "c"}]},
]}


class DrugFeeds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.counts = build_rss.build(NEWS, SETS, os.path.join(cls.dir, "rss"), "https://example.org/")
        cls.idx = __import__("json").load(open(os.path.join(cls.dir, "rss", "index.json"), encoding="utf-8"))

    def feed(self, kind, key):
        path = os.path.join(self.dir, "rss", kind, self.idx[kind][key] + ".xml")
        return ET.parse(path).getroot().find("channel")

    def test_build_returns_four_counts(self):
        self.assertEqual(len(self.counts), 4)

    def test_drug_feed_per_alias(self):
        for key in ("pembrolizumab", "mk3475"):
            self.assertIn(key, self.idx["d"], key)
        self.assertEqual(self.idx["dn"]["pembrolizumab"], "Pembrolizumab")

    def test_registry_interventions_and_their_codes(self):
        # 注册库的干预名和 other names 里的代号都能订阅
        self.assertIn("revumenib", self.idx["d"])
        self.assertIn("acme1234", self.idx["d"])

    def test_controls_get_no_feed(self):
        self.assertNotIn("placebo", self.idx["d"])

    def test_feed_items_and_channel(self):
        ch = self.feed("d", "pembrolizumab")
        self.assertEqual(ch.find("title").text, "Hit or Miss · Pembrolizumab")
        items = ch.findall("item")
        self.assertEqual(len(items), 1)
        self.assertIn("Keytruda hits", items[0].find("title").text)

    def test_target_and_company_feeds_still_built(self):
        self.assertIn("PD-1", self.idx["t"])
        self.assertIn("MSD", self.idx["c"])
        self.assertEqual(len(self.feed("t", "Menin").findall("item")), 1)

    def test_channel_link_falls_back_when_no_static_page(self):
        # 测试目录里没有静态页，链接要退回站内锚点而不是指向 404
        self.assertEqual(self.feed("d", "pembrolizumab").find("link").text,
                         "https://example.org/#d-pembrolizumab")


if __name__ == "__main__":
    unittest.main()
