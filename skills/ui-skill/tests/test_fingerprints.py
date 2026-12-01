import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from retrieval import build_direction_set  # noqa: E402
from tests.common import high_brief, monitor_brief  # noqa: E402

KNOWLEDGE_DIR = SKILL_ROOT / "knowledge"
PROVENANCE_DIR = SKILL_ROOT / "provenance"
FINGERPRINT_REQUIRED_FIELDS = {
    "id",
    "name",
    "composition_family",
    "silhouette",
    "anchor_object",
    "spatial_system",
    "overlap_strategy",
    "depth_strategy",
    "shape_grammar",
    "page_count",
    "page_topology",
    "route_roles",
    "content_depth",
    "signature",
}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def all_cards():
    return {
        "patterns": load_json(KNOWLEDGE_DIR / "patterns.json")["patterns"],
        "principles": load_json(KNOWLEDGE_DIR / "principles.json")["principles"],
        "styles": load_json(KNOWLEDGE_DIR / "styles.json")["styles"],
        "negative_patterns": load_json(KNOWLEDGE_DIR / "negative-patterns.json")["patterns"],
    }


def fingerprints():
    payload = load_json(KNOWLEDGE_DIR / "template-fingerprints.json")
    return payload, payload["fingerprints"]


def retrieve(brief, fps=None):
    cards = all_cards()
    if fps is None:
        _, fps = fingerprints()
    return build_direction_set(
        brief,
        patterns=cards["patterns"],
        principles=cards["principles"],
        styles=cards["styles"],
        negative_patterns=cards["negative_patterns"],
        fingerprints=fps,
    )


class FingerprintKnowledgeTests(unittest.TestCase):
    def test_all_303_templates_have_a_runtime_fingerprint(self):
        payload, fps = fingerprints()
        self.assertEqual(payload["count"], 303)
        self.assertEqual(len(fps), 303)
        self.assertEqual(len({item["id"] for item in fps}), 303)
        self.assertEqual(len({item["composition_family"] for item in fps}), 18)

    def test_every_fingerprint_contains_spatial_composition_fields(self):
        _, fps = fingerprints()
        for fingerprint in fps:
            with self.subTest(id=fingerprint["id"]):
                self.assertTrue(FINGERPRINT_REQUIRED_FIELDS.issubset(fingerprint))
                for field in FINGERPRINT_REQUIRED_FIELDS - {"id", "page_count", "route_roles"}:
                    self.assertIsInstance(fingerprint[field], str)
                    self.assertTrue(fingerprint[field].strip())
                self.assertGreaterEqual(int(fingerprint["page_count"]), 1)
                self.assertTrue(fingerprint["route_roles"])
                self.assertNotEqual(
                    fingerprint["signature"].strip(),
                    fingerprint["composition_family"].strip(),
                    "signature must encode more than a family label",
                )

    def test_fingerprint_page_topology_covers_templates_without_source_text(self):
        _, fps = fingerprints()
        topologies = {item["page_topology"] for item in fps}
        depths = {item["content_depth"] for item in fps}
        self.assertIn("single-scroll-rich", topologies)
        self.assertIn("multi-page-service-map", topologies)
        self.assertTrue(depths.issubset({"standard", "rich", "deep"}))
        serialized = json.dumps(fps, ensure_ascii=False)
        self.assertNotIn("Pages & Sections", serialized)
        self.assertNotIn("DESIGN.md", serialized)

    def test_fingerprint_provenance_is_one_to_one(self):
        _, fps = fingerprints()
        provenance = load_json(PROVENANCE_DIR / "template-fingerprints-provenance.json")
        sources = provenance["sources"]
        runtime_ids = {item["id"] for item in fps}
        provenance_ids = {item["fingerprint_id"] for item in sources}
        self.assertEqual(provenance["count"], 303)
        self.assertEqual(len(sources), 303)
        self.assertEqual(runtime_ids, provenance_ids)
        self.assertEqual(len({item["source_slug"] for item in sources}), 303)
        self.assertEqual(len({item["sha1"] for item in sources}), 303)

    def test_runtime_fingerprints_do_not_embed_template_identity_or_documents(self):
        runtime_text = "\n".join(
            path.read_text(encoding="utf-8") for path in KNOWLEDGE_DIR.glob("*.json")
        )
        catalog = load_json(PROVENANCE_DIR / "source-catalog.json")
        self.assertEqual(catalog["count"], 303)
        for template in catalog["templates"]:
            with self.subTest(slug=template["slug"]):
                self.assertNotIn(template["slug"], runtime_text)
                self.assertNotIn(template["title"], runtime_text)
                if template["tagline"]:
                    self.assertNotIn(template["tagline"], runtime_text)
        self.assertNotIn("```", runtime_text)
        self.assertNotIn("DESIGN.md", runtime_text)
        self.assertNotIn("prompt.md", runtime_text)


