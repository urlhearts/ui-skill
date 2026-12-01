import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from confidence import evaluate_confidence  # noqa: E402
from tests.common import high_brief, medium_brief  # noqa: E402


class ConfidenceTests(unittest.TestCase):
    def test_high_when_critical_dimensions_are_grounded(self):
        report = evaluate_confidence(high_brief())
        self.assertEqual(report["level"], "high")
        self.assertTrue(report["should_build"])

    def test_medium_when_one_critical_dimension_is_assumed(self):
        report = evaluate_confidence(medium_brief())
        self.assertEqual(report["level"], "medium")
        self.assertTrue(report["should_build"])

    def test_low_when_product_form_is_missing(self):
        brief = medium_brief()
        brief["product_form"] = {"value": "", "status": "missing", "evidence": ""}
        report = evaluate_confidence(brief)
        self.assertEqual(report["level"], "low")
        self.assertFalse(report["should_build"])
        self.assertIn("product_form", report["critical_missing"])

    def test_low_when_brief_has_contradictions(self):
        brief = high_brief()
        brief["contradictions"] = ["要求极简但列出二十个首屏模块"]
        report = evaluate_confidence(brief)
        self.assertEqual(report["level"], "low")
        self.assertFalse(report["should_build"])

    def test_empty_assumed_critical_dimension_is_still_missing(self):
        brief = high_brief()
        brief["core_objects"] = {"value": [], "status": "assumed", "evidence": "暂定稍后再想"}
        report = evaluate_confidence(brief)
        self.assertEqual(report["level"], "low")
        self.assertFalse(report["should_build"])
        self.assertIn("core_objects", report["critical_missing"])


if __name__ == "__main__":
    unittest.main()
