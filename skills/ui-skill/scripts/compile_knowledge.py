#!/usr/bin/env python3
"""Development-time compiler for compact UI knowledge cards.

Runtime retrieval consumes only the generated cards.  This module may inspect
template README metadata during maintenance, but never copies template prose,
full designs, prompts, layouts, palettes, or assets into the runtime knowledge.
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Iterable

LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
TAG_SPLIT_RE = re.compile(r"\s*(?:,|/|;|\||·)\s*")
LICENSE_NOTE = (
    "Source IDs are provenance metadata from CC BY-NC 4.0 template READMEs; "
    "the card is an independent abstraction and must not be used to copy source content."
)
PROVENANCE_NOTE = (
    "Abstracted and normalized during development. Runtime cards contain no template prose, "
    "prompt, layout implementation, palette, or asset; source IDs stay in provenance/."
)


def normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value)).lower()
    return " ".join(re.findall(r"[0-9a-z\u3400-\u9fff]+", text))


def _clean_cell(value: str) -> str:
    value = value.strip()
    value = LINK_RE.sub(r"\1", value)
    return value.strip()


def _split_multi(value: str) -> list[str]:
    if not value or value in {"—", "-", "–"}:
        return []
    parts = re.split(r"\s*[,，]\s*", value)
    return [part.strip() for part in parts if part.strip()]


def _table_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue
        key = _clean_cell(cells[0]).lower()
        value = _clean_cell("|".join(cells[1:]))
        if key and value and key not in {"---", ""}:
            fields[key] = value
    return fields


def parse_readme(text: str, slug: str) -> dict[str, Any]:
    """Extract only reusable faceted metadata from a template README."""

    title_match = re.search(r"^#\s+(.+?)\s*$", text, flags=re.MULTILINE)
    title = _clean_cell(title_match.group(1)) if title_match else slug.replace("-", " ").title()

    tagline = ""
    quote_match = re.search(r"^>\s*(.+?)\s*$", text, flags=re.MULTILINE)
    if quote_match:
        tagline = _clean_cell(quote_match.group(1))

    fields = _table_fields(text)
    category = fields.get("category", "")
    site_types = _split_multi(fields.get("site type", fields.get("site types", "")))
    styles = _split_multi(fields.get("style", fields.get("styles", "")))
    effects = [
        part.strip()
        for part in re.split(r"\s*[,，]\s*", fields.get("effects", ""))
        if part.strip()
    ]
    pages_value = fields.get("pages", "1")
    pages_match = re.search(r"\d+", pages_value)
    pages = int(pages_match.group(0)) if pages_match else 1

    return {
        "slug": slug,
        "title": title,
        "tagline": tagline,
        "category": category,
        "site_types": site_types,
        "styles": styles,
        "effects": effects,
        "pages": pages,
    }


def source_tokens(source: dict[str, Any]) -> set[str]:
    values: list[Any] = [
        source.get("title", ""),
        source.get("tagline", ""),
        source.get("category", ""),
        *list(source.get("site_types", []) or []),
        *list(source.get("styles", []) or []),
        *list(source.get("effects", []) or []),
    ]
    tokens: set[str] = set()
    for value in values:
        normalized = normalize(value)
        if normalized:
            tokens.add(normalized)
            tokens.update(token for token in normalized.split() if token)
    return tokens


def _tag_hit(tag: str, tokens: set[str]) -> bool:
    needle = normalize(tag)
    if not needle:
        return False
    if needle in tokens:
        return True
    return any(needle in token or token in needle for token in tokens if len(token) >= 2)


def compile_patterns(patterns: list[dict[str, Any]], sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Attach source provenance to abstract pattern cards by facet matching.

    Provenance is evidence of design-space coverage, not permission to copy.
    A source must match at least two match tags (or all tags when the card has
    fewer than two) unless the pattern explicitly opts into single-tag matches.
    """

    compiled: list[dict[str, Any]] = []
    for original in patterns:
        pattern = dict(original)
        match_tags = [str(tag) for tag in pattern.get("match_tags", []) if str(tag).strip()]
        threshold = 1 if pattern.get("allow_single_match") else min(2, max(1, len(match_tags)))
        source_ids: list[str] = []
        for source in sources:
            tokens = source_tokens(source)
            hits = sum(1 for tag in match_tags if _tag_hit(tag, tokens))
            if hits >= threshold:
                slug = str(source.get("slug", "")).strip()
                if slug:
                    source_ids.append(slug)
        pattern["provenance_source_ids"] = list(dict.fromkeys(source_ids))
        pattern["source_count"] = len(pattern["provenance_source_ids"])
        pattern.setdefault("license_note", LICENSE_NOTE)
        pattern.setdefault("provenance_note", PROVENANCE_NOTE)
        compiled.append(pattern)
    return compiled


