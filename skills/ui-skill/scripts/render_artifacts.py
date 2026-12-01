#!/usr/bin/env python3
"""Render a structured DesignSpec into durable design and build prompts.

The generated Markdown is intentionally explicit: an implementation agent should
be able to build the interface without consulting the private template corpus.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Iterable, Mapping

from portfolio import record_family_choice
from reuse_policy import pattern_use_errors, reuse_summary

REQUIRED_PROMPT_SECTIONS = (
    "Brief",
    "Confidence and Direction",
    "Pattern Reuse Ledger",
    "Information Architecture",
    "Layout and Composition",
    "Visual Direction",
    "Content Model",
    "Stack and Variables",
    "Pages and Sections",
    "Component States",
    "Interactions",
    "Responsive Behavior",
    "Accessibility",
    "Assets",
    "Build and Verification",
    "Acceptance Criteria",
    "Don'ts",
)

REQUIRED_ACCEPTANCE_CATEGORIES = {
    "build",
    "content",
    "navigation",
    "interaction",
    "keyboard",
    "responsive",
    "motion",
    "accessibility",
    "visual",
}

ALLOWED_AUTO_CHECKS = {
    "build",
    "manual",
    "no_horizontal_overflow",
    "keyboard_focus",
    "reduced_motion",
    "interactive_names",
    "language_lock",
    "language_intent",
    "runtime_clean",
    "visual_review",
    "page_coverage",
    "page_content_depth",
    "shared_navigation",
    "no_broken_links",
    "route_scale",
    "route_diversity",
}

PLACEHOLDER_RE = re.compile(r"\[([A-Z][A-Z0-9_]*)\]")
UNFINISHED_RE = re.compile(r"\b(TBD|TODO)\b", re.IGNORECASE)


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _text(value: Any, fallback: str = "未定义") -> str:
    if value is None or str(value).strip() == "":
        return fallback
    return str(value).strip()


def _bullets(items: Iterable[Any], empty: str = "无") -> str:
    values = [str(item).strip() for item in items if str(item).strip()]
    if not values:
        return f"- {empty}"
    # Some callers pass pre-rendered bullet lines. Preserve their existing
    # marker instead of creating Markdown such as "- - **Component**".
    return "\n".join(
        value if value.startswith(("- ", "* ", "+ ")) else f"- {value}"
        for value in values
    )


def _join(items: Iterable[Any], separator: str = " / ", empty: str = "无") -> str:
    values = [str(item).strip() for item in items if str(item).strip()]
    return separator.join(values) if values else empty


def _cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def _candidate_rationale(direction: Mapping[str, Any]) -> str:
    """Turn retrieval facets into an honest, human-readable candidate rationale."""

    labels = {
        "job": "任务",
        "scenario": "场景",
        "content": "内容结构",
        "tone": "气质",
        "terms": "关键词",
        "avoid": "避坑",
    }
    readable: list[str] = []
    principle_driven = False
    for raw_reason in _as_list(direction.get("match_reasons")):
        reason = str(raw_reason).strip()
        if not reason:
            continue
        if reason == "principle-driven-alternative":
            principle_driven = True
            continue
        prefix, separator, values = reason.partition(":")
        values = values.strip()
        if separator and prefix in labels and values:
            readable.append(f"{labels[prefix]} {values.replace(',', ' / ')}")

    if readable:
        return (
            f"需求分面命中：{'；'.join(readable)}。"
            "这只说明主题或结构与需求相关，仍需确认核心任务、内容对象和视觉气质。"
        )
    if principle_driven:
        return "该方向由设计原则直接合成，不依赖现成结构模式；需要用真实任务和内容进一步验证。"
    return "尚未找到足够近的结构前例；该方向只是待确认的设计假设，不应直接当作可构建方案。"


def _selected_direction(spec: Mapping[str, Any]) -> dict[str, Any]:
    directions = [item for item in _as_list(spec.get("directions")) if isinstance(item, dict)]
    for direction in directions:
        if direction.get("chosen") is True:
            return direction
    if directions:
        return directions[0]
    return {}


def _project(spec: Mapping[str, Any]) -> dict[str, Any]:
    project = spec.get("project")
    return project if isinstance(project, dict) else {}


def _chosen_direction_entry(spec: Mapping[str, Any]) -> tuple[dict[str, Any], int]:
    directions = [item for item in _as_list(spec.get("directions")) if isinstance(item, dict)]
    for index, direction in enumerate(directions):
        if direction.get("chosen") is True:
            return direction, index
    return (directions[0], 0) if directions else ({}, -1)


def _pattern_use_errors_for_spec(spec: Mapping[str, Any], direction: Mapping[str, Any], index: int) -> list[str]:
    """Validate a ledger and make sure it only cites sources the spec carries."""

    prefix = f"directions[{index}].pattern_use"
    errors = [f"{prefix}: {error}" for error in pattern_use_errors(direction)]
    ledger = direction.get("pattern_use")
    if not isinstance(ledger, Mapping) or errors:
        return errors

    allowed_patterns = {
        str(direction.get("anchor_pattern_id") or ""),
        *[str(item) for item in _as_list(direction.get("support_pattern_ids"))],
    } - {""}
    composition = _composition(spec)
    allowed_fingerprints = {str(item) for item in _as_list(composition.get("fingerprint_ids"))}
    allowed_principles = {str(item) for item in _as_list(direction.get("principle_ids"))}

    for item in _as_list(ledger.get("dimensions")):
        if not isinstance(item, Mapping):
            continue
        source_type = _text(item.get("source_type"), "")
        source_id = _text(item.get("source_id"), "")
        dimension = _text(item.get("dimension"), "dimension")
        if source_type == "pattern" and source_id not in allowed_patterns:
            errors.append(f"{prefix}.{dimension}: pattern source '{source_id}' is not the anchor or a support pattern in this direction")
        elif source_type == "fingerprint" and source_id not in allowed_fingerprints:
            errors.append(f"{prefix}.{dimension}: fingerprint source '{source_id}' is not in layout.composition.fingerprint_ids")
        elif source_type == "principle" and source_id not in allowed_principles:
            errors.append(f"{prefix}.{dimension}: principle source '{source_id}' is not in this direction's principle_ids")
    return errors


def _selection_errors(spec: Mapping[str, Any], direction: Mapping[str, Any], direction_count: int) -> list[str]:
    """Require a recorded, evidence-bearing choice when alternatives exist."""

    if direction_count <= 1:
        return []
    selection = spec.get("selection")
    if not isinstance(selection, Mapping):
        return ["selection is required when a build spec lists multiple directions; record why this direction won"]

    errors: list[str] = []
    if _text(selection.get("direction_id"), "") != _text(direction.get("id"), ""):
        errors.append("selection.direction_id must match the chosen direction id")
    if len(_text(selection.get("rationale"), "")) < 24:
        errors.append("selection.rationale must explain the choice in at least one substantive sentence")
    if not [item for item in _as_list(selection.get("evidence")) if _text(item)]:
        errors.append("selection.evidence must cite the brief evidence used to choose the direction")
    if not _text(selection.get("accepted_tradeoff"), ""):
        errors.append("selection.accepted_tradeoff is required")

    rejected = [item for item in _as_list(selection.get("rejected")) if isinstance(item, Mapping)]
    rejected_ids = {_text(item.get("direction_id"), "") for item in rejected}
    other_ids = {
        _text(item.get("id"), "")
        for item in _as_list(spec.get("directions"))
        if isinstance(item, Mapping) and _text(item.get("id"), "") != _text(direction.get("id"), "")
    }
    missing = sorted(other_ids - rejected_ids)
    if missing:
        errors.append("selection.rejected must name every rejected direction: " + ", ".join(missing))
    for item in rejected:
        if not _text(item.get("reason"), ""):
            errors.append(f"selection.rejected[{_text(item.get('direction_id'), '?')}].reason is required")
    return errors


def validate_spec(spec: Mapping[str, Any]) -> list[str]:
    """Return contract errors.  An empty list means the spec is buildable."""

    errors: list[str] = []
    if not isinstance(spec, Mapping):
        return ["spec must be an object"]

    if spec.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    project = _project(spec)
    for field in ("title", "summary", "language"):
        if not _text(project.get(field), ""):
            errors.append(f"project.{field} is required")

    brief = spec.get("brief")
    if not isinstance(brief, dict) or not brief:
        errors.append("brief is required")

    confidence = spec.get("confidence")
    if not isinstance(confidence, dict):
        errors.append("confidence is required")
    elif confidence.get("level") not in {"high", "medium"}:
        errors.append("confidence.level must be high or medium for a build spec")

    directions = spec.get("directions")
    if not isinstance(directions, list) or not directions:
        errors.append("at least one direction is required")
    chosen_count = sum(
        1 for item in _as_list(directions) if isinstance(item, dict) and item.get("chosen") is True
    )
    if chosen_count > 1:
        errors.append("only one direction may be marked chosen")
    if len(_as_list(directions)) > 1 and chosen_count != 1:
        errors.append("one direction must be marked chosen")
    direction_ids: set[str] = set()
    for index, direction in enumerate(_as_list(directions)):
        if not isinstance(direction, dict):
            errors.append(f"directions[{index}] must be an object")
            continue
        for field in ("id", "title", "thesis", "tradeoff"):
            if not _text(direction.get(field), ""):
                errors.append(f"directions[{index}].{field} is required")
        direction_id = _text(direction.get("id"), "")
        if direction_id:
            if direction_id in direction_ids:
                errors.append(f"duplicate direction id: {direction_id}")
            direction_ids.add(direction_id)

    chosen_direction, chosen_index = _chosen_direction_entry(spec)
    if chosen_direction:
        errors.extend(_pattern_use_errors_for_spec(spec, chosen_direction, chosen_index))
        errors.extend(_selection_errors(spec, chosen_direction, len(_as_list(directions))))

    ia = spec.get("information_architecture")
    if not isinstance(ia, list) or not ia:
        errors.append("information_architecture must contain at least one section")
    else:
        for index, section in enumerate(ia):
            if not isinstance(section, dict):
                errors.append(f"information_architecture[{index}] must be an object")
                continue
            for field in ("id", "label", "purpose", "priority"):
                if not _text(section.get(field), ""):
                    errors.append(f"information_architecture[{index}].{field} is required")
            for field in ("content_objects", "actions"):
                if not isinstance(section.get(field), list) or not section.get(field):
                    errors.append(f"information_architecture[{index}].{field} must be a non-empty list")

    site_map = spec.get("site_map")
    pages = spec.get("pages")
    page_ids: set[str] = set()
    page_paths: set[str] = set()
    site_scale = "standard"
    if not isinstance(site_map, dict):
        errors.append("site_map is required; a build spec must name shared navigation and cross-page states")
    else:
        for field in ("topology_id",):
            if not _text(site_map.get(field), ""):
                errors.append(f"site_map.{field} is required")
        raw_scale = _text(site_map.get("scale"), "standard").strip().lower()
        if raw_scale not in {"standard", "compact"}:
            errors.append("site_map.scale must be 'standard' or 'compact'")
        else:
            site_scale = raw_scale
        if site_scale == "compact" and not _text(site_map.get("compact_evidence"), ""):
            errors.append("site_map.compact_evidence is required when site_map.scale is compact")
        for field in ("navigation", "shared_shell", "cross_page_states"):
            value = site_map.get(field)
            minimum = 2 if field == "cross_page_states" else 3
            if not isinstance(value, list) or len(value) < minimum:
                errors.append(f"site_map.{field} must contain at least {minimum} entries")
    if not isinstance(pages, list):
        errors.append("pages is required; build specs must define a connected multi-page site map")
    else:
        minimum_routes = 6 if site_scale == "standard" else 4
        maximum_routes = 8 if site_scale == "standard" else 5
        if len(pages) < minimum_routes:
            if site_scale == "standard":
                errors.append(
                    "standard builds must contain 6-8 connected routes; a single landing page or a four-page demo is not a complete build spec"
                )
            else:
                errors.append("compact builds must contain at least four connected routes")
        elif len(pages) > maximum_routes:
            if site_scale == "standard":
                errors.append("standard builds must contain 6-8 connected routes")
            else:
                errors.append("compact builds may contain at most five connected routes")
        root_pages = 0
        page_roles: set[str] = set()
        purpose_keys: list[tuple[str, str]] = []
        for index, page in enumerate(pages):
            if not isinstance(page, dict):
                errors.append(f"pages[{index}] must be an object")
                continue
            for field in ("id", "path", "title", "nav_label", "role", "purpose"):
                if not _text(page.get(field), ""):
                    errors.append(f"pages[{index}].{field} is required")
            page_id = _text(page.get("id"), "")
            path = _text(page.get("path"), "")
            role = _text(page.get("role"), "").strip().casefold()
            purpose = _text(page.get("purpose"), "").strip()
            if role:
                page_roles.add(role)
            if purpose:
                purpose_key = re.sub(r"[^0-9A-Za-z\u3400-\u9fff]+", "", purpose.casefold())
                for previous_key, previous_purpose in purpose_keys:
                    if purpose_key and purpose_key == previous_key:
                        errors.append(f"pages[{index}].purpose duplicates another page purpose: {purpose}")
                        break
                    if (
                        len(purpose_key) >= 20
                        and len(previous_key) >= 20
                        and SequenceMatcher(None, purpose_key, previous_key).ratio() >= 0.90
                    ):
                        errors.append(
                            f"pages[{index}].purpose is too close to another page purpose: {purpose}"
                        )
                        break
                purpose_keys.append((purpose_key, purpose))
            if page_id:
                if page_id in page_ids:
                    errors.append(f"duplicate page id: {page_id}")
                page_ids.add(page_id)
            if path:
                if not path.startswith("/"):
                    errors.append(f"pages[{index}].path must be an absolute site path")
                if path in page_paths:
                    errors.append(f"duplicate page path: {path}")
                page_paths.add(path)
                if path == "/":
                    root_pages += 1
            sections = page.get("sections")
            if not isinstance(sections, list) or len(sections) < 4:
                errors.append(f"pages[{index}].sections must contain at least four substantive sections")
            else:
                section_ids: set[str] = set()
                for section_index, section in enumerate(sections):
                    if not isinstance(section, dict):
                        errors.append(f"pages[{index}].sections[{section_index}] must be an object")
                        continue
                    for field in ("id", "label", "purpose", "priority"):
                        if not _text(section.get(field), ""):
                            errors.append(f"pages[{index}].sections[{section_index}].{field} is required")
                    for field in ("content_objects", "actions"):
                        if not isinstance(section.get(field), list) or not section.get(field):
                            errors.append(f"pages[{index}].sections[{section_index}].{field} must be a non-empty list")
                    section_id = _text(section.get("id"), "")
                    if section_id:
                        if section_id in section_ids:
                            errors.append(f"duplicate section id on page {page_id}: {section_id}")
                        section_ids.add(section_id)
        if len(page_roles) < 4:
            errors.append("pages must use at least four distinct page roles")
        if root_pages != 1:
            errors.append("pages must contain exactly one root route: /")
        for index, page in enumerate(pages):
            if not isinstance(page, dict):
                continue
            links = page.get("links_to")
            if not isinstance(links, list) or not links:
                errors.append(f"pages[{index}].links_to must contain at least one destination")
            else:
                for link in links:
                    if _text(link, "") not in page_ids:
                        errors.append(f"pages[{index}].links_to contains unknown page: {_text(link, '')}")
        if isinstance(site_map, dict):
            navigation = site_map.get("navigation")
            if isinstance(navigation, list):
                nav_ids = {_text(item, "") for item in navigation if _text(item, "")}
                missing = sorted(page_ids - nav_ids)
                if missing:
                    errors.append("site_map.navigation omits pages: " + ", ".join(missing))

    inventory = spec.get("content_inventory")
    if not isinstance(inventory, list) or len(inventory) < 3:
        errors.append("content_inventory must contain at least three entity types")
    else:
        inventory_ids: set[str] = set()
        for index, item in enumerate(inventory):
            if not isinstance(item, dict):
                errors.append(f"content_inventory[{index}] must be an object")
                continue
            for field in ("id", "type"):
                if not _text(item.get(field), ""):
                    errors.append(f"content_inventory[{index}].{field} is required")
            item_id = _text(item.get("id"), "")
            if item_id:
                if item_id in inventory_ids:
                    errors.append(f"duplicate content_inventory id: {item_id}")
                inventory_ids.add(item_id)
            count = item.get("count")
            if not isinstance(count, int) or count < 4:
                errors.append(f"content_inventory[{index}].count must be an integer of at least 4")
            fields = item.get("fields")
            if not isinstance(fields, list) or len(fields) < 2:
                errors.append(f"content_inventory[{index}].fields must contain at least two fields")

    layout = spec.get("layout")
    if not isinstance(layout, dict):
        errors.append("layout is required")
    else:
        for field in ("opening", "primary_axis", "navigation", "rhythm", "counterpoint", "mobile_transformation"):
            if not _text(layout.get(field), ""):
                errors.append(f"layout.{field} is required")
        if not isinstance(layout.get("regions"), list) or not layout.get("regions"):
            errors.append("layout.regions must contain at least one region")
        composition = layout.get("composition")
        if not isinstance(composition, dict):
            errors.append("layout.composition is required; build specs must name a spatial composition")
        else:
            for field in (
                "composition_family",
                "signature",
                "silhouette",
                "anchor_object",
                "spatial_system",
                "overlap_strategy",
                "depth_strategy",
                "shape_grammar",
                "anti_uniformity",
            ):
                if not _text(composition.get(field), ""):
                    errors.append(f"layout.composition.{field} is required")
            if not isinstance(composition.get("structural_breaks"), list) or not composition.get("structural_breaks"):
                errors.append("layout.composition.structural_breaks must contain at least one concrete break")
            fingerprint_ids = composition.get("fingerprint_ids")
            source = _text(composition.get("composition_source"), "fingerprint")
            if not isinstance(fingerprint_ids, list):
                errors.append("layout.composition.fingerprint_ids must be a list")
            elif not fingerprint_ids and source != "principle-synthesis":
                errors.append("layout.composition.fingerprint_ids may be empty only for principle-synthesis")
            if source == "principle-synthesis" and not _text(composition.get("synthesis_reason"), ""):
                errors.append("layout.composition.synthesis_reason is required for principle-synthesis")

    visual = spec.get("visual_direction")
    if not isinstance(visual, dict):
        errors.append("visual_direction is required")
    else:
        palette = visual.get("palette")
        if not isinstance(palette, dict) or not 4 <= len(palette) <= 6:
            errors.append("visual_direction.palette must contain 4-6 named roles")
        elif any(not _text(key, "") or not _text(value, "") for key, value in palette.items()):
            errors.append("visual_direction.palette roles and values must be non-empty")
        typography = visual.get("typography")
        if not isinstance(typography, dict):
            errors.append("visual_direction.typography is required")
        else:
            for role in ("display", "body", "meta"):
                if not _text(typography.get(role), ""):
                    errors.append(f"visual_direction.typography.{role} is required")
        for field in ("concept", "shape", "imagery", "motion"):
            if not _text(visual.get(field), ""):
                errors.append(f"visual_direction.{field} is required")

    content = spec.get("content")
    if not isinstance(content, dict):
        errors.append("content is required")
    else:
        if not _text(content.get("voice"), ""):
            errors.append("content.voice is required")
        objects = content.get("objects")
        if not isinstance(objects, list) or len(objects) < 2:
            errors.append("content.objects must contain at least two demo objects")
        else:
            for index, obj in enumerate(objects):
                if not isinstance(obj, dict):
                    errors.append(f"content.objects[{index}] must be an object")
                    continue
                for field in ("id", "type"):
                    if not _text(obj.get(field), ""):
                        errors.append(f"content.objects[{index}].{field} is required")
                if not isinstance(obj.get("fields"), dict) or not obj.get("fields"):
                    errors.append(f"content.objects[{index}].fields must be a non-empty object")
        if not _text(content.get("demo_note"), ""):
            errors.append("content.demo_note is required")

    components = spec.get("components")
    if not isinstance(components, list) or not components:
        errors.append("components must contain at least one component")
    else:
        for index, component in enumerate(components):
            if not isinstance(component, dict):
                errors.append(f"components[{index}] must be an object")
                continue
            if not _text(component.get("id"), ""):
                errors.append(f"components[{index}].id is required")
            if not _text(component.get("name"), ""):
                errors.append(f"components[{index}].name is required")
            if not isinstance(component.get("states"), list) or not component.get("states"):
                errors.append(f"components[{index}].states is required")
            if not _text(component.get("behavior"), ""):
                errors.append(f"components[{index}].behavior is required")

    interactions = spec.get("interactions")
    if not isinstance(interactions, list) or not interactions:
        errors.append("interactions must contain at least one interaction")
    else:
        for index, interaction in enumerate(interactions):
            if not isinstance(interaction, dict):
                errors.append(f"interactions[{index}] must be an object")
                continue
            for field in ("id", "trigger", "result", "keyboard", "reduced_motion"):
                if not _text(interaction.get(field), ""):
                    errors.append(f"interactions[{index}].{field} is required")

    responsive = spec.get("responsive")
    if not isinstance(responsive, dict):
        errors.append("responsive is required")
    else:
        if not isinstance(responsive.get("breakpoints"), dict) or not responsive.get("breakpoints"):
            errors.append("responsive.breakpoints is required")
        if not isinstance(responsive.get("priorities"), list) or not responsive.get("priorities"):
            errors.append("responsive.priorities is required")
        if not _text(responsive.get("navigation"), ""):
            errors.append("responsive.navigation is required")

    accessibility = spec.get("accessibility")
    if not isinstance(accessibility, dict):
        errors.append("accessibility is required")
    else:
        for field in ("contrast", "keyboard", "focus", "semantics", "motion", "targets"):
            if not _text(accessibility.get(field), ""):
                errors.append(f"accessibility.{field} is required")

    technology = spec.get("technology")
    if not isinstance(technology, dict):
        errors.append("technology is required")
    else:
        for field in ("stack", "build"):
            if not _text(technology.get(field), ""):
                errors.append(f"technology.{field} is required")
        if not isinstance(technology.get("files"), list) or not technology.get("files"):
            errors.append("technology.files must contain at least one file")

    assets = spec.get("assets")
    if not isinstance(assets, list) or not assets or any(not _text(item, "") for item in assets):
        errors.append("assets must contain at least one non-empty asset strategy")

    variables = spec.get("variables", [])
    if not isinstance(variables, list):
        errors.append("variables must be a list")
        variables = []
    variable_keys: set[str] = set()
    for index, variable in enumerate(variables):
        if not isinstance(variable, dict) or not _text(variable.get("key"), ""):
            errors.append(f"variables[{index}].key is required")
            continue
        key = str(variable["key"])
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", key):
            errors.append(f"variables[{index}].key must be an uppercase token")
        if key in variable_keys:
            errors.append(f"duplicate variable key: {key}")
        variable_keys.add(key)

    acceptance = spec.get("acceptance_criteria")
    categories: set[str] = set()
    acceptance_ids: set[str] = set()
    if not isinstance(acceptance, list) or not acceptance:
        errors.append("acceptance_criteria must contain at least one criterion")
    else:
        for index, criterion in enumerate(acceptance):
            if not isinstance(criterion, dict):
                errors.append(f"acceptance_criteria[{index}] must be an object")
                continue
            for field in ("id", "category", "criterion", "check", "evidence"):
                if not _text(criterion.get(field), ""):
                    errors.append(f"acceptance_criteria[{index}].{field} is required")
            category = _text(criterion.get("category"), "").lower()
            if category:
                categories.add(category)
            criterion_id = _text(criterion.get("id"), "")
            if criterion_id:
                if criterion_id in acceptance_ids:
                    errors.append(f"duplicate acceptance id: {criterion_id}")
                acceptance_ids.add(criterion_id)
            auto_check = _text(criterion.get("auto_check"), "manual")
            if auto_check not in ALLOWED_AUTO_CHECKS:
                errors.append(f"unknown auto_check: {auto_check}")

    if acceptance:
        missing = sorted(REQUIRED_ACCEPTANCE_CATEGORIES - categories)
        if missing:
            errors.append("acceptance criteria missing categories: " + ", ".join(missing))

    don_ts = spec.get("don'ts")
    if not isinstance(don_ts, list) or not don_ts:
        errors.append("don'ts must contain at least one constraint")

    serialized = json.dumps(spec, ensure_ascii=False)
    if UNFINISHED_RE.search(serialized):
        errors.append("spec contains unfinished placeholder (TBD/TODO)")

    return errors


def validate_prompt(prompt: str, spec: Mapping[str, Any]) -> list[str]:
    """Validate a rendered prompt against the required prompt contract."""

    errors: list[str] = []
    headings = set(re.findall(r"^## (.+)$", prompt, flags=re.MULTILINE))
    for section in REQUIRED_PROMPT_SECTIONS:
        if section not in headings:
            errors.append(f"missing prompt section: {section}")

    if "| ID | Category | Criterion | Check | Evidence |" not in prompt:
        errors.append("acceptance matrix header is malformed")
    if "data-section-role" not in prompt:
        errors.append("prompt must require data-section-role on every top-level section")
    if "reuse_audit.py" not in prompt:
        errors.append("prompt must include the structural reuse audit command")

    acceptance = [item for item in _as_list(spec.get("acceptance_criteria")) if isinstance(item, dict)]
    for criterion in acceptance:
        criterion_id = _text(criterion.get("id"), "")
        if criterion_id and criterion_id not in prompt:
            errors.append(f"acceptance criterion missing from prompt: {criterion_id}")

    for page in _as_list(spec.get("pages")):
        if not isinstance(page, dict):
            continue
        route = _text(page.get("path"), "")
        title = _text(page.get("title"), "")
        if route and route not in prompt:
            errors.append(f"page route missing from prompt: {route}")
        if title and title not in prompt:
            errors.append(f"page title missing from prompt: {title}")

    variables = {
        str(item.get("key"))
        for item in _as_list(spec.get("variables"))
        if isinstance(item, dict) and item.get("key")
    }
    placeholders = set(PLACEHOLDER_RE.findall(prompt))
    for token in sorted(placeholders - variables):
        errors.append(f"undefined placeholder: {token}")

    if UNFINISHED_RE.search(prompt):
        errors.append("prompt contains unfinished placeholder (TBD/TODO)")

    return errors


def _composition(spec: Mapping[str, Any]) -> dict[str, Any]:
    layout = spec.get("layout") if isinstance(spec.get("layout"), dict) else {}
    composition = layout.get("composition") if isinstance(layout.get("composition"), dict) else {}
    return composition


def _composition_lines(composition: Mapping[str, Any]) -> str:
    return "\n".join(
        [
            f"- **视觉指纹**：{_join(_as_list(composition.get('fingerprint_ids')), ', ', '无（原则合成）')}",
            f"- **构图家族**：{_text(composition.get('composition_family'), '未定义')}",
            f"- **构图签名**：{_text(composition.get('signature'), '未定义')}",
            f"- **空间轮廓**：{_text(composition.get('silhouette'), '未定义')}",
            f"- **锚定对象**：{_text(composition.get('anchor_object'), '未定义')}",
            f"- **空间系统**：{_text(composition.get('spatial_system'), '未定义')}",
            f"- **叠压策略**：{_text(composition.get('overlap_strategy'), '未定义')}",
            f"- **深度策略**：{_text(composition.get('depth_strategy'), '未定义')}",
            f"- **形状语法**：{_text(composition.get('shape_grammar'), '未定义')}",
            f"- **材料过渡**：{_text(composition.get('material_transitions'), '未定义')}",
            f"- **视觉母题**：{_join(_as_list(composition.get('visual_motifs')), '、', '无')}",
            f"- **运动构图**：{_text(composition.get('motion_composition'), '未定义')}",
        ]
    )


def _structural_breaks(composition: Mapping[str, Any]) -> str:
    return _bullets(_as_list(composition.get("structural_breaks")), "未定义结构断点")


def _composition_acceptance(composition: Mapping[str, Any]) -> str:
    return "；".join(
        [
            f"首屏可辨认出“{_text(composition.get('silhouette'), '独特空间轮廓')}”",
            "至少一个真实内容对象跨栏、越界、裁切或叠压",
            "主要任务不只由等宽卡片网格或普通表格承载",
            f"不得只靠统一圆角和阴影伪装非方正：{_text(composition.get('anti_uniformity'), '布局必须改变')}",
        ]
    )


def _site_map(spec: Mapping[str, Any]) -> dict[str, Any]:
    value = spec.get("site_map")
    return value if isinstance(value, dict) else {}


def _site_scale(spec: Mapping[str, Any]) -> str:
    value = _text(_site_map(spec).get("scale"), "standard").strip().lower()
    return value if value in {"standard", "compact"} else "standard"


def _page_label_map(spec: Mapping[str, Any]) -> dict[str, str]:
    return {
        _text(page.get("id"), ""): _text(page.get("title"), _text(page.get("id"), "page"))
        for page in _as_list(spec.get("pages"))
        if isinstance(page, dict) and _text(page.get("id"), "")
    }


def _page_table(spec: Mapping[str, Any], english: bool = False) -> str:
    labels = _page_label_map(spec)
    # Keep one stable machine-readable header across languages so prompt
    # validation and downstream tooling can parse both renderings.
    header = "| Page | Route | Role | Sections | Links |\n|---|---|---|---:|---|"
    rows = []
    for page in _as_list(spec.get("pages")):
        if not isinstance(page, dict):
            continue
        links = ", ".join(labels.get(_text(item, ""), _text(item, "")) for item in _as_list(page.get("links_to")))
        rows.append(
            "| "
            + " | ".join(
                [
                    _cell(_text(page.get("title"), "page")),
                    f"`{_cell(_text(page.get('path'), '/'))}`",
                    _cell(_text(page.get("role"), "—")),
                    str(len(_as_list(page.get("sections")))),
                    _cell(links or "—"),
                ]
            )
            + " |"
        )
    return "\n".join([header, *rows])


def _page_details(spec: Mapping[str, Any], english: bool = False) -> str:
    labels = _page_label_map(spec)
    blocks: list[str] = []
    for index, page in enumerate(_as_list(spec.get("pages")), start=1):
        if not isinstance(page, dict):
            continue
        if english:
            lines = [
                f"### P{index} — {_text(page.get('title'), 'page')} (`{_text(page.get('path'), '/')}`)",
                "",
                f"- **Navigation label**: {_text(page.get('nav_label'), '—')}",
                f"- **Page role**: {_text(page.get('role'), '—')}",
                f"- **Purpose**: {_text(page.get('purpose'), '—')}",
                "- **Required sections**:",
            ]
            for section in _as_list(page.get("sections")):
                if not isinstance(section, dict):
                    continue
                lines.append(
                    f"  - `{_text(section.get('id'), 'section')}` **{_text(section.get('label'), 'section')}** "
                    f"({_text(section.get('priority'), '—')}) — {_text(section.get('purpose'), '—')} "
                    f"Content: {_join(_as_list(section.get('content_objects')))}. "
                    f"Actions: {_join(_as_list(section.get('actions')))}."
                )
            links = ", ".join(labels.get(_text(item, ""), _text(item, "")) for item in _as_list(page.get("links_to")))
            lines.append(f"- **Links to**: {links or '—'}")
        else:
            lines = [
                f"### P{index} — {_text(page.get('title'), '页面')} (`{_text(page.get('path'), '/')}`)",
                "",
                f"- **导航名**：{_text(page.get('nav_label'), '—')}",
                f"- **页面角色**：{_text(page.get('role'), '—')}",
                f"- **目的**：{_text(page.get('purpose'), '—')}",
                "- **必需区块**：",
            ]
            for section in _as_list(page.get("sections")):
                if not isinstance(section, dict):
                    continue
                lines.append(
                    f"  - `{_text(section.get('id'), 'section')}` **{_text(section.get('label'), '区块')}** "
                    f"（{_text(section.get('priority'), '—')}）— {_text(section.get('purpose'), '—')} "
                    f"内容：{_join(_as_list(section.get('content_objects')))}。"
                    f"动作：{_join(_as_list(section.get('actions')))}。"
                )
            links = "、".join(labels.get(_text(item, ""), _text(item, "")) for item in _as_list(page.get("links_to")))
            lines.append(f"- **链接到**：{links or '—'}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) or ("No pages defined." if english else "未定义页面。")


def _inventory_table(spec: Mapping[str, Any], english: bool = False) -> str:
    header = (
        "| Entity | Type | Minimum examples | Required fields |\n|---|---|---:|---|"
        if english
        else "| 实体 | 类型 | 最少示例 | 必需字段 |\n|---|---|---:|---|"
    )
    rows = []
    for item in _as_list(spec.get("content_inventory")):
        if not isinstance(item, dict):
            continue
        rows.append(
            "| "
            + " | ".join(
                [
                    f"`{_cell(_text(item.get('id'), 'entity'))}`",
                    _cell(_text(item.get("type"), "—")),
                    str(item.get("count", "—")),
                    _cell(_join(_as_list(item.get("fields")))),
                ]
            )
            + " |"
        )
    return "\n".join([header, *rows])


def _ledger_rows(direction: Mapping[str, Any]) -> list[list[str]]:
    ledger = direction.get("pattern_use") if isinstance(direction.get("pattern_use"), dict) else {}
    rows: list[list[str]] = []
    for item in _as_list(ledger.get("dimensions")):
        if not isinstance(item, dict):
            continue
        rows.append(
            [
                _text(item.get("dimension"), "—"),
                f"{_text(item.get('source_type'), '—')}:`{_text(item.get('source_id'), '—')}`",
                _text(item.get("move"), "—"),
                _text(item.get("transformation"), "—"),
            ]
        )
    return rows


def _ledger_lines_zh(direction: Mapping[str, Any]) -> str:
    ledger = direction.get("pattern_use") if isinstance(direction.get("pattern_use"), dict) else {}
    summary = reuse_summary(direction)
    rows = _ledger_rows(direction)
    table = "\n".join(
        f"| {_cell(row[0])} | {_cell(row[1])} | {_cell(row[2])} | {_cell(row[3])} |"
        for row in rows
    ) or "| — | — | — | — |"
    lines = [
        f"- **复用判定**：`{summary['level']}`；借用维度 {summary.get('borrowed_dimensions', 0)} 个，独立合成 {summary.get('independent_dimensions', 0)} 个。",
        f"- **完整版式复用**：{'否' if ledger.get('complete_layout') is False else '未声明'}。任何检索源都不得提供完整版式。",
        "",
        "| 维度 | 来源 | 借用的动作 | 本需求的改写 |",
        "|---|---|---|---|",
        table,
        "",
        "**必须由实现者补全的空位**",
        "",
        _bullets(_as_list(ledger.get("open_slots")), "未声明"),
        "",
        "**本需求新增、检索源没有的动作**",
        "",
        _bullets(_as_list(ledger.get("new_moves")), "未声明"),
        "",
        "**明确拒绝的来源结构**",
        "",
        _bullets(_as_list(ledger.get("rejected_from_source")), "未声明"),
    ]
    return "\n".join(lines)


def _ledger_lines_en(direction: Mapping[str, Any]) -> str:
    ledger = direction.get("pattern_use") if isinstance(direction.get("pattern_use"), dict) else {}
    summary = reuse_summary(direction)
    rows = _ledger_rows(direction)
    table = "\n".join(
        f"| {_cell(row[0])} | {_cell(row[1])} | {_cell(row[2])} | {_cell(row[3])} |"
        for row in rows
    ) or "| — | — | — | — |"
    lines = [
        f"- **Reuse classification**: `{summary['level']}`; borrowed dimensions {summary.get('borrowed_dimensions', 0)}, independent synthesis {summary.get('independent_dimensions', 0)}.",
        f"- **Complete-layout reuse**: {'no' if ledger.get('complete_layout') is False else 'not declared'}. No retrieved source may supply a complete layout.",
        "",
        "| Dimension | Source | Borrowed move | Brief-specific transformation |",
        "|---|---|---|---|",
        table,
        "",
        "**Open slots the implementer must decide**",
        "",
        _bullets(_as_list(ledger.get("open_slots")), "not declared"),
        "",
        "**New moves not present in any retrieved source**",
        "",
        _bullets(_as_list(ledger.get("new_moves")), "not declared"),
        "",
        "**Source structures deliberately rejected**",
        "",
        _bullets(_as_list(ledger.get("rejected_from_source")), "not declared"),
    ]
    return "\n".join(lines)


def _selection_lines_en(spec: Mapping[str, Any]) -> str:
    selection = spec.get("selection") if isinstance(spec.get("selection"), dict) else {}
    if not selection:
        return "- Single-direction spec; no competing direction was available."
    rejected = [item for item in _as_list(selection.get("rejected")) if isinstance(item, dict)]
    rejected_lines = _bullets(
        [f"`{_text(item.get('direction_id'), '?')}` — {_text(item.get('reason'), 'no reason recorded')}" for item in rejected],
        "no alternatives recorded",
    )
    evidence = _bullets(_as_list(selection.get("evidence")), "no evidence recorded")
    return "\n".join(
        [
            f"- **Direction id**: `{_text(selection.get('direction_id'), '—')}`",
            f"- **Rationale**: {_text(selection.get('rationale'), '—')}",
            f"- **Accepted tradeoff**: {_text(selection.get('accepted_tradeoff'), '—')}",
            "",
            "**Evidence used**",
            "",
            evidence,
            "",
            "**Rejected alternatives**",
            "",
            rejected_lines,
        ]
    )


def _selection_lines_zh(spec: Mapping[str, Any]) -> str:
    selection = spec.get("selection") if isinstance(spec.get("selection"), dict) else {}
    if not selection:
        return "- 单一方向 spec；没有其他候选可比较。"
    rejected = [item for item in _as_list(selection.get("rejected")) if isinstance(item, dict)]
    rejected_lines = _bullets(
        [f"`{_text(item.get('direction_id'), '?')}` — {_text(item.get('reason'), '未记录理由')}" for item in rejected],
        "未记录替代方向",
    )
    evidence = _bullets(_as_list(selection.get("evidence")), "未记录证据")
    return "\n".join(
        [
            f"- **方向 ID**：`{_text(selection.get('direction_id'), '—')}`",
            f"- **选择理由**：{_text(selection.get('rationale'), '—')}",
            f"- **接受的取舍**：{_text(selection.get('accepted_tradeoff'), '—')}",
            "",
            "**采用的证据**",
            "",
            evidence,
            "",
            "**被拒绝的方向**",
            "",
            rejected_lines,
        ]
    )


def render_design(spec: Mapping[str, Any]) -> str:
    if _is_english(spec):
        return _render_design_en(spec)
    project = _project(spec)
    title = _text(project.get("title"), "Untitled UI")
    direction = _selected_direction(spec)
    layout = spec.get("layout") if isinstance(spec.get("layout"), dict) else {}
    composition = _composition(spec)
    visual = spec.get("visual_direction") if isinstance(spec.get("visual_direction"), dict) else {}
    palette = visual.get("palette") if isinstance(visual.get("palette"), dict) else {}
    typography = visual.get("typography") if isinstance(visual.get("typography"), dict) else {}
    components = [item for item in _as_list(spec.get("components")) if isinstance(item, dict)]
    interactions = [item for item in _as_list(spec.get("interactions")) if isinstance(item, dict)]
    responsive = spec.get("responsive") if isinstance(spec.get("responsive"), dict) else {}
    accessibility = spec.get("accessibility") if isinstance(spec.get("accessibility"), dict) else {}
    content = spec.get("content") if isinstance(spec.get("content"), dict) else {}
    acceptance = [item for item in _as_list(spec.get("acceptance_criteria")) if isinstance(item, dict)]
    site_map = _site_map(spec)
    page_table = _page_table(spec, english=False)
    page_details = _page_details(spec, english=False)
    inventory_table = _inventory_table(spec, english=False)

    palette_rows = "\n".join(
        f"| {_cell(key)} | `{_cell(value)}` |" for key, value in palette.items()
    ) or "| 未定义 | — |"
    type_rows = "\n".join(
        f"| {_cell(key)} | {_cell(value)} |" for key, value in typography.items()
    ) or "| 未定义 | — |"
    component_lines = []
    for component in components:
        component_lines.append(
            f"- **{_text(component.get('name'), component.get('id', '组件'))}**："
            f"{_text(component.get('behavior'))}；状态：{_join(_as_list(component.get('states')))}"
        )
    interaction_lines = []
    for interaction in interactions:
        interaction_lines.append(
            f"- **{_text(interaction.get('id'), '交互')}**：{_text(interaction.get('trigger'))} → "
            f"{_text(interaction.get('result'))}。键盘：{_text(interaction.get('keyboard'))}。"
            f"减少动态：{_text(interaction.get('reduced_motion'))}。"
        )
    acceptance_lines = "\n".join(
        f"- {_text(item.get('id'))} [{_text(item.get('category'))}] {_text(item.get('criterion'))}"
        for item in acceptance
    ) or "- 无"

    return f"""# {title} — Design System

