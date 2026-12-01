#!/usr/bin/env python3
"""Track recent composition families so a batch does not converge on one look.

A single retrieval call cannot know that six earlier landing pages already used
``product-pedestal``.  This small portfolio ledger gives the next call that
memory.  It stores only family names, an opaque brief id and a timestamp; no
brief text, content, or template material is retained.

The ledger is opt-in.  Batch work passes the same ``--history`` path to every
prepare/render call; one-off builds can ignore it.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

SCHEMA_VERSION = 1
DEFAULT_WINDOW = 12


def _recent(payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    items = payload.get("recent")
    return [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []


def load_family_history(path: str | Path | None, window: int = DEFAULT_WINDOW) -> dict[str, int]:
    """Return family counts from the most recent ``window`` recorded choices."""

    if not path:
        return {}
    file_path = Path(path)
    if not file_path.exists():
        return {}
    try:
        payload = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    counts: Counter[str] = Counter()
    for item in _recent(payload)[-max(1, window):]:
        family = str(item.get("composition_family") or "").strip()
        if family:
            counts[family] += 1
    return dict(counts)


def record_family_choice(
    path: str | Path,
    composition_family: str,
    *,
    brief_id: str = "",
    window: int = DEFAULT_WINDOW,
) -> dict[str, int]:
    """Record one chosen family, replacing an earlier entry for the same brief.

    Re-rendering the same brief must not inflate the ledger, so ``brief_id`` is
    the deduplication key.  Callers can pass a stable hash of the brief/spec.
    """

    family = str(composition_family or "").strip()
    if not family:
        return load_family_history(path, window)
    file_path = Path(path)
    payload: dict[str, Any] = {"schema_version": SCHEMA_VERSION, "recent": []}
    if file_path.exists():
        try:
            loaded = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                payload = loaded
                payload.setdefault("schema_version", SCHEMA_VERSION)
                payload["recent"] = _recent(loaded)
        except (OSError, json.JSONDecodeError):
            pass
    if brief_id:
        payload["recent"] = [
            item for item in payload["recent"] if str(item.get("brief_id") or "") != brief_id
        ]
    payload["recent"].append(
        {
            "composition_family": family,
            "brief_id": brief_id,
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
    )
    payload["recent"] = payload["recent"][-max(1, window):]
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return load_family_history(file_path, window)
