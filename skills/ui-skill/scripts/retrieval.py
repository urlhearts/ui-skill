#!/usr/bin/env python3
"""Retrieve a compact, explainable design bundle from precompiled cards.

The retrieval layer never reads template prompts or full template documents.
It consumes only abstract pattern, principle, style, and negative-pattern cards.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Iterable, Mapping

from confidence import evaluate_confidence
from language_policy import resolve_output_language

REUSE_DIMENSIONS_DOC = ("outline", "anchor_object", "information_order", "navigation", "interaction")


def normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value)).lower()
    return " ".join(re.findall(r"[0-9a-z\u3400-\u9fff]+", text))


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return [str(item) for item in value if str(item).strip()]
    return [str(value)] if str(value).strip() else []


def overlap(left: Iterable[Any], right: Iterable[Any]) -> list[str]:
    right_norm = {normalize(item): str(item) for item in right}
    hits: list[str] = []
    for item in left:
        key = normalize(item)
        if not key:
            continue
        if key in right_norm:
            hits.append(right_norm[key])
            continue
        # Allow compound tags such as "realtime monitoring" to match "monitor".
        if any(key in candidate or candidate in key for candidate in right_norm):
            hits.append(right_norm.get(key, str(item)))
    return list(dict.fromkeys(hits))


DIRECTION_ONLY_PHRASES = (
    "只给方向", "先给方向", "只看方向", "先看方向", "只出方向", "先出方向",
    "只看概念", "先看概念", "只给概念", "先给概念", "只要概念", "只做方案",
    "只出方案", "先出方案", "先做方案", "不要生成网页", "不生成网页",
    "不要做网页", "先不要做网页", "先别做网页", "别做网页", "不要写代码",
    "先不写代码", "directions only", "concept only", "no build", "do not build",
    "don't build", "no website yet", "no ui yet",
)
BUILD_OVERRIDE_PHRASES = (
    "不要只给方向", "别只给方向", "不只是方向", "不要只看方向",
    "不要先看方向", "不要只做方案", "直接生成网页", "直接构建网页", "just build it",
)


def resolve_delivery(brief: dict[str, Any]) -> dict[str, str]:
    """Resolve whether the user asked for a build or directions only.

    A structured ``delivery`` or ``requested_output`` field is authoritative.
    Conservative phrase detection is a fallback for the common case where the
    requirement was captured in ``request`` but no delivery field was emitted.
    User choice is separate from confidence: a high-confidence brief can still
    intentionally stop at candidate directions.
    """

    def normalize_mode(value: Any) -> str | None:
        text = normalize(value).replace(" ", "-")
        if text in {"directions", "direction", "candidates", "candidate", "concept", "concept-only", "directions-only"}:
            return "directions"
        if text in {"build", "website", "web", "ui", "implement", "implementation", "build-ui"}:
            return "build"
        return None

    for field in ("delivery", "requested_output"):
        raw = brief.get(field)
        if isinstance(raw, dict):
            for key in ("mode", "value", "kind"):
                mode = normalize_mode(raw.get(key))
                if mode:
                    return {
                        "mode": mode,
                        "source": "structured",
                        "evidence": str(raw.get("evidence") or raw.get(key) or field),
                    }
        else:
            mode = normalize_mode(raw)
            if mode:
                return {"mode": mode, "source": "structured", "evidence": str(raw)}

    terms = [str(brief.get("request", ""))]
    constraints = brief.get("constraints", {})
    if isinstance(constraints, dict):
        terms.extend(as_list(constraints.get("value")))
    else:
        terms.extend(as_list(constraints))
    text = normalize(" ".join(terms))

    for phrase in BUILD_OVERRIDE_PHRASES:
        if normalize(phrase) in text:
            return {"mode": "build", "source": "phrase", "evidence": phrase}
    for phrase in DIRECTION_ONLY_PHRASES:
        if normalize(phrase) in text:
            return {"mode": "directions", "source": "phrase", "evidence": phrase}
    return {"mode": "build", "source": "default", "evidence": ""}


def brief_query(brief: dict[str, Any]) -> dict[str, list[str]]:
    def dimension_value(name: str) -> list[str]:
        raw = brief.get(name, {})
        if isinstance(raw, dict):
            return as_list(raw.get("value"))
        return as_list(raw)

    return {
        "job_tags": as_list(brief.get("job_tags")),
        "scenario_tags": as_list(brief.get("scenario_tags")),
        "content_shapes": as_list(brief.get("content_shapes")),
        "tone": as_list(brief.get("tone")),
        "avoid": as_list(brief.get("avoid")),
        "request_terms": [
            *as_list(brief.get("request")),
            *dimension_value("subject"),
            *dimension_value("primary_job"),
        ],
    }


GENERIC_SCENE_TAGS = {
    "app",
    "business",
    "general",
    "landing",
    "local",
    "product",
    "saas",
    "service",
    "tool",
}


def score_pattern(pattern: dict[str, Any], query: dict[str, list[str]]) -> tuple[float, list[str]]:
    score = 0.0
    reasons: list[str] = []

    job_hits = overlap(query["job_tags"], pattern.get("job_tags", []))
    if job_hits:
        score += 6.0 * len(job_hits)
        reasons.append("job:" + ",".join(job_hits))
    elif query["job_tags"]:
        # A card that cannot support any requested job is weak as the *anchor*
        # for the primary task.  It may still surface as a supporting card, but
        # content/scene coincidences must not let it outrank task-fit structures.
        score -= 5.0
        reasons.append("penalty:no-job-match")

    scenario_hits = overlap(query["scenario_tags"], pattern.get("scenario_tags", []))
    if scenario_hits:
        specific_scene_hits = [
            hit for hit in scenario_hits if normalize(hit) not in GENERIC_SCENE_TAGS
        ]
        generic_scene_hits = [
            hit for hit in scenario_hits if normalize(hit) in GENERIC_SCENE_TAGS
        ]
        score += 4.0 * len(specific_scene_hits) + 1.0 * len(generic_scene_hits)
        if specific_scene_hits:
            reasons.append("scenario:" + ",".join(specific_scene_hits))
        if generic_scene_hits:
            reasons.append("weak-scenario:" + ",".join(generic_scene_hits))
    elif query["scenario_tags"] and job_hits:
        # A single shared verb is not enough to move a restaurant ledger into a
        # ceramics shop.  Cross-domain job overlap can support a comparison,
        # but without any scenario evidence it is a weak anchor.
        score -= 5.0
        reasons.append("penalty:scenario-mismatch")

    content_hits = overlap(query["content_shapes"], pattern.get("content_shapes", []))
    if content_hits:
        score += 3.0 * len(content_hits)
        reasons.append("content:" + ",".join(content_hits))

    tone_hits = overlap(query["tone"], pattern.get("visual_affinities", []))
    if tone_hits:
        score += 2.0 * len(tone_hits)
        reasons.append("tone:" + ",".join(tone_hits))

    avoid_hits = overlap(query["avoid"], pattern.get("anti_patterns", []))
    if avoid_hits:
        score -= 4.0 * len(avoid_hits)
        reasons.append("avoid:" + ",".join(avoid_hits))

    haystack = normalize(
        " ".join(
            [
                str(pattern.get("name", "")),
                str(pattern.get("summary", "")),
                *as_list(pattern.get("job_tags")),
                *as_list(pattern.get("scenario_tags")),
                *as_list(pattern.get("content_shapes")),
            ]
        )
    )
    request_tokens = {
        token
        for term in query["request_terms"]
        for token in normalize(term).split()
        if len(token) >= 2
    }
    term_hits = [token for token in request_tokens if token in haystack]
    if term_hits:
        score += min(3.0, 0.5 * len(term_hits))
        reasons.append("terms:" + ",".join(sorted(term_hits)[:4]))

    return round(score, 3), reasons


def score_principle(principle: dict[str, Any], query: dict[str, list[str]]) -> tuple[float, list[str]]:
    all_tags = [
        *query["job_tags"],
        *query["scenario_tags"],
        *query["content_shapes"],
        *query["tone"],
    ]
    use_when = as_list(principle.get("use_when"))
    hits = overlap(all_tags, use_when)
    score = 4.0 * len(hits)
    reasons = ["use_when:" + ",".join(hits)] if hits else []
    if "all" in {normalize(item) for item in use_when}:
        score += 1.0
        reasons.append("universal")
    return round(score, 3), reasons


GENERIC_STYLE_SCENES = {
    "app",
    "business",
    "landing",
    "local",
    "product",
    "saas",
    "service",
    "tool",
}


def score_style(
    style: dict[str, Any],
    query: dict[str, list[str]],
    anchor: dict[str, Any] | None = None,
) -> tuple[float, list[str]]:
    """Score a style capsule for a brief and, optionally, a structural anchor.

    Broad commerce/software tags such as ``saas`` and ``local`` are useful but
    weak evidence: many unrelated styles list them.  Specific domain tags carry
    most of the scene weight, while the anchor's visual affinities prevent a
    style from being chosen merely because it rotates into the next direction.
    """

    scene_hits = overlap(query["scenario_tags"], style.get("use_when", []))
    tone_hits = overlap(query["tone"], style.get("tone_tags", []))
    specific_scene_hits = [
        hit for hit in scene_hits if normalize(hit) not in GENERIC_STYLE_SCENES
    ]
    generic_scene_hits = [
        hit for hit in scene_hits if normalize(hit) in GENERIC_STYLE_SCENES
    ]
    score = 5.0 * len(specific_scene_hits) + 1.5 * len(generic_scene_hits)
    score += 4.0 * len(tone_hits)
    reasons: list[str] = []
    if specific_scene_hits:
        reasons.append("scene:" + ",".join(specific_scene_hits))
    if generic_scene_hits:
        reasons.append("weak-scene:" + ",".join(generic_scene_hits))
    if tone_hits:
        reasons.append("tone:" + ",".join(tone_hits))

    if anchor:
        affinity_hits = overlap(
            style.get("tone_tags", []), anchor.get("visual_affinities", [])
        )
        if affinity_hits:
            score += 3.0 * len(affinity_hits)
            reasons.append("anchor-affinity:" + ",".join(affinity_hits))

    all_query_tags = [
        *query["job_tags"],
        *query["scenario_tags"],
        *query["content_shapes"],
        *query["tone"],
    ]
    avoid_hits = overlap(all_query_tags, style.get("avoid_when", []))
    if avoid_hits:
        score -= 5.0 * len(avoid_hits)
        reasons.append("avoid:" + ",".join(avoid_hits))
    return round(score, 3), reasons


GENERIC_OBJECTS = {"主题对象与证据", "对象", "作品"}


def score_fingerprint(
    fingerprint: dict[str, Any], query: dict[str, list[str]]
) -> tuple[float, list[str]]:
    """Score one visual fingerprint as a *composition* precedent.

    Fingerprints are scored separately from pattern cards: the pattern decides
    the task structure, while the fingerprint decides how space, depth, overlap
    and material are composed.  A fingerprint can therefore be useful even when
    the pattern tags only partly overlap.
    """

    score = 0.0
    reasons: list[str] = []

    scenario_hits = overlap(query["scenario_tags"], fingerprint.get("scenario_tags", []))
    if scenario_hits:
        score += 5.0 * len(scenario_hits)
        reasons.append("scenario:" + ",".join(scenario_hits))

    # Fingerprint job tags are coarse (browse/understand/act), so they are a
    # weak signal compared with a concrete subject scenario.
    job_hits = overlap(query["job_tags"], fingerprint.get("job_tags", []))
    if job_hits:
        score += 1.5 * len(job_hits)
        reasons.append("job:" + ",".join(job_hits))

    content_hits = overlap(query["content_shapes"], fingerprint.get("content_shapes", []))
    if content_hits:
        score += 3.0 * len(content_hits)
        reasons.append("content:" + ",".join(content_hits))

    tone_hits = overlap(query["tone"], fingerprint.get("tone_tags", []))
    if tone_hits:
        score += 2.0 * len(tone_hits)
        reasons.append("tone:" + ",".join(tone_hits))

    scenario_tags = {normalize(item) for item in fingerprint.get("scenario_tags", [])}
    if scenario_tags == {"general"}:
        score -= 2.0
        reasons.append("penalty:generic-scenario")
    anchor_norm = normalize(fingerprint.get("anchor_object", ""))
    if anchor_norm in GENERIC_OBJECTS:
        score -= 3.0
        reasons.append("penalty:generic-object")
    elif anchor_norm:
        score += 1.5
        reasons.append("bonus:specific-object")

    haystack = normalize(
        " ".join(
            [
                str(fingerprint.get("name", "")),
                str(fingerprint.get("anchor_object", "")),
                str(fingerprint.get("silhouette", "")),
                *[str(item) for item in as_list(fingerprint.get("visual_devices"))],
            ]
        )
    )
    request_tokens = {
        token
        for term in query["request_terms"]
        for token in normalize(term).split()
        if len(token) >= 2
    }
    term_hits = [token for token in request_tokens if token in haystack]
    if term_hits:
        score += min(2.0, 0.4 * len(term_hits))
        reasons.append("terms:" + ",".join(sorted(term_hits)[:4]))

    return round(score, 3), reasons


def _select_fingerprints(
    scored_fingerprints: list[dict[str, Any]],
    limit: int,
    used_families: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Pick a small, compositionally distinct fingerprint set.

    The first fingerprint must not repeat a family already used by another
    direction, so candidate directions differ in silhouette before colour.
    Remaining slots also prefer new families; fingerprints are never stacked
    into a single look-alike collage.
    """

    if limit <= 0 or not scored_fingerprints:
        return []

    ordered = sorted(
        scored_fingerprints,
        key=lambda item: (-float(item.get("_score", 0)), str(item.get("id", ""))),
    )
    families = set(used_families or set())
    picked: list[dict[str, Any]] = []
    picked_ids: set[str] = set()

    for fingerprint in ordered:
        if len(picked) >= limit:
            break
        family = str(fingerprint.get("composition_family", fingerprint.get("id", "")))
        if family in families:
            continue
        picked.append(fingerprint)
        picked_ids.add(str(fingerprint.get("id", "")))
        families.add(family)

    for fingerprint in ordered:
        if len(picked) >= limit:
            break
        fingerprint_id = str(fingerprint.get("id", ""))
        if fingerprint_id in picked_ids:
            continue
        family = str(fingerprint.get("composition_family", fingerprint_id))
        if family in families:
            continue
        picked.append(fingerprint)
        picked_ids.add(fingerprint_id)
        families.add(family)

    return picked