> {_text(project.get('summary'), '未定义项目摘要')}

## Direction

- **方向**：{_text(direction.get('title'), '原则驱动')}
- **主张**：{_text(direction.get('thesis'), '以任务和内容结构决定界面。')}
- **取舍**：{_text(direction.get('tradeoff'), '保持克制，优先任务清晰。')}
- **适配度**：{_text(direction.get('fit'), '—')}

## Pattern Composition

- **主模式**：{_text(direction.get('anchor_pattern_id'), '原则驱动合成')}
- **支持模式**：{_join(_as_list(direction.get('support_pattern_ids')), ', ', '无')}
- **设计原则**：{_join(_as_list(direction.get('principle_ids')), ', ', '无')}
- **风格胶囊**：{_text(direction.get('style_id'), '未定义')}
- **负向模式**：{_text((spec.get('negative_pattern') or {}).get('id') if isinstance(spec.get('negative_pattern'), dict) else '', '不使用模式复刻')}

### Template Fingerprint Composition

{_composition_lines(composition)}

**结构断点（必须由 DOM 与布局实现）**

{_structural_breaks(composition)}

- **去方正约束**：{_text(composition.get('anti_uniformity'), '不得用统一卡片网格承载主要任务')}
- **去假方正**：统一圆角、统一阴影、换色或加渐变都不算实现非方正构图；DOM、轮廓、越界与叠压关系必须改变。
- **原创边界**：视觉指纹只提供抽象空间构图；不继承源模板的文案、品牌、色板、资产、组件树或代码。