class FingerprintRetrievalTests(unittest.TestCase):
    def test_retrieval_scans_all_303_but_loads_only_fingerprint_cards(self):
        result = retrieve(high_brief())
        limits = result["limits"]
        self.assertEqual(limits["template_fingerprints_available"], 303)
        self.assertEqual(limits["template_documents_loaded"], 0)
        self.assertLessEqual(
            limits["template_fingerprints_loaded"],
            limits["max_directions"] * limits["max_fingerprints_per_direction"],
        )
        self.assertGreater(limits["template_fingerprints_loaded"], 0)

    def test_directions_differ_by_composition_family_and_signature(self):
        result = retrieve(high_brief())
        self.assertGreaterEqual(len(result["directions"]), 2)
        families = [item["composition_family"] for item in result["directions"]]
        signatures = [item["composition_signature"] for item in result["directions"]]
        self.assertEqual(len(families), len(set(families)))
        self.assertEqual(len(signatures), len(set(signatures)))
        for direction in result["directions"]:
            self.assertTrue(direction["silhouette"])
            self.assertTrue(direction["anchor_object"])
            self.assertTrue(direction["spatial_system"])
            self.assertTrue(direction["overlap_strategy"])
            self.assertTrue(direction["page_topology"])
            self.assertGreaterEqual(direction["page_count"], 1)
            self.assertTrue(direction["route_roles"])
            self.assertIn(direction["content_depth"], {"standard", "rich", "deep"})

    def test_each_direction_uses_at_most_three_distinct_families(self):
        result = retrieve(monitor_brief())
        by_id = {item["id"]: item for item in fingerprints()[1]}
        for direction in result["directions"]:
            with self.subTest(direction=direction["id"]):
                ids = direction["template_fingerprint_ids"]
                self.assertGreaterEqual(len(ids), 1)
                self.assertLessEqual(len(ids), 3)
                families = [by_id[fingerprint_id]["composition_family"] for fingerprint_id in ids]
                self.assertEqual(len(families), len(set(families)))

    def test_different_briefs_change_the_leading_composition(self):
        restaurant = retrieve(high_brief())["directions"][0]
        operations = retrieve(monitor_brief())["directions"][0]
        self.assertNotEqual(restaurant["composition_family"], operations["composition_family"])
        self.assertNotEqual(restaurant["composition_signature"], operations["composition_signature"])
        self.assertNotEqual(restaurant["silhouette"], operations["silhouette"])

    def test_fingerprint_content_changes_composition_signature(self):
        fps = deepcopy(fingerprints()[1])
        baseline = retrieve(high_brief(), fps)["directions"][0]
        target_id = baseline["template_fingerprint_ids"][0]
        for fingerprint in fps:
            if fingerprint["id"] == target_id:
                fingerprint["silhouette"] = "test silhouette that must reach the direction"
                fingerprint["signature"] = "test-family / test silhouette / test anchor"
                fingerprint["composition_family"] = "test-family"
                break
        changed = retrieve(high_brief(), fps)["directions"][0]
        self.assertIn(target_id, changed["template_fingerprint_ids"])
        self.assertEqual(changed["composition_signature"], "test-family / test silhouette / test anchor")
        self.assertIn("test silhouette", changed["silhouette"])

    def test_without_fingerprints_retrieval_has_no_spatial_claim(self):
        result = retrieve(high_brief(), [])
        self.assertEqual(result["limits"]["template_fingerprints_available"], 0)
        self.assertEqual(result["limits"]["template_fingerprints_loaded"], 0)
        for direction in result["directions"]:
            self.assertEqual(direction["template_fingerprint_ids"], [])
            self.assertFalse(direction["composition_signature"])
            self.assertFalse(direction["silhouette"])


if __name__ == "__main__":
    unittest.main()