def _composition_payload(
    fingerprints: list[dict[str, Any]],
    *,
    available: int = 0,
) -> dict[str, Any]:
    """Flatten the chosen fingerprints into direction fields used by the spec."""

    if not fingerprints:
        return {
            "template_fingerprint_ids": [],
            "template_fingerprint_names": [],
            "fingerprint_match": "none",
            "fingerprint_fit": 0.0,
            "composition_family": None,
            "composition_signature": "",
            "silhouette": "",
            "anchor_object": "",
            "spatial_system": "",
            "overlap_strategy": "",
            "depth_strategy": "",
            "depth_and_overlap": "",
            "shape_grammar": "",
            "material_transitions": "",
            "visual_motifs": [],
            "motion_composition": "",
            "page_count": 0,
            "page_topology": "",
            "route_roles": [],
            "content_depth": "",
            "composition_available": available,
        }

    top = fingerprints[0]
    top_score = float(top.get("_score", 0))
    best_score = max(1.0, top_score)
    return {
        "template_fingerprint_ids": [str(item.get("id", "")) for item in fingerprints],
        "template_fingerprint_names": [str(item.get("name", "")) for item in fingerprints],
        "fingerprint_match": "strong" if top_score > 0 else "exploratory",
        "fingerprint_fit": round(max(0.0, min(1.0, top_score / best_score)), 3) if top_score > 0 else 0.0,
        "composition_family": top.get("composition_family"),
        "composition_signature": str(top.get("signature", "")),
        "silhouette": str(top.get("silhouette", "")),
        "anchor_object": str(top.get("anchor_object", "")),
        "spatial_system": str(top.get("spatial_system", "")),
        "overlap_strategy": str(top.get("overlap_strategy", "")),
        "depth_strategy": str(top.get("depth_strategy", "")),
        "depth_and_overlap": "；".join(
            part
            for part in (str(top.get("depth_strategy", "")), str(top.get("overlap_strategy", "")))
            if part
        ),
        "shape_grammar": str(top.get("shape_grammar", "")),
        "material_transitions": str(top.get("material_grammar", "")),
        "visual_motifs": [str(item) for item in as_list(top.get("visual_devices"))],
        "motion_composition": str(top.get("motion_composition", "")),
        "page_count": int(top.get("page_count", 0) or 0),
        "page_topology": str(top.get("page_topology", "")),
        "route_roles": [str(item) for item in as_list(top.get("route_roles"))],
        "content_depth": str(top.get("content_depth", "")),
        "composition_available": available,
    }