## Pattern Reuse Ledger

{_ledger_lines_zh(direction)}

## Information Architecture

{_bullets([
    f"**{_text(section.get('label'), section.get('id', '区块'))}** — {_text(section.get('purpose'))}；对象：{_join(_as_list(section.get('content_objects')), '、')}；动作：{_join(_as_list(section.get('actions')), '、')}"
    for section in _as_list(spec.get('information_architecture')) if isinstance(section, dict)
])}

## Site Map

{page_table}

**共享外壳**

{_bullets(_as_list(site_map.get('shared_shell')), '未定义共享外壳')}

**跨页状态**

{_bullets(_as_list(site_map.get('cross_page_states')), '未定义跨页状态')}

### Page Contracts

{page_details}

### Content Inventory

{inventory_table}

## Visual System

### Palette

| Role | Value |
|---|---|
{palette_rows}

### Typography

| Role | Specification |
|---|---|
{type_rows}

- **概念**：{_text(visual.get('concept'), '未定义')}
- **形状语言**：{_text(visual.get('shape'), '未定义')}
- **影像策略**：{_text(visual.get('imagery'), '未定义')}
- **动态策略**：{_text(visual.get('motion'), '未定义')}

## Layout

- **开场**：{_text(layout.get('opening'), '未定义')}
- **主阅读轴**：{_text(layout.get('primary_axis'), '未定义')}
- **导航**：{_text(layout.get('navigation'), '未定义')}
- **节奏**：{_text(layout.get('rhythm'), '未定义')}
- **反向焦点**：{_text(layout.get('counterpoint'), '未定义')}
- **移动端转译**：{_text(layout.get('mobile_transformation'), '未定义')}

