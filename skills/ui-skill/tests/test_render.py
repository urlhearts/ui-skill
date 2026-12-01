import re
from copy import deepcopy
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from render_artifacts import (  # noqa: E402
    REQUIRED_PROMPT_SECTIONS,
    render_candidates,
    render_design,
    render_prompt,
    validate_prompt,
    validate_spec,
)
from tests.common import make_spec  # noqa: E402


class RenderTests(unittest.TestCase):
    def test_prompt_contains_all_required_sections(self):
        prompt = render_prompt(make_spec())
        for section in REQUIRED_PROMPT_SECTIONS:
            self.assertIn(f"## {section}", prompt)

    def test_prompt_contains_acceptance_matrix(self):
        prompt = render_prompt(make_spec())
        self.assertIn("| ID | Category | Criterion | Check | Evidence |", prompt)
        self.assertIn("AC-01", prompt)
        self.assertIn("AC-07", prompt)

    def test_design_contains_composition_and_visual_system(self):
        design = render_design(make_spec())
        self.assertIn("# 潮汐餐桌 — Design System", design)
        self.assertIn("## Direction", design)
        self.assertIn("## Pattern Composition", design)
        self.assertIn("## Visual System", design)

    def test_rendered_markdown_has_no_double_bullets(self):
        spec = make_spec()
        for text in (render_design(spec), render_prompt(spec)):
            self.assertNotIn("\n- - ", text)

    def test_validate_prompt_detects_missing_section(self):
        spec = make_spec()
        prompt = render_prompt(spec).replace("## Accessibility", "## A11y Notes")
        errors = validate_prompt(prompt, spec)
        self.assertTrue(any("Accessibility" in error for error in errors))

    def test_validate_spec_requires_spatial_composition(self):
        spec = deepcopy(make_spec())
        del spec["layout"]["composition"]
        errors = validate_spec(spec)
        self.assertTrue(any("layout.composition" in error for error in errors))

    def test_validate_spec_requires_structural_breaks(self):
        spec = deepcopy(make_spec())
        spec["layout"]["composition"]["structural_breaks"] = []
        errors = validate_spec(spec)
        self.assertTrue(any("structural_breaks" in error for error in errors))

    def test_design_and_prompt_encode_fingerprint_geometry(self):
        spec = make_spec()
        composition = spec["layout"]["composition"]
        design = render_design(spec)
        prompt = render_prompt(spec)
        self.assertIn("### Template Fingerprint Composition", design)
        self.assertIn("### Spatial Composition", prompt)
        for text in (design, prompt):
            self.assertIn(composition["silhouette"], text)
            self.assertIn(composition["anchor_object"], text)
            self.assertIn(composition["spatial_system"], text)
            self.assertIn(composition["structural_breaks"][0], text)
            self.assertIn("统一圆角、统一阴影、换色或加渐变都不算实现非方正构图", text)


    def test_validate_spec_requires_page_map(self):
        spec = deepcopy(make_spec())
        del spec["pages"]
        errors = validate_spec(spec)
        self.assertTrue(any("pages" in error for error in errors))

    def test_validate_spec_rejects_five_page_standard_build(self):
        spec = deepcopy(make_spec())
        spec["pages"] = spec["pages"][:5]
        kept = {page["id"] for page in spec["pages"]}
        for page in spec["pages"]:
            page["links_to"] = [link for link in page["links_to"] if link in kept]
        spec["site_map"]["navigation"] = [page["id"] for page in spec["pages"]]
        errors = validate_spec(spec)
        self.assertTrue(any("6-8 connected routes" in error for error in errors))

    def test_validate_spec_requires_four_substantive_sections_per_page(self):
        spec = deepcopy(make_spec())
        spec["pages"][0]["sections"] = spec["pages"][0]["sections"][:3]
        errors = validate_spec(spec)
        self.assertTrue(any("sections" in error and "four" in error for error in errors))

    def test_compact_scale_allows_four_routes_only_with_evidence(self):
        spec = deepcopy(make_spec())
        spec["pages"] = spec["pages"][:4]
        kept = {page["id"] for page in spec["pages"]}
        for page in spec["pages"]:
            page["links_to"] = [link for link in page["links_to"] if link in kept]
        spec["site_map"]["scale"] = "compact"
        spec["site_map"]["navigation"] = [page["id"] for page in spec["pages"]]
        spec["site_map"]["compact_evidence"] = "用户明确说只要四页精简版"
        self.assertEqual(validate_spec(spec), [])
        del spec["site_map"]["compact_evidence"]
        errors = validate_spec(spec)
        self.assertTrue(any("compact_evidence" in error for error in errors))

    def test_validate_spec_requires_navigation_coverage(self):
        spec = deepcopy(make_spec())
        spec["site_map"]["navigation"] = spec["site_map"]["navigation"][:-1]
        errors = validate_spec(spec)
        self.assertTrue(any("navigation omits pages" in error for error in errors))

    def test_validate_spec_rejects_duplicate_page_purpose(self):
        spec = deepcopy(make_spec())
        spec["pages"][1]["purpose"] = spec["pages"][0]["purpose"]
        errors = validate_spec(spec)
        self.assertTrue(any("duplicates another page purpose" in error for error in errors))

    def test_validate_spec_rejects_broken_page_links(self):
        spec = deepcopy(make_spec())
        spec["pages"][0]["links_to"].append("missing-page")
        errors = validate_spec(spec)
        self.assertTrue(any("unknown page" in error for error in errors))

    def test_validate_spec_requires_content_inventory(self):
        spec = deepcopy(make_spec())
        del spec["content_inventory"]
        errors = validate_spec(spec)
        self.assertTrue(any("content_inventory" in error for error in errors))

    def test_prompt_renders_page_table_and_every_section(self):
        spec = make_spec()
        prompt = render_prompt(spec)
        self.assertIn("| Page | Route | Role | Sections | Links |", prompt)
        self.assertIn("标准完整站点，共 **6 个互联页面**", prompt)
        self.assertIn("每个页面至少包含 4 个实质 section", prompt)
        for page in spec["pages"]:
            self.assertIn(page["path"], prompt)
            self.assertIn(page["title"], prompt)
            for section in page["sections"]:
                self.assertIn(section["label"], prompt)

    def test_validate_prompt_detects_missing_page_route(self):
        spec = make_spec()
        prompt = render_prompt(spec).replace("/book/", "/rsvp/")
        errors = validate_prompt(prompt, spec)
        self.assertTrue(any("page route" in error for error in errors))

    def test_validate_spec_requires_acceptance_categories(self):
        spec = make_spec()
        spec["acceptance_criteria"] = [spec["acceptance_criteria"][0]]
        errors = validate_spec(spec)
        self.assertTrue(any("acceptance" in error.lower() for error in errors))

    def test_validate_spec_requires_complete_information_architecture(self):
        spec = deepcopy(make_spec())
        del spec["information_architecture"][0]["actions"]
        errors = validate_spec(spec)
        self.assertTrue(any("content_objects" in error or "actions" in error for error in errors))

    def test_validate_spec_requires_two_content_objects_with_fields(self):
        spec = deepcopy(make_spec())
        spec["content"]["objects"] = spec["content"]["objects"][:1]
        errors = validate_spec(spec)
        self.assertTrue(any("at least two" in error for error in errors))

    def test_validate_spec_requires_palette_roles_and_typography(self):
        spec = deepcopy(make_spec())
        spec["visual_direction"]["palette"] = {"surface": "#fff", "text": "#111"}
        spec["visual_direction"]["typography"] = {"body": "System sans"}
        errors = validate_spec(spec)
        self.assertTrue(any("palette" in error for error in errors))
        self.assertTrue(any("typography.display" in error for error in errors))

    def test_validate_spec_rejects_multiple_chosen_directions(self):
        spec = deepcopy(make_spec())
        spec["directions"].append(deepcopy(spec["directions"][0]))
        spec["directions"][1]["id"] = "d2"
        spec["directions"][1]["chosen"] = True
        errors = validate_spec(spec)
        self.assertTrue(any("only one direction" in error for error in errors))

    def test_validate_prompt_allows_defined_variables_only(self):
        spec = make_spec()
        spec["don'ts"].append("不要硬编码 [UNDEFINED_TOKEN]。")
        prompt = render_prompt(spec)
        errors = validate_prompt(prompt, spec)
        self.assertTrue(any("UNDEFINED_TOKEN" in error for error in errors))

    def test_rendered_prompt_has_no_unfinished_placeholders(self):
        prompt = render_prompt(make_spec())
        self.assertIsNone(re.search(r"\b(TBD|TODO)\b", prompt))


