#!/usr/bin/env python3
"""Measure pattern reuse and cross-run structural convergence.

Two different questions are reported:

1. Per run: did the chosen direction let one retrieved card supply too much of
   the layout?  This is read from the mandatory pattern-use ledger.
2. Across runs: did different briefs converge on the same page skeleton?  This
   is read from the rendered HTML, independent of what the spec claims.

The second check is deliberately not based on colours, fonts, or screenshots.
It compares the ordered top-level section roles and coarse density features.
"""

from __future__ import annotations

import argparse
import html
import itertools
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from statistics import mean
from typing import Any, Iterable, Mapping

from reuse_policy import reuse_summary

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}
ROLE_ORDER = (
    "opening", "index", "compare", "detail", "task", "method", "story",
    "proof", "trust", "cta", "utility", "other",
)
ROLE_KEYWORDS = (
    ("opening", ("intro", "hero", "masthead", "cover", "lede", "landing")),
    ("compare", ("comparison", "compare", "matrix", "versus")),
    ("index", ("index", "catalog", "catalogue", "ledger", "menu", "directory", "archive", "collection", "shelf", "browse")),
    ("detail", ("detail", "profile", "object", "record", "case-file", "dossier")),
    ("task", ("book", "booking", "visit", "checkout", "apply", "intake", "contact", "request", "order", "schedule", "tool", "workspace", "console", "queue", "plan")),
    ("method", ("method", "process", "how-it-works", "approach", "blueprint", "documentation", "guide", "spec")),
    ("story", ("story", "journal", "editorial", "chapter", "narrative", "field-note", "dispatch")),
    ("proof", ("proof", "testimonial", "review", "evidence", "result", "impact")),
    ("trust", ("trust", "faq", "notice", "policy", "safety", "transparency", "about", "team", "care")),
    ("cta", ("cta", "subscribe", "signup", "sign-up", "offer")),
)


def _clean(value: Any) -> str:
    return " ".join(str(value or "").split())


def _infer_role(class_name: str, heading: str) -> str:
    haystack = f"{class_name} {heading}".casefold().replace("_", "-")
    for role, words in ROLE_KEYWORDS:
        if any(word in haystack for word in words):
            return role
    return "other"


def _normalize_role(value: Any) -> str:
    role = re.sub(r"[^a-z0-9]+", "-", _clean(value).casefold()).strip("-")
    if not role:
        return ""
    aliases = {
        "intro": "opening", "hero": "opening", "masthead": "opening", "cover": "opening",
        "catalog": "index", "catalogue": "index", "ledger": "index", "directory": "index",
        "compare": "compare", "comparison": "compare",
        "profile": "detail", "object": "detail", "record": "detail",
        "book": "task", "booking": "task", "checkout": "task", "intake": "task",
        "guide": "method", "process": "method",
        "faq": "trust", "about": "trust",
        "cta": "cta",
    }
    return aliases.get(role, role)


class _MainStructureParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.main_depth: int | None = None
        self.sections: list[dict[str, Any]] = []
        self.current: dict[str, Any] | None = None
        self.current_depth = 0
        self.heading_tag: str | None = None
        self.all_roles: list[str] = []
        self.classes: list[str] = []
        self.composition_markers = 0
        self.article_count = 0
        self.figure_count = 0
        self.svg_count = 0
        self.nav_links = 0
        self._in_nav = 0

    def _is_section(self, tag: str, attrs: Mapping[str, Any]) -> bool:
        if tag in {"section", "article"}:
            return True
        return tag in {"div", "aside"} and bool(attrs.get("data-page-section"))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {key: (value or "") for key, value in attrs}
        class_name = attr.get("class", "")
        if class_name:
            self.classes.extend(class_name.split())
        if tag == "main":
            self.main_depth = len(self.stack)
        elif (
            self.main_depth is not None
            and self._is_section(tag, attr)
            and self.current is None
        ):
            declared = _normalize_role(attr.get("data-section-role", ""))
            self.current = {
                "tag": tag,
                "class": class_name,
                "declared_role": declared,
                "heading": "",
                "depth": len(self.stack),
            }
            self.current_depth = len(self.stack)
        if self.current is not None and tag in {"h1", "h2", "h3"} and not self.heading_tag:
            self.heading_tag = tag
        if tag == "nav":
            self._in_nav += 1
        if tag == "a" and self._in_nav:
            self.nav_links += 1
        if "data-composition" in attr:
            self.composition_markers += 1
        if tag == "article":
            self.article_count += 1
        elif tag == "figure":
            self.figure_count += 1
        elif tag == "svg":
            self.svg_count += 1
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_data(self, data: str) -> None:
        if self.current is not None and self.heading_tag:
            self.current["heading"] += data

    def handle_endtag(self, tag: str) -> None:
        if self.current is not None and tag == self.current["tag"] and len(self.stack) == self.current_depth + 1:
            heading = _clean(html.unescape(self.current["heading"]))
            role = self.current["declared_role"] or _infer_role(self.current["class"], heading)
            self.sections.append(
                {
                    "role": role,
                    "declared_role": self.current["declared_role"],
                    "heading": heading,
                    "class": self.current["class"],
                }
            )
            self.all_roles.append(role)
            self.current = None
            self.heading_tag = None
        if tag == "main":
            self.main_depth = None
        if tag == "nav" and self._in_nav:
            self._in_nav -= 1
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()


