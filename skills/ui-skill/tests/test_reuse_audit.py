import json
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from render_artifacts import validate_spec  # noqa: E402
from reuse_audit import audit_suite, extract_structure  # noqa: E402
from tests.common import make_spec  # noqa: E402

DIMENSIONS = ("outline", "anchor_object", "information_order", "navigation", "interaction")


def ledger(anchor="anchor-card"):
    return {
        "complete_layout": False,
        "open_slots": ["opening gesture", "mobile order", "empty state"],
        "new_moves": ["a brief-specific status object", "a brief-specific proof rhythm"],
        "rejected_from_source": ["the source's flat category header"],
        "dimensions": [
            {
                "dimension": name,
                "source_type": source_type,
                "source_id": source_id,
                "move": f"borrowed move for {name}",
                "transformation": f"Rebuild {name} around this brief's own objects and reading order, not the source example.",
            }
            for name, source_type, source_id in (
                ("outline", "fingerprint", "fp-1"),
                ("anchor_object", "pattern", anchor),
                ("information_order", "principle", "task-first"),
                ("navigation", "content_synthesis", "content-model"),
                ("interaction", "principle", "state-visibility"),
            )
        ],
    }


def page(roles):
    sections = "\n".join(
        f'<section data-section-role="{role}"><h2>{role} heading</h2><p>Substantive body copy for {role}.</p></section>'
        for role in roles
    )
    return f"<!doctype html><html><body><main>{sections}</main></body></html>"


def write_run(root, name, roles, chosen=0, with_ledger=True, family="family-a"):
    run = root / name
    run.mkdir(parents=True)
    directions = []
    for index, direction_id in enumerate(("d1", "d2")):
        item = {
            "id": direction_id,
            "title": f"Direction {direction_id}",
            "thesis": "A brief-specific direction with a distinct thesis and tradeoff.",
            "tradeoff": "Requires original content composition.",
            "anchor_pattern_id": "anchor-card",
            "support_pattern_ids": [],
            "principle_ids": ["task-first", "state-visibility"],
            "chosen": index == chosen,
        }
        if with_ledger:
            item["pattern_use"] = ledger()
        directions.append(item)
    spec = {
        "schema_version": 1,
        "directions": directions,
        "layout": {"composition": {"composition_family": family, "fingerprint_ids": ["fp-1"]}},
    }
    (run / "design-spec.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    site = run / "site"
    site.mkdir()
    (site / "index.html").write_text(page(roles), encoding="utf-8")
    return run


class ReuseAuditTests(unittest.TestCase):
    def test_data_section_role_is_read_before_inference(self):
        structure = extract_structure(page(["opening", "index", "task", "proof", "trust", "cta"]))
        self.assertEqual(
            structure["roles"], ["opening", "index", "task", "proof", "trust", "cta"]
        )
        self.assertEqual(structure["declared_role_count"], 6)
        self.assertEqual(structure["inferred_role_count"], 0)

    def test_identical_home_sequences_are_near_duplicates(self):
        roles = ["opening", "index", "task", "proof", "trust", "cta"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_run(root, "a", roles, family="family-a")
            write_run(root, "b", roles, family="family-b")
            report = audit_suite(root)
        self.assertEqual(report["summary"]["near_duplicate_rate"], 1.0)
        self.assertTrue(any("near-duplicates" in reason for reason in report["summary"]["gate"]["reasons"]))

    def test_different_roles_and_density_are_not_near_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_run(root, "a", ["opening", "index", "detail", "task", "proof", "cta"], chosen=0, family="family-a")
            write_run(root, "b", ["story", "method", "compare", "trust"], chosen=1, family="family-b")
            report = audit_suite(root)
        self.assertEqual(report["summary"]["near_duplicate_rate"], 0.0)
        pair = report["closest_pairs"][0]
        self.assertFalse(pair["near_duplicate"])
        self.assertLess(pair["sequence_similarity"], 0.8)

    def test_first_direction_share_and_ledger_coverage_are_computed(self):
        roles = ["opening", "index", "task", "proof", "trust", "cta"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_run(root, "a", roles, chosen=0, with_ledger=True, family="family-a")
            write_run(root, "b", roles[::-1], chosen=0, with_ledger=True, family="family-b")
            write_run(root, "c", ["story", "method", "compare", "trust"], chosen=1, with_ledger=False, family="family-c")
            report = audit_suite(root, require_ledger=True)
        summary = report["summary"]
        self.assertEqual(summary["first_direction_count"], 2)
        self.assertAlmostEqual(summary["first_direction_share"], 0.667)
        self.assertAlmostEqual(summary["ledger_coverage"], 0.667)
        self.assertEqual(summary["reuse_levels"]["unverifiable"], 1)

    def test_missing_ledger_fails_when_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_run(root, "a", ["opening", "index", "task", "proof", "trust", "cta"], with_ledger=False)
            report = audit_suite(root, require_ledger=True)
        self.assertFalse(report["summary"]["gate"]["pass"])
        self.assertTrue(
            any("no valid pattern-use ledger" in reason for reason in report["summary"]["gate"]["reasons"])
        )

    def test_renderer_rejects_ledger_source_not_present_in_direction(self):
        spec = deepcopy(make_spec())
        spec["directions"][0]["pattern_use"]["dimensions"][0]["source_id"] = "ghost-fingerprint"
        errors = validate_spec(spec)
        self.assertTrue(any("ghost-fingerprint" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