def _coverage(pattern: dict[str, Any], query: dict[str, list[str]]) -> dict[str, set[str]]:
    """Return the normalized query needs covered by one pattern card."""

    result: dict[str, set[str]] = {}
    for field in ("job_tags", "content_shapes", "scenario_tags", "tone"):
        result[field] = {
            normalize(item)
            for item in query[field]
            if overlap([item], pattern.get(field, []))
        }
    return result


def _new_coverage(
    pattern: dict[str, Any],
    covered: dict[str, set[str]],
    query: dict[str, list[str]],
) -> tuple[dict[str, set[str]], int]:
    """Return newly covered needs and a task-weighted coverage bonus."""

    current = _coverage(pattern, query)
    new = {field: current[field] - covered.get(field, set()) for field in current}
    bonus = (
        10 * len(new["job_tags"])
        + 4 * len(new["content_shapes"])
        + 2 * len(new["scenario_tags"])
        + len(new["tone"])
    )
    return new, bonus


def _merge_coverage(covered: dict[str, set[str]], new: dict[str, set[str]]) -> None:
    for field, values in new.items():
        covered.setdefault(field, set()).update(values)


def _select_pattern_pool(
    scored_patterns: list[dict[str, Any]],
    query: dict[str, list[str]],
    limit: int,
) -> list[dict[str, Any]]:
    """Select a small pattern pool that includes evidence for secondary tasks.

    Raw score remains the first anchor signal, but the remaining slots are used
    to cover job/content needs that the first card does not explain.  This keeps
    a multi-step request from retrieving three near-duplicate catalog cards.
    """

    positive = [pattern for pattern in scored_patterns if float(pattern.get("_score", 0)) > 0]
    if not positive or limit <= 0:
        return []

    selected: list[dict[str, Any]] = [positive[0]]
    selected_ids = {str(positive[0].get("id", ""))}
    covered: dict[str, set[str]] = {field: set() for field in ("job_tags", "content_shapes", "scenario_tags", "tone")}
    _merge_coverage(covered, _coverage(positive[0], query))

    while len(selected) < limit:
        best: dict[str, Any] | None = None
        best_key: tuple[float, ...] | None = None
        for pattern in positive:
            pattern_id = str(pattern.get("id", ""))
            if pattern_id in selected_ids:
                continue
            _, bonus = _new_coverage(pattern, covered, query)
            if bonus <= 0:
                continue
            key = (float(bonus), float(pattern.get("_score", 0)), pattern_id)
            if best_key is None or key > best_key:
                best = pattern
                best_key = key
        if best is None:
            break
        selected.append(best)
        selected_ids.add(str(best.get("id", "")))
        _merge_coverage(covered, _coverage(best, query))

    for pattern in positive:
        if len(selected) >= limit:
            break
        if str(pattern.get("id", "")) not in selected_ids:
            selected.append(pattern)
            selected_ids.add(str(pattern.get("id", "")))

    return sorted(selected, key=lambda item: (-float(item.get("_score", 0)), str(item.get("id", ""))))


