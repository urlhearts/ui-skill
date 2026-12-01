#!/usr/bin/env python3
"""Validate how retrieved design sources are used in a chosen direction.

The point of this module is not to reward "originality" as a vibe.  It makes
the reuse budget explicit and machine-checkable: a direction must name which
dimension came from which source, must transform every borrowed move for the
current brief, and must synthesize at least two dimensions from the content or
from principles rather than inheriting a complete skeleton.

Two questions are kept separate:

``ledger_shape_errors``
    Is there a complete, machine-readable reuse ledger at all?  A missing or
    malformed ledger is *unverifiable*; it says nothing about how much was
    copied.

``reuse_policy_errors``
    Given a readable ledger, does it stay inside the reuse budget?  A readable
    ledger can still describe an almost unchanged layout; that is evidence, not
    an absence of evidence.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Mapping

REUSE_DIMENSIONS = (
    "outline",
    "anchor_object",
    "information_order",
    "navigation",
    "interaction",
)
CONCRETE_SOURCE_TYPES = {"pattern", "fingerprint"}
INDEPENDENT_SOURCE_TYPES = {"principle", "content_synthesis"}
SOURCE_TYPES = CONCRETE_SOURCE_TYPES | INDEPENDENT_SOURCE_TYPES
COPY_PHRASES = ("copy", "same as", "unchanged", "原样", "照抄", "直接套用", "复制")
STRUCTURAL_ANCHOR_DIMENSIONS = {"information_order", "navigation", "interaction"}


def _text(value: Any) -> str:
    return str(value or "").strip()


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _dimensions(ledger: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return [item for item in _as_list(ledger.get("dimensions")) if isinstance(item, Mapping)]


def _copy_phrase_found(transformation: str) -> bool:
    lowered = transformation.casefold()
    return any(phrase in lowered for phrase in COPY_PHRASES)


def ledger_shape_errors(direction: Mapping[str, Any]) -> list[str]:
    """Return errors that make the reuse ledger unreadable or incomplete.

    These errors mean the audit cannot tell how much was reused.  They are
    deliberately separated from budget violations, which are readable evidence
    of over-reuse and should be classified as ``unchanged`` or ``partial``
    rather than hidden behind ``unverifiable``.
    """

    errors: list[str] = []
    ledger = direction.get("pattern_use")
    if not isinstance(ledger, Mapping):
        return ["chosen direction requires pattern_use (reuse ledger)"]

    if ledger.get("complete_layout") is not False:
        errors.append("pattern_use.complete_layout must be false; a retrieved source cannot supply a complete layout")

    open_slots = _as_list(ledger.get("open_slots"))
    if len([item for item in open_slots if _text(item)]) < 3:
        errors.append("pattern_use.open_slots must contain at least three decisions the implementer must invent")

    new_moves = [item for item in _as_list(ledger.get("new_moves")) if _text(item)]
    if len(new_moves) < 2:
        errors.append("pattern_use.new_moves must contain at least two brief-specific moves")

    rejected = [item for item in _as_list(ledger.get("rejected_from_source")) if _text(item)]
    if not rejected:
        errors.append("pattern_use.rejected_from_source must name at least one source move that is deliberately not used")

    dimensions = ledger.get("dimensions")
    if not isinstance(dimensions, list):
        return errors + ["pattern_use.dimensions must be a list"]

    seen: set[str] = set()
    for index, item in enumerate(dimensions):
        if not isinstance(item, Mapping):
            errors.append(f"pattern_use.dimensions[{index}] must be an object")
            continue
        dimension = _text(item.get("dimension"))
        if dimension not in REUSE_DIMENSIONS:
            errors.append(f"pattern_use.dimensions[{index}].dimension must be one of {', '.join(REUSE_DIMENSIONS)}")
            continue
        if dimension in seen:
            errors.append(f"pattern_use.dimensions repeats {dimension}")
            continue
        seen.add(dimension)
        source_type = _text(item.get("source_type"))
        source_id = _text(item.get("source_id"))
        if source_type not in SOURCE_TYPES:
            errors.append(f"pattern_use.{dimension}.source_type must be one of {', '.join(sorted(SOURCE_TYPES))}")
        if not source_id:
            errors.append(f"pattern_use.{dimension}.source_id is required")
        if not _text(item.get("move")):
            errors.append(f"pattern_use.{dimension}.move is required")
        transformation = _text(item.get("transformation"))
        if len(transformation) < 8:
            errors.append(f"pattern_use.{dimension}.transformation must explain the brief-specific change")

    for dimension in REUSE_DIMENSIONS:
        if dimension not in seen:
            errors.append(f"pattern_use.dimensions must cover {dimension}")

    return errors


def reuse_policy_errors(direction: Mapping[str, Any]) -> list[str]:
    """Return budget violations for a readable ledger.

    A non-empty result is not "unknown reuse"; it is a ledger that admits a
    source was used too broadly or that a borrowed move was copied verbatim.
    """

    ledger = direction.get("pattern_use")
    if not isinstance(ledger, Mapping) or ledger_shape_errors(direction):
        return []

    errors: list[str] = []
    dimensions = _dimensions(ledger)
    source_counts: Counter[str] = Counter()
    independent = 0
    anchor_id = _text(direction.get("anchor_pattern_id"))
    anchor_structural = 0

    for item in dimensions:
        dimension = _text(item.get("dimension"))
        source_type = _text(item.get("source_type"))
        source_id = _text(item.get("source_id"))
        if _copy_phrase_found(_text(item.get("transformation"))):
            errors.append(f"pattern_use.{dimension}.transformation must describe a transformation, not copying")
        if source_type in INDEPENDENT_SOURCE_TYPES:
            independent += 1
        if source_type in CONCRETE_SOURCE_TYPES and source_id:
            source_counts[source_id] += 1
        if anchor_id and source_id == anchor_id and dimension in STRUCTURAL_ANCHOR_DIMENSIONS:
            anchor_structural += 1

    if source_counts and max(source_counts.values()) > 2:
        worst = source_counts.most_common(1)[0][0]
        errors.append(f"pattern_use lets one retrieved source own more than two dimensions: {worst}")

    if independent < 2:
        errors.append("pattern_use must synthesize at least two dimensions from principles or the brief's content model")

    if anchor_structural == 3:
        errors.append("pattern_use lets the anchor pattern supply the complete structural trio: information_order, navigation, and interaction")

    return errors


def pattern_use_errors(direction: Mapping[str, Any]) -> list[str]:
    """Return every contract error for one direction's reuse ledger."""

    return ledger_shape_errors(direction) + reuse_policy_errors(direction)


