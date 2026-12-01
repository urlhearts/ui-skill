#!/usr/bin/env python3
"""Run a batch of briefs through retrieval and report composition diversity.

This is the cross-run counterpart of ``reuse_audit.py``.  It answers:

* how often the first listed direction becomes the recommendation;
* how concentrated the recommended composition families are;
* whether every direction carries an enforceable reuse budget.

It does not claim that a model built seven pages.  It audits the retrieval
distribution that feeds those builds, and can record the recommended family
into the shared history so the next brief is scheduled away from it.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from portfolio import record_family_choice
from prepare import prepare

DEFAULT_REQUIRED_BUDGET_KEYS = {"source_contributions", "must_transform", "ledger_contract"}


def _load_briefs(path: Path) -> list[tuple[str, dict[str, Any]]]:
    if path.is_dir():
        return [
            (child.stem, json.loads(child.read_text(encoding="utf-8")))
            for child in sorted(path.glob("*.json"))
            if child.is_file()
        ]
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return [(str(item.get("name") or f"brief-{index + 1}"), item) for index, item in enumerate(payload)]
    if isinstance(payload, dict) and isinstance(payload.get("briefs"), list):
        return [(str(item.get("name") or f"brief-{index + 1}"), item) for index, item in enumerate(payload["briefs"])]
    raise SystemExit("briefs must be a directory, a JSON array, or an object with a 'briefs' array")


def run_regression(
    briefs: list[tuple[str, dict[str, Any]]],
    *,
    knowledge_dir: Path,
    out_dir: Path,
    history_path: Path | None,
    record: bool,
) -> dict[str, Any]:
    rows = []
    for name, brief in briefs:
        run_dir = out_dir / name
        run_dir.mkdir(parents=True, exist_ok=True)
        brief_path = run_dir / "brief.json"
        brief_path.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = prepare(brief_path, knowledge_dir, run_dir / ".ui-skill", history_path)
        bundle = json.loads((run_dir / ".ui-skill" / "directions.json").read_text(encoding="utf-8"))
        directions = [item for item in bundle.get("directions", []) if isinstance(item, dict)]
        selection = bundle.get("selection") or {}
        recommended_id = selection.get("recommended_direction_id")
        chosen = next((item for item in directions if item.get("id") == recommended_id), directions[0])
        family = str(chosen.get("composition_family") or chosen.get("id") or "")
        budgets_ok = all(
            DEFAULT_REQUIRED_BUDGET_KEYS.issubset(set((item.get("reuse_budget") or {}).keys()))
            for item in directions
        )
        selected_id = str(chosen.get("id") or "")
        rows.append(
            {
                "name": name,
                "mode": result["mode"],
                "confidence": result["confidence"],
                "direction_count": len(directions),
                "recommended_id": selected_id,
                "recommended_rank": int(chosen.get("retrieval_rank", 0) or 0),
                "first_direction": bool(directions and chosen is directions[0]),
                "composition_family": family,
                "anchor_pattern_id": str(chosen.get("anchor_pattern_id") or ""),
                "tie_break": str((selection.get("recommendation") or {}).get("tie_break") or ""),
                "budget_complete": budgets_ok,
            }
        )
        if record and history_path:
            record_family_choice(history_path, family, brief_id=name)

    families = Counter(row["composition_family"] for row in rows)
    anchors = Counter(row["anchor_pattern_id"] for row in rows if row["anchor_pattern_id"])
    ranks = Counter(row["recommended_rank"] for row in rows)
    first_count = sum(1 for row in rows if row["first_direction"])
    budget_count = sum(1 for row in rows if row["budget_complete"])
    dominant_family, dominant_count = (families.most_common(1) or [("", 0)])[0]
    summary = {
        "run_count": len(rows),
        "first_direction_count": first_count,
        "first_direction_share": round(first_count / len(rows), 3) if rows else 0.0,
        "dominant_family": dominant_family,
        "dominant_family_share": round(dominant_count / len(rows), 3) if rows else 0.0,
        "distinct_family_count": len(families),
        "family_counts": dict(families.most_common()),
        "anchor_counts": dict(anchors.most_common()),
        "recommended_rank_counts": dict(sorted(ranks.items())),
        "budget_coverage": round(budget_count / len(rows), 3) if rows else 0.0,
    }
    reasons = []
    if summary["first_direction_share"] > 0.6:
        reasons.append("the first listed direction is still acting like a default")
    if summary["dominant_family_share"] > 0.5:
        reasons.append(f"composition family {dominant_family!r} exceeds 50% of the batch")
    if len(rows) >= 6 and summary["distinct_family_count"] < 3:
        reasons.append("fewer than three composition families across a six-plus-brief batch")
    if summary["budget_coverage"] < 1.0:
        reasons.append("some directions lack a complete reuse budget")
    summary["gate"] = {"pass": not reasons, "reasons": reasons}
    return {"schema_version": 1, "mode": "retrieval-diversity", "summary": summary, "runs": rows}


def render_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Retrieval Diversity Regression",
        "",
        "This report measures whether similar briefs are being routed to distinguishable compositions before any page is built.",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Briefs | {summary['run_count']} |",
        f"| First direction recommended | {summary['first_direction_count']}/{summary['run_count']} ({summary['first_direction_share']:.0%}) |",
        f"| Dominant family | `{summary['dominant_family']}` ({summary['dominant_family_share']:.0%}) |",
        f"| Distinct families | {summary['distinct_family_count']} |",
        f"| Reuse-budget coverage | {summary['budget_coverage']:.0%} |",
        f"| Gate | {'PASS' if summary['gate']['pass'] else 'FAIL'} |",
        "",
    ]
    if summary["gate"]["reasons"]:
        lines.extend(["## Gate reasons", ""])
        lines.extend(f"- {reason}" for reason in summary["gate"]["reasons"])
        lines.append("")
    lines.extend(
        [
            "## Runs",
            "",
            "| Brief | Recommended | Rank | Family | Anchor | Portfolio rule |",
            "|---|---|---:|---|---|---|",
        ]
    )
    for run in report["runs"]:
        lines.append(
            f"| {run['name']} | {run['recommended_id']} | {run['recommended_rank']} | "
            f"`{run['composition_family']}` | `{run['anchor_pattern_id']}` | {run['tie_break']} |"
        )
    lines.extend(
        [
            "",
            "## Family Counts",
            "",
            *[f"- `{family}`: {count}" for family, count in summary["family_counts"].items()],
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure composition diversity across a batch of briefs.")
    parser.add_argument("--briefs", required=True, help="Directory of brief JSON files, or one JSON array")
    parser.add_argument("--knowledge", default=str(Path(__file__).resolve().parent.parent / "knowledge"))
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--history", help="Shared composition-family ledger")
    parser.add_argument("--record", action="store_true", help="Record each recommendation into the history ledger")
    parser.add_argument("--out", help="JSON report path")
    parser.add_argument("--markdown", help="Markdown report path")
    args = parser.parse_args()

    briefs = _load_briefs(Path(args.briefs))
    report = run_regression(
        briefs,
        knowledge_dir=Path(args.knowledge),
        out_dir=Path(args.out_dir),
        history_path=Path(args.history) if args.history else None,
        record=args.record,
    )
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        md = Path(args.markdown)
        md.parent.mkdir(parents=True, exist_ok=True)
        md.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({"summary": report["summary"]}, ensure_ascii=False))
    return 0 if report["summary"]["gate"]["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
