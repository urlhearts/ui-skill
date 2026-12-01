#!/usr/bin/env python3
"""Resolve the interface language from an explicit user request.

The skill defaults to English even when the product brief is written in
Chinese.  Chinese and bilingual interfaces are opt-in and must be supported by
the user's request or quoted language evidence.  Keeping this policy in one
module prevents retrieval and audit from drifting apart.
"""

from __future__ import annotations

import re


_NEGATIVES = (
    "不要",
    "不需要",
    "别用",
    "无需",
    "不用",
    "不是",
    "并非",
    "而非",
    "除了",
    "no ",
    "not ",
    "without ",
)

_BILINGUAL_PATTERNS = (
    r"中英双语",
    r"中英文",
    r"双语",
    r"中英对照",
    r"\bbilingual\b",
    r"\bboth\s+(?:in\s+)?chinese\s+and\s+english\b",
    r"\bboth\s+(?:in\s+)?english\s+and\s+chinese\b",
)

_CHINESE_PATTERNS = (
    r"中文版",
    r"中文界面",
    r"中文页面",
    r"中文网站",
    r"中文站点",
    r"中文应用",
    r"中文文案",
    r"中文语言",
    r"简体中文",
    r"繁体中文",
    r"汉语版",
    r"(?:用|使用|采用|以|改成|改为|换成|切换成|切换到|转成|显示|设为|设置为)中文",
    r"\bin\s+chinese\b",
    r"\bchinese\s+(?:ui|interface|version|localization|localisation|copy)\b",
    r"\b(?:ui|interface|website|site|page|app)\b[^.\n]{0,30}\bin\s+chinese\b",
    r"\bchinese\s+language\b(?!\s+(?:learning|course|school|studies|literature|history|culture|cuisine|food|restaurant))",
    r"\buse\s+chinese\b",
    r"\bswitch\s+to\s+chinese\b",
)

_ENGLISH_PATTERNS = (
    r"英文版",
    r"英文界面",
    r"英文页面",
    r"英文网站",
    r"英文站点",
    r"英文应用",
    r"英文文案",
    r"英文语言",
    r"英语版",
    r"(?:用|使用|采用|以|改成|改为|换成|切换成|切换到|转成|显示|设为|设置为)英文",
    r"(?:用|使用|采用|以|改成|改为|换成|切换成|切换到|转成|显示|设为|设置为)英语",
    r"\bin\s+english\b",
    r"\benglish\s+(?:ui|interface|version|localization|localisation|copy)\b",
    r"\b(?:ui|interface|website|site|page|app)\b[^.\n]{0,30}\bin\s+english\b",
    r"\benglish\s+language\b(?!\s+(?:learning|course|school|studies|literature|history|culture|cuisine|food|restaurant))",
    r"\buse\s+english\b",
    r"\bswitch\s+to\s+english\b",
)

_NON_UI_REQUEST_PATTERNS = (
    r"(?:请)?(?:用|使用|以|采用)?(?:中文|英文|英语)\s*(?:回答|回复|交流|沟通|解释|说明|描述|写需求|写说明|写提示词|写要求)",
    r"\b(?:answer|reply|respond|explain|describe|communicate|write\s+the\s+brief)\b[^.\n]{0,20}\bin\s+(?:chinese|english)\b",
    r"\bin\s+(?:chinese|english)\b[^.\n]{0,20}\b(?:answer|reply|respond|explain|describe|communicate)\b",
)


def _remove_non_ui_language_requests(text: str) -> str:
    """Remove language choices about chat/copy instructions, not UI language."""

    for pattern in _NON_UI_REQUEST_PATTERNS:
        text = re.sub(pattern, " ", text)
    return text


def _has_requested_phrase(text: str, patterns: tuple[str, ...]) -> bool:
    """Return whether a non-negated language-request phrase appears."""

    for pattern in patterns:
        for match in re.finditer(pattern, text):
            prefix = text[max(0, match.start() - 16) : match.start()]
            if not any(negative in prefix for negative in _NEGATIVES):
                return True
    return False


def explicit_language_request(text: str) -> str:
    """Return ``zh``, ``en``, ``bilingual``, or an empty string.

    English is the skill's default output language.  A Chinese page, or a
    bilingual page, therefore needs an explicit phrase in the user's request or
    the quoted ``language_evidence``.  Negated phrases such as "不要中文" do not
    count as a Chinese request.
    """

    text = str(text or "").lower()
    if not text.strip():
        return ""

    stripped = text.strip().strip(".!。！？?")
    if stripped in {"中英双语", "中英文", "双语", "bilingual"}:
        return "bilingual"
    if stripped in {"中文", "chinese", "汉语", "简体中文", "繁体中文"}:
        return "zh"
    if stripped in {"英文", "英语", "english"}:
        return "en"

    ui_text = _remove_non_ui_language_requests(text)

    if _has_requested_phrase(ui_text, _BILINGUAL_PATTERNS):
        return "bilingual"

    wants_chinese = _has_requested_phrase(ui_text, _CHINESE_PATTERNS)
    wants_english = _has_requested_phrase(ui_text, _ENGLISH_PATTERNS)
    if wants_chinese and wants_english:
        return "bilingual"
    if wants_chinese:
        return "zh"
    if wants_english:
        return "en"
    return ""


def resolve_output_language(
    declared: str | None,
    request: str = "",
    evidence: str = "",
) -> str:
    """Return the effective interface language for retrieval and rendering.

    ``declared`` is advisory.  Without an explicit Chinese or bilingual request,
    an accidental ``zh-CN`` declaration is normalized back to English.  This
    makes the default policy deterministic even if the brief parser drifts.
    """

    requested = explicit_language_request(f"{request or ''} {evidence or ''}")
    if requested == "zh":
        return "zh-CN"
    if requested == "bilingual":
        return "zh-CN+en"
    return "en"