def _select_anchors(
    scored_patterns: list[dict[str, Any]],
    selected_patterns: list[dict[str, Any]],
    query: dict[str, list[str]],
    limit: int,
) -> list[dict[str, Any]]:
    """Pick structurally distinct anchors while covering secondary tasks."""

    selected_ids = {str(item.get("id", "")) for item in selected_patterns}
    pool = [
        item
        for item in scored_patterns
        if str(item.get("id", "")) in selected_ids and float(item.get("_score", 0)) > 0
    ]
    if not pool or limit <= 0:
        return []
    pool.sort(key=lambda item: (-float(item.get("_score", 0)), str(item.get("id", ""))))

    # An anchor must explain the task through more than a generic verb.  Cross-
    # domain cards such as a restaurant ledger can share "browse" or "choose"
    # with a bookstore or a gym without sharing any scene or content object.
    # Require domain evidence when a card claims several jobs, while still
    # allowing one strong job-only support structure (for example an impact
    # report used as a secondary reading of a donation brief).
    eligible_pool: list[dict[str, Any]] = []
    for pattern in pool:
        coverage = _coverage(pattern, query)
        job_count = len(coverage["job_tags"])
        specific_scenarios = {
            hit
            for hit in coverage["scenario_tags"]
            if normalize(hit) not in GENERIC_SCENE_TAGS
        }
        scenario_count = len(specific_scenarios)
        content_count = len(coverage["content_shapes"])
        has_domain_evidence = bool(scenario_count or content_count)
        if job_count >= 2:
            # Several overlapping verbs are only convincing when the card also
            # names a specific scene or at least two concrete content objects.
            # This blocks ``browse + discover`` from turning a shop shelf into
            # a podcast structure, and ``book + choose`` from importing a menu.
            if scenario_count >= 1 or content_count >= 2:
                eligible_pool.append(pattern)
            continue
        if job_count == 1:
            # One purposeful job match may justify a secondary support
            # structure even when the scenario is not named on the card.
            eligible_pool.append(pattern)
            continue
        if scenario_count >= 2 or content_count >= 2:
            eligible_pool.append(pattern)
    pool = eligible_pool
    if not pool:
        return []

    anchors: list[dict[str, Any]] = [pool[0]]
    used_ids = {str(pool[0].get("id", ""))}
    used_families = {str(pool[0].get("composition_family", pool[0].get("id", "")))}
    covered: dict[str, set[str]] = {field: set() for field in ("job_tags", "content_shapes", "scenario_tags", "tone")}
    _merge_coverage(covered, _coverage(pool[0], query))

    while len(anchors) < limit:
        best: dict[str, Any] | None = None
        best_key: tuple[float, ...] | None = None
        for pattern in pool:
            pattern_id = str(pattern.get("id", ""))
            family = str(pattern.get("composition_family", pattern_id))
            if pattern_id in used_ids or family in used_families:
                continue
            _, bonus = _new_coverage(pattern, covered, query)
            key = (
                float(pattern.get("_score", 0)) + float(bonus),
                float(bonus),
                float(pattern.get("_score", 0)),
                pattern_id,
            )
            if best_key is None or key > best_key:
                best = pattern
                best_key = key
        if best is None:
            break
        anchors.append(best)
        used_ids.add(str(best.get("id", "")))
        used_families.add(str(best.get("composition_family", best.get("id", ""))))
        _merge_coverage(covered, _coverage(best, query))

    return anchors


def _select_support_patterns(
    anchor: dict[str, Any],
    selected_patterns: list[dict[str, Any]],
    query: dict[str, list[str]],
    limit: int = 2,
) -> list[dict[str, Any]]:
    """Choose supporting cards that close gaps instead of repeating the anchor."""

    anchor_id = str(anchor.get("id", ""))
    covered = {field: set() for field in ("job_tags", "content_shapes", "scenario_tags", "tone")}
    _merge_coverage(covered, _coverage(anchor, query))
    used_ids = {anchor_id}
    used_families = {str(anchor.get("composition_family", anchor_id))}
    support: list[dict[str, Any]] = []

    while len(support) < limit:
        best: dict[str, Any] | None = None
        best_key: tuple[float, ...] | None = None
        for pattern in selected_patterns:
            pattern_id = str(pattern.get("id", ""))
            if pattern_id in used_ids:
                continue
            family = str(pattern.get("composition_family", pattern_id))
            _, bonus = _new_coverage(pattern, covered, query)
            key = (
                float(bonus),
                1.0 if family not in used_families else 0.0,
                float(pattern.get("_score", 0)),
                pattern_id,
            )
            if best_key is None or key > best_key:
                best = pattern
                best_key = key
        if best is None:
            break
        support.append(best)
        used_ids.add(str(best.get("id", "")))
        used_families.add(str(best.get("composition_family", best.get("id", ""))))
        _merge_coverage(covered, _coverage(best, query))

    return support


def choose_negative(
    query: dict[str, list[str]], negative_patterns: list[dict[str, Any]]
) -> dict[str, Any] | None:
    tags = [*query["job_tags"], *query["scenario_tags"]]
    ranked: list[tuple[int, dict[str, Any]]] = []
    for pattern in negative_patterns:
        hits = overlap(tags, pattern.get("tags", []))
        ranked.append((len(hits), pattern))
    ranked.sort(key=lambda item: (-item[0], str(item[1].get("id", ""))))
    return ranked[0][1] if ranked and ranked[0][0] > 0 else None


def _selection_evidence(
    pattern: dict[str, Any] | None,
    query: dict[str, list[str]],
    *,
    composition: Mapping[str, Any],
    anchor_score: float,
    top_score: float,
    principle_ids: list[str],
) -> dict[str, Any]:
    """Describe why a direction is a candidate, without declaring it a default.

    The evidence is deliberately explicit so a build step can record a real
    selection instead of taking the first array item.  ``fit`` is relative to
    the best anchor score; ``coverage`` counts distinct brief needs the card
    actually explains.
    """

    if pattern is None:
        return {
            "raw_score": 0.0,
            "fit": 0.0,
            "coverage": {
                "job_tags": [],
                "content_shapes": [],
                "scenario_tags": [],
                "tone": [],
            },
            "matched_needs": 0,
            "principle_ids": principle_ids,
            "basis": ["principle-driven synthesis; no structural card is treated as default"],
        }

    coverage = _coverage(pattern, query)
    coverage_lists = {field: sorted(values) for field, values in coverage.items()}
    matched_needs = sum(len(values) for values in coverage.values())
    basis: list[str] = []
    for field in ("job_tags", "content_shapes", "scenario_tags", "tone"):
        if coverage_lists[field]:
            basis.append(f"{field}: " + ", ".join(coverage_lists[field]))
    if not basis:
        basis.append("structural affinity only; no direct brief facet matched")

    return {
        "raw_score": round(float(pattern.get("_score", 0)), 3),
        "fit": round(max(0.0, min(1.0, anchor_score / max(top_score, 1.0))), 3),
        "coverage": coverage_lists,
        "matched_needs": matched_needs,
        "principle_ids": principle_ids,
        "basis": basis,
    }