## Components and States

{_bullets(component_lines)}

## Interaction and Motion

{_bullets(interaction_lines)}

## Responsive Behavior

- **断点**：{_join([f'{key}: {value}' for key, value in (responsive.get('breakpoints') or {}).items()], '；')}
- **优先级**：{_join(_as_list(responsive.get('priorities')), '；')}
- **导航策略**：{_text(responsive.get('navigation'), '未定义')}

## Accessibility

- **对比度**：{_text(accessibility.get('contrast'), '未定义')}
- **键盘**：{_text(accessibility.get('keyboard'), '未定义')}
- **焦点**：{_text(accessibility.get('focus'), '未定义')}
- **语义**：{_text(accessibility.get('semantics'), '未定义')}
- **动态**：{_text(accessibility.get('motion'), '未定义')}
- **触摸目标**：{_text(accessibility.get('targets'), '未定义')}

## Content and Assets

- **语气**：{_text(content.get('voice'), '未定义')}
- **演示数据说明**：{_text(content.get('demo_note'), '未定义')}
- **资产约束**：{_join(_as_list(spec.get('assets')), '；')}

## Acceptance Snapshot

{acceptance_lines}
"""


def _content_object_line(item: Mapping[str, Any]) -> str:
    fields = item.get("fields") if isinstance(item.get("fields"), dict) else {}
    pairs = "；".join(f"{key}: {value}" for key, value in fields.items())
    return f"- `{_text(item.get('id'), 'object')}` ({_text(item.get('type'), '对象')}) — {pairs or '无字段'}"


def render_prompt(spec: Mapping[str, Any]) -> str:
    """Render the exact, implementation-ready build prompt."""

    if _is_english(spec):
        return _render_prompt_en(spec)
    project = _project(spec)
    title = _text(project.get("title"), "Untitled UI")
    direction = _selected_direction(spec)
    brief = spec.get("brief") if isinstance(spec.get("brief"), dict) else {}
    confidence = spec.get("confidence") if isinstance(spec.get("confidence"), dict) else {}
    layout = spec.get("layout") if isinstance(spec.get("layout"), dict) else {}
    composition = _composition(spec)
    visual = spec.get("visual_direction") if isinstance(spec.get("visual_direction"), dict) else {}
    palette = visual.get("palette") if isinstance(visual.get("palette"), dict) else {}
    typography = visual.get("typography") if isinstance(visual.get("typography"), dict) else {}
    content = spec.get("content") if isinstance(spec.get("content"), dict) else {}
    technology = spec.get("technology") if isinstance(spec.get("technology"), dict) else {}
    responsive = spec.get("responsive") if isinstance(spec.get("responsive"), dict) else {}
    accessibility = spec.get("accessibility") if isinstance(spec.get("accessibility"), dict) else {}
    dimensions = confidence.get("dimensions") if isinstance(confidence.get("dimensions"), dict) else {}

    ia_lines = []
    for section in _as_list(spec.get("information_architecture")):
        if not isinstance(section, dict):
            continue
        ia_lines.append(
            f"### {_text(section.get('label'), section.get('id', '区块'))}\n\n"
            f"- 目的：{_text(section.get('purpose'))}\n"
            f"- 内容对象：{_join(_as_list(section.get('content_objects')), '、')}\n"
            f"- 可用动作：{_join(_as_list(section.get('actions')), '、')}\n"
            f"- 优先级：{_text(section.get('priority'), '—')}"
        )
    ia_body = "\n\n".join(ia_lines) or "- 按 brief 中的主要任务建立单页信息层级。"

    regions = [item for item in _as_list(layout.get("regions")) if isinstance(item, dict)]
    region_lines = "\n".join(
        f"- `{_text(item.get('id'), 'region')}`：{_text(item.get('role'), '区域')}，优先级 {_text(item.get('priority'), '—')}。"
        for item in regions
    ) or "- 未定义区域；以主阅读轴为准建立布局。"

    site_map = _site_map(spec)
    page_table = _page_table(spec, english=False)
    page_details = _page_details(spec, english=False)
    inventory_table = _inventory_table(spec, english=False)
    shared_shell = _bullets(_as_list(site_map.get("shared_shell")), "未定义共享外壳")
    cross_page_states = _bullets(
        _as_list(site_map.get("cross_page_states")), "未定义跨页状态"
    )
    page_count = len([page for page in _as_list(spec.get("pages")) if isinstance(page, dict)])
    if _site_scale(spec) == "compact":
        scale_contract_zh = (
            f"这是用户明确要求的精简版站点，共 **{page_count} 个互联页面**；"
            "每个页面仍须至少包含 4 个实质 section。"
        )
    else:
        scale_contract_zh = (
            f"这是标准完整站点，共 **{page_count} 个互联页面**，必须落在 6–8 页的默认范围内；"
            "每个页面至少包含 4 个实质 section，长篇叙事、指南或编辑页至少 6 个。"
        )
    page_scale_clause_zh = (
        scale_contract_zh
        + " 不是一页主页加锚点。必须构建下表全部路由；每个 section 都要有真实内容对象、明确作用和可执行动作。"
        "禁止用单个长首页、移动端视图、弹窗或状态层替代其他页面。"
    )

    component_lines = "\n".join(
        f"- **{_text(item.get('name'), item.get('id', '组件'))}** (`{_text(item.get('id'), 'component')}`)："
        f"状态 {_join(_as_list(item.get('states')), ', ')}；{_text(item.get('behavior'))}"
        for item in _as_list(spec.get("components")) if isinstance(item, dict)
    ) or "- 使用原生按钮、链接、表单控件和可见焦点。"

    interaction_lines = "\n".join(
        f"- **{_text(item.get('id'), '交互')}**：{_text(item.get('trigger'))} → {_text(item.get('result'))}。"
        f"键盘：{_text(item.get('keyboard'))}；减少动态效果：{_text(item.get('reduced_motion'))}。"
        for item in _as_list(spec.get("interactions")) if isinstance(item, dict)
    ) or "- 主要操作必须可通过点击、键盘和触摸完成。"

    object_lines = "\n".join(
        _content_object_line(item) for item in _as_list(content.get("objects")) if isinstance(item, dict)
    ) or "- 使用有明确字段的演示对象。"

    variable_lines = "\n".join(
        f"- `[{_text(item.get('key'), 'KEY')}]`：{_text(item.get('description'), '可替换变量')}；默认值：{_text(item.get('default'), '—')}"
        for item in _as_list(spec.get("variables")) if isinstance(item, dict)
    ) or "- 无外部变量；演示内容集中在单一内容文件。"

    acceptance_rows = []
    for item in _as_list(spec.get("acceptance_criteria")):
        if not isinstance(item, dict):
            continue
        acceptance_rows.append(
            "| " + " | ".join(
                _cell(item.get(field))
                for field in ("id", "category", "criterion", "check", "evidence")
            ) + " |"
        )
    acceptance_body = "\n".join(acceptance_rows) or "| — | — | — | — | — |"

    files = _join(_as_list(technology.get("files")), "、")
    assumptions = _join(_as_list(confidence.get("assumptions")), "；", "无额外假设")
    dimensions_text = _join(
        [f"{name}: {value.get('status')}" for name, value in dimensions.items() if isinstance(value, dict)],
        "；",
        "未提供",
    )
    confidence_text = (
        f"等级 `{_text(confidence.get('level'), '未定义')}`，得分 "
        f"`{_text(confidence.get('score'), '—')}`；维度：{dimensions_text}。"
    )
    risks = _join(_as_list((spec.get("negative_pattern") or {}).get("why_bad") if isinstance(spec.get("negative_pattern"), dict) else []), "；", "无")

    return f"""# Build Prompt: {title}