def extract_structure(html_text: str) -> dict[str, Any]:
    parser = _MainStructureParser()
    parser.feed(html_text)
    roles = [item["role"] for item in parser.sections]
    declared = [item for item in parser.sections if item["declared_role"]]
    count = len(roles)
    if count <= 3:
        density = "sparse"
    elif count <= 5:
        density = "medium"
    elif count <= 7:
        density = "rich"
    else:
        density = "dense"
    return {
        "section_count": count,
        "roles": roles,
        "sections": parser.sections,
        "declared_role_count": len(declared),
        "inferred_role_count": count - len(declared),
        "article_count": parser.article_count,
        "figure_count": parser.figure_count,
        "svg_count": parser.svg_count,
        "nav_link_count": parser.nav_links,
        "composition_marker_count": parser.composition_markers,
        "density": density,
        "role_counts": dict(Counter(roles)),
    }


def _lcs_length(left: list[str], right: list[str]) -> int:
    if not left or not right:
        return 0
    previous = [0] * (len(right) + 1)
    for item in left:
        current = [0]
        for index, other in enumerate(right, start=1):
            if item == other:
                current.append(previous[index - 1] + 1)
            else:
                current.append(max(previous[index], current[-1]))
        previous = current
    return previous[-1]


def sequence_similarity(left: list[str], right: list[str]) -> float:
    if not left or not right:
        return 0.0
    return round(2 * _lcs_length(left, right) / (len(left) + len(right)), 3)


def jaccard(left: Iterable[str], right: Iterable[str]) -> float:
    left_set = set(left)
    right_set = set(right)
    if not left_set and not right_set:
        return 0.0
    return round(len(left_set & right_set) / len(left_set | right_set), 3)


def structure_tokens(structure: Mapping[str, Any]) -> list[str]:
    tokens = [f"role:{role}" for role in structure.get("roles", [])]
    density = _clean(structure.get("density"))
    if density:
        tokens.append(f"density:{density}")
    articles = int(structure.get("article_count", 0) or 0)
    tokens.append("articles:0" if articles == 0 else "articles:1-3" if articles <= 3 else "articles:4+")
    markers = int(structure.get("composition_marker_count", 0) or 0)
    tokens.append("composition:yes" if markers else "composition:no")
    return tokens


def _find_spec(run: Path) -> Path | None:
    candidates = (
        run / ".ui-skill" / "design-spec.json",
        run / "design-spec.json",
        run / "spec.json",
    )
    return next((path for path in candidates if path.exists()), None)


def _find_site(run: Path) -> Path | None:
    for relative in ("site/dist", "site", "dist", "build"):
        candidate = run / relative
        if candidate.is_dir() and (candidate / "index.html").exists():
            return candidate
    return None


def _runs_in(path: Path) -> list[Path]:
    if _find_spec(path):
        return [path]
    runs = []
    for child in sorted(path.iterdir()):
        if child.is_dir() and _find_spec(child):
            runs.append(child)
    return runs


def _chosen_direction(spec: Mapping[str, Any]) -> tuple[Mapping[str, Any], int]:
    directions = [item for item in spec.get("directions", []) if isinstance(item, Mapping)]
    for index, direction in enumerate(directions):
        if direction.get("chosen") is True:
            return direction, index
    return (directions[0], 0) if directions else ({}, -1)