def _reuse_contract(
    anchor: dict[str, Any] | None,
    support: list[dict[str, Any]],
    principles: list[dict[str, Any]],
    composition: Mapping[str, Any],
    brief: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a per-direction budget that the DesignSpec ledger must satisfy."""

    contributions: list[dict[str, Any]] = []
    if anchor:
        contributions.append(
            {
                "source_type": "pattern",
                "source_id": str(anchor.get("id", "")),
                "max_dimensions": 2,
                "may_supply": ["outline", "anchor_object", "information_order", "navigation", "interaction"],
                "must_not_supply": [
                    "complete_layout",
                    "information_order + navigation + interaction together",
                ],
            }
        )
    for item in support:
        contributions.append(
            {
                "source_type": "pattern",
                "source_id": str(item.get("id", "")),
                "max_dimensions": 2,
                "may_supply": ["information_order", "navigation", "interaction", "outline"],
                "must_not_supply": ["complete_layout", "anchor_object unless the anchor is principle-driven"],
            }
        )
    for fingerprint_id in as_list(composition.get("template_fingerprint_ids")):
        contributions.append(
            {
                "source_type": "fingerprint",
                "source_id": str(fingerprint_id),
                "max_dimensions": 2,
                "may_supply": ["outline", "anchor_object"],
                "must_not_supply": ["complete_layout", "information_order + navigation + interaction"],
            }
        )
    for principle in principles:
        contributions.append(
            {
                "source_type": "principle",
                "source_id": str(principle.get("id", "")),
                "max_dimensions": 2,
                "may_supply": list(REUSE_DIMENSIONS_DOC),
                "must_not_supply": ["complete_layout"],
            }
        )

    primary_job = brief.get("primary_job")
    if isinstance(primary_job, dict):
        primary_job = primary_job.get("value")
    job = str(primary_job or brief.get("request") or "the primary task").strip()
    objects = brief.get("core_objects")
    if isinstance(objects, dict):
        objects = objects.get("value")
    object_text = ", ".join(str(item) for item in (objects or []) if str(item).strip()) or "the brief's real content objects"
    silhouette = str(composition.get("silhouette", "")).strip()

    must_transform = [
        f"Restate the borrowed outline as a path through {job}; do not keep the source card's original section order.",
        f"Recast the anchor object using {object_text}; it must remain operable, not become a decorative illustration.",
        "Choose the information order from the task decision sequence, then write which source move you rejected.",
        "Derive navigation from this site's page roles; the retrieved card may not dictate the global nav unchanged.",
        "Specify interaction states and keyboard behavior from this brief's task flow rather than copying a card interaction.",
    ]
    if silhouette:
        must_transform.append(f"Translate the '{silhouette}' silhouette into this brief's geometry and confirm it in the DOM, not just the palette.")
    must_transform.append("Fill at least three open slots and two new moves that no retrieved card contains.")

    return {
        "budget": {
            "complete_layout_allowed": False,
            "max_dimensions_per_source": 2,
            "min_independent_dimensions": 2,
            "required_dimensions": list(REUSE_DIMENSIONS_DOC),
            "anchor_structural_dimension_limit": 2,
        },
        "source_contributions": contributions,
        "must_transform": must_transform,
        "ledger_contract": (
            "The DesignSpec direction must include pattern_use with complete_layout=false, "
            "at least three open_slots, at least two new_moves, at least one rejected_from_source, "
            "all five dimensions, and at least two dimensions sourced from principle or content_synthesis."
        ),
    }


def _pick_principles(
    query: dict[str, list[str]],
    principles: list[dict[str, Any]],
    offset: int,
    limit: int = 3,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    scored = []
    for principle in principles:
        score, reasons = score_principle(principle, query)
        scored.append({**principle, "_score": score, "_reasons": reasons})
    scored.sort(key=lambda item: (-item["_score"], str(item.get("id", ""))))
    if not scored:
        return [], []
    rotated = scored[offset % len(scored):] + scored[: offset % len(scored)]
    selected = rotated[: min(limit, len(rotated))]
    if len(selected) < 2 and len(scored) >= 2:
        selected = scored[:2]
    return selected, scored


def _pick_styles(
    query: dict[str, list[str]], styles: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    scored = []
    for style in styles:
        score, reasons = score_style(style, query)
        scored.append({**style, "_score": score, "_reasons": reasons})
    scored.sort(key=lambda item: (-item["_score"], str(item.get("id", ""))))
    return scored


def _select_style_for_direction(
    scored_styles: list[dict[str, Any]],
    query: dict[str, list[str]],
    anchor: dict[str, Any] | None,
    used_style_ids: set[str],
    fallback: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Pick a relevant, non-repeating style instead of rotating by index.

    A style must clear a relative relevance gate to be used while stronger
    evidence exists.  Unused styles win ties, which preserves visual diversity
    without allowing a low-scoring "next in the list" style to pollute a
    direction.  If no unused style clears the gate, the best unused style is an
    explicitly marked exploratory fallback; a previously used style is never
    silently recycled when alternatives exist.
    """

    if not scored_styles:
        return None

    ranked: list[dict[str, Any]] = []
    for style in scored_styles:
        score, reasons = score_style(style, query, anchor)
        ranked.append({**style, "_anchor_score": score, "_anchor_reasons": reasons})
    ranked.sort(key=lambda item: (-float(item["_anchor_score"]), str(item.get("id", ""))))

    top_score = float(ranked[0]["_anchor_score"])
    gate = max(4.0, top_score * 0.35)
    relevant_unused = [
        style
        for style in ranked
        if str(style.get("id", "")) not in used_style_ids
        and float(style["_anchor_score"]) >= gate
    ]
    if relevant_unused:
        return relevant_unused[0]

    unused = [style for style in ranked if str(style.get("id", "")) not in used_style_ids]
    if unused:
        chosen = dict(unused[0])
        chosen["_reasons"] = [
            *list(chosen.get("_anchor_reasons", [])),
            "exploratory-fallback",
        ]
        return chosen

    return fallback or ranked[0]


def _humanize_identifier(value: Any) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    return " ".join(part.capitalize() for part in re.split(r"[-_\s]+", text) if part)


def _direction_title(
    anchor: dict[str, Any] | None,
    style: dict[str, Any] | None,
    index: int,
    composition: dict[str, Any] | None = None,
    *,
    english: bool = False,
) -> str:
    """Name the direction by its spatial silhouette first, not just its tags."""

    composition = composition or {}
    if english:
        family = _humanize_identifier(composition.get("composition_family"))
        style_name = _humanize_identifier(style.get("id")) if style else ""
        anchor_name = _humanize_identifier(anchor.get("id")) if anchor else ""
        if family and style_name:
            return f"{family} × {style_name}"
        if family and anchor_name:
            return f"{family} × {anchor_name}"
        if family:
            return family
        if anchor_name and style_name:
            return f"{anchor_name} × {style_name}"
        if anchor_name:
            return anchor_name
        if style_name:
            return f"Principle-driven × {style_name}"
        return f"Direction {index + 1}"

    fingerprint_names = [
        str(item) for item in composition.get("template_fingerprint_names", []) if str(item).strip()
    ]
    if fingerprint_names:
        lead = fingerprint_names[0]
        if style:
            return f"{lead} × {style.get('name', '风格')}"
        if anchor:
            return f"{lead} × {anchor.get('name', '模式')}"
        return lead
    if anchor and style:
        return f"{anchor.get('name', '模式')} × {style.get('name', '风格')}"
    if anchor:
        return str(anchor.get("name", f"Direction {index + 1}"))
    if style:
        return f"原则驱动 × {style.get('name', '风格')}"
    return f"Direction {index + 1}"


def _direction_thesis(
    anchor: dict[str, Any] | None,
    style: dict[str, Any] | None,
    composition: dict[str, Any] | None,
    *,
    english: bool = False,
) -> str:
    """Explain how the spatial composition changes the task structure."""

    composition = composition or {}
    silhouette = str(composition.get("silhouette", "")).strip()
    anchor_object = str(composition.get("anchor_object", "")).strip()
    if english:
        style_name = _humanize_identifier(style.get("id")) if style else "restrained visual language"
        anchor_name = _humanize_identifier(anchor.get("id")) if anchor else "task structure"
        if silhouette:
            if anchor_object and not re.search(r"[\u3400-\u9fff]", anchor_object):
                object_phrase = f", making “{anchor_object}” the operable main object"
            elif anchor_object:
                object_phrase = ", with the primary content set as the operable main object"
            else:
                object_phrase = ""
            return (
                f"Use the “{silhouette}” silhouette to carry {anchor_name}{object_phrase}, "
                f"then unify type, material, and state feedback through {style_name}."
            )
        return (
            f"Organize the primary reading path around {anchor_name}, "
            f"then establish identity through {style_name}."
        )

    style_name = style.get("name", "克制视觉") if style else "克制视觉"
    anchor_name = anchor.get("name", "任务结构") if anchor else "任务结构"
    if silhouette:
        object_phrase = f"，让“{anchor_object}”成为可操作的主对象" if anchor_object else ""
        return (
            f"用“{silhouette}”的空间轮廓承载{anchor_name}{object_phrase}，"
            f"再以{style_name}统一字体、材料与状态反馈。"
        )
    return f"以{anchor_name}组织主要阅读路径，再用{style_name}建立辨识度。"


def build_direction_set(
    brief: dict[str, Any],
    *,
    patterns: list[dict[str, Any]],
    principles: list[dict[str, Any]],
    styles: list[dict[str, Any]],
    negative_patterns: list[dict[str, Any]],
    fingerprints: list[dict[str, Any]] | None = None,
    family_history: Mapping[str, int] | None = None,
    max_patterns: int = 5,
    max_directions: int = 3,
    max_fingerprints_per_direction: int = 3,
) -> dict[str, Any]:
    confidence = evaluate_confidence(brief)
    delivery = resolve_delivery(brief)
    query = brief_query(brief)
    language = resolve_output_language(
        brief.get("language"),
        str(brief.get("request", "")),
        str(brief.get("language_evidence", "")),
    )

    scored_patterns = []
    for pattern in patterns:
        score, reasons = score_pattern(pattern, query)
        scored_patterns.append({**pattern, "_score": score, "_reasons": reasons})
    scored_patterns.sort(key=lambda item: (-item["_score"], str(item.get("id", ""))))

    has_match = bool(scored_patterns and scored_patterns[0]["_score"] > 0)
    if not has_match:
        chosen_patterns: list[dict[str, Any]] = []
        fallback = "principle-driven"
    else:
        # Zero-score cards are not evidence of fit.  Keep only positive
        # matches so a single weak hit cannot pull unrelated patterns into the
        # composition bundle.
        chosen_patterns = _select_pattern_pool(scored_patterns, query, max_patterns)
        fallback = "none"

    scored_styles = _pick_styles(query, styles)
    selected_style = scored_styles[0] if scored_styles else None
    selected_principles, _ = _pick_principles(query, principles, offset=0, limit=3)

    scored_fingerprints: list[dict[str, Any]] = []
    for fingerprint in fingerprints or []:
        score, reasons = score_fingerprint(fingerprint, query)
        scored_fingerprints.append({**fingerprint, "_score": score, "_reasons": reasons})
    scored_fingerprints.sort(
        key=lambda item: (-float(item.get("_score", 0)), str(item.get("id", "")))
    )
    used_fingerprint_families: set[str] = set()

    def next_composition() -> dict[str, Any]:
        chosen = _select_fingerprints(
            scored_fingerprints,
            max_fingerprints_per_direction,
            used_fingerprint_families,
        )
        if chosen:
            used_fingerprint_families.add(
                str(chosen[0].get("composition_family", chosen[0].get("id", "")))
            )
        return _composition_payload(chosen, available=len(scored_fingerprints))

    directions: list[dict[str, Any]] = []
    used_style_ids: set[str] = set()
    english = language.split("-")[0] == "en"
    anchors = (
        _select_anchors(scored_patterns, chosen_patterns, query, max_directions)
        if chosen_patterns
        else []
    )
    if chosen_patterns and not anchors:
        # Pattern matches existed, but none had enough domain evidence to
        # become an anchor.  Treat the bundle as principle-driven instead of
        # crashing or forcing a weakly related card.
        chosen_patterns = []
        fallback = "principle-driven"

    if chosen_patterns:
        for index, anchor in enumerate(anchors):
            support = _select_support_patterns(anchor, chosen_patterns, query, limit=2)
            direction_principles, _ = _pick_principles(query, principles, offset=index, limit=3)
            style = _select_style_for_direction(
                scored_styles, query, anchor, used_style_ids, selected_style
            )
            if style:
                used_style_ids.add(str(style.get("id", "")))
            anchor_score = float(anchor.get("_score", 0))
            denominator = max(float(scored_patterns[0].get("_score", 1)), 1.0)
            composition = next_composition()
            directions.append(
                {
                    **composition,
                    "id": f"D{index + 1}",
                    "title": _direction_title(
                        anchor, style, index, composition, english=english
                    ),
                    "thesis": _direction_thesis(
                        anchor, style, composition, english=english
                    ),
                    "fit": round(max(0.0, min(1.0, anchor_score / denominator)), 3),
                    "tradeoff": (
                        "Limit decorative treatments so the structural pattern serves the visitor's task."
                        if english
                        else "需要限制视觉装饰，确保结构模式服务于访客任务。"
                    ),
                    "anchor_pattern_id": anchor.get("id"),
                    "support_pattern_ids": [item.get("id") for item in support],
                    "principle_ids": [item.get("id") for item in direction_principles],
                    "style_id": style.get("id") if style else None,
                    "match_reasons": list(anchor.get("_reasons", [])),
                    "question": (
                        (
                            f"Does a direction led by “{_humanize_identifier(anchor.get('id'))}” "
                            f"with “{_humanize_identifier(style.get('id')) if style else 'restrained visual language'}” "
                            "as its visual language fit your primary task and content tone?"
                        )
                        if english
                        else (
                            f"这个以“{anchor.get('name', '检索模式')}”为主结构、"
                            f"“{style.get('name', '克制视觉') if style else '克制视觉'}”为视觉语言的方向，"
                            "是否符合你的主要任务和内容气质？"
                        )
                    ),
                    "risk": (
                        "Do not treat the pattern card as a layout template; content, copy, and visual material must be original."
                        if english
                        else "不要把模式卡当成版式模板；内容、文案和视觉材料必须原创。"
                    ),
                }
            )
    elif principles:
        # No structural match: offer principle-driven starting points rather than
        # forcing an unrelated pattern card.
        for index in range(min(2, max_directions)):
            direction_principles, _ = _pick_principles(query, principles, offset=index, limit=3)
            style = _select_style_for_direction(
                scored_styles, query, None, used_style_ids, selected_style
            )
            if style:
                used_style_ids.add(str(style.get("id", "")))
            composition = next_composition()
            directions.append(
                {
                    **composition,
                    "id": f"D{index + 1}",
                    "title": _direction_title(
                        None, style, index, composition, english=english
                    ),
                    "thesis": _direction_thesis(
                        None, style, composition, english=english
                    )
                    if composition.get("silhouette")
                    else (
                        "No close structural precedent; synthesize a new interface skeleton from the task, information hierarchy, and accessibility principles."
                        if english
                        else "没有足够近的结构前例，先由任务、信息层级和可访问性原则合成新的界面骨架。"
                    ),
                    "fit": 0.0,
                    "tradeoff": (
                        "Requires more design judgment; do not borrow an off-the-shelf pattern directly."
                        if english
                        else "需要更多设计判断，不能直接借用一个现成模式。"
                    ),
                    "anchor_pattern_id": None,
                    "support_pattern_ids": [],
                    "principle_ids": [item.get("id") for item in direction_principles],
                    "style_id": style.get("id") if style else None,
                    "match_reasons": [],
                    "question": (
                        "Would you rather derive structure directly from task relationships, or start from a specific content pattern?"
                        if english
                        else "你希望从任务关系直接推导结构，还是更偏好一个具体的内容模式？"
                    ),
                    "risk": (
                        "Avoid forcing an unrelated template when structural evidence is missing."
                        if english
                        else "避免在缺少结构证据时硬套一个不相关的模板。"
                    ),
                }
            )

    # A single structural match is useful evidence, but it should not collapse
    # the choice set.  Offer one principle-driven alternative rather than
    # padding the candidate list with unrelated zero-score cards.
    target_directions = min(2, max_directions)
    if chosen_patterns and principles and len(directions) < target_directions:
        index = len(directions)
        direction_principles, _ = _pick_principles(query, principles, offset=index, limit=3)
        style = _select_style_for_direction(
            scored_styles, query, None, used_style_ids, selected_style
        )
        if style:
            used_style_ids.add(str(style.get("id", "")))
        composition = next_composition()
        directions.append(
            {
                **composition,
                "id": f"D{index + 1}",
                "title": _direction_title(
                    None, style, index, composition, english=english
                ),
                "thesis": _direction_thesis(
                    None, style, composition, english=english
                )
                if composition.get("silhouette")
                else (
                    "Use the matched task structure as a reference without copying one pattern, and synthesize an alternative skeleton directly from content relationships."
                    if english
                    else "以已匹配的任务结构为参照，但不套用单一模式，直接从内容关系合成替代骨架。"
                ),
                "fit": 0.0,
                "tradeoff": (
                    "More structural freedom, but information priority and responsive re-composition must be stated more explicitly."
                    if english
                    else "结构自由度更高，但需要更明确地写出信息优先级和响应式重编排。"
                ),
                "anchor_pattern_id": None,
                "support_pattern_ids": [],
                "principle_ids": [item.get("id") for item in direction_principles],
                "style_id": style.get("id") if style else None,
                "match_reasons": ["principle-driven-alternative"],
                "question": (
                    "Do you prefer staying close to the retrieved structure, or trying an alternative derived directly from principles?"
                    if english
                    else "你更愿意贴近已检索到的结构，还是尝试一个由原则直接推导的替代方向？"
                ),
                "risk": (
                    "Do not treat principles as decorative labels; each principle must map to a verifiable structural decision."
                    if english
                    else "不要把原则当成装饰标签；每个原则都要对应可验收的结构决策。"
                ),
            }
        )

    # Attach an explicit evidence record and reuse budget to every direction.
    # A direction must earn selection from the brief; array position is not a
    # decision.  This is the retrieval-side counterpart of the DesignSpec
    # pattern_use ledger.
    patterns_by_id = {str(item.get("id", "")): item for item in scored_patterns}
    principles_by_id = {str(item.get("id", "")): item for item in principles}
    total_needs = max(
        1,
        len(query["job_tags"]) + len(query["content_shapes"]) + len(query["scenario_tags"]) + len(query["tone"]),
    )
    top_score = max((float(item.get("_score", 0)) for item in scored_patterns), default=1.0)
    for rank, direction in enumerate(directions, start=1):
        anchor = patterns_by_id.get(str(direction.get("anchor_pattern_id") or ""))
        support_objs = [
            patterns_by_id[pattern_id]
            for pattern_id in direction.get("support_pattern_ids", [])
            if pattern_id in patterns_by_id
        ]
        principle_objs = [
            principles_by_id[principle_id]
            for principle_id in direction.get("principle_ids", [])
            if principle_id in principles_by_id
        ]
        anchor_score = float((anchor or {}).get("_score", 0))
        evidence = _selection_evidence(
            anchor,
            query,
            composition=direction,
            anchor_score=anchor_score,
            top_score=top_score,
            principle_ids=list(direction.get("principle_ids", [])),
        )
        evidence["brief_need_coverage"] = round(min(1.0, evidence["matched_needs"] / total_needs), 3)
        direction["retrieval_rank"] = rank
        direction["selection_evidence"] = evidence
        direction["reuse_budget"] = _reuse_contract(
            anchor,
            support_objs,
            principle_objs,
            direction,
            brief,
        )

    def _direction_priority(direction: Mapping[str, Any]) -> float:
        evidence = direction.get("selection_evidence") or {}
        return round(
            0.60 * float(evidence.get("fit", 0.0))
            + 0.25 * float(evidence.get("brief_need_coverage", 0.0))
            + 0.15 * float(direction.get("fingerprint_fit", 0.0)),
            4,
        )

    recommendation: dict[str, Any] | None = None
    portfolio_rotation: dict[str, Any] = {}
    if directions:
        scored_directions = sorted(
            (
                (_direction_priority(direction), direction)
                for direction in directions
            ),
            key=lambda item: (-item[0], str(item[1].get("id", ""))),
        )
        top_priority, top_direction = scored_directions[0]
        runner_up = scored_directions[1] if len(scored_directions) > 1 else None
        margin = round(top_priority - (runner_up[0] if runner_up else 0.0), 4)
        seed = str(brief.get("request", "")) + "|" + str(brief.get("subject", ""))

        history = {
            str(key): int(value)
            for key, value in (family_history or {}).items()
            if str(key).strip() and int(value) > 0
        }

        def family_of(direction: Mapping[str, Any]) -> str:
            return str(direction.get("composition_family") or direction.get("id") or "")

        # Portfolio mode: when a batch shares a history file, choose the
        # highest-evidence direction whose composition family is least used in
        # that batch.  Directions that were retrieved but are clearly weaker
        # are excluded by a fit floor, so this is rotation among viable
        # structures rather than random novelty for its own sake.
        viable = [
            (priority, direction)
            for priority, direction in scored_directions
            if float((direction.get("selection_evidence") or {}).get("fit", 0.0)) >= 0.30
            or not direction.get("anchor_pattern_id")
        ]
        if history and viable:
            least_used = min(history.get(family_of(direction), 0) for _, direction in viable)
            balanced = [
                (priority, direction)
                for priority, direction in viable
                if history.get(family_of(direction), 0) == least_used
            ]
            balanced.sort(key=lambda item: (-item[0], str(item[1].get("id", ""))))
            if len(balanced) > 1 and abs(balanced[0][0] - balanced[1][0]) <= 0.05:
                top_priority, top_direction = min(
                    balanced,
                    key=lambda item: hashlib.sha1(
                        (seed + "|" + family_of(item[1])).encode("utf-8")
                    ).hexdigest(),
                )
                tie_break = "portfolio-family-balance|brief-hash"
            else:
                top_priority, top_direction = balanced[0]
                tie_break = "portfolio-family-balance"
            portfolio_rotation = {
                "enabled": True,
                "family_history": history,
                "selected_family": family_of(top_direction),
                "selected_family_uses": history.get(family_of(top_direction), 0),
                "least_used_family_count": least_used,
                "viable_direction_ids": [str(item[1].get("id", "")) for item in viable],
            }
        else:
            tied = [item for item in scored_directions if top_priority - item[0] <= 0.05]
            if len(tied) > 1:
                # Near-ties are common when several cards share the same job and
                # content evidence.  Rotate among them deterministically from the
                # brief text so a familiar first slot does not become the house
                # layout.  The reason is recorded, not hidden.
                top_direction = min(
                    tied,
                    key=lambda item: hashlib.sha1(
                        (seed + "|" + family_of(item[1])).encode("utf-8")
                    ).hexdigest(),
                )[1]
                tie_break = "brief-hash-among-near-ties"
            else:
                tie_break = "highest-brief-evidence"
            portfolio_rotation = {
                "enabled": False,
                "family_history": history,
                "selected_family": family_of(top_direction),
                "selected_family_uses": history.get(family_of(top_direction), 0),
                "viable_direction_ids": [str(item[1].get("id", "")) for item in viable],
            }

        recommendation = {
            "direction_id": str(top_direction.get("id", "")),
            "score": _direction_priority(top_direction),
            "runner_up_id": str(runner_up[1].get("id", "")) if runner_up else None,
            "margin": margin,
            "tie_break": tie_break,
            "portfolio": portfolio_rotation,
            "is_default": False,
            "note": (
                "This is a recommendation with recorded evidence, not an automatic selection. "
                "The build must record selection.rationale, evidence, accepted_tradeoff and rejected alternatives."
            ),
        }

    should_build = bool(
        confidence["should_build"] and directions and delivery["mode"] == "build"
    )
    mode = "build" if should_build else "candidates"
    selection_required = bool(should_build and len(directions) > 1)
    selected_direction_id = (
        str(directions[0].get("id", ""))
        if should_build and len(directions) == 1
        else None
    )

    return {
        "mode": mode,
        "should_build": should_build,
        "language": language,
        "fallback": fallback,
        "confidence": confidence,
        "delivery": delivery,
        "query": query,
        "unknowns": [str(item) for item in brief.get("unknowns", []) if str(item).strip()],
        "patterns": chosen_patterns,
        "principles": selected_principles,
        "style": selected_style,
        "negative_pattern": choose_negative(query, negative_patterns),
        "directions": directions,
        "selected_direction_id": selected_direction_id,
        "selection": {
            "required": selection_required,
            "selected_direction_id": selected_direction_id,
            "recommended_direction_id": recommendation["direction_id"] if recommendation else None,
            "recommendation": recommendation,
            "instruction": (
                "Choose a direction from brief evidence, then write selection.rationale, "
                "selection.evidence, selection.accepted_tradeoff and selection.rejected in the DesignSpec. "
                "Do not treat the recommended or first direction as a default."
            ),
        },
        "limits": {
            "max_patterns": max_patterns,
            "max_principles": 3,
            "max_directions": max_directions,
            "max_fingerprints_per_direction": max_fingerprints_per_direction,
            "template_fingerprints_loaded": len(
                {
                    fingerprint_id
                    for direction in directions
                    for fingerprint_id in direction.get("template_fingerprint_ids", [])
                }
            ),
            "template_fingerprints_available": len(scored_fingerprints),
            "template_documents_loaded": 0,
        },
    }


def sanitize_for_output(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: sanitize_for_output(item)
            for key, item in value.items()
            if not str(key).startswith("_")
        }
    if isinstance(value, list):
        return [sanitize_for_output(item) for item in value]
    return value


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_optional_json(path: Path) -> Any:
    return load_json(path) if path.exists() else None


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare a compact design retrieval bundle.")
    parser.add_argument("--brief", required=True, help="Structured brief JSON")
    parser.add_argument("--knowledge", default=str(Path(__file__).resolve().parent.parent / "knowledge"))
    parser.add_argument("--out", required=True, help="Output direction-set JSON")
    parser.add_argument("--max-patterns", type=int, default=5)
    parser.add_argument("--max-directions", type=int, default=3)
    args = parser.parse_args()

    knowledge = Path(args.knowledge)
    fingerprint_payload = load_optional_json(knowledge / "template-fingerprints.json")
    fingerprints = (
        fingerprint_payload.get("fingerprints", [])
        if isinstance(fingerprint_payload, dict)
        else []
    )
    result = build_direction_set(
        load_json(Path(args.brief)),
        patterns=load_json(knowledge / "patterns.json")["patterns"],
        principles=load_json(knowledge / "principles.json")["principles"],
        styles=load_json(knowledge / "styles.json")["styles"],
        negative_patterns=load_json(knowledge / "negative-patterns.json")["patterns"],
        fingerprints=fingerprints,
        max_patterns=args.max_patterns,
        max_directions=args.max_directions,
    )
    output = sanitize_for_output(result)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"mode": output["mode"], "selected": output["selected_direction_id"], "out": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
