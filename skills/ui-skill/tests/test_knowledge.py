import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from compile_knowledge import split_compiled_patterns  # noqa: E402
from retrieval import build_direction_set, sanitize_for_output  # noqa: E402
from tests.common import high_brief  # noqa: E402

KNOWLEDGE_DIR = SKILL_ROOT / "knowledge"
PROVENANCE_DIR = SKILL_ROOT / "provenance"


def load_knowledge(name):
    return json.loads((KNOWLEDGE_DIR / name).read_text(encoding="utf-8"))


def all_cards():
    return {
        "patterns": load_knowledge("patterns.json")["patterns"],
        "principles": load_knowledge("principles.json")["principles"],
        "styles": load_knowledge("styles.json")["styles"],
        "negative_patterns": load_knowledge("negative-patterns.json")["patterns"],
    }


def retrieval_args(cards):
    return {
        "patterns": cards["patterns"],
        "principles": cards["principles"],
        "styles": cards["styles"],
        "negative_patterns": cards["negative_patterns"],
    }


def brief_with(**changes):
    brief = {
        "request": "",
        "language": "zh-CN",
        "subject": {"value": "", "status": "explicit", "evidence": ""},
        "product_form": {"value": "", "status": "explicit", "evidence": ""},
        "audience": {"value": "", "status": "explicit", "evidence": ""},
        "primary_job": {"value": "", "status": "inferred", "evidence": ""},
        "core_objects": {"value": [], "status": "inferred", "evidence": ""},
        "state_model": {"value": "本地演示状态", "status": "inferred", "evidence": ""},
        "constraints": {"value": [], "status": "explicit", "evidence": ""},
        "tone": [],
        "job_tags": [],
        "scenario_tags": [],
        "content_shapes": [],
        "avoid": [],
        "unknowns": [],
        "contradictions": [],
        "assumptions": [],
    }
    brief.update(deepcopy(changes))
    return brief


def operations_brief():
    return brief_with(
        request="做一个面向运维团队的实时事件工作台，按严重度处理，深色技术感。",
        subject={"value": "运维事件工作台", "status": "explicit", "evidence": "运维事件工作台"},
        product_form={"value": "Web 应用", "status": "explicit", "evidence": "工作台"},
        audience={"value": "运维团队", "status": "explicit", "evidence": "面向运维团队"},
        primary_job={"value": "监控、分诊并处理事件", "status": "inferred", "evidence": "实时事件、按严重度处理"},
        core_objects={"value": ["事件", "指标", "处理状态"], "status": "inferred", "evidence": "事件工作台"},
        constraints={"value": ["深色", "技术感", "实时"], "status": "explicit", "evidence": "深色技术感"},
        tone=["technical", "calm", "dense"],
        job_tags=["monitor", "triage", "operate"],
        scenario_tags=["saas", "operations", "analytics"],
        content_shapes=["metrics", "incidents", "time-series"],
        avoid=["marketing hero", "decorative bento"],
    )


def restaurant_brief():
    return brief_with(
        request="做一个海鲜餐厅网站，能看菜单并预约，暖色编辑感。",
        subject={"value": "海鲜餐厅", "status": "explicit", "evidence": "海鲜餐厅"},
        product_form={"value": "餐厅网站", "status": "explicit", "evidence": "网站"},
        audience={"value": "本地晚餐客人", "status": "explicit", "evidence": "本地晚餐客人"},
        primary_job={"value": "查看菜单并预约", "status": "inferred", "evidence": "看菜单并预约"},
        core_objects={"value": ["菜单", "预约时段"], "status": "inferred", "evidence": "菜单、预约"},
        constraints={"value": ["暖色", "编辑感"], "status": "explicit", "evidence": "暖色编辑感"},
        tone=["warm", "editorial"],
        job_tags=["browse", "book", "order"],
        scenario_tags=["restaurant", "local", "hospitality"],
        content_shapes=["menu", "booking", "story"],
        avoid=["dark", "generic hero cards"],
    )


