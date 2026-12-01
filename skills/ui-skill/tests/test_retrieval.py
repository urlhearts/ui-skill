import re
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from retrieval import build_direction_set  # noqa: E402
from tests.common import (  # noqa: E402
    high_brief,
    medium_brief,
    monitor_brief,
    negative_patterns,
    patterns,
    principles,
    styles,
)


class RetrievalTests(unittest.TestCase):
    def test_build_mode_returns_limited_diverse_directions(self):
        result = build_direction_set(
            monitor_brief(),
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["mode"], "build")
        self.assertIsNone(result["selected_direction_id"])
        self.assertTrue(result["selection"]["required"])
        self.assertIsNotNone(result["selection"]["recommended_direction_id"])
        self.assertGreaterEqual(len(result["directions"]), 2)
        self.assertLessEqual(len(result["directions"]), 3)
        self.assertLessEqual(len(result["patterns"]), 5)
        self.assertLessEqual(len(result["principles"]), 3)
        self.assertEqual(result["patterns"][0]["id"], "control-desk")
        anchors = {item["anchor_pattern_id"] for item in result["directions"]}
        self.assertEqual(len(anchors), len(result["directions"]))
        for direction in result["directions"]:
            self.assertFalse(direction["reuse_budget"]["budget"]["complete_layout_allowed"])
            self.assertEqual(direction["reuse_budget"]["budget"]["max_dimensions_per_source"], 2)
            self.assertTrue(direction["reuse_budget"]["must_transform"])

    def test_low_confidence_returns_candidates_without_selection(self):
        brief = medium_brief()
        brief["primary_job"] = {"value": "", "status": "missing", "evidence": ""}
        brief["core_objects"] = {"value": [], "status": "missing", "evidence": ""}
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["mode"], "candidates")
        self.assertIsNone(result["selected_direction_id"])
        self.assertGreaterEqual(len(result["directions"]), 2)
        self.assertFalse(result["should_build"])

    def test_pattern_hits_without_domain_evidence_fall_back_to_principles(self):
        brief = medium_brief()
        brief["primary_job"] = {"value": "", "status": "missing", "evidence": ""}
        brief["core_objects"] = {"value": [], "status": "missing", "evidence": ""}
        brief["job_tags"] = []
        brief["scenario_tags"] = ["music"]
        brief["content_shapes"] = []
        brief["tone"] = []
        weak_pattern = {
            "id": "weak-music-card",
            "name": "弱音乐卡",
            "summary": "只有泛化场景标签。",
            "job_tags": [],
            "scenario_tags": ["music"],
            "content_shapes": [],
            "composition_family": "weak-music",
            "visual_affinities": [],
            "structure": ["不得成为 anchor"],
            "navigation": [],
            "interactions": [],
            "responsive": [],
            "accessibility": [],
            "anti_patterns": [],
            "match_tags": ["music"],
        }
        result = build_direction_set(
            brief,
            patterns=[weak_pattern],
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["mode"], "candidates")
        self.assertEqual(result["fallback"], "principle-driven")
        self.assertEqual(result["patterns"], [])
        self.assertEqual(result["directions"][0]["anchor_pattern_id"], None)
        self.assertGreaterEqual(len(result["directions"]), 2)
        self.assertIsNone(result["selected_direction_id"])

    def test_no_match_falls_back_to_principles(self):
        brief = high_brief()
        brief["job_tags"] = ["unknown-job"]
        brief["scenario_tags"] = ["unknown-scenario"]
        brief["content_shapes"] = ["unknown-shape"]
        brief["tone"] = ["unknown-tone"]
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["fallback"], "principle-driven")
        self.assertEqual(result["patterns"], [])
        self.assertGreaterEqual(len(result["principles"]), 2)
        self.assertLessEqual(len(result["principles"]), 3)
        self.assertEqual(result["mode"], "build")
        self.assertTrue(result["should_build"])
        self.assertIsNone(result["selected_direction_id"])
        self.assertTrue(result["selection"]["required"])
        self.assertIsNotNone(result["selection"]["recommended_direction_id"])

    def test_directions_only_phrase_stops_high_confidence_build(self):
        brief = high_brief()
        brief["request"] = "先只给方向，不要生成网页：做一个海鲜餐厅网站，能看菜单并预约。"
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["confidence"]["level"], "high")
        self.assertTrue(result["confidence"]["should_build"])
        self.assertEqual(result["delivery"]["mode"], "directions")
        self.assertEqual(result["delivery"]["source"], "phrase")
        self.assertEqual(result["mode"], "candidates")
        self.assertFalse(result["should_build"])
        self.assertIsNone(result["selected_direction_id"])
        self.assertGreaterEqual(len(result["directions"]), 2)

    def test_structured_delivery_directions_is_authoritative(self):
        brief = high_brief()
        brief["delivery"] = {"mode": "directions", "evidence": "本轮只看概念"}
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["delivery"]["source"], "structured")
        self.assertEqual(result["mode"], "candidates")
        self.assertIsNone(result["selected_direction_id"])

    def test_negated_directions_phrase_does_not_block_build(self):
        brief = high_brief()
        brief["request"] = "不要只给方向，直接生成网页：做一个海鲜餐厅网站，能看菜单并预约。"
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["delivery"]["mode"], "build")
        self.assertEqual(result["mode"], "build")
        self.assertTrue(result["should_build"])
        self.assertIsNone(result["selected_direction_id"])
        self.assertTrue(result["selection"]["required"])

    def test_medium_confidence_can_build_with_assumptions(self):
        result = build_direction_set(
            medium_brief(),
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["mode"], "build")
        self.assertTrue(result["should_build"])
        self.assertIsNone(result["selected_direction_id"])
        self.assertTrue(result["selection"]["required"])
        self.assertTrue(result["confidence"]["assumptions"])

    def test_direction_settings_reference_valid_ids(self):
        result = build_direction_set(
            high_brief(),
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        pattern_ids = {item["id"] for item in patterns()}
        principle_ids = {item["id"] for item in principles()}
        style_ids = {item["id"] for item in styles()}
        recommended_id = result["selection"]["recommended_direction_id"]
        chosen = [direction for direction in result["directions"] if direction["id"] == recommended_id]
        self.assertEqual(len(chosen), 1)
        self.assertIsNone(result["selected_direction_id"])
        for direction in result["directions"]:
            anchor_id = direction["anchor_pattern_id"]
            if anchor_id is not None:
                self.assertIn(anchor_id, pattern_ids)
            for pattern_id in direction["support_pattern_ids"]:
                self.assertIn(pattern_id, pattern_ids)
            self.assertIn(direction["style_id"], style_ids)
            self.assertGreaterEqual(len(direction["principle_ids"]), 2)
            self.assertLessEqual(len(direction["principle_ids"]), 3)
            self.assertTrue(set(direction["principle_ids"]).issubset(principle_ids))

    def test_missing_brief_language_defaults_to_english(self):
        brief = high_brief()
        brief.pop("language", None)
        brief["language_evidence"] = ""
        brief["request"] = "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。"
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["language"], "en")
        for direction in result["directions"]:
            for field in ("title", "thesis", "tradeoff", "question", "risk"):
                value = str(direction.get(field, ""))
                self.assertIsNone(
                    re.search(r"[\u3400-\u9fff]", value),
                    f"{direction.get('id')}.{field} leaked CJK: {value}",
                )

    def test_declared_chinese_without_explicit_intent_falls_back_to_english(self):
        brief = high_brief()
        brief["language"] = "zh-CN"
        brief["language_evidence"] = ""
        brief["request"] = "做一个给社区读者使用的阅览室网站，能浏览新书、预约座位。"
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )
        self.assertEqual(result["language"], "en")
        for direction in result["directions"]:
            for field in ("title", "thesis", "tradeoff", "question", "risk"):
                value = str(direction.get(field, ""))
                self.assertIsNone(
                    re.search(r"[\u3400-\u9fff]", value),
                    f"{direction.get('id')}.{field} leaked CJK: {value}",
                )

    def test_english_brief_keeps_direction_metadata_english(self):
        brief = high_brief()
        brief["language"] = "en"
        brief["language_evidence"] = ""
        brief["request"] = "Build a seafood restaurant site for local dinner guests with a menu and bookings."
        fingerprint = {
            "id": "tf-zh-anchor",
            "name": "Cut-earth Island",
            "composition_family": "play-diorama",
            "signature": "cut-earth island with tilted specimen tags",
            "silhouette": "cut-earth island floating over a tabletop",
            "anchor_object": "种子标本与季节谱系",
            "spatial_system": "central specimen dish with rim nodes",
            "overlap_strategy": "specimen tags cross the island edge",
            "depth_strategy": "cut earth layers and paper shadows",
            "shape_grammar": "organic rim, torn paper, tilted tags",
            "material_grammar": "soil, paper, ink",
            "motion_grammar": "gentle drift, reduced-motion fallback",
            "visual_devices": ["tilted specimen tags"],
            "scenario_tags": ["restaurant", "local", "hospitality"],
            "job_tags": ["browse", "book"],
            "content_shapes": ["menu", "booking"],
            "tone_tags": ["warm", "editorial"],
        }
        result = build_direction_set(
            brief,
            patterns=patterns(),
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
            fingerprints=[fingerprint],
        )
        self.assertEqual(result["language"], "en")
        self.assertEqual(result["limits"]["template_fingerprints_loaded"], 1)
        for direction in result["directions"]:
            for field in ("title", "thesis", "tradeoff", "question", "risk"):
                value = str(direction.get(field, ""))
                self.assertIsNone(
                    re.search(r"[\u3400-\u9fff]", value),
                    f"{direction.get('id')}.{field} leaked CJK: {value}",
                )

    def test_support_patterns_close_secondary_task_gaps(self):
        brief = high_brief()
        brief["job_tags"] = ["browse", "filter", "request"]
        brief["scenario_tags"] = ["ecommerce", "local"]
        brief["content_shapes"] = ["products", "filters", "form"]
        brief["tone"] = ["editorial"]

        def card(pattern_id, family, jobs, shapes, scenarios):
            return {
                "id": pattern_id,
                "name": pattern_id,
                "summary": pattern_id,
                "job_tags": jobs,
                "scenario_tags": scenarios,
                "content_shapes": shapes,
                "composition_family": family,
                "visual_affinities": ["editorial"],
                "anti_patterns": [],
            }

        local_patterns = [
            card("catalog", "catalog-family", ["browse", "filter"], ["products", "filters"], ["ecommerce"]),
            card("shelf", "shelf-family", ["browse"], ["products"], ["ecommerce"]),
            card("intake", "intake-family", ["request"], ["form"], ["local"]),
        ]
        result = build_direction_set(
            brief,
            patterns=local_patterns,
            principles=principles(),
            styles=styles(),
            negative_patterns=negative_patterns(),
        )

        selected = next(
            direction
            for direction in result["directions"]
            if direction["id"] == result["selection"]["recommended_direction_id"]
        )
        self.assertEqual(selected["anchor_pattern_id"], "catalog")
        self.assertIn("intake", selected["support_pattern_ids"])
        self.assertIn("intake", {direction["anchor_pattern_id"] for direction in result["directions"]})


if __name__ == "__main__":
    unittest.main()
