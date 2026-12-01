import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from prepare import prepare  # noqa: E402
from tests.common import high_brief  # noqa: E402

KNOWLEDGE_DIR = SKILL_ROOT / "knowledge"


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def assert_no_internal_scores(test_case, value):
    if isinstance(value, dict):
        test_case.assertFalse(any(str(key).startswith("_") for key in value))
        for item in value.values():
            assert_no_internal_scores(test_case, item)
    elif isinstance(value, list):
        for item in value:
            assert_no_internal_scores(test_case, item)


class PrepareTests(unittest.TestCase):
    def test_low_confidence_writes_candidates_only(self):
        brief = high_brief()
        brief["product_form"] = {"value": "", "status": "missing", "evidence": ""}
        brief["core_objects"] = {"value": [], "status": "missing", "evidence": ""}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            out = root / ".ui-skill"
            write_json(brief_path, brief)
            result = prepare(brief_path, KNOWLEDGE_DIR, out)

            self.assertEqual(result["mode"], "candidates")
            self.assertIsNone(result["selected_direction_id"])
            self.assertGreaterEqual(result["direction_count"], 2)
            self.assertTrue((out / "confidence.json").exists())
            self.assertTrue((out / "directions.json").exists())
            self.assertTrue((out / "candidate-directions.md").exists())
            self.assertFalse((out / "design-spec.json").exists())
            self.assertFalse((root / "DESIGN.md").exists())
            self.assertFalse((root / "prompt.md").exists())
            self.assertFalse((root / "site").exists())

            candidate_text = (out / "candidate-directions.md").read_text(encoding="utf-8")
            self.assertIn("不要直接生成网页", candidate_text)
            self.assertIn("尚未选择方向，也未进入构建", candidate_text)
            self.assertIn("- **适用理由**：需求分面命中：", candidate_text)
            self.assertNotRegex(candidate_text, r"- \*\*适用理由\*\*：\d")
            self.assertNotIn("\n- - ", candidate_text)
            bundle = json.loads((out / "directions.json").read_text(encoding="utf-8"))
            assert_no_internal_scores(self, bundle)

    def test_directions_only_high_confidence_writes_candidates_not_build(self):
        brief = high_brief()
        brief["request"] = "请用中文，先只给方向，不要生成网页：做一个面向本地客人的海鲜餐厅网站，能看菜单并预约。"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            out = root / ".ui-skill"
            write_json(brief_path, brief)
            result = prepare(brief_path, KNOWLEDGE_DIR, out)

            self.assertEqual(result["mode"], "candidates")
            self.assertIsNone(result["selected_direction_id"])
            self.assertTrue((out / "candidate-directions.md").exists())
            self.assertFalse((out / "design-spec.json").exists())
            self.assertFalse((root / "DESIGN.md").exists())
            self.assertFalse((root / "prompt.md").exists())
            self.assertFalse((root / "site").exists())
            bundle = json.loads((out / "directions.json").read_text(encoding="utf-8"))
            self.assertEqual(bundle["confidence"]["level"], "high")
            self.assertEqual(bundle["delivery"]["mode"], "directions")
            self.assertFalse(bundle["should_build"])
            candidate_text = (out / "candidate-directions.md").read_text(encoding="utf-8")
            self.assertIn("你明确要求先停在方向阶段", candidate_text)
            self.assertIn("尚未进入构建", candidate_text)
            self.assertIn("构建门控：用户要求先看方向", candidate_text)

    def test_low_confidence_english_brief_writes_english_candidates(self):
        brief = high_brief()
        brief.update(
            {
                "language": "en",
                "language_evidence": "",
                "request": "Build a seafood restaurant site for local dinner guests with a menu and bookings.",
                "subject": {"value": "Seafood restaurant", "status": "explicit", "evidence": "seafood restaurant"},
                "audience": {"value": "Local dinner guests", "status": "explicit", "evidence": "local dinner guests"},
                "primary_job": {"value": "Browse the menu and book a table", "status": "explicit", "evidence": "menu and bookings"},
                "constraints": {"value": ["warm", "editorial"], "status": "explicit", "evidence": "warm editorial"},
                "assumptions": ["Build a no-backend demo with a local booking confirmation."],
            }
        )
        brief["product_form"] = {"value": "", "status": "missing", "evidence": ""}
        brief["core_objects"] = {"value": [], "status": "missing", "evidence": ""}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            out = root / ".ui-skill"
            write_json(brief_path, brief)
            result = prepare(brief_path, KNOWLEDGE_DIR, out)
            self.assertEqual(result["mode"], "candidates")
            bundle = json.loads((out / "directions.json").read_text(encoding="utf-8"))
            self.assertEqual(bundle["language"], "en")
            candidate_text = (out / "candidate-directions.md").read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"[\u3400-\u9fff]", candidate_text))
            self.assertIn("## Confidence", candidate_text)
            self.assertIn("Waiting for critical information", candidate_text)
            self.assertIn("## Next Step", candidate_text)

    def test_chinese_request_with_omitted_language_writes_english_candidates(self):
        brief = high_brief()
        brief.pop("language", None)
        brief["language_evidence"] = ""
        brief["request"] = "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。"
        brief["product_form"] = {"value": "", "status": "missing", "evidence": ""}
        brief["core_objects"] = {"value": [], "status": "missing", "evidence": ""}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            out = root / ".ui-skill"
            write_json(brief_path, brief)
            result = prepare(brief_path, KNOWLEDGE_DIR, out)

            self.assertEqual(result["mode"], "candidates")
            bundle = json.loads((out / "directions.json").read_text(encoding="utf-8"))
            self.assertEqual(bundle["language"], "en")
            candidate_text = (out / "candidate-directions.md").read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"[\u3400-\u9fff]", candidate_text))
            self.assertIn("Waiting for critical information", candidate_text)

    def test_build_mode_removes_stale_candidate_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief_path = root / "brief.json"
            out = root / ".ui-skill"
            out.mkdir()
            stale = out / "candidate-directions.md"
            stale.write_text("stale candidates\n", encoding="utf-8")
            write_json(brief_path, high_brief())
            result = prepare(brief_path, KNOWLEDGE_DIR, out)

            self.assertEqual(result["mode"], "build")
            self.assertIsNone(result["selected_direction_id"])
            self.assertTrue(result["selection_required"])
            self.assertIsNotNone(result["recommended_direction_id"])
            self.assertEqual(result["direction_count"], 3)
            self.assertFalse(stale.exists())
            self.assertTrue((out / "confidence.json").exists())
            self.assertTrue((out / "directions.json").exists())
            bundle = json.loads((out / "directions.json").read_text(encoding="utf-8"))
            self.assertEqual(bundle["mode"], "build")
            self.assertEqual(bundle["selected_direction_id"], result["selected_direction_id"])
            self.assertTrue(bundle["selection"]["required"])
            self.assertEqual(
                bundle["selection"]["recommended_direction_id"],
                result["recommended_direction_id"],
            )
            self.assertEqual(bundle["limits"]["template_documents_loaded"], 0)
            assert_no_internal_scores(self, bundle)


if __name__ == "__main__":
    unittest.main()