def wooden_fish_brief():
    return brief_with(
        request="做一个可以敲击发声的 3D 木鱼玩具网页，轻松有趣。",
        subject={"value": "3D 木鱼玩具", "status": "explicit", "evidence": "3D 木鱼玩具"},
        product_form={"value": "互动网页", "status": "explicit", "evidence": "网页"},
        audience={"value": "想放松的年轻人", "status": "inferred", "evidence": "轻松有趣"},
        primary_job={"value": "敲击木鱼并获得声音与计数反馈", "status": "inferred", "evidence": "敲击发声"},
        core_objects={"value": ["木鱼", "声音", "计数"], "status": "inferred", "evidence": "木鱼、发声"},
        constraints={"value": ["3D", "轻松有趣"], "status": "explicit", "evidence": "3D、轻松有趣"},
        tone=["playful", "tactile"],
        job_tags=["play", "experiment", "create"],
        scenario_tags=["toy", "music", "3d"],
        content_shapes=["controls", "sound", "canvas"],
        avoid=["dashboard"],
    )


def donation_brief():
    return brief_with(
        request="做一个面向城市居民的社区食物银行捐赠网站，能了解真实需求、选择捐赠金额并查看去向，气质真诚克制。",
        subject={"value": "食物银行捐赠网站", "status": "explicit", "evidence": "食物银行捐赠网站"},
        product_form={"value": "网站", "status": "explicit", "evidence": "网站"},
        audience={"value": "城市居民", "status": "explicit", "evidence": "面向城市居民"},
        primary_job={"value": "了解需求、选择金额并查看去向", "status": "inferred", "evidence": "了解真实需求、选择捐赠金额并查看去向"},
        core_objects={"value": ["需求", "捐赠金额", "资金去向"], "status": "inferred", "evidence": "需求、金额、去向"},
        constraints={"value": ["真诚", "克制"], "status": "explicit", "evidence": "真诚克制"},
        tone=["warm", "trustworthy", "editorial", "calm"],
        job_tags=["donate", "support", "discover", "understand"],
        scenario_tags=["nonprofit", "community", "charity", "food"],
        content_shapes=["campaigns", "impact", "donation", "story", "amounts"],
        avoid=["generic marketing hero", "emotional manipulation"],
    )


def clinic_brief():
    return brief_with(
        request="做一个社区诊所的在线预约网站，让附近居民选择科室和医生、看到可约时段并确认预约，界面安静清楚。",
        subject={"value": "社区诊所预约网站", "status": "explicit", "evidence": "社区诊所预约网站"},
        product_form={"value": "网站", "status": "explicit", "evidence": "网站"},
        audience={"value": "附近居民", "status": "explicit", "evidence": "附近居民"},
        primary_job={"value": "选择科室医生并确认预约", "status": "inferred", "evidence": "选择科室和医生、看到可约时段并确认预约"},
        core_objects={"value": ["科室", "医生", "可约时段", "预约"], "status": "inferred", "evidence": "科室、医生、时段"},
        constraints={"value": ["安静", "清楚"], "status": "explicit", "evidence": "安静清楚"},
        tone=["calm", "clear", "friendly", "warm"],
        job_tags=["book", "reserve", "schedule", "confirm"],
        scenario_tags=["healthcare", "service", "local", "clinic"],
        content_shapes=["slots", "availability", "appointment", "confirmation", "services"],
        avoid=["generic marketing hero"],
    )


def ambiguous_music_brief():
    return brief_with(
        request="做个音乐相关的东西，酷一点。",
        subject={"value": "音乐", "status": "inferred", "evidence": "音乐"},
        product_form={"value": "", "status": "missing", "evidence": ""},
        audience={"value": "", "status": "missing", "evidence": ""},
        primary_job={"value": "体验音乐", "status": "assumed", "evidence": "未说明具体任务"},
        core_objects={"value": [], "status": "missing", "evidence": ""},
        constraints={"value": ["酷"], "status": "explicit", "evidence": "酷一点"},
        tone=["cool"],
        job_tags=["play", "listen"],
        scenario_tags=["music"],
        content_shapes=["controls"],
    )


class KnowledgeIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = all_cards()

    def test_ids_are_globally_unique(self):
        ids = [card["id"] for cards in self.cards.values() for card in cards]
        self.assertEqual(len(ids), len(set(ids)))

    def test_required_fields_and_value_shapes(self):
        schemas = {
            "patterns": {
                "id",
                "name",
                "summary",
                "job_tags",
                "scenario_tags",
                "content_shapes",
                "visual_affinities",
                "composition_family",
                "structure",
                "navigation",
                "interactions",
                "responsive",
                "accessibility",
                "anti_patterns",
                "match_tags",
                "source_count",
                "license_note",
                "provenance_note",
            },
            "principles": {"id", "name", "statement", "use_when", "application", "test", "failure_mode"},
            "styles": {
                "id",
                "name",
                "summary",
                "use_when",
                "tone_tags",
                "typography",
                "palette_strategy",
                "surface",
                "shape",
                "imagery",
                "motion",
                "avoid",
            },
            "negative_patterns": {"id", "name", "tags", "pattern", "why_bad", "replace_with", "check"},
        }
        list_fields = {
            "job_tags",
            "scenario_tags",
            "content_shapes",
            "visual_affinities",
            "structure",
            "navigation",
            "interactions",
            "responsive",
            "accessibility",
            "anti_patterns",
            "match_tags",
            "use_when",
            "tone_tags",
            "avoid",
            "tags",
        }
        for group, required in schemas.items():
            for card in self.cards[group]:
                with self.subTest(group=group, id=card.get("id")):
                    self.assertTrue(required.issubset(card))
                    for field in required:
                        if field in list_fields:
                            self.assertIsInstance(card[field], list)
                            self.assertTrue(card[field], f"{field} must not be empty")
                        elif field != "source_count":
                            self.assertIsInstance(card[field], str)
                            self.assertTrue(card[field].strip())
                    if group == "patterns":
                        self.assertIsInstance(card["source_count"], int)
                        self.assertGreaterEqual(card["source_count"], 0)

    def test_runtime_patterns_keep_license_and_provenance_notes(self):
        for card in self.cards["patterns"]:
            self.assertIn("provenance", card["license_note"].lower())
            self.assertIn("runtime", card["provenance_note"].lower())

    def test_direction_references_are_resolvable(self):
        result = build_direction_set(operations_brief(), **retrieval_args(self.cards))
        pattern_ids = {card["id"] for card in self.cards["patterns"]}
        principle_ids = {card["id"] for card in self.cards["principles"]}
        style_ids = {card["id"] for card in self.cards["styles"]}
        self.assertEqual(result["mode"], "build")
        for direction in result["directions"]:
            anchor_id = direction["anchor_pattern_id"]
            if anchor_id is not None:
                self.assertIn(anchor_id, pattern_ids)
            self.assertTrue(set(direction["support_pattern_ids"]).issubset(pattern_ids))
            self.assertTrue(set(direction["principle_ids"]).issubset(principle_ids))
            self.assertGreaterEqual(len(direction["principle_ids"]), 2)
            self.assertLessEqual(len(direction["principle_ids"]), 3)
            self.assertIn(direction["style_id"], style_ids)

    def test_donation_uses_impact_ledger_not_menu_ledger(self):
        result = build_direction_set(donation_brief(), **retrieval_args(self.cards))
        anchors = [direction["anchor_pattern_id"] for direction in result["directions"]]
        styles = [direction["style_id"] for direction in result["directions"]]
        self.assertEqual(anchors[0], "impact-ledger")
        self.assertNotIn("menu-ledger", anchors)
        self.assertIn("warm-editorial", styles)
        self.assertNotIn("generic-saas-hero", styles)

    def test_style_selection_is_relevance_gated_not_rotated(self):
        operations = build_direction_set(operations_brief(), **retrieval_args(self.cards))
        operation_styles = [direction["style_id"] for direction in operations["directions"]]
        self.assertIn("control-room", operation_styles)
        self.assertNotIn("soft-aurora", operation_styles)
        self.assertEqual(len(set(operation_styles)), len(operation_styles))

        clinic = build_direction_set(clinic_brief(), **retrieval_args(self.cards))
        clinic_styles = [direction["style_id"] for direction in clinic["directions"]]
        self.assertNotIn("handmade-print", clinic_styles)
        self.assertNotIn("control-room", clinic_styles)
        self.assertTrue(
            {"warm-editorial", "pastel-soft-tech", "soft-aurora"}.intersection(clinic_styles)
        )

    def test_principle_driven_direction_may_have_no_anchor(self):
        brief = high_brief()
        brief["job_tags"] = ["unknown-job"]
        brief["scenario_tags"] = ["unknown-scenario"]
        brief["content_shapes"] = ["unknown-shape"]
        brief["tone"] = ["unknown-tone"]
        brief["avoid"] = []
        result = build_direction_set(brief, **retrieval_args(self.cards))
        self.assertEqual(result["mode"], "build")
        self.assertEqual(result["fallback"], "principle-driven")
        self.assertEqual(result["patterns"], [])
        self.assertGreaterEqual(len(result["principles"]), 2)
        self.assertGreaterEqual(len(result["directions"]), 2)
        self.assertTrue(all(direction["anchor_pattern_id"] is None for direction in result["directions"]))

    def test_retrieval_limits_and_template_isolation_flag(self):
        for brief in (operations_brief(), restaurant_brief(), wooden_fish_brief()):
            with self.subTest(request=brief["request"]):
                result = build_direction_set(brief, **retrieval_args(self.cards))
                self.assertLessEqual(len(result["patterns"]), 5)
                self.assertLessEqual(len(result["principles"]), 3)
                self.assertLessEqual(len(result["directions"]), 3)
                self.assertEqual(result["limits"]["max_patterns"], 5)
                self.assertEqual(result["limits"]["max_principles"], 3)
                self.assertEqual(result["limits"]["max_directions"], 3)
                self.assertEqual(result["limits"]["template_documents_loaded"], 0)

    def test_representative_requests_hit_relevant_patterns(self):
        cases = (
            (operations_brief(), {"control-desk"}),
            (restaurant_brief(), {"menu-ledger", "indexed-catalog"}),
            (wooden_fish_brief(), {"playable-stage"}),
        )
        for brief, expected in cases:
            with self.subTest(request=brief["request"]):
                result = build_direction_set(brief, **retrieval_args(self.cards))
                anchors = {direction["anchor_pattern_id"] for direction in result["directions"]}
                self.assertTrue(anchors.intersection(expected), anchors)

    def test_ambiguous_music_request_offers_candidates_without_selection(self):
        result = sanitize_for_output(
            build_direction_set(ambiguous_music_brief(), **retrieval_args(self.cards))
        )
        self.assertEqual(result["mode"], "candidates")
        self.assertFalse(result["should_build"])
        self.assertIsNone(result["selected_direction_id"])
        self.assertGreaterEqual(len(result["directions"]), 2)
        self.assertLessEqual(len(result["directions"]), 3)

    def test_runtime_knowledge_excludes_provenance_ids_and_source_cards(self):
        runtime_text = "\n".join(path.read_text(encoding="utf-8") for path in KNOWLEDGE_DIR.glob("*.json"))
        for card in self.cards["patterns"]:
            self.assertNotIn("provenance_source_ids", card)
        self.assertNotIn("provenance_source_ids", runtime_text)

        catalog = json.loads((PROVENANCE_DIR / "source-catalog.json").read_text(encoding="utf-8"))
        for template in catalog["templates"]:
            self.assertNotIn(template["slug"], runtime_text)
            self.assertNotIn(template["title"], runtime_text)
            if template["tagline"]:
                self.assertNotIn(template["tagline"], runtime_text)

        self.assertNotIn("```", runtime_text)
        for card in self.cards["patterns"]:
            self.assertLess(max(len(value) for value in card.values() if isinstance(value, str)), 500)

    def test_launch_sequence_has_small_auditable_source_set(self):
        launch = next(card for card in self.cards["patterns"] if card["id"] == "launch-sequence")
        provenance = json.loads((PROVENANCE_DIR / "pattern-provenance.json").read_text(encoding="utf-8"))
        launch_provenance = next(card for card in provenance["patterns"] if card["id"] == "launch-sequence")
        self.assertEqual(launch["source_count"], 3)
        self.assertEqual(launch["source_count"], len(launch_provenance["provenance_source_ids"]))
        self.assertNotIn("provenance_source_ids", launch)

    def test_split_compiled_patterns_separates_runtime_and_provenance(self):
        compiled = [
            {
                "id": "demo-pattern",
                "name": "Demo",
                "source_count": 2,
                "provenance_source_ids": ["source-a", "source-b"],
            }
        ]
        catalog = {"source": "demo", "source_license": "CC BY-NC 4.0"}
        runtime, provenance = split_compiled_patterns(compiled, catalog)
        self.assertEqual(runtime["patterns"][0]["source_count"], 2)
        self.assertNotIn("provenance_source_ids", runtime["patterns"][0])
        self.assertEqual(
            provenance["patterns"][0]["provenance_source_ids"],
            ["source-a", "source-b"],
        )


if __name__ == "__main__":
    unittest.main()