## Brief

为一个可运行的前端体验实现以下产品：

- **项目**：{title}
- **摘要**：{_text(project.get('summary'), '未定义')}
- **用户原始需求**：{_text(brief.get('request'), '未提供')}
- **界面语言**：{_text(project.get('language'), 'en')}
- **主要任务**：{_text((brief.get('primary_job') or {}).get('value') if isinstance(brief.get('primary_job'), dict) else brief.get('primary_job'), '未定义')}
- **受众**：{_text((brief.get('audience') or {}).get('value') if isinstance(brief.get('audience'), dict) else brief.get('audience'), '未定义')}

只实现一句话需求所指向的完整体验。演示数据必须明确标注为演示数据；没有真实后端时，所有提交只保存在本地会话中，不得伪造服务器成功。

## Confidence and Direction

- **置信度**：{confidence_text}
- **可逆假设**：{assumptions}
- **选定方向**：{_text(direction.get('title'), '原则驱动合成')}
- **设计主张**：{_text(direction.get('thesis'), '让任务、内容和状态决定结构。')}
- **取舍**：{_text(direction.get('tradeoff'), '优先清晰和可用，减少装饰性结构。')}
- **负向风险**：{risks}

如果实现中发现假设与内容冲突，保留信息架构和可访问性，优先修正局部编排；不要换成通用营销模板。

## Pattern Reuse Ledger

{_ledger_lines_zh(direction)}

本节的硬约束：

- 检索源只允许贡献最多两个复用维度；同一来源不得同时拥有 `information_order`、`navigation`、`interaction`。
- 五个维度中至少两个必须来自 `principle` 或 `content_synthesis`，不能全部由模式卡或视觉指纹拼成。
- `open_slots` 是实现者必须自行决定的内容；不得从来源卡里补全。
- `rejected_from_source` 必须对应一个真实存在但不采用的来源动作。
- 实现时每个顶层 section 必须写 `data-section-role`（opening/index/compare/detail/task/method/story/proof/trust/cta/utility/other 之一），供结构近邻审计读取。

## Information Architecture

{ia_body}

## Layout and Composition

### Spatial Composition

{_composition_lines(composition)}

### Structural Breaks

{_structural_breaks(composition)}

### Layout Rules

- **首屏开场**：{_text(layout.get('opening'), '首屏直接呈现核心对象或任务。')}
- **主阅读轴**：{_text(layout.get('primary_axis'), '从主任务到辅助内容。')}
- **导航**：{_text(layout.get('navigation'), '使用简短、可达的锚点导航。')}
- **节奏**：{_text(layout.get('rhythm'), '主内容与辅助内容交替。')}
- **反向焦点**：{_text(layout.get('counterpoint'), '用一个不同尺度的区域打破规则。')}
- **区域**：
{region_lines}

实现时必须让视觉指纹进入 DOM 结构和几何关系，而不只是配色：

1. 先实现空间轮廓和锚定对象，再安放标题、筛选和操作；不得先做通用网格再贴装饰。
2. 至少让一个真实内容对象跨栏、越界、裁切或叠压；该行为要承载信息或交互，不能只是背景装饰。
3. 主要任务不得完全由等宽卡片网格或普通表格承载；列表/目录必须采用与构图签名一致的读法（轨道、叠页、标本架、路线、浮岛等）。
4. 统一圆角、统一阴影、换色或加渐变都不算实现非方正构图。若主结构仍是矩形 sidebar + 表格 + 卡片表单，视为未满足本契约。
5. 移动端必须重新编排空间关系，不能只是把桌面三栏压成一列矩形。

不要把布局实现成通用 header + hero + 三张功能卡。区域之间必须有真实的内容和任务关系。

## Visual Direction

- **视觉概念**：{_text(visual.get('concept'), '以主题材料为线索')}
- **形状语言**：{_text(visual.get('shape'), '明确边界与层级')}
- **影像策略**：{_text(visual.get('imagery'), '只使用原创 CSS/SVG 或明确授权的资产')}
- **动态策略**：{_text(visual.get('motion'), '短促、可中断、尊重减少动态效果')}
- **色彩约束**：{_join([f'{key}: {value}' for key, value in palette.items()], '；')}
- **字体约束**：{_join([f'{key}: {value}' for key, value in typography.items()], '；')}

视觉方向要通过字体、材料、尺度和一个主题性隐喻共同成立；不要把所有内容装进同样的圆角玻璃卡片，也不要以颜色作为唯一状态信号。

## Content Model

- **文案语气**：{_text(content.get('voice'), '具体、简短、可用。')}
- **演示数据说明**：{_text(content.get('demo_note'), '所有内容为演示数据。')}
- **内容对象**：
{object_lines}

### Content Inventory

以下数量是构建下限，不是装饰建议。目录页、详情页和任务页必须复用同一批内容实体，不能每页临时编造互不相关的小样本。

{inventory_table}

所有面向用户的文案、数据、图像、图形和插画必须原创或使用明确授权的素材。不得复制任何模板的源文案、品牌、独特布局、色板或资产。

## Stack and Variables

- **技术栈**：{_text(technology.get('stack'), '原生 HTML + CSS + JavaScript')}
- **建议文件**：{files}
- **构建/运行**：{_text(technology.get('build'), '静态 `index.html` 可直接打开')}
- **可替换变量**：
{variable_lines}

使用集中式 token（CSS custom properties 或等价机制）管理颜色、字体、间距、圆角和动态时长。变量必须有语义名称，不要散落魔法数。

## Pages and Sections

{page_scale_clause_zh}

{page_table}

### Shared Shell

{shared_shell}

所有页面复用同一套 header、主导航、footer 和演示数据声明。当前页必须在导航中有可感知的选中状态；移动端导航必须能到达全部页面，而不是只返回首页。

### Page-by-Page Contract

{page_details}

### Cross-page States

{cross_page_states}

页面之间必须形成连续任务：从索引进入详情、从详情进入任务、从任务返回上下文。筛选条件、选中对象、表单草稿和本地回执在适用的页面间延续；刷新或直接打开深链时仍能渲染真实内容。不要用弹窗或折叠面板替代本应独立的目录、详情、解释或任务页。

每个区块都要在 DOM 中保留语义标签和可理解的标题层级。没有真实内容支撑的区块应删除，而不是用装饰填充。

## Component States

{_bullets(component_lines.splitlines()) if component_lines else '- 所有按钮、链接、输入和可操作对象必须有默认、悬停、焦点、按下、禁用、加载/成功/错误（适用时）和空状态。'}

## Interactions

{_bullets(interaction_lines.splitlines()) if interaction_lines else '- 交互必须有可见反馈、可恢复路径和键盘等价操作。'}

## Responsive Behavior

- **断点**：{_join([f'{key}: {value}' for key, value in (responsive.get('breakpoints') or {}).items()], '；')}
- **移动优先事项**：{_join(_as_list(responsive.get('priorities')), '；')}
- **导航转译**：{_text(responsive.get('navigation'), '移动端保留主要任务入口。')}
- 在至少 1440px 和 390px 宽度下保持可读、可操作；禁止依赖横向滚动完成主任务（内容带可另行设计，但必须有替代路径）。

## Accessibility

- **对比度**：{_text(accessibility.get('contrast'), '正文至少 4.5:1。')}
- **键盘**：{_text(accessibility.get('keyboard'), '所有主要操作可键盘完成。')}
- **焦点**：{_text(accessibility.get('focus'), '焦点环清晰可见。')}
- **语义**：{_text(accessibility.get('semantics'), '使用原生语义元素和可访问名称。')}
- **动态**：{_text(accessibility.get('motion'), '实现 prefers-reduced-motion。')}
- **触摸目标**：{_text(accessibility.get('targets'), '至少 44×44px。')}

## Assets

{_bullets(_as_list(spec.get('assets')))}

不得引入未经授权的远程图片、字体或图标。优先使用原创 CSS/SVG、代码绘制图形和明确授权的自托管字体。所有图标必须有可访问名称或装饰性标记。

## Build and Verification

1. 构建或启动页面：`{_text(technology.get('build'), '按项目说明运行')}`。记录真实命令和产物目录，未执行的步骤不得标记为通过。
2. 从项目根目录执行浏览器审计；如果产物不在 `site/`，替换 `--site`：

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \
  --site site \
  --spec .ui-skill/design-spec.json \
  --out verification/report.json \
  --screenshots verification/screenshots
```

3. 自动验证只有同时满足以下条件才算通过：
   - 审计命令退出码为 0；
   - `verification/report.json` 的 `summary.failed` 为 0；
   - `verification/report.json` 的 `checks.runtime_clean` 为 true；
   - `checks.page_coverage`、`checks.page_content_depth`、`checks.shared_navigation` 与 `checks.no_broken_links` 均为 true；
   - 每个路由都有对应的桌面与移动截图，且根路由的 `desktop.png` 与 `mobile.png` 兼容截图存在。
4. 用键盘从页面起点访问所有主要操作，检查焦点可见性、焦点顺序、错误恢复和减少动态效果；同时核验默认、加载、空、错误、成功等适用状态。
5. 实际查看桌面 1440×900 与移动 390×844 截图，记录视觉审阅结论。`manual` 与 `visual_review` 不得被自动报告转成通过；未查看时必须写“视觉审阅待人工完成”。
6. 运行结构复用审计，确认所有顶层 section 都有 `data-section-role`，并检查本次输出与同批案例是否存在近重复骨架：

```bash
python3 "$SKILL_DIR/scripts/reuse_audit.py" \
  --suite . \
  --out verification/reuse-report.json \
  --markdown verification/reuse-report.md \
  --require-ledger
