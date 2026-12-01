#!/usr/bin/env python3
"""Deterministic confidence gate for a structured UI brief."""

from __future__ import annotations

from typing import Any


DIMENSIONS = (
    "subject",
    "product_form",
    "audience",
    "primary_job",
    "core_objects",
    "state_model",
    "constraints",
)
CRITICAL_DIMENSIONS = (
    "subject",
    "product_form",
    "audience",
    "primary_job",
    "core_objects",
)
STATUS_WEIGHTS = {
    "explicit": 1.0,
    "inferred": 0.65,
    "assumed": 0.4,
    "missing": 0.0,
}
CRITICAL_WEIGHTS = {
    "subject": 0.18,
    "product_form": 0.2,
    "audience": 0.2,
    "primary_job": 0.27,
    "core_objects": 0.15,
}


def _dimension(brief: dict[str, Any], name: str) -> dict[str, Any]:
    raw = brief.get(name, {})
    if isinstance(raw, dict):
        value = raw.get("value")
        status = str(raw.get("status", "missing")).lower()
        evidence = raw.get("evidence", "")
    else:
        value = raw
        status = "explicit" if raw not in (None, "", [], {}) else "missing"
        evidence = ""
    if value in (None, "", [], {}):
        # `assumed` still needs a concrete provisional value.  An empty value is
        # missing evidence, not a license to continue with an undefined object.
        status = "missing"
    if status not in STATUS_WEIGHTS:
        status = "missing"
    return {"value": value, "status": status, "evidence": evidence}


def evaluate_confidence(brief: dict[str, Any]) -> dict[str, Any]:
    """Classify a brief as high, medium, or low confidence.

    The score reflects how well the five critical design dimensions are grounded.
    Explicit contradictions always force a low-confidence, candidate-only result.
    """

    dimensions = {name: _dimension(brief, name) for name in DIMENSIONS}
    critical = [dimensions[name] for name in CRITICAL_DIMENSIONS]
    critical_missing = [
        name
        for name in CRITICAL_DIMENSIONS
        if dimensions[name]["status"] == "missing"
    ]
    contradictions = [str(item) for item in brief.get("contradictions", []) if str(item).strip()]

    weighted_score = 0.0
    for name, weight in CRITICAL_WEIGHTS.items():
        weighted_score += weight * STATUS_WEIGHTS[dimensions[name]["status"]]

    explicit_critical = sum(
        1 for name in CRITICAL_DIMENSIONS if dimensions[name]["status"] == "explicit"
    )
    statuses = [dimensions[name]["status"] for name in CRITICAL_DIMENSIONS]
    all_at_least_assumed = all(STATUS_WEIGHTS[status] >= STATUS_WEIGHTS["assumed"] for status in statuses)
    all_grounded = all(STATUS_WEIGHTS[status] >= STATUS_WEIGHTS["inferred"] for status in statuses)

    reasons: list[str] = []
    for name in CRITICAL_DIMENSIONS:
        dimension = dimensions[name]
        reasons.append(f"{name}: {dimension['status']}")
    if contradictions:
        reasons.append("brief contains explicit contradictions")

    if contradictions or critical_missing or not all_at_least_assumed:
        level = "low"
    elif all_grounded and explicit_critical >= 2:
        level = "high"
    else:
        level = "medium"

    if level == "low" and not reasons:
        reasons.append("one or more critical dimensions are not grounded")

    return {
        "level": level,
        "score": round(weighted_score, 3),
        "should_build": level != "low",
        "critical_missing": critical_missing,
        "dimensions": dimensions,
        "reasons": reasons,
        "assumptions": [str(item) for item in brief.get("assumptions", []) if str(item).strip()],
        "contradictions": contradictions,
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Evaluate a UI brief's confidence.")
    parser.add_argument("brief", help="Path to a brief JSON file")
    parser.add_argument("--out", help="Optional path for the confidence report")
    args = parser.parse_args()

    from pathlib import Path

    payload = json.loads(Path(args.brief).read_text(encoding="utf-8"))
    report = evaluate_confidence(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