def audit_run(run: Path) -> dict[str, Any]:
    spec_path = _find_spec(run)
    if not spec_path:
        return {"name": run.name, "error": "design-spec.json not found"}
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    direction, chosen_index = _chosen_direction(spec)
    composition = (spec.get("layout") or {}).get("composition") or {}
    direction_count = len([item for item in spec.get("directions", []) if isinstance(item, Mapping)])
    reuse = reuse_summary(direction)

    site = _find_site(run)
    home = {}
    routes = []
    if site:
        for index_file in [site / "index.html", *sorted(site.glob("*/index.html"))]:
            text = index_file.read_text(encoding="utf-8", errors="replace")
            structure = extract_structure(text)
            rel = str(index_file.relative_to(site)).replace("\\", "/")
            if index_file == site / "index.html":
                home = structure
            if structure["section_count"]:
                routes.append({"path": rel, **structure})
    return {
        "name": run.name,
        "spec": str(spec_path),
        "site": str(site) if site else "",
        "composition_family": _clean(composition.get("composition_family")),
        "anchor_pattern_id": _clean(direction.get("anchor_pattern_id")),
        "fingerprint_ids": list(composition.get("fingerprint_ids") or []),
        "direction_count": direction_count,
        "chosen_index": chosen_index,
        "first_direction": chosen_index == 0,
        "reuse": reuse,
        "home": home,
        "route_count": len(routes),
        "routes": routes,
    }


def audit_suite(path: Path, require_ledger: bool = False) -> dict[str, Any]:
    runs = [audit_run(run) for run in _runs_in(path)]
    runs = [run for run in runs if not run.get("error")]
    if not runs:
        raise SystemExit(f"no design specs found under {path}")

    family_counts = Counter(run["composition_family"] for run in runs if run["composition_family"])
    anchor_counts = Counter(run["anchor_pattern_id"] for run in runs if run["anchor_pattern_id"])
    level_counts = Counter(run["reuse"]["level"] for run in runs)
    first_direction_count = sum(1 for run in runs if run["first_direction"])

    pairs = []
    raw_pairs = 0
    for left, right in itertools.combinations(runs, 2):
        left_home = left.get("home") or {}
        right_home = right.get("home") or {}
        if int(left_home.get("section_count", 0)) < 3 or int(right_home.get("section_count", 0)) < 3:
            continue
        raw_pairs += 1
        seq = sequence_similarity(left_home.get("roles", []), right_home.get("roles", []))
        tokens = jaccard(structure_tokens(left_home), structure_tokens(right_home))
        count_gap = abs(int(left_home.get("section_count", 0)) - int(right_home.get("section_count", 0)))
        near = (seq >= 0.8 and count_gap <= 2) or (seq == 1.0 and count_gap <= 1)
        pairs.append(
            {
                "left": left["name"],
                "right": right["name"],
                "sequence_similarity": seq,
                "token_similarity": tokens,
                "section_count_gap": count_gap,
                "near_duplicate": near,
            }
        )

    near_pairs = [pair for pair in pairs if pair["near_duplicate"]]
    route_sequences = [
        tuple(route.get("roles", []))
        for run in runs
        for route in run.get("routes", [])
        if len(route.get("roles", [])) >= 3
    ]
    route_sequence_counts = Counter(route_sequences)
    repeated_route_sequences = sum(
        1 for sequence, count in route_sequence_counts.items() if count > 1 and sequence
    )
    dominant_family, dominant_family_count = (family_counts.most_common(1) or [("", 0)])[0]
    dominant_anchor, dominant_anchor_count = (anchor_counts.most_common(1) or [("", 0)])[0]
    summary = {
        "run_count": len(runs),
        "pair_count": raw_pairs,
        "family_shares": {
            key: round(count / len(runs), 3) for key, count in family_counts.most_common()
        },
        "dominant_family": dominant_family,
        "dominant_family_share": round(dominant_family_count / len(runs), 3),
        "dominant_anchor": dominant_anchor,
        "dominant_anchor_share": round(dominant_anchor_count / len(runs), 3),
        "first_direction_count": first_direction_count,
        "first_direction_share": round(first_direction_count / len(runs), 3),
        "reuse_levels": dict(level_counts),
        "ledger_coverage": round(
            sum(1 for run in runs if run["reuse"]["level"] != "unverifiable") / len(runs), 3
        ),
        "near_duplicate_pairs": len(near_pairs),
        "near_duplicate_rate": round(len(near_pairs) / raw_pairs, 3) if raw_pairs else 0.0,
        "mean_home_sequence_similarity": round(
            mean(pair["sequence_similarity"] for pair in pairs), 3
        ) if pairs else 0.0,
        "repeated_route_sequences": repeated_route_sequences,
        "route_sequence_count": len(route_sequences),
    }

    reasons: list[str] = []
    if summary["dominant_family_share"] > 0.5:
        reasons.append(
            f"dominant composition family {dominant_family!r} is used by {dominant_family_count}/{len(runs)} runs"
        )
    if summary["first_direction_share"] > 0.6:
        reasons.append(
            f"{first_direction_count}/{len(runs)} runs chose the first listed direction; candidates are acting like a default layout"
        )
    if summary["near_duplicate_rate"] > 0.12:
        reasons.append(
            f"{len(near_pairs)}/{raw_pairs} home-page pairs are structural near-duplicates"
        )
    if level_counts.get("unchanged", 0):
        reasons.append(f"{level_counts['unchanged']} run(s) let one retrieved source supply an almost unchanged layout")
    if require_ledger and level_counts.get("unverifiable", 0):
        reasons.append(f"{level_counts['unverifiable']} run(s) have no valid pattern-use ledger")
    summary["gate"] = {"pass": not reasons, "reasons": reasons}

    return {
        "schema_version": 1,
        "mode": "suite",
        "root": str(path),
        "summary": summary,
        "near_duplicate_pairs": near_pairs,
        "closest_pairs": sorted(pairs, key=lambda item: (-item["sequence_similarity"], item["left"], item["right"]))[:8],
        "runs": runs,
    }