```

只有 `gate.pass` 为 true 才能报告结构复用审计通过；单个案例可以只检查账本，批量回归必须同时检查近重复率。

## Acceptance Criteria

构图验收至少覆盖：{_composition_acceptance(composition)}。

| ID | Category | Criterion | Check | Evidence |
|---|---|---|---|---|
{acceptance_body}

## Don'ts

{_bullets(_as_list(spec.get("don'ts")))}

- 不要把本 prompt 当成源模板复刻指令；模式卡和视觉指纹只提供抽象设计约束。
- 不要用统一圆角、阴影、换色、渐变或装饰性插画掩盖仍然方正的结构。
- 不要让主任务退化成 header + 等宽卡片网格/表格 + 矩形侧栏 + 矩形表单。
- 不要用占位标题、无意义装饰或虚假数据来填充尚未解决的设计问题。
- 不要把“多页”做成同一张首页换标题的复制页；每页必须承担不同信息角色和任务。
- 不要在未完成浏览器验证时声称实现已通过验收。
"""



def _is_english(spec: Mapping[str, Any]) -> bool:
    return _text(_project(spec).get("language"), "en").lower().startswith("en")


def _composition_lines_en(composition: Mapping[str, Any]) -> str:
    return "\n".join(
        [
            f"- **Fingerprints**: {_join(_as_list(composition.get('fingerprint_ids')), ', ', 'none (principle synthesis)')}",
            f"- **Composition family**: {_text(composition.get('composition_family'), 'undefined')}",
            f"- **Composition signature**: {_text(composition.get('signature'), 'undefined')}",
            f"- **Silhouette**: {_text(composition.get('silhouette'), 'undefined')}",
            f"- **Anchor object**: {_text(composition.get('anchor_object'), 'undefined')}",
            f"- **Spatial system**: {_text(composition.get('spatial_system'), 'undefined')}",
            f"- **Overlap strategy**: {_text(composition.get('overlap_strategy'), 'undefined')}",
            f"- **Depth strategy**: {_text(composition.get('depth_strategy'), 'undefined')}",
            f"- **Shape grammar**: {_text(composition.get('shape_grammar'), 'undefined')}",
            f"- **Material transitions**: {_text(composition.get('material_transitions'), 'undefined')}",
            f"- **Visual motifs**: {_join(_as_list(composition.get('visual_motifs')), ', ', 'none')}",
            f"- **Motion composition**: {_text(composition.get('motion_composition'), 'undefined')}",
        ]
    )


def _structural_breaks_en(composition: Mapping[str, Any]) -> str:
    return _bullets(_as_list(composition.get("structural_breaks")), "No structural breaks defined")


def _composition_acceptance_en(composition: Mapping[str, Any]) -> str:
    return "; ".join(
        [
            f"the first viewport makes the “{_text(composition.get('silhouette'), 'distinct spatial silhouette')}” silhouette legible",
            "at least one real content object spans columns, breaks its container, clips, or overlaps",
            "the primary task is not carried only by an equal-width card grid or a conventional table",
            f"non-rectangular composition is not faked with uniform radii and shadows: {_text(composition.get('anti_uniformity'), 'the layout itself must change')}",
        ]
    )


def _content_object_line_en(item: Mapping[str, Any]) -> str:
    fields = item.get("fields") if isinstance(item.get("fields"), dict) else {}
    pairs = "; ".join(f"{key}: {value}" for key, value in fields.items())
    return f"- `{_text(item.get('id'), 'object')}` ({_text(item.get('type'), 'object')}) — {pairs or 'no fields'}"


def _render_design_en(spec: Mapping[str, Any]) -> str:
    project = _project(spec)
    title = _text(project.get("title"), "Untitled UI")
    direction = _selected_direction(spec)
    layout = spec.get("layout") if isinstance(spec.get("layout"), dict) else {}
    composition = _composition(spec)
    visual = spec.get("visual_direction") if isinstance(spec.get("visual_direction"), dict) else {}
    palette = visual.get("palette") if isinstance(visual.get("palette"), dict) else {}
    typography = visual.get("typography") if isinstance(visual.get("typography"), dict) else {}
    components = [item for item in _as_list(spec.get("components")) if isinstance(item, dict)]
    interactions = [item for item in _as_list(spec.get("interactions")) if isinstance(item, dict)]
    responsive = spec.get("responsive") if isinstance(spec.get("responsive"), dict) else {}
    accessibility = spec.get("accessibility") if isinstance(spec.get("accessibility"), dict) else {}
    content = spec.get("content") if isinstance(spec.get("content"), dict) else {}
    acceptance = [item for item in _as_list(spec.get("acceptance_criteria")) if isinstance(item, dict)]
    site_map = _site_map(spec)
    page_table = _page_table(spec, english=True)
    page_details = _page_details(spec, english=True)
    inventory_table = _inventory_table(spec, english=True)

    palette_rows = "\n".join(
        f"| {_cell(key)} | `{_cell(value)}` |" for key, value in palette.items()
    ) or "| undefined | — |"
    type_rows = "\n".join(
        f"| {_cell(key)} | {_cell(value)} |" for key, value in typography.items()
    ) or "| undefined | — |"
    component_lines = []
    for component in components:
        component_lines.append(
            f"- **{_text(component.get('name'), component.get('id', 'component'))}**: "
            f"{_text(component.get('behavior'))}; states: {_join(_as_list(component.get('states')))}"
        )
    interaction_lines = []
    for interaction in interactions:
        interaction_lines.append(
            f"- **{_text(interaction.get('id'), 'interaction')}**: {_text(interaction.get('trigger'))} → "
            f"{_text(interaction.get('result'))}. Keyboard: {_text(interaction.get('keyboard'))}. "
            f"Reduced motion: {_text(interaction.get('reduced_motion'))}."
        )
    acceptance_lines = "\n".join(
        f"- {_text(item.get('id'))} [{_text(item.get('category'))}] {_text(item.get('criterion'))}"
        for item in acceptance
    ) or "- None"

    return f"""# {title} — Design System

> {_text(project.get('summary'), 'No project summary provided.')}

## Direction

- **Direction**: {_text(direction.get('title'), 'Principle-driven synthesis')}
- **Thesis**: {_text(direction.get('thesis'), 'Let the task and content structure determine the interface.')}
- **Tradeoff**: {_text(direction.get('tradeoff'), 'Stay restrained and prioritize task clarity.')}
- **Fit**: {_text(direction.get('fit'), '—')}

## Pattern Composition

- **Anchor pattern**: {_text(direction.get('anchor_pattern_id'), 'principle-driven synthesis')}
- **Support patterns**: {_join(_as_list(direction.get('support_pattern_ids')), ', ', 'none')}
- **Design principles**: {_join(_as_list(direction.get('principle_ids')), ', ', 'none')}
- **Style capsule**: {_text(direction.get('style_id'), 'undefined')}
- **Negative pattern**: {_text((spec.get('negative_pattern') or {}).get('id') if isinstance(spec.get('negative_pattern'), dict) else '', 'no pattern reproduction')}

### Template Fingerprint Composition

{_composition_lines_en(composition)}

**Structural breaks (must be implemented in DOM and layout)**

{_structural_breaks_en(composition)}

- **Anti-rectangular constraint**: {_text(composition.get('anti_uniformity'), 'The primary task must not be carried by a uniform card grid.')}
- **No fake non-rectangularity**: Uniform radii, uniform shadows, recoloring, or added gradients do not count as a non-rectangular composition. DOM, contour, overflow, and overlap relationships must change.
- **Originality boundary**: Visual fingerprints provide abstract spatial composition only. Do not inherit the source template's copy, brand, palette tokens, assets, component tree, or code.

## Pattern Reuse Ledger

{_ledger_lines_en(direction)}

## Information Architecture

{_bullets([
    f"**{_text(section.get('label'), section.get('id', 'section'))}** — {_text(section.get('purpose'))}; objects: {_join(_as_list(section.get('content_objects')), ', ')}; actions: {_join(_as_list(section.get('actions')), ', ')}"
    for section in _as_list(spec.get('information_architecture')) if isinstance(section, dict)
])}

## Site Map

{page_table}

**Shared shell**

{_bullets(_as_list(site_map.get('shared_shell')), 'No shared shell defined')}

**Cross-page states**

{_bullets(_as_list(site_map.get('cross_page_states')), 'No cross-page states defined')}

### Page Contracts

{page_details}

### Content Inventory

{inventory_table}

## Visual System

### Palette

| Role | Value |
|---|---|
{palette_rows}

### Typography

| Role | Specification |
|---|---|
{type_rows}

- **Concept**: {_text(visual.get('concept'), 'undefined')}
- **Shape language**: {_text(visual.get('shape'), 'undefined')}
- **Imagery strategy**: {_text(visual.get('imagery'), 'undefined')}
- **Motion strategy**: {_text(visual.get('motion'), 'undefined')}

## Layout

- **Opening**: {_text(layout.get('opening'), 'undefined')}
- **Primary reading axis**: {_text(layout.get('primary_axis'), 'undefined')}
- **Navigation**: {_text(layout.get('navigation'), 'undefined')}
- **Rhythm**: {_text(layout.get('rhythm'), 'undefined')}
- **Counterpoint**: {_text(layout.get('counterpoint'), 'undefined')}
- **Mobile transformation**: {_text(layout.get('mobile_transformation'), 'undefined')}

## Components and States

{_bullets(component_lines)}

## Interaction and Motion

{_bullets(interaction_lines)}

## Responsive Behavior

- **Breakpoints**: {_join([f'{key}: {value}' for key, value in (responsive.get('breakpoints') or {}).items()], '; ')}
- **Priorities**: {_join(_as_list(responsive.get('priorities')), '; ')}
- **Navigation strategy**: {_text(responsive.get('navigation'), 'undefined')}

## Accessibility

- **Contrast**: {_text(accessibility.get('contrast'), 'undefined')}
- **Keyboard**: {_text(accessibility.get('keyboard'), 'undefined')}
- **Focus**: {_text(accessibility.get('focus'), 'undefined')}
- **Semantics**: {_text(accessibility.get('semantics'), 'undefined')}
- **Motion**: {_text(accessibility.get('motion'), 'undefined')}
- **Touch targets**: {_text(accessibility.get('targets'), 'undefined')}

## Content and Assets

- **Voice**: {_text(content.get('voice'), 'undefined')}
- **Demo-data note**: {_text(content.get('demo_note'), 'undefined')}
- **Asset constraints**: {_join(_as_list(spec.get('assets')), '; ')}

## Acceptance Snapshot

{acceptance_lines}
"""


def _render_prompt_en(spec: Mapping[str, Any]) -> str:
    project = _project(spec)
    title = _text(project.get("title"), "Untitled UI")
    direction = _selected_direction(spec)
    brief = spec.get("brief") if isinstance(spec.get("brief"), dict) else {}
    confidence = spec.get("confidence") if isinstance(spec.get("confidence"), dict) else {}
    layout = spec.get("layout") if isinstance(spec.get("layout"), dict) else {}
    composition = _composition(spec)
    visual = spec.get("visual_direction") if isinstance(spec.get("visual_direction"), dict) else {}
    palette = visual.get("palette") if isinstance(visual.get("palette"), dict) else {}
    typography = visual.get("typography") if isinstance(visual.get("typography"), dict) else {}
    content = spec.get("content") if isinstance(spec.get("content"), dict) else {}
    technology = spec.get("technology") if isinstance(spec.get("technology"), dict) else {}
    responsive = spec.get("responsive") if isinstance(spec.get("responsive"), dict) else {}
    accessibility = spec.get("accessibility") if isinstance(spec.get("accessibility"), dict) else {}
    dimensions = confidence.get("dimensions") if isinstance(confidence.get("dimensions"), dict) else {}

    ia_lines = []
    for section in _as_list(spec.get("information_architecture")):
        if not isinstance(section, dict):
            continue
        ia_lines.append(
            f"### {_text(section.get('label'), section.get('id', 'section'))}\n\n"
            f"- Purpose: {_text(section.get('purpose'))}\n"
            f"- Content objects: {_join(_as_list(section.get('content_objects')), ', ')}\n"
            f"- Available actions: {_join(_as_list(section.get('actions')), ', ')}\n"
            f"- Priority: {_text(section.get('priority'), '—')}"
        )
    ia_body = "\n\n".join(ia_lines) or "- Establish a single-page hierarchy around the primary job in the brief."

    regions = [item for item in _as_list(layout.get("regions")) if isinstance(item, dict)]
    region_lines = "\n".join(
        f"- `{_text(item.get('id'), 'region')}`: {_text(item.get('role'), 'region')}; priority {_text(item.get('priority'), '—')}."
        for item in regions
    ) or "- No regions defined; establish the layout around the primary reading axis."

    site_map = _site_map(spec)
    page_table = _page_table(spec, english=True)
    page_details = _page_details(spec, english=True)
    inventory_table = _inventory_table(spec, english=True)
    shared_shell = _bullets(_as_list(site_map.get("shared_shell")), "No shared shell defined")
    cross_page_states = _bullets(
        _as_list(site_map.get("cross_page_states")), "No cross-page states defined"
    )
    page_count = len([page for page in _as_list(spec.get("pages")) if isinstance(page, dict)])
    if _site_scale(spec) == "compact":
        scale_contract_en = (
            f"This is an explicitly compact **{page_count}-route site**; every route still needs "
            "at least four substantive sections."
        )
    else:
        scale_contract_en = (
            f"This is a complete standard **{page_count}-route connected site** within the default 6-8 route range. "
            "Every page needs at least four substantive sections; long-scroll story, guide, and editorial pages need at least six."
        )
    page_scale_clause_en = (
        scale_contract_en
        + " It is not one landing page with in-page anchors. Build every route in the table; each section needs real content objects, a clear purpose, and executable actions."
        " A single long home page, a mobile view, a modal, or a state layer does not replace the other routes."
    )

    component_lines = "\n".join(
        f"- **{_text(item.get('name'), item.get('id', 'component'))}** (`{_text(item.get('id'), 'component')}`): "
        f"states {_join(_as_list(item.get('states')), ', ')}; {_text(item.get('behavior'))}"
        for item in _as_list(spec.get("components")) if isinstance(item, dict)
    ) or "- Use native buttons, links, and form controls with visible focus."

    interaction_lines = "\n".join(
        f"- **{_text(item.get('id'), 'interaction')}**: {_text(item.get('trigger'))} → {_text(item.get('result'))}. "
        f"Keyboard: {_text(item.get('keyboard'))}; reduced motion: {_text(item.get('reduced_motion'))}."
        for item in _as_list(spec.get("interactions")) if isinstance(item, dict)
    ) or "- Primary actions must work by pointer, keyboard, and touch."

    object_lines = "\n".join(
        _content_object_line_en(item) for item in _as_list(content.get("objects")) if isinstance(item, dict)
    ) or "- Use demo objects with explicit fields."

    variable_lines = "\n".join(
        f"- `[{_text(item.get('key'), 'KEY')}]`: {_text(item.get('description'), 'replaceable variable')}; default: {_text(item.get('default'), '—')}"
        for item in _as_list(spec.get("variables")) if isinstance(item, dict)
    ) or "- No external variables; keep demo content in a single content file."

    acceptance_rows = []
    for item in _as_list(spec.get("acceptance_criteria")):
        if not isinstance(item, dict):
            continue
        acceptance_rows.append(
            "| " + " | ".join(
                _cell(item.get(field))
                for field in ("id", "category", "criterion", "check", "evidence")
            ) + " |"
        )
    acceptance_body = "\n".join(acceptance_rows) or "| — | — | — | — | — |"

    files = _join(_as_list(technology.get("files")), ", ")
    assumptions = _join(_as_list(confidence.get("assumptions")), "; ", "No additional assumptions.")
    dimensions_text = _join(
        [f"{name}: {value.get('status')}" for name, value in dimensions.items() if isinstance(value, dict)],
        "; ",
        "not provided",
    )
    confidence_text = (
        f"level `{_text(confidence.get('level'), 'undefined')}`, score "
        f"`{_text(confidence.get('score'), '—')}`; dimensions: {dimensions_text}."
    )
    risks = _join(_as_list((spec.get("negative_pattern") or {}).get("why_bad") if isinstance(spec.get("negative_pattern"), dict) else []), "; ", "None recorded.")

    return f"""# Build Prompt: {title}

## Brief

Implement the following product as a runnable front-end experience:

- **Project**: {title}
- **Summary**: {_text(project.get('summary'), 'undefined')}
- **User request**: {_text(brief.get('request'), 'not provided')}
- **Interface language**: {_text(project.get('language'), 'en')}
- **Primary job**: {_text((brief.get('primary_job') or {}).get('value') if isinstance(brief.get('primary_job'), dict) else brief.get('primary_job'), 'undefined')}
- **Audience**: {_text((brief.get('audience') or {}).get('value') if isinstance(brief.get('audience'), dict) else brief.get('audience'), 'undefined')}

Implement only the complete experience implied by the request. Clearly label demo data as demo data; when no real backend exists, keep submissions in the local session only and never fake a server success.

## Confidence and Direction

- **Confidence**: {confidence_text}
- **Reversible assumptions**: {assumptions}
- **Selected direction**: {_text(direction.get('title'), 'principle-driven synthesis')}
- **Design thesis**: {_text(direction.get('thesis'), 'Let the task, content, and states determine the structure.')}
- **Tradeoff**: {_text(direction.get('tradeoff'), 'Prioritize clarity and usability over decorative structure.')}
- **Negative-pattern risk**: {risks}

If implementation reveals a conflict between assumptions and content, preserve the information architecture and accessibility, fix the local composition first, and do not replace it with a generic marketing template.

## Pattern Reuse Ledger

{_ledger_lines_en(direction)}

Hard constraints for this section:

- One retrieved source may contribute at most two reuse dimensions; it may not own `information_order`, `navigation`, and `interaction` together.
- At least two of the five dimensions must come from a `principle` or `content_synthesis`; the direction may not be assembled entirely from pattern cards or fingerprints.
- `open_slots` are decisions the implementer must invent; do not fill them from the source card.
- `rejected_from_source` must name a real move in the retrieved material that is deliberately not used.
- Every top-level section in the built HTML must declare `data-section-role` with one of opening/index/compare/detail/task/method/story/proof/trust/cta/utility/other so the structure audit can compare outputs.

## Information Architecture

{ia_body}

## Layout and Composition

### Spatial Composition

{_composition_lines_en(composition)}

### Structural Breaks

{_structural_breaks_en(composition)}

### Layout Rules

- **Opening**: {_text(layout.get('opening'), 'The first viewport presents the core object or task directly.')}
- **Primary reading axis**: {_text(layout.get('primary_axis'), 'From the primary task to supporting content.')}
- **Navigation**: {_text(layout.get('navigation'), 'Use short, reachable anchor navigation.')}
- **Rhythm**: {_text(layout.get('rhythm'), 'Alternate primary and supporting content.')}
- **Counterpoint**: {_text(layout.get('counterpoint'), 'Use one area at a different scale to break the rule.')}
- **Regions**:
{region_lines}

The visual fingerprint must enter the DOM structure and geometry, not just the color scheme:

1. Implement the silhouette and anchor object first, then place the title, filters, and actions; do not build a generic grid and decorate it afterward.
2. Let at least one real content object span columns, break its container, clip, or overlap; that behavior must carry information or interaction, not serve as background decoration.
3. The primary task must not be carried entirely by an equal-width card grid or a conventional table; list and catalog structures must use a reading pattern consistent with the composition signature (tracks, folded sheets, specimen racks, routes, floating islands, and so on).
4. Uniform radii, uniform shadows, recoloring, or gradients do not achieve a non-rectangular composition. If the main structure is still a rectangular sidebar + table + card form, the contract is not met.
5. Mobile must recompose the spatial relationships, not simply stack the desktop columns into one rectangular column.

Do not implement the layout as a generic header + hero + three feature cards. Regions must have real content and task relationships.

## Visual Direction

- **Visual concept**: {_text(visual.get('concept'), 'Use the subject material as the visual clue.')}
- **Shape language**: {_text(visual.get('shape'), 'Clear boundaries and hierarchy.')}
- **Imagery strategy**: {_text(visual.get('imagery'), 'Use only original CSS/SVG or explicitly licensed assets.')}
- **Motion strategy**: {_text(visual.get('motion'), 'Brief, interruptible, and respectful of reduced motion.')}
- **Color constraints**: {_join([f'{key}: {value}' for key, value in palette.items()], '; ')}
- **Typography constraints**: {_join([f'{key}: {value}' for key, value in typography.items()], '; ')}

The visual direction must hold through type, material, scale, and one thematic metaphor; do not place every item in the same rounded glass card, and do not use color as the only state signal.

## Content Model

- **Voice**: {_text(content.get('voice'), 'Specific, concise, and usable.')}
- **Demo-data note**: {_text(content.get('demo_note'), 'All content is demo data.')}
- **Content objects**:
{object_lines}

### Content Inventory

These counts are build minimums, not decoration suggestions. Catalog, detail, and task pages must reuse the same content entities instead of inventing unrelated token samples on each page.

{inventory_table}

All user-facing copy, data, images, graphics, and illustrations must be original or explicitly licensed. Do not copy any template's source copy, brand, distinctive layout, palette, or assets.

## Stack and Variables

- **Stack**: {_text(technology.get('stack'), 'Native HTML + CSS + JavaScript')}
- **Suggested files**: {files}
- **Build/run**: {_text(technology.get('build'), 'Static `index.html` can be opened directly')}
- **Replaceable variables**:
{variable_lines}

Manage color, type, spacing, radii, and motion duration with centralized tokens (CSS custom properties or an equivalent mechanism). Use semantic variable names; do not scatter magic numbers.

## Pages and Sections

{page_scale_clause_en}

{page_table}

### Shared Shell

{shared_shell}

Every page reuses the same header, primary navigation, footer, and demo-data notice. The current page must have a perceptible selected navigation state, and mobile navigation must reach every page rather than only returning home.

### Page-by-Page Contract

{page_details}

### Cross-page States

{cross_page_states}

Pages must form a continuous task: index to detail, detail to task, task back to context. Preserve filters, selected objects, form drafts, and local receipts where applicable; direct deep links and refreshes must still render real content. Do not substitute a modal or accordion for a catalog, detail, explanation, or task page that deserves its own route.

Every section must keep semantic markup and a comprehensible heading hierarchy in the DOM. Delete sections that lack real content instead of filling them with decoration.

## Component States

{_bullets(component_lines.splitlines()) if component_lines else '- Every button, link, input, and actionable object needs default, hover, focus, pressed, disabled, loading/success/error (when applicable), and empty states.'}

## Interactions

{_bullets(interaction_lines.splitlines()) if interaction_lines else '- Every interaction needs visible feedback, a recoverable path, and a keyboard equivalent.'}

## Responsive Behavior

- **Breakpoints**: {_join([f'{key}: {value}' for key, value in (responsive.get('breakpoints') or {}).items()], '; ')}
- **Mobile priorities**: {_join(_as_list(responsive.get('priorities')), '; ')}
- **Navigation translation**: {_text(responsive.get('navigation'), 'Keep the primary task entry point on mobile.')}
- Keep the interface readable and operable at widths of at least 1440px and 390px. Do not require horizontal scrolling to complete the primary task (content strips may be designed separately, but must have an alternative path).

## Accessibility

- **Contrast**: {_text(accessibility.get('contrast'), 'Body text at least 4.5:1.')}
- **Keyboard**: {_text(accessibility.get('keyboard'), 'All primary actions can be completed by keyboard.')}
- **Focus**: {_text(accessibility.get('focus'), 'The focus indicator is clearly visible.')}
- **Semantics**: {_text(accessibility.get('semantics'), 'Use native semantic elements and accessible names.')}
- **Motion**: {_text(accessibility.get('motion'), 'Implement prefers-reduced-motion.')}
- **Touch targets**: {_text(accessibility.get('targets'), 'At least 44×44px.')}

## Assets

{_bullets(_as_list(spec.get('assets')))}

Do not introduce unauthorized remote images, fonts, or icons. Prefer original CSS/SVG, code-drawn graphics, and clearly licensed self-hosted fonts. Every icon needs an accessible name or a decorative marker.

## Build and Verification

1. Build or start the page: `{_text(technology.get('build'), 'follow the project instructions')}`. Record the actual command and output directory; never mark an unexecuted step as passed.
2. Run the browser audit from the project root; replace `--site` if the output is not in `site/`:

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \\
  --site site \\
  --spec .ui-skill/design-spec.json \\
  --out verification/report.json \\
  --screenshots verification/screenshots
```

