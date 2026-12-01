import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from reuse_policy import (  # noqa: E402
    ledger_shape_errors,
    pattern_use_errors,
    reuse_policy_errors,
    reuse_summary,
)

DIMENSIONS = ("outline", "anchor_object", "information_order", "navigation", "interaction")


def dimension(name, source_type, source_id, transformation=None):
    return {
        "dimension": name,
        "source_type": source_type,
        "source_id": source_id,
        "move": f"borrowed move for {name}",
        "transformation": transformation
        or f"Rebuild {name} around this brief's own objects and reading order, not the source example.",
    }


def direction(dimensions, anchor="anchor-card"):
    return {
        "id": "d1",
        "anchor_pattern_id": anchor,
        "pattern_use": {
            "complete_layout": False,
            "open_slots": ["opening gesture", "mobile order", "empty state"],
            "new_moves": ["a brief-specific status object", "a brief-specific proof rhythm"],
            "rejected_from_source": ["the source's flat category header"],
            "dimensions": dimensions,
        },
    }


class ReusePolicyTests(unittest.TestCase):
    def test_missing_ledger_is_unverifiable(self):
        summary = reuse_summary({"id": "d1", "anchor_pattern_id": "anchor-card"})
        self.assertEqual(summary["level"], "unverifiable")
        self.assertTrue(summary["schema_errors"])

    def test_composed_ledger_passes(self):
        item = direction(
            [
                dimension("outline", "fingerprint", "fp-1"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "principle", "task-first"),
                dimension("navigation", "content_synthesis", "content-model"),
                dimension("interaction", "principle", "state-visibility"),
            ]
        )
        self.assertEqual(pattern_use_errors(item), [])
        summary = reuse_summary(item)
        self.assertEqual(summary["level"], "composed")
        self.assertEqual(summary["independent_dimensions"], 3)
        self.assertEqual(summary["dominant_share"], 0.2)

    def test_partial_ledger_is_readable_but_flagged(self):
        item = direction(
            [
                dimension("outline", "pattern", "anchor-card"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "pattern", "anchor-card"),
                dimension("navigation", "principle", "task-first"),
                dimension("interaction", "content_synthesis", "content-model"),
            ]
        )
        self.assertTrue(reuse_policy_errors(item))
        summary = reuse_summary(item)
        self.assertEqual(summary["level"], "partial")
        self.assertEqual(summary["dominant_share"], 0.6)

    def test_unchanged_ledger_is_readable_not_unverifiable(self):
        item = direction(
            [
                dimension("outline", "pattern", "anchor-card"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "pattern", "anchor-card"),
                dimension("navigation", "pattern", "anchor-card"),
                dimension("interaction", "principle", "task-first"),
            ]
        )
        self.assertTrue(reuse_policy_errors(item))
        summary = reuse_summary(item)
        self.assertEqual(summary["level"], "unchanged")
        self.assertEqual(summary["dominant_share"], 0.8)
        self.assertEqual(summary["schema_errors"], [])

    def test_anchor_structural_trio_is_unchanged(self):
        item = direction(
            [
                dimension("outline", "fingerprint", "fp-1"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "pattern", "anchor-card"),
                dimension("navigation", "pattern", "anchor-card"),
                dimension("interaction", "pattern", "anchor-card"),
            ]
        )
        summary = reuse_summary(item)
        self.assertEqual(summary["level"], "unchanged")
        self.assertTrue(any("structural trio" in error for error in summary["errors"]))

    def test_same_source_three_dimensions_fails_budget(self):
        item = direction(
            [
                dimension("outline", "pattern", "anchor-card"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "pattern", "anchor-card"),
                dimension("navigation", "principle", "task-first"),
                dimension("interaction", "content_synthesis", "content-model"),
            ]
        )
        errors = pattern_use_errors(item)
        self.assertTrue(any("more than two dimensions" in error for error in errors))

    def test_copy_language_fails_and_reads_as_unchanged(self):
        item = direction(
            [
                dimension("outline", "fingerprint", "fp-1", "Same as the source layout."),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "principle", "task-first"),
                dimension("navigation", "content_synthesis", "content-model"),
                dimension("interaction", "principle", "state-visibility"),
            ]
        )
        self.assertTrue(any("not copying" in error for error in pattern_use_errors(item)))
        self.assertEqual(reuse_summary(item)["level"], "unchanged")

    def test_missing_dimension_is_unverifiable(self):
        item = direction(
            [
                dimension("outline", "fingerprint", "fp-1"),
                dimension("anchor_object", "pattern", "anchor-card"),
                dimension("information_order", "principle", "task-first"),
                dimension("navigation", "content_synthesis", "content-model"),
            ]
        )
        self.assertTrue(ledger_shape_errors(item))
        self.assertEqual(reuse_summary(item)["level"], "unverifiable")


if __name__ == "__main__":
    unittest.main()