def reuse_summary(direction: Mapping[str, Any]) -> dict[str, Any]:
    """Classify a direction as composed, partial, unchanged, or unverifiable.

    ``unverifiable`` means there is no readable ledger.  ``unchanged`` means the
    ledger is readable and admits that one source supplied most of the page or
    that a borrowed move was copied verbatim.  The two must not be conflated:
    otherwise old, copy-heavy runs quietly pass as "unknown" and the audit can
    never report the failure the user actually observed.
    """

    shape_errors = ledger_shape_errors(direction)
    if shape_errors:
        return {
            "level": "unverifiable",
            "dominant_source": "",
            "dominant_share": None,
            "independent_dimensions": 0,
            "borrowed_dimensions": 0,
            "errors": shape_errors,
            "schema_errors": shape_errors,
            "policy_errors": [],
        }

    ledger = direction["pattern_use"]
    dimensions = _dimensions(ledger)
    counts: Counter[str] = Counter(
        _text(item.get("source_id"))
        for item in dimensions
        if _text(item.get("source_type")) in CONCRETE_SOURCE_TYPES and _text(item.get("source_id"))
    )
    independent = sum(
        1 for item in dimensions if _text(item.get("source_type")) in INDEPENDENT_SOURCE_TYPES
    )
    dominant_source = counts.most_common(1)[0][0] if counts else ""
    dominant_share = round(counts.most_common(1)[0][1] / 5, 2) if counts else 0.0
    anchor_id = _text(direction.get("anchor_pattern_id"))
    anchor_trio = sum(
        1
        for item in dimensions
        if anchor_id
        and _text(item.get("source_id")) == anchor_id
        and _text(item.get("dimension")) in STRUCTURAL_ANCHOR_DIMENSIONS
    )
    copied_verbatim = any(
        _copy_phrase_found(_text(item.get("transformation"))) for item in dimensions
    )
    policy_errors = reuse_policy_errors(direction)

    if copied_verbatim or dominant_share >= 0.8 or anchor_trio == 3 or independent == 0:
        level = "unchanged"
    elif dominant_share >= 0.6 or independent < 2:
        level = "partial"
    else:
        level = "composed"

    return {
        "level": level,
        "dominant_source": dominant_source,
        "dominant_share": dominant_share,
        "independent_dimensions": independent,
        "borrowed_dimensions": len(dimensions) - independent,
        "errors": policy_errors,
        "schema_errors": [],
        "policy_errors": policy_errors,
    }