def _replace_cjk(value):
    if isinstance(value, dict):
        return {key: _replace_cjk(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_replace_cjk(item) for item in value]
    if isinstance(value, str) and re.search(r"[\u3400-\u9fff]", value):
        return "Sample English text"
    return value


class EnglishRenderTests(unittest.TestCase):
    def test_english_spec_renders_english_scaffolding_only(self):
        spec = _replace_cjk(deepcopy(make_spec()))
        spec["project"]["language"] = "en"
        design = render_design(spec)
        prompt = render_prompt(spec)
        for text in (design, prompt):
            self.assertIsNone(re.search(r"[\u3400-\u9fff]", text))
        self.assertIn("Implement the following product as a runnable front-end experience:", prompt)
        self.assertIn("Anti-rectangular constraint", design)
        self.assertIn("Do not claim the build passed acceptance", prompt)

    def test_english_prompt_keeps_required_contract_sections(self):
        spec = _replace_cjk(deepcopy(make_spec()))
        spec["project"]["language"] = "en"
        prompt = render_prompt(spec)
        self.assertEqual(validate_prompt(prompt, spec), [])
        for section in REQUIRED_PROMPT_SECTIONS:
            self.assertIn(f"## {section}", prompt)
        self.assertIn("6-8 route range", prompt)
        self.assertIn("at least four substantive sections", prompt)

    def test_compact_prompt_names_the_evidence_bound_exception(self):
        spec = _replace_cjk(deepcopy(make_spec()))
        spec["project"]["language"] = "en"
        spec["site_map"]["scale"] = "compact"
        spec["site_map"]["compact_evidence"] = "User explicitly asked for a four-route compact build."
        prompt = render_prompt(spec)
        self.assertIn("explicitly compact", prompt)
        self.assertIn("at least four substantive sections", prompt)

    def test_english_candidate_bundle_renders_without_cjk(self):
        bundle = {
            "language": "en",
            "confidence": {
                "level": "low",
                "score": 0.42,
                "critical_missing": ["primary_job"],
                "reasons": ["primary_job: missing"],
            },
            "delivery": {"mode": "build"},
            "unknowns": ["Will launch need accounts or postage rules?"],
            "directions": [
                {
                    "title": "Play Diorama × Warm Editorial",
                    "thesis": "Use the cut-earth island silhouette to carry the seed index.",
                    "tradeoff": "Limit decoration so the specimen structure serves the task.",
                    "question": "Should the island remain the primary navigation surface?",
                    "risk": "Do not turn the specimen tags into a uniform card grid.",
                    "match_reasons": ["job: browse,filter"],
                }
            ],
        }
        text = render_candidates(bundle)
        self.assertIsNone(re.search(r"[\u3400-\u9fff]", text))
        self.assertIn("## Confidence", text)
        self.assertIn("Waiting for critical information", text)
        self.assertIn("Facet hits: job browse / filter", text)
        self.assertIn("## Open Questions", text)
        self.assertIn("## Next Step", text)

        bundle_without_language = deepcopy(bundle)
        bundle_without_language.pop("language")
        default_text = render_candidates(bundle_without_language)
        self.assertIsNone(re.search(r"[\u3400-\u9fff]", default_text))
        self.assertIn("Waiting for critical information", default_text)


if __name__ == "__main__":
    unittest.main()