def split_compiled_patterns(
    compiled: list[dict[str, Any]], source_catalog: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Separate compact runtime cards from development-only source evidence."""

    runtime_cards: list[dict[str, Any]] = []
    provenance_cards: list[dict[str, Any]] = []
    for card in compiled:
        runtime_cards.append(
            {key: value for key, value in card.items() if key != "provenance_source_ids"}
        )
        provenance_cards.append(
            {
                "id": card.get("id"),
                "source_count": card.get("source_count", 0),
                "provenance_source_ids": list(card.get("provenance_source_ids", [])),
            }
        )

    runtime = {
        "schema_version": 1,
        "source_license": str(source_catalog.get("source_license", "CC BY-NC 4.0")),
        "provenance_note": PROVENANCE_NOTE,
        "patterns": runtime_cards,
    }
    provenance = {
        "schema_version": 1,
        "source": str(source_catalog.get("source", "")),
        "source_license": str(source_catalog.get("source_license", "CC BY-NC 4.0")),
        "note": "Development-only provenance. Do not load this file for UI retrieval.",
        "patterns": provenance_cards,
    }
    return runtime, provenance


def build_source_catalog(readmes_root: Path) -> dict[str, Any]:
    sources: list[dict[str, Any]] = []
    for readme in sorted(readmes_root.glob("*/README.md")):
        sources.append(parse_readme(readme.read_text(encoding="utf-8"), readme.parent.name))
    return {
        "source": "https://github.com/liyupi/awesome-vibe-coding-websites",
        "source_license": "CC BY-NC 4.0",
        "note": "Compact faceted metadata only. No template copy, prompt, layout, palette, or asset is included.",
        "count": len(sources),
        "templates": sources,
    }


def catalog_from_metadata(metadata: dict[str, Any] | list[dict[str, Any]]) -> dict[str, Any]:
    rows = metadata.get("templates", []) if isinstance(metadata, dict) else metadata
    sources = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        slug = str(row.get("slug", "")).strip()
        if not slug:
            continue
        sources.append(
            {
                "slug": slug,
                "title": str(row.get("title", "")).strip(),
                "tagline": str(row.get("tagline", "")).strip(),
                "category": str(row.get("category", "")).strip(),
                "site_types": [str(item) for item in row.get("types", []) if str(item).strip()],
                "styles": [str(item) for item in row.get("styles", []) if str(item).strip()],
                "effects": [str(item) for item in row.get("effects", []) if str(item).strip()],
                "pages": int(row.get("pages", 1) or 1),
            }
        )
    return {
        "source": (metadata.get("source") if isinstance(metadata, dict) else "")
        or "https://github.com/liyupi/awesome-vibe-coding-websites",
        "source_license": (metadata.get("source_license") if isinstance(metadata, dict) else "")
        or "CC BY-NC 4.0",
        "note": "Compact faceted metadata only. No template copy, prompt, layout, palette, or asset is included.",
        "count": len(sources),
        "templates": sources,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile or validate compact UI knowledge cards.")
    sub = parser.add_subparsers(dest="command", required=True)

    catalog_parser = sub.add_parser("catalog", help="Build source-catalog.json from metadata or READMEs")
    catalog_parser.add_argument("--metadata")
    catalog_parser.add_argument("--readmes-root")
    catalog_parser.add_argument("--out", required=True)

    patterns_parser = sub.add_parser("patterns", help="Attach provenance to pattern cards")
    patterns_parser.add_argument("--patterns", required=True)
    patterns_parser.add_argument("--sources", required=True)
    patterns_parser.add_argument("--out", required=True)
    patterns_parser.add_argument(
        "--provenance-out",
        help="Optional split file for development-only source IDs",
    )

    fingerprints_parser = sub.add_parser(
        "fingerprints",
        help="Compile the template corpus into compact visual fingerprints + 1:1 provenance",
    )
    fingerprints_parser.add_argument("--templates", required=True)
    fingerprints_parser.add_argument("--out", required=True)
    fingerprints_parser.add_argument("--provenance-out", required=True)

    args = parser.parse_args()
    if args.command == "fingerprints":
        # Imported locally so the module and fingerprint_compiler can share
        # parse_readme without a circular import at load time.
        from fingerprint_compiler import compile_catalog

        runtime, provenance = compile_catalog(Path(args.templates))
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(runtime, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        provenance_out = Path(args.provenance_out)
        provenance_out.parent.mkdir(parents=True, exist_ok=True)
        provenance_out.write_text(
            json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            json.dumps(
                {
                    "fingerprints": runtime["count"],
                    "sources": provenance["count"],
                    "out": str(out),
                    "provenance_out": str(provenance_out),
                },
                ensure_ascii=False,
            )
        )
        return 0

    if args.command == "catalog":
        if args.metadata:
            metadata = json.loads(Path(args.metadata).read_text(encoding="utf-8"))
            catalog = catalog_from_metadata(metadata)
        elif args.readmes_root:
            catalog = build_source_catalog(Path(args.readmes_root))
        else:
            parser.error("catalog needs --metadata or --readmes-root")
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"sources": catalog["count"], "out": str(out)}, ensure_ascii=False))
        return 0

    patterns = json.loads(Path(args.patterns).read_text(encoding="utf-8"))
    sources_payload = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    compiled = compile_patterns(patterns["patterns"], sources_payload["templates"])
    payload = {**patterns, "patterns": compiled}
    provenance_out = None
    if args.provenance_out:
        payload, provenance = split_compiled_patterns(compiled, sources_payload)
        provenance_out = Path(args.provenance_out)
        provenance_out.parent.mkdir(parents=True, exist_ok=True)
        provenance_out.write_text(
            json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "patterns": len(compiled),
                "out": str(out),
                "provenance_out": str(provenance_out) if provenance_out else None,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
