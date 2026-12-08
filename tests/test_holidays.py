import importlib.util
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_builder():
    spec = importlib.util.spec_from_file_location("build_holidays", ROOT / "tools" / "build_holidays.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class HolidayDataTest(unittest.TestCase):
    def test_cp932_decoding(self):
        mod = load_builder()
        sample = "国民の祝日・休日月日,国民の祝日・休日名称\n2026/1/1,元日\n".encode("cp932")
        text, enc = mod.decode_cao_bytes(sample)
        self.assertEqual(enc, "cp932")
        self.assertIn("元日", text)

    def test_parse_holidays_year_filter(self):
        mod = load_builder()
        sample = "国民の祝日・休日月日,国民の祝日・休日名称\n2025/1/1,元日\n2026/9/22,休日\n2027/3/22,休日\n"
        parsed = mod.parse_holidays(sample, from_year=2026, to_year=2026)
        self.assertEqual(parsed, {"2026-09-22": "休日"})

    def test_json_counts_and_key_dates(self):
        data = json.loads((ROOT / "assets" / "jp-holidays.json").read_text(encoding="utf-8"))
        self.assertEqual(data["counts_by_year"], {"2026": 18, "2027": 17})
        self.assertEqual(len(data["dates"]), 35)
        self.assertEqual(data["dates"], sorted(set(data["dates"])))
        self.assertEqual(data["names"]["2026-09-22"], "休日")
        self.assertEqual(data["names"]["2027-03-22"], "休日")
        for d in data["dates"]:
            self.assertRegex(d, r"^\d{4}-\d{2}-\d{2}$")
            self.assertIn(d, data["names"])

    def test_liquid_snippet_matches_json(self):
        data = json.loads((ROOT / "assets" / "jp-holidays.json").read_text(encoding="utf-8"))
        liquid = (ROOT / "snippets" / "jp-cart-holidays-json.liquid").read_text(encoding="utf-8")
        m = re.search(r"window\.JPCartHolidays\s*=\s*window\.JPCartHolidays\s*\|\|\s*(\{.*\});", liquid, re.S)
        self.assertIsNotNone(m, "window.JPCartHolidays payload missing")
        embedded = json.loads(m.group(1))
        self.assertEqual(embedded["dates"], data["dates"])
        self.assertEqual(embedded["names"], data["names"])


if __name__ == "__main__":
    unittest.main()
