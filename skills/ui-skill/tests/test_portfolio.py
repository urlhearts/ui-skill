import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from portfolio import load_family_history, record_family_choice  # noqa: E402


class PortfolioTests(unittest.TestCase):
    def test_missing_and_corrupt_history_are_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            self.assertEqual(load_family_history(path), {})
            path.write_text("{not json", encoding="utf-8")
            self.assertEqual(load_family_history(path), {})

    def test_same_brief_replaces_instead_of_inflating(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            record_family_choice(path, "product-pedestal", brief_id="brief-a")
            counts = record_family_choice(path, "chapter-route", brief_id="brief-a")
            self.assertEqual(counts, {"chapter-route": 1})
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["recent"]), 1)

    def test_window_keeps_recent_choices(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            for index in range(6):
                record_family_choice(path, f"family-{index}", brief_id=f"b{index}", window=3)
            counts = load_family_history(path, window=3)
            self.assertEqual(counts, {"family-3": 1, "family-4": 1, "family-5": 1})


if __name__ == "__main__":
    unittest.main()
