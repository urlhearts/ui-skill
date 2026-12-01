#!/usr/bin/env python3
"""Prepare a brief for design synthesis or candidate-only review.

This is the deterministic front half of the skill:

    brief.json -> confidence.json + directions.json
    low confidence -> candidate-directions.md and no build artifacts

It reads only the five compact knowledge files (patterns, principles,
styles, negative patterns and template fingerprints).  It never opens the
template corpus, template DESIGN.md files, or template prompt.md files.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from render_artifacts import render_candidates
from portfolio import load_family_history
from retrieval import build_direction_set, load_json, sanitize_for_output


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(
    brief_path: str | Path,
    knowledge_dir: str | Path,
    out_dir: str | Path,
    history_path: str | Path | None = None,
) -> dict[str, Any]:
    """Evaluate confidence, retrieve a compact bundle, and write intermediates."""

    brief = load_json(Path(brief_path))
    knowledge = Path(knowledge_dir)
    fingerprint_path = knowledge / "template-fingerprints.json"
    fingerprints = (
        load_json(fingerprint_path).get("fingerprints", [])
        if fingerprint_path.exists()
        else []
    )
    bundle = sanitize_for_output(
        build_direction_set(
            brief,
            patterns=load_json(knowledge / "patterns.json")["patterns"],
            principles=load_json(knowledge / "principles.json")["principles"],
            styles=load_json(knowledge / "styles.json")["styles"],
            negative_patterns=load_json(knowledge / "negative-patterns.json")["patterns"],
            fingerprints=fingerprints,
            family_history=load_family_history(history_path),
        )
    )
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    _write_json(out / "confidence.json", bundle["confidence"])
    _write_json(out / "directions.json", bundle)

    candidate_path = out / "candidate-directions.md"
    if bundle["mode"] == "candidates":
        candidate_path.write_text(render_candidates(bundle).rstrip() + "\n", encoding="utf-8")
    elif candidate_path.exists():
        candidate_path.unlink()

    selection = bundle.get("selection") or {}
    return {
        "mode": bundle["mode"],
        "confidence": bundle["confidence"]["level"],
        "selected_direction_id": bundle["selected_direction_id"],
        "selection_required": bool(selection.get("required")),
        "recommended_direction_id": selection.get("recommended_direction_id"),
        "direction_count": len(bundle["directions"]),
        "out_dir": str(out),
        "candidate_directions": str(candidate_path) if bundle["mode"] == "candidates" else None,
        "history_path": str(history_path) if history_path else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare confidence and direction candidates for a UI brief.")
    parser.add_argument("--brief", required=True)
    parser.add_argument(
        "--knowledge",
        default=str(Path(__file__).resolve().parent.parent / "knowledge"),
    )
    parser.add_argument("--out-dir", default=".ui-skill")
    parser.add_argument(
        "--history",
        help="Optional shared composition-family ledger for batch work; pass the same path to every build.",
    )
    args = parser.parse_args()
    result = prepare(args.brief, args.knowledge, args.out_dir, args.history)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