def render_markdown(report: Mapping[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Pattern Reuse Audit",
        "",
        "This report answers two separate questions: whether one retrieved card supplied too much of a run's layout, and whether different briefs converged on the same rendered page skeleton.",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Runs | {summary['run_count']} |",
        f"| Dominant family | `{summary['dominant_family']}` ({summary['dominant_family_share']:.0%}) |",
        f"| First listed direction chosen | {summary['first_direction_count']}/{summary['run_count']} ({summary['first_direction_share']:.0%}) |",
        f"| Ledger coverage | {summary['ledger_coverage']:.0%} |",
        f"| Reuse levels | {summary['reuse_levels']} |",
        f"| Structural near-duplicate pairs | {summary['near_duplicate_pairs']}/{summary['pair_count']} ({summary['near_duplicate_rate']:.0%}) |",
        f"| Mean home sequence similarity | {summary['mean_home_sequence_similarity']:.2f} |",
        f"| Gate | {'PASS' if summary['gate']['pass'] else 'FAIL'} |",
        "",
    ]
    if summary["gate"]["reasons"]:
        lines.extend(["### Gate reasons", ""])
        lines.extend(f"- {reason}" for reason in summary["gate"]["reasons"])
        lines.append("")

    lines.extend(
        [
            "## Runs",
            "",
            "| Run | Family | Anchor | Chosen | Reuse | Home sections | Declared roles |",
            "|---|---|---|---:|---|---:|---:|",
        ]
    )
    for run in report["runs"]:
        home = run.get("home") or {}
        lines.append(
            f"| {run['name']} | `{run['composition_family']}` | `{run['anchor_pattern_id']}` | "
            f"{run['chosen_index'] + 1}/{run['direction_count']} | {run['reuse']['level']} | "
            f"{home.get('section_count', 0)} | {home.get('declared_role_count', 0)} |"
        )
    lines.append("")

    if report["closest_pairs"]:
        lines.extend(
            [
                "## Closest home-page structures",
                "",
                "| Left | Right | Sequence similarity | Near duplicate |",
                "|---|---|---:|---|",
            ]
        )
        for pair in report["closest_pairs"]:
            lines.append(
                f"| {pair['left']} | {pair['right']} | {pair['sequence_similarity']:.2f} | "
                f"{'yes' if pair['near_duplicate'] else 'no'} |"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit pattern reuse and cross-run layout convergence.")
    parser.add_argument("--suite", required=True, help="A run directory or a directory containing runs")
    parser.add_argument("--out", help="JSON report path")
    parser.add_argument("--markdown", help="Optional Markdown report path")
    parser.add_argument(
        "--require-ledger",
        action="store_true",
        help="Fail the gate when any run lacks a valid pattern-use ledger",
    )
    args = parser.parse_args()
    report = audit_suite(Path(args.suite), require_ledger=args.require_ledger)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        out = Path(args.markdown)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_markdown(report).rstrip() + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "runs": report["summary"]["run_count"],
                "gate": report["summary"]["gate"],
                "near_duplicate_rate": report["summary"]["near_duplicate_rate"],
            },
            ensure_ascii=False,
        )
    )
    return 0 if report["summary"]["gate"]["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