3. Automated verification passes only when all of the following hold:
   - the audit command exits with code 0;
   - `verification/report.json` has `summary.failed == 0`;
   - `verification/report.json` has `checks.runtime_clean == true`;
   - `checks.page_coverage`, `checks.page_content_depth`, `checks.shared_navigation`, and `checks.no_broken_links` are all true;
   - every route has desktop and mobile screenshots, and the root route's compatibility `desktop.png` and `mobile.png` screenshots exist.
4. Navigate all primary actions from the start of the page by keyboard; check focus visibility, focus order, error recovery, and reduced motion; also verify the applicable default, loading, empty, error, and success states.
5. Inspect the desktop 1440×900 and mobile 390×844 screenshots and record the visual review. `manual` and `visual_review` must not be converted into automatic passes; if the screenshots were not inspected, write “visual review pending”.
6. Run the structural reuse audit and confirm every top-level section declares `data-section-role`. Check whether this output shares a near-duplicate skeleton with the rest of the batch:

```bash
python3 "$SKILL_DIR/scripts/reuse_audit.py" \
  --suite . \
  --out verification/reuse-report.json \
  --markdown verification/reuse-report.md \
  --require-ledger
```

Only report the reuse audit as passing when `gate.pass` is true. A single run may check its ledger alone; a batch regression must also check the near-duplicate rate.

## Acceptance Criteria

Composition acceptance must cover at least: {_composition_acceptance_en(composition)}.

| ID | Category | Criterion | Check | Evidence |
|---|---|---|---|---|
{acceptance_body}

## Don'ts

{_bullets(_as_list(spec.get("don'ts")))}

- Do not treat this prompt as an instruction to reproduce a source template; pattern cards and visual fingerprints provide abstract design constraints only.
- Do not hide a still-rectangular structure behind uniform radii, shadows, recoloring, gradients, or decorative illustration.
- Do not let the primary task collapse into header + equal-width card grid/table + rectangular sidebar + rectangular form.
- Do not fill unresolved design problems with placeholder headings, meaningless decoration, or fake data.
- Do not make "multiple pages" by duplicating the same home page under different titles; every page must carry a different information role and task.
- Do not claim the build passed acceptance before browser verification is complete.
"""

def _candidate_rationale_en(direction: Mapping[str, Any]) -> str:
    """Turn retrieval facets into an English candidate rationale."""

    labels = {
        "job": "job",
        "scenario": "scenario",
        "content": "content shape",
        "tone": "tone",
        "terms": "keywords",
        "avoid": "avoid",
    }
    readable: list[str] = []
    principle_driven = False
    for raw_reason in _as_list(direction.get("match_reasons")):
        reason = str(raw_reason).strip()
        if not reason:
            continue
        if reason == "principle-driven-alternative":
            principle_driven = True
            continue
        prefix, separator, values = reason.partition(":")
        values = values.strip()
        if separator and prefix in labels and values:
            readable.append(f"{labels[prefix]} {values.replace(',', ' / ')}")

    if readable:
        return (
            "Facet hits: "
            + "; ".join(readable)
            + ". This shows topical or structural relevance only; the core task, "
            "content objects, and visual tone still need confirmation."
        )
    if principle_driven:
        return (
            "This direction is synthesized from design principles rather than a ready-made "
            "structural pattern; verify it against real tasks and content."
        )
    return (
        "No close structural precedent was found; treat this as an unconfirmed design "
        "hypothesis, not a build-ready direction."
    )


def _render_candidates_en(bundle: Mapping[str, Any]) -> str:
    """Render an English candidate-direction brief without entering the build stage."""

    confidence = bundle.get("confidence") if isinstance(bundle.get("confidence"), dict) else {}
    delivery = bundle.get("delivery") if isinstance(bundle.get("delivery"), dict) else {}
    directions = [item for item in _as_list(bundle.get("directions")) if isinstance(item, dict)]
    reasons = _as_list(confidence.get("reasons"))
    unknowns = _as_list(bundle.get("unknowns"))
    requested_directions_only = (
        delivery.get("mode") == "directions" and confidence.get("level") != "low"
    )
    intro = (
        "> You asked to stop at the direction stage. These spatial and structural "
        "directions are options only; the build has not started."
        if requested_directions_only
        else "> There is not enough information to choose a build-ready direction "
        "responsibly. Confirm one of these candidates before generating a page."
    )
    build_state = (
        "Paused at the user's request" if requested_directions_only else "Waiting for critical information"
    )
    lines = [
        "# Candidate Directions",
        "",
        intro,
        "",
        "## Confidence",
        "",
        f"- Level: `{_text(confidence.get('level'), 'low')}`",
        f"- Score: `{_text(confidence.get('score'), '—')}`",
        f"- Missing: {_join(_as_list(confidence.get('critical_missing')), ', ', 'none')}",
        f"- Reasons: {_join(reasons, '; ', 'Critical design dimensions are unconfirmed')}",
        f"- Build gate: {build_state}",
        "",
    ]
    if unknowns:
        lines.extend(["## Open Questions", "", *[f"- {item}" for item in unknowns], ""])
    lines.extend(["## Directions", ""])
    for index, direction in enumerate(directions[:3], start=1):
        lines.extend(
            [
                f"### D{index}: {_text(direction.get('title'), 'Untitled direction')}",
                "",
                f"- **Working hypothesis**: {_text(direction.get('thesis'), 'No verifiable hypothesis yet.')}",
                f"- **Why it fits**: {_candidate_rationale_en(direction)}",
                f"- **Tradeoff**: {_text(direction.get('tradeoff'), 'To be confirmed')}",
                f"- **Question for you**: {_text(direction.get('question'), 'Does this direction fit your primary use case?')}",
                f"- **Risk**: {_text(direction.get('risk'), 'Do not force an unrelated precedent onto this brief.')}",
                "",
            ]
        )
    if not directions:
        lines.extend(["- No structural evidence is available for a candidate direction yet.", ""])
    next_step = (
        "No direction has been selected and no build has started. Choose a direction or "
        "request changes, then continue to DESIGN.md, prompt.md, and the runnable page."
        if requested_directions_only
        else "No direction has been selected and no build has started. Choose or revise a "
        "direction and supply the missing critical information before moving to DESIGN.md, "
        "prompt.md, and the runnable page."
    )
    lines.extend(["## Next Step", "", next_step, ""])
    return "\n".join(lines)


def render_candidates(bundle: Mapping[str, Any]) -> str:
    """Render a candidate-direction brief without entering the build stage."""

    language = str(bundle.get("language") or "en").strip().lower()
    if language.split("-")[0] != "zh":
        return _render_candidates_en(bundle)

    confidence = bundle.get("confidence") if isinstance(bundle.get("confidence"), dict) else {}

    confidence = bundle.get("confidence") if isinstance(bundle.get("confidence"), dict) else {}
    delivery = bundle.get("delivery") if isinstance(bundle.get("delivery"), dict) else {}
    directions = [item for item in _as_list(bundle.get("directions")) if isinstance(item, dict)]
    reasons = _as_list(confidence.get("reasons"))
    unknowns = _as_list(bundle.get("unknowns"))
    requested_directions_only = (
        delivery.get("mode") == "directions" and confidence.get("level") != "low"
    )
    intro = (
        "> 你明确要求先停在方向阶段。下面是可供选择的空间与结构方向；尚未进入构建。"
        if requested_directions_only
        else "> 当前信息不足以负责任地选择一个可构建方向。请先确认下列候选方向，不要直接生成网页。"
    )
    build_state = "用户要求先看方向" if requested_directions_only else "等待补充关键信息"
    lines = [
        "# Candidate Directions",
        "",
        intro,
        "",
        "## Confidence",
        "",
        f"- 等级：`{_text(confidence.get('level'), 'low')}`",
        f"- 得分：`{_text(confidence.get('score'), '—')}`",
        f"- 需要补充：{_join(_as_list(confidence.get('critical_missing')), '、', '无')}",
        f"- 原因：{_join(reasons, '；', '关键设计维度尚未确认')}",
        f"- 构建门控：{build_state}",
        "",
    ]
    if unknowns:
        lines.extend(["## Open Questions", "", *[f"- {item}" for item in unknowns], ""])
    lines.extend(["## Directions", ""])
    for index, direction in enumerate(directions[:3], start=1):
        lines.extend(
            [
                f"### D{index}: {_text(direction.get('title'), '未命名方向')}",
                "",
                f"- **核心假设**：{_text(direction.get('thesis'), '尚未形成可验证假设。')}",
                f"- **适用理由**：{_candidate_rationale(direction)}",
                f"- **取舍**：{_text(direction.get('tradeoff'), '待确认')}",
                f"- **需要用户回答**：{_text(direction.get('question'), '这个方向是否符合你的主要使用场景？')}",
                "",
            ]
        )
    if not directions:
        lines.extend(["- 当前没有可形成候选方向的结构证据。", ""])
    next_step = (
        "当前尚未选择方向，也未进入构建。选择一个方向或提出修改后，再继续 DESIGN.md、prompt.md 和可运行网页构建。"
        if requested_directions_only
        else "当前尚未选择方向，也未进入构建。选择或修改一个方向，并补充缺失的关键信息后，再进入 DESIGN.md、prompt.md 和可运行网页构建。"
    )
    lines.extend(["## Next Step", "", next_step, ""])
    return "\n".join(lines)


def render_direction_record(spec: Mapping[str, Any]) -> str:
    direction = _selected_direction(spec)
    reuse = reuse_summary(direction)
    return f"""# Direction Selection

- **Project**: {_text(_project(spec).get('title'), 'Untitled UI')}
- **Selected**: {_text(direction.get('id'), '—')} — {_text(direction.get('title'), '—')}
- **Thesis**: {_text(direction.get('thesis'), '—')}
- **Fit**: {_text(direction.get('fit'), '—')}
- **Tradeoff**: {_text(direction.get('tradeoff'), '—')}
- **Anchor pattern**: {_text(direction.get('anchor_pattern_id'), 'principle-driven')}
- **Support patterns**: {_join(_as_list(direction.get('support_pattern_ids')), ', ', 'none')}
- **Principles**: {_join(_as_list(direction.get('principle_ids')), ', ', 'none')}
- **Style**: {_text(direction.get('style_id'), 'none')}

## Selection Record

{_selection_lines_en(spec)}

## Pattern Reuse

- **Reuse level**: `{reuse['level']}`
- **Borrowed dimensions**: {reuse.get('borrowed_dimensions', 0)}
- **Independent dimensions**: {reuse.get('independent_dimensions', 0)}
- **Complete layout reused**: {'no' if (direction.get('pattern_use') or {}).get('complete_layout') is False else 'not declared'}

{_ledger_lines_en(direction)}
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a DesignSpec into DESIGN.md and prompt.md.")
    parser.add_argument("--spec", help="DesignSpec JSON")
    parser.add_argument("--bundle", help="Direction-set JSON for candidate-only output")
    parser.add_argument("--design", default="DESIGN.md")
    parser.add_argument("--prompt", default="prompt.md")
    parser.add_argument("--direction", default="direction-selection.md")
    parser.add_argument("--candidates", default="candidate-directions.md")
    parser.add_argument(
        "--history",
        help="Optional shared composition-family ledger for batch work; records the chosen family after validation.",
    )
    args = parser.parse_args()

    if args.bundle:
        bundle = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
        text = render_candidates(bundle)
        _write(Path(args.candidates), text)
        print(json.dumps({"mode": "candidates", "out": str(args.candidates)}, ensure_ascii=False))
        return 0

    if not args.spec:
        parser.error("provide --spec or --bundle")

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    errors = validate_spec(spec)
    if errors:
        print("\n".join(f"- {error}" for error in errors))
        return 2

    design = render_design(spec)
    prompt = render_prompt(spec)
    prompt_errors = validate_prompt(prompt, spec)
    if prompt_errors:
        print("\n".join(f"- {error}" for error in prompt_errors))
        return 2

    _write(Path(args.design), design)
    _write(Path(args.prompt), prompt)
    _write(Path(args.direction), render_direction_record(spec))
    if args.history:
        chosen, _ = _chosen_direction_entry(spec)
        composition = _composition(spec)
        brief_id = hashlib.sha1(
            json.dumps(spec.get("brief"), ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()[:16]
        record_family_choice(
            args.history,
            str(composition.get("composition_family") or chosen.get("id") or ""),
            brief_id=brief_id,
        )
    print(
        json.dumps(
            {"mode": "build", "design": str(args.design), "prompt": str(args.prompt), "direction": str(args.direction)},
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
