#!/usr/bin/env python3
"""Offline compiler for compact visual fingerprints of the 303 source templates.

A fingerprint is an independent visual abstraction, not a template summary.  It
keeps the source's *way of composing space* (silhouette, anchor object,
overlap, depth, shape, material, motion) while discarding prose, brands,
palettes, assets, component trees and implementation code.

Runtime retrieval loads only the generated JSON.  Full template documents stay
out of context.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Iterable

from compile_knowledge import parse_readme

LICENSE_NOTE = (
    "Independent visual abstraction derived offline from a CC BY-NC 4.0 source template; "
    "not a template summary and not reusable source copy."
)

FAMILY_NAMES = {
    "spatial-corridor": "光廊穿行",
    "play-diorama": "浮岛试验场",
    "walkable-gallery": "可行走画廊",
    "turntable-stage": "旋转展台",
    "immersive-field": "沉浸场",
    "pinned-film": "胶片长镜",
    "chapter-route": "章节航迹",
    "control-desk": "信号台",
    "modular-mosaic": "偏心拼块",
    "poster-stack": "海报叠层",
    "invitation-fold": "折页请柬",
    "product-pedestal": "悬浮展台",
    "type-index": "字体索引墙",
    "salon-hang": "错层画廊",
    "project-rail": "项目竖轨",
    "storefront-story": "街角橱窗",
    "reference-rail": "参考侧轨",
    "index-atlas": "索引地图",
    "reading-column": "阅读长栏",
    "product-story": "产品长卷",
    "split-proof": "偏心证据场",
    "poster-grid": "硬边海报",
    "cutout-collage": "剪纸拼贴",
    "asymmetric-editorial": "偏心编辑页",
}

CATEGORY_SCENARIOS = {
    "local-business": ["local", "service"],
    "saas-ai-apps": ["saas", "product"],
    "games-3d-toys": ["game", "play"],
    "portfolios-blogs": ["portfolio", "editorial"],
    "ecommerce": ["ecommerce", "retail"],
    "explainers-slides": ["explainer", "education"],
    "launch": ["launch", "product"],
    "food-travel": ["food", "travel", "hospitality"],
    "events": ["event", "culture"],
    "landing": ["landing", "marketing"],
}

CATEGORY_ROUTE_ROLES = {
    "local-business": ["overview", "services", "proof", "visit-or-booking"],
    "saas-ai-apps": ["overview", "workspace", "record-detail", "settings-or-pricing"],
    "games-3d-toys": ["overview", "playground", "object-detail", "progress-or-guide"],
    "portfolios-blogs": ["overview", "work-index", "case-or-article", "about"],
    "ecommerce": ["overview", "catalog", "product-detail", "cart-or-checkout"],
    "explainers-slides": ["overview", "chapters", "detail-or-simulation", "quiz-or-summary"],
    "launch": ["overview", "product-proof", "specs", "waitlist-or-pricing"],
    "food-travel": ["overview", "menu-or-destinations", "story", "booking-or-itinerary"],
    "events": ["overview", "schedule", "lineup-or-detail", "tickets"],
    "landing": ["overview", "proof", "features", "conversion"],
}

CATEGORY_OBJECTS = {
    "local-business": ("本地服务现场与证据物件", "服务现场", ["locations", "services", "proof"]),
    "saas-ai-apps": ("产品工作区与实时证据", "工作区", ["product", "data", "workflow"]),
    "games-3d-toys": ("可玩的主题对象与反馈场", "玩具", ["play", "objects", "feedback"]),
    "portfolios-blogs": ("作品图版与作者声音", "作品", ["projects", "images", "story"]),
    "ecommerce": ("产品对象与规格碎片", "产品", ["products", "specs", "cart"]),
    "explainers-slides": ("主题剖面与可探索证据", "剖面", ["diagram", "chapters", "evidence"]),
    "launch": ("发布对象与倒计时证据", "发布物", ["product", "specs", "launch"]),
    "food-travel": ("季节物产与到访路径", "物产", ["menu", "season", "booking"]),
    "events": ("活动海报与节目单", "节目单", ["lineup", "schedule", "tickets"]),
    "landing": ("产品证据与入口动作", "产品", ["product", "proof", "cta"]),
}

# Keywords are checked before generic title nouns.  Each row adds a small,
# original object abstraction and content shapes used by retrieval.
OBJECT_RULES: list[tuple[tuple[str, ...], str, str, list[str]]] = [
    (("cathedral", "chapel", "church", "nave"), "教堂剖面与移动光束", "教堂", ["architecture", "light", "diagram"]),
    (("colosseum", "ruin", "ancient history"), "遗址剖面与历史时间线", "遗址", ["history", "diagram", "timeline"]),
    (("flower anatomy", "flower", "bloom", "botan"), "花卉结构与生长标本", "花卉", ["specimen", "diagram", "growth"]),
    (("seed", "garden", "meadow", "plant shop"), "种子标本与季节谱系", "种子", ["specimen", "season", "care"]),
    (("architecture", "architect", "floor plan", "apartment", "property"), "建筑图版与平面线稿", "建筑", ["plans", "projects", "images"]),
    (("watch", "mechanical"), "机芯剖面与零件层级", "机芯", ["mechanism", "diagram", "specs"]),
    (("bike", "bicycle", "motorcycle"), "产品对象与骑行场景", "单车", ["product", "specs", "story"]),
    (("car", "automotive", "vehicle", "dealership", "rental"), "车辆展台与规格轨道", "车辆", ["product", "specs", "booking"]),
    (("drone", "robot", "robotics", "satellite", "spacecraft"), "机器对象与能力剖面", "机器", ["product", "capabilities", "diagram"]),
    (("planet", "solar", "space", "black hole", "constellation", "mars"), "天体场与轨道尺度", "天体", ["space", "orbit", "scale"]),
    (("ocean", "aquarium", "sea", "koi", "yacht", "surf"), "水层剖面与漂移证据", "水层", ["depth", "species", "routes"]),
    (("mountain", "ski", "camp", "trail", "hiking", "safari"), "地形等高线与路线标记", "地形", ["route", "elevation", "season"]),
    (("restaurant", "menu", "sushi", "pizza", "chef", "bakery", "food truck", "gelato", "coffee", "tea"), "菜单账本与制作证据", "菜单", ["menu", "booking", "story"]),
    (("hotel", "lodge", "resort", "vacation", "tourism", "travel", "flight"), "目的地卡片与行程路线", "目的地", ["rooms", "routes", "booking"]),
    (("fashion", "lookbook", "eyewear", "jewelry", "bridal", "perfume", "skincare", "sea salt"), "服装/物件轮廓与规格标签", "物件", ["looks", "specs", "shop"]),
    (("photo", "photographer", "gallery", "museum", "exhibition", "art", "painter"), "作品图版与观看顺序", "图版", ["works", "images", "captions"]),
    (("music", "audio", "synth", "podcast", "record", "musician", "festival", "club"), "声音波形与节目时间轴", "声场", ["tracks", "lineup", "player"]),
    (("game", "toy", "arcade", "puzzle", "sandbox", "pet", "room"), "可玩对象与反馈状态", "玩法", ["play", "score", "feedback"]),
    (("dashboard", "analytics", "crm", "kanban", "budget", "admin", "monitor", "status"), "实时信号与任务队列", "信号", ["metrics", "queue", "detail"]),
    (("chat", "assistant", "ai ", "agent", "llm", "code playground", "developer", "docs", "api"), "对话/代码样本与上下文", "样本", ["messages", "code", "context"]),
    (("shop", "store", "marketplace", "ecommerce", "product", "catalog", "drop"), "商品对象与筛选证据", "商品", ["products", "filters", "cart"]),
    (("book", "author", "blog", "essay", "magazine", "news", "newsletter"), "长文版面与页边注", "长文", ["chapters", "notes", "reading"]),
    (("school", "course", "lesson", "learning", "university", "bootcamp", "tutor", "preschool"), "课程路径与学习证据", "课程", ["lessons", "progress", "proof"]),
    (("health", "clinic", "medical", "therapist", "dental", "therapy", "nutrition", "spa", "yoga", "gym", "fitness"), "护理路径与可信证据", "护理", ["services", "booking", "proof"]),
    (("finance", "bank", "insurance", "mortgage", "accounting", "crypto", "fintech", "invoice"), "数字证据与决策路径", "数字", ["numbers", "options", "calculator"]),
    (("event", "conference", "wedding", "party", "hackathon", "webinar", "venue", "festival"), "节目单与到场信息", "活动", ["schedule", "lineup", "rsvp"]),
    (("nonprofit", "charity", "community", "crowdfunding", "donation", "church"), "影响账本与参与路径", "影响", ["impact", "stories", "donate"]),
    (("real estate", "home", "housing", "leasing", "coworking", "storage", "moving"), "空间图与比较证据", "空间", ["plans", "options", "booking"]),
    (("law", "consulting", "agency", "studio", "company", "corporate", "manufacturing", "logistics", "construction", "service"), "能力证据与项目图版", "项目", ["services", "proof", "contact"]),
]

STYLE_TONES = {
    "minimal": "minimal",
    "editorial": "editorial",
    "dark": "dark",
    "playful": "playful",
    "swiss": "precise",
    "luxury": "luxury",
    "retro": "retro",
    "glass": "glassy",
    "brutalist": "brutal",
    "hand-drawn": "handmade",
    "aurora": "atmospheric",
    "bento": "modular",
    "terminal": "technical",
    "bold": "bold",
    "pixel": "pixel",
    "warm": "warm",
    "industrial": "industrial",
    "technical": "technical",
    "colorful": "colorful",
    "y2k": "y2k",
    "isometric": "isometric",
    "retro-os": "retro-os",
    "illustrated": "illustrated",
    "daylight": "airy",
    "risograph": "print",
    "pastel": "soft",
    "cinematic": "cinematic",
    "earthy": "earthy",
    "neon": "neon",
    "nautical": "nautical",
    "tactical": "tactical",
    "memphis": "playful",
    "cartoon": "playful",
    "futuristic": "futuristic",
    "modern": "modern",
    "typography": "typographic",
    "duotone": "print",
    "glassmorphism": "glassy",
}

TYPE_JOBS = {
    "game": ["play", "experiment", "share"],
    "toy": ["play", "experiment", "share"],
    "interactive-toy": ["play", "experiment", "share"],
    "dashboard": ["monitor", "triage", "operate"],
    "web-app": ["operate", "organize", "act"],
    "app": ["operate", "organize", "act"],
    "docs": ["learn", "search", "reference"],
    "ecommerce": ["browse", "compare", "buy"],
    "portfolio": ["browse", "evaluate", "contact"],
    "personal": ["read", "evaluate", "contact"],
    "blog": ["read", "discover", "subscribe"],
    "restaurant": ["browse", "book", "order"],
    "event": ["learn", "register", "plan"],
    "hotel": ["browse", "compare", "book"],
    "explainer": ["explore", "learn", "compare"],
    "slides": ["learn", "present", "explore"],
    "landing-page": ["understand", "evaluate", "convert"],
    "saas": ["understand", "evaluate", "convert"],
    "app-landing": ["understand", "evaluate", "convert"],
    "agency": ["evaluate", "contact", "browse"],
    "directory": ["search", "filter", "compare"],
}

LAYOUT_NAMES = {
    "spatial-corridor": ("full-bleed vanishing-point passage", "camera path through spatial stops; no page grid", "captions and controls float over the scene while a section drawing cuts into the next band"),
    "play-diorama": ("cut-earth island floating in a soft field", "single continuous play canvas with a control dock at one edge", "toy controls and feedback tags overlap the scene at different depths"),
    "walkable-gallery": ("receding frames along a one-point corridor", "walkable sequence of framed works, not a thumbnail grid", "frames overlap in perspective and captions sit outside the frame"),
    "turntable-stage": ("single object on an open turntable", "radial spec callouts orbiting one product object", "callout labels cross the object silhouette instead of sitting in boxes"),
    "immersive-field": ("edge-to-edge atmospheric field", "full-viewport scene with anchored overlay islands", "text and controls sit directly on the field with generous negative space"),
    "pinned-film": ("stacked full-bleed scenes pinned behind advancing captions", "vertical film strip with sticky scene windows", "captions cross the image edge and overlap the next scene"),
    "chapter-route": ("meandering spine with alternating evidence ledges", "numbered route with sticky diagrams and short evidence stops", "diagram fragments overlap chapter boundaries"),
    "control-desk": ("status ribbon above one triage stream and a sliding inspector", "single queue with an inspector that enters from the edge", "inspector panel overlaps the queue instead of forming a third column"),
    "modular-mosaic": ("unequal tiles radiating from one dominant hero tile", "offset mosaic with one tile breaking the outer frame", "tiles overlap by a few pixels and change scale, never equal weight"),
    "poster-stack": ("three overlapping poster planes at different angles", "layered poster stack with one live window cut through", "posters overlap and crop each other to create foreground depth"),
    "invitation-fold": ("folded card opening across a tabletop", "central fold with asymmetric printed panels", "panels overlap at the fold and reveal a hidden reply slip"),
    "product-pedestal": ("asymmetric pedestal with spec fragments orbiting the object", "open stage with object, proof and purchase path around one axis", "spec fragments and price tags overlap the object's negative space"),
    "type-index": ("oversized type block against a narrow index rail", "strict alignment grid used as tension, with one enormous type mass", "index numbers and captions cross the type block edge"),
    "salon-hang": ("works hung at different scales off a shared baseline", "gallery wall with deliberate scale jumps and wide gaps", "captions sit close to some works and far from others; images crop at the edge"),
    "project-rail": ("vertical project rail with a full-bleed preview pane", "rail of projects beside a preview that changes in place", "preview image bleeds under the rail and project metadata"),
    "storefront-story": ("threshold, menu strip and proof objects along a diagonal", "diagonal path from welcome object to offer to proof", "produce/menu labels overlap the main image and the next band"),
    "reference-rail": ("persistent facet rail beside a measured reading column", "facet rail plus one long reading axis", "code/specimen blocks break the reading measure and sit in the margin"),
    "index-atlas": ("faceted side rail and a map-like reading field", "faceted index with a spatial browsing field", "selected index entries expand over the field instead of opening a new page"),
    "reading-column": ("narrow reading measure with wide margin notes", "single reading column with a floating margin apparatus", "notes, quotes and figures hang into the margin"),
    "product-story": ("zigzag proof panels between full-width product moments", "alternating claim and proof bands with one continuous product thread", "product detail crops overlap the claim band edges"),
    "split-proof": ("off-center claim with proof objects breaking the split", "asymmetric split that is repeatedly broken by real objects", "one proof object crosses the split line and anchors the composition"),
    "poster-grid": ("hard-edged poster grid with one oversized type block", "poster grid with deliberate scale rupture and exposed rules", "type and images overlap cell boundaries"),
    "cutout-collage": ("layered paper cutouts at different scales and rotations", "free collage with a few alignment anchors", "cutouts overlap, cast short shadows and leave torn edges"),
    "asymmetric-editorial": ("off-center editorial spread with intentional empty mass", "editorial spread with one dominant mass and a narrow counter-column", "headline and images cross the column boundary"),
}


def _norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").lower())


def _has(text: str, *words: str) -> bool:
    return any(word in text for word in words)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _frontmatter(design: str) -> str:
    match = re.match(r"^---\s*\n(.*?)\n---", design, flags=re.DOTALL)
    return match.group(1) if match else ""


def _section(design: str, name: str) -> str:
    pattern = rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)"
    match = re.search(pattern, design, flags=re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else ""


def _extract_source(source: dict[str, Any], design: str, prompt: str) -> dict[str, Any]:
    fm = _frontmatter(design)
    radius_match = re.search(r"^radius:\s*\"(.*?)\"\s*$", fm, flags=re.MULTILINE | re.DOTALL)
    radius = radius_match.group(1) if radius_match else ""
    colors = re.findall(r"^\s{2}([a-z0-9_]+):\s*\"(#[0-9a-fA-F]{3,8}|rgba?\([^\"]+)\"", fm, flags=re.MULTILINE)
    fonts = re.findall(r"family:\s*\"([^\"]+)\"", fm)
    motion = _section(design, "Motion")
    imagery = _section(design, "Imagery")
    tone = _section(design, "Tone")
    spacing = _section(design, "Spacing & shape")
    all_text = " ".join(
        [
            source.get("title", ""),
            source.get("tagline", ""),
            source.get("category", ""),
            *source.get("site_types", []),
            *source.get("styles", []),
            *source.get("effects", []),
            design,
            prompt[:30000],
        ]
    ).lower()
    return {
        "radius": radius,
        "color_names": [name for name, _ in colors],
        "fonts": fonts,
        "motion": motion,
        "imagery": imagery,
        "tone": tone,
        "spacing": spacing,
        "text": all_text,
    }


def _flags(source: dict[str, Any], extra: dict[str, Any]) -> dict[str, bool]:
    text = extra["text"]
    styles = {str(item).lower() for item in source.get("styles", [])}
    types = {str(item).lower() for item in source.get("site_types", [])}
    effects = {str(item).lower() for item in source.get("effects", [])}
    return {
        "3d": bool("3d" in effects or _has(text, "three.js", "threejs", "webgl", "orbitcontrols", "3d scene")),
        "game": bool(types & {"game", "toy", "interactive-toy"} or _has(text, "arcade game", "playable", "game loop")),
        "scroll": "scroll-animation" in effects,
        "parallax": "parallax" in effects or "parallax" in text,
        "drag": "drag" in effects or "drag to" in text,
        "marquee": "marquee" in effects or "marquee" in text,
        "text_anim": "text-animation" in effects or "typed" in text or "kinetic type" in text,
        "generative": "generative" in effects or "procedural" in text or "code-drawn" in text,
        "micro": "micro-interactions" in effects,
        "cinematic": _has(text, "cinematic", "film-style", "film still", "pinned scene", "movie"),
        "editorial": "editorial" in styles,
        "minimal": "minimal" in styles,
        "dark": "dark" in styles or _has(text, "near-black", "deep umber", "void"),
        "playful": bool(styles & {"playful", "cartoon", "memphis"} or _has(text, "toy", "playful")),
        "swiss": "swiss" in styles,
        "brutalist": "brutalist" in styles,
        "luxury": "luxury" in styles or _has(text, "luxury", "premium", "jewel"),
        "glass": bool(styles & {"glass", "glassmorphism"} or _has(text, "glassmorphism", "translucent", "liquid glass")),
        "hand": "hand-drawn" in styles or _has(text, "hand-drawn", "handmade", "collage"),
        "retro": bool(styles & {"retro", "y2k", "retro-os", "pixel"} or _has(text, "pixel", "arcade", "8-bit")),
        "bento": "bento" in styles or "bento" in text,
        "dashboard": bool(types & {"dashboard", "web-app", "app", "saas"} or _has(text, "dashboard", "workspace")),
        "portfolio": bool(types & {"portfolio", "personal"} or "portfolio" in text),
        "explainer": bool(types & {"explainer", "slides", "slide-deck"} or _has(text, "explainer", "lesson", "how it works")),
        "ecommerce": bool(types & {"ecommerce", "product"} or _has(text, "shop", "store", "checkout", "cart")),
        "event": bool(types & {"event"} or _has(text, "festival", "conference", "wedding invitation", "countdown")),
        "docs": bool(types & {"docs", "tool"} or _has(text, "documentation", "api reference", "knowledge base")),
        "local": bool(source.get("category") == "local-business" or _has(text, "local business", "service area", "appointment")),
        "food": bool(source.get("category") == "food-travel" or _has(text, "restaurant", "menu", "coffee", "bakery", "food")),
        "hospitality": _has(text, "hotel", "resort", "lodge", "travel", "booking", "vacation"),
        "saas": bool(source.get("category") == "saas-ai-apps" or "saas" in types),
        "film": _has(text, "film", "cinema", "movie"),
        "technical": bool(styles & {"terminal", "technical", "industrial"} or _has(text, "terminal", "monospace", "developer")),
        "paper": _has(text, "paper", "print", "risograph", "zine", "newsprint", "letterpress"),
    }


def _object_for(source: dict[str, Any]) -> tuple[str, str, list[str]]:
    haystack = _norm(" ".join([source.get("slug", ""), source.get("title", ""), source.get("tagline", "")]))
    for keys, obj, short, shapes in OBJECT_RULES:
        if any(key in haystack for key in keys):
            return obj, short, shapes
    return CATEGORY_OBJECTS.get(source.get("category", ""), ("主题对象与证据", "对象", ["objects", "evidence"]))


def _jobs_for(source: dict[str, Any]) -> list[str]:
    jobs: list[str] = []
    for site_type in source.get("site_types", []):
        jobs.extend(TYPE_JOBS.get(str(site_type).lower(), []))
    if not jobs:
        jobs = ["browse", "understand", "act"]
    return list(dict.fromkeys(jobs))[:4]


def _scenarios_for(source: dict[str, Any]) -> list[str]:
    scenes = list(CATEGORY_SCENARIOS.get(source.get("category", ""), ["general"]))
    haystack = _norm(" ".join([source.get("slug", ""), source.get("title", ""), source.get("tagline", "")]))
    vocabulary = [
        ("architecture", ("architecture", "building", "apartment", "property")),
        ("museum", ("museum", "exhibition", "gallery", "colosseum")),
        ("fashion", ("fashion", "lookbook", "jewelry", "eyewear", "bridal", "perfume")),
        ("music", ("music", "audio", "synth", "podcast", "record", "festival", "club")),
        ("garden", ("garden", "plant", "flower", "seed", "farm", "florist")),
        ("food", ("restaurant", "menu", "food", "coffee", "tea", "bakery", "pizza", "gelato", "chef")),
        ("travel", ("travel", "hotel", "resort", "tourism", "flight", "yacht", "camp", "ski")),
        ("finance", ("finance", "bank", "insurance", "mortgage", "accounting", "crypto", "invoice")),
        ("health", ("health", "clinic", "medical", "dental", "therapy", "nutrition", "spa", "yoga", "gym")),
        ("education", ("school", "course", "lesson", "learning", "university", "bootcamp", "tutor")),
        ("real-estate", ("real estate", "property", "apartment", "leasing", "coworking")),
        ("community", ("community", "nonprofit", "charity", "church", "donation", "crowdfunding")),
        ("sports", ("sports", "gym", "boxing", "climbing", "golf", "racing", "martial")),
        ("nature", ("ocean", "mountain", "forest", "garden", "flower", "animal", "earth")),
        ("science", ("science", "physics", "chemistry", "biology", "space", "solar", "anatomy")),
        ("history", ("history", "colosseum", "cathedral", "heritage", "museum")),
        ("ecommerce", ("shop", "store", "product", "marketplace", "cart", "checkout")),
        ("ai", ("ai ", "agent", "llm", "generator", "chat")),
        ("game", ("game", "arcade", "toy", "puzzle", "sandbox", "pet")),
        ("event", ("event", "festival", "conference", "wedding", "party", "hackathon")),
        ("media", ("blog", "magazine", "news", "podcast", "video", "film", "movie")),
        ("developer", ("developer", "code", "api", "docs", "terminal", "github")),
    ]
    for tag, words in vocabulary:
        if any(word in haystack for word in words):
            scenes.append(tag)
    return list(dict.fromkeys(scenes))[:6]


def _tones_for(source: dict[str, Any], flags: dict[str, bool]) -> list[str]:
    tones = [STYLE_TONES.get(str(style).lower(), str(style).lower()) for style in source.get("styles", [])]
    for key in ("cinematic", "glassy", "technical", "paper", "warm", "atmospheric"):
        if flags.get(key):
            tones.append(key)
    if flags["3d"]:
        tones.append("spatial")
    if flags["scroll"]:
        tones.append("scroll-led")
    return list(dict.fromkeys(tones))[:6]


def _composition_family(source: dict[str, Any], flags: dict[str, bool]) -> str:
    category = source.get("category", "")
    if flags["3d"]:
        if flags["game"]:
            return "play-diorama"
        if flags["portfolio"] and _has(_norm(source.get("title", "")), "photo", "gallery"):
            return "walkable-gallery"
        if flags["ecommerce"]:
            return "turntable-stage"
        if flags["explainer"] or _has(_norm(source.get("title", "")), "cathedral", "colosseum", "anatomy", "system"):
            return "spatial-corridor"
        return "immersive-field"
    if flags["bento"]:
        return "modular-mosaic"
    if flags["dashboard"] and category in {"saas-ai-apps", "local-business"}:
        return "control-desk"
    if flags["cinematic"] and (flags["scroll"] or flags["film"]):
        return "pinned-film"
    if flags["explainer"] or category == "explainers-slides":
        return "chapter-route"
    if flags["event"]:
        return "poster-stack" if flags["dark"] or flags["playful"] else "invitation-fold"
    if flags["ecommerce"]:
        return "product-pedestal"
    if flags["portfolio"]:
        if flags["swiss"] or flags["brutalist"]:
            return "type-index"
        if flags["editorial"] or flags["minimal"]:
            return "salon-hang"
        return "project-rail"
    if flags["docs"]:
        return "reference-rail"
    if flags["food"] or flags["hospitality"] or flags["local"]:
        return "storefront-story"
    if flags["saas"]:
        return "product-story" if flags["scroll"] else "split-proof"
    if flags["brutalist"] or flags["swiss"]:
        return "poster-grid"
    if flags["hand"] or flags["playful"]:
        return "cutout-collage"
    if flags["editorial"] or flags["minimal"]:
        return "asymmetric-editorial"
    return "asymmetric-editorial"


def _pick(options: list[str], key: str) -> str:
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()
    return options[int(digest[:8], 16) % len(options)]


def _silhouette(family: str, slug: str) -> str:
    base = LAYOUT_NAMES[family]
    variants = {
        "spatial-corridor": [
            base[0],
            "vertical shaft of light with labels pinned to the rim",
            "curved route through floating architectural fragments",
        ],
        "play-diorama": [base[0], "toy stage with a bottom control dock and objects breaking the top edge"],
        "pinned-film": [base[0], "horizontal film strip crossing a dark stage with captions overlapping frames"],
        "chapter-route": [base[0], "diagonal evidence ledges around one sticky specimen"],
        "product-pedestal": [base[0], "open plinth with fragments of the product floating behind it"],
        "storefront-story": [base[0], "arched threshold with produce and labels spilling into the next band"],
        "asymmetric-editorial": [base[0], "single oversized type mass with a narrow counter-column and deep empty field"],
        "salon-hang": [base[0], "salon wall with one work cropped by the viewport edge"],
        "poster-grid": [base[0], "broken poster grid with one type block escaping the frame"],
    }
    return _pick(variants.get(family, [base[0]]), slug + ":silhouette")


def _shape_grammar(extra: dict[str, Any], flags: dict[str, bool]) -> str:
    radius = extra["radius"].lower()
    if flags["retro"] and _has(radius, "999", "capsule"):
        return "胶囊按钮、切角窗口与液态金属弧线"
    if flags["brutalist"] or flags["swiss"] or _has(radius, "0 everywhere", "zero everywhere", "0px everywhere"):
        return "0–2px 硬边、裸露细线和方形图版"
    if flags["playful"] or flags["hand"]:
        return "不规则纸片边、圆润控件和手绘弧线"
    if flags["glass"]:
        return "大圆角半透明层、柔和折射边与细高光"
    if flags["retro"]:
        return "8px 阶梯角、硬阴影和窗口边框"
    if flags["luxury"] or flags["minimal"]:
        return "窄圆角、细线和宽留白"
    return "2px 结构边 + 12–18px 控件圆角"


def _material_grammar(extra: dict[str, Any], flags: dict[str, bool]) -> str:
    text = extra["text"]
    materials: list[str] = []
    rules = [
        ("石材/混凝土", ("stone", "concrete", "limestone", "marble")),
        ("玻璃/折射", ("glass", "translucent", "refraction")),
        ("金属/铬", ("metal", "chrome", "steel", "aluminum")),
        ("纸张/油墨", ("paper", "print", "newsprint", "risograph", "zine")),
        ("木材/陶土", ("wood", "clay", "terracotta", "ceramic")),
        ("水光/雾", ("water", "ocean", "mist", "fog", "aquarium")),
        ("草地/土壤", ("grass", "meadow", "soil", "garden", "farm")),
        ("织物/皮肤", ("fabric", "textile", "silk", "leather")),
        ("像素/扫描线", ("pixel", "scanline", "crt", "8-bit")),
        ("胶片颗粒", ("grain", "film still", "35mm", "cinematic")),
        ("霓虹/冷光", ("neon", "cyan", "glow", "ultraviolet")),
    ]
    for label, words in rules:
        if any(word in text for word in words):
            materials.append(label)
        if len(materials) >= 3:
            break
    if not materials:
        materials = ["纸面/墨色", "一个材质强调"]
    return "、".join(materials[:3])


def _typography_behavior(extra: dict[str, Any], flags: dict[str, bool]) -> str:
    fonts = " ".join(extra["fonts"]).lower()
    if _has(fonts, "fraunces", "newsreader", "playfair", "serif") or flags["editorial"]:
        return "高反差衬线展示字 + 中性正文 + 等宽编号"
    if flags["swiss"] or flags["brutalist"]:
        return "紧排无衬线大标题 + 表格数字 + 小型全大写标签"
    if flags["playful"] or flags["hand"]:
        return "圆润展示字 + 友好正文 + 手写注记"
    if flags["technical"]:
        return "等宽标签 + 紧凑无衬线正文"
    if _has(fonts, "oswald", "condensed") or _has(_norm(extra["text"]), "condensed"):
        return "窄体全大写展示字 + 小型规格标签"
    if flags["retro"]:
        return "像素/几何展示字 + 紧凑无衬线正文"
    return "高对比展示字 + 中性正文"


def _depth_strategy(flags: dict[str, bool], family: str) -> str:
    if flags["3d"]:
        return "真实透视/相机深度 + 局部叠压"
    if flags["glass"]:
        return "半透明叠层 + 折射高光"
    if flags["parallax"] and flags["scroll"]:
        return "分层视差 + 粘性图层"
    if flags["cinematic"] or flags["dark"]:
        return "明暗聚光 + 前景遮挡"
    if flags["brutalist"] or flags["swiss"]:
        return "平面硬边 + 极少阴影"
    if family in {"salon-hang", "asymmetric-editorial", "storefront-story", "cutout-collage"}:
        return "纸片叠压 + 尺度对比"
    return "2.5D 叠压与局部负边距"


def _overlap_strategy(flags: dict[str, bool], family: str) -> str:
    if flags["3d"]:
        return "文字与控制叠在场景之上，说明图切入下一段"
    if flags["editorial"] or family in {"salon-hang", "asymmetric-editorial"}:
        return "图文互相压边，标题跨出图版边界"
    if flags["playful"] or flags["hand"]:
        return "贴纸、标签和对象以不同角度压叠"
    if flags["minimal"]:
        return "极少叠压，用留白和尺度建立层次"
    if family == "control-desk":
        return "详情抽屉覆盖主队列"
    return "局部负边距叠压，避免所有区域并排"


def _spatial_system(family: str, flags: dict[str, bool]) -> str:
    base = LAYOUT_NAMES[family][1]
    if flags["swiss"] or flags["brutalist"]:
        return base + "；网格只用于对齐，不允许每块占满整行"
    return base + "；12 列只作对齐锚点，至少一个主体要越界或跨层"


def _visual_devices(flags: dict[str, bool], family: str, key: str) -> list[str]:
    pool: list[str] = []
    if flags["editorial"] or flags["paper"]:
        pool += ["章节编号", "细线刻度", "页边注", "票据/印章"]
    if flags["3d"]:
        pool += ["轨道环", "聚光灯", "剖面图"]
    if flags["playful"] or flags["hand"]:
        pool += ["贴纸", "手绘箭头", "不规则纸片"]
    if flags["retro"]:
        pool += ["像素窗口", "色带", "扫描线"]
    if flags["minimal"] or flags["swiss"]:
        pool += ["大号数字", "点阵/网格", "裸露分割线"]
    if flags["cinematic"] or flags["dark"]:
        pool += ["聚光灯", "颗粒", "前景遮挡"]
    if flags["ecommerce"]:
        pool += ["悬浮标签", "规格刻度", "价格轨道"]
    if flags["dashboard"]:
        pool += ["状态色带", "微型图表", "检查器边缘"]
    if family in {"chapter-route", "index-atlas", "reference-rail"}:
        pool += ["索引栏", "粘性章节标记"]
    pool += ["局部裁切", "跨栏标题"]
    unique = list(dict.fromkeys(pool))
    # Deterministic rotation keeps fingerprints distinct without random builds.
    offset = int(hashlib.sha1(key.encode()).hexdigest()[:4], 16) % max(1, len(unique))
    rotated = unique[offset:] + unique[:offset]
    return rotated[:4]


def _motion_composition(flags: dict[str, bool]) -> str:
    if flags["3d"] and flags["scroll"]:
        return "滚动驱动的相机/场景变化 + 短促界面反馈"
    if flags["3d"] and flags["drag"]:
        return "拖拽旋转/穿行 + 键盘等价步进"
    if flags["parallax"]:
        return "粘性场景与分层视差，文字在固定窗口内推进"
    if flags["text_anim"]:
        return "分行/打字式文字入场 + 状态过渡"
    if flags["marquee"]:
        return "连续走马灯带 + 悬停减速"
    if flags["drag"]:
        return "拖拽浏览 + 键盘等价步进"
    if flags["micro"]:
        return "120–220ms 状态过渡，无环境漂移"
    return "静态构图，动效只服务状态"


def _density(flags: dict[str, bool]) -> str:
    if flags["minimal"] or flags["luxury"]:
        return "疏"
    if flags["technical"] or flags["dashboard"]:
        return "密"
    return "中"


def _avoid(flags: dict[str, bool], family: str) -> list[str]:
    avoid = ["等宽等高卡片网格", "通用 SaaS 首屏"]
    if flags["3d"]:
        avoid.append("用假截图替代真实空间")
    if flags["editorial"]:
        avoid.append("把编辑感做成米色卡片堆")
    if flags["playful"]:
        avoid.append("企业仪表盘外壳")
    if flags["dark"]:
        avoid.append("霓虹渐变堆叠")
    if family == "modular-mosaic":
        avoid.append("所有 tile 等权")
    if family == "control-desk":
        avoid.append("指标卡墙")
    return avoid[:4]


def _signature(family: str, silhouette: str, anchor: str, depth: str) -> str:
    return f"{family} / {silhouette} / {anchor} / {depth}"


# Curated high-value fingerprints.  These are still abstractions, not template
# summaries, but they keep the strongest visual archetypes from collapsing into
# generic family labels.
OVERRIDES: dict[str, dict[str, Any]] = {
    "3d-cathedral-light-tour": {
        "name": "光廊穿行 · 教堂",
        "composition_family": "spatial-corridor",
        "silhouette": "full-bleed vanishing-point nave with captions pinned to the lower edge",
        "anchor_object": "procedural nave, ribbed vaults and moving stained-glass light",
        "spatial_system": "first-person camera path through six architectural stops; no page grid",
        "overlap_strategy": "captions and light console float over the scene; a section drawing cuts into the next band",
        "depth_strategy": "real perspective, parallax and luminous floor projection",
        "shape_grammar": "pointed arches, lancet windows and hairline rules; 0–6px radius",
        "material_grammar": "limestone, umber shadow, stained glass, aged brass",
        "typography_behavior": "editorial serif display with mono stop numbers",
        "visual_devices": ["numbered stops", "architectural section", "light console", "projected color"],
        "motion_composition": "scroll-scrubbed camera with constrained look; a time control drives light",
        "density": "medium",
        "avoid": ["floating glass card grid", "generic dark dashboard", "fake screenshot hero"],
    },
    "3d-flower-garden-toy": {
        "name": "浮岛试验场 · 花园",
        "composition_family": "play-diorama",
        "silhouette": "cut-earth garden island floating in a pale sky, with a control dock at the bottom edge",
        "anchor_object": "procedural flower families growing on an asymmetric soil island",
        "spatial_system": "one continuous 3D play canvas; UI only at the rim",
        "overlap_strategy": "intro copy and flower labels sit over the field; the dock overlaps the island edge",
        "depth_strategy": "orbiting 3D depth with soft shadows and a visible cut-earth side",
        "shape_grammar": "organic petals, rounded dock controls and pill counters",
        "material_grammar": "meadow grass, cut soil, cream petals, soft daylight",
        "typography_behavior": "soft serif display + friendly sans + tabular bloom count",
        "visual_devices": ["floating island", "flower selector glyphs", "wind control", "bloom counter"],
        "motion_composition": "growth staging, subtle wind sway and orbit-only camera; no autoplay spin",
        "density": "medium",
        "avoid": ["glassmorphism blur stacks", "confetti burst", "dashboard chrome"],
    },
    "architecture-firm-portfolio": {
        "name": "建筑图版 · 硬边轴测",
        "composition_family": "type-index",
        "silhouette": "oversized project index against a narrow drawing rail, with one image cropping the page edge",
        "anchor_object": "architectural photographs paired with code-drawn floor plans",
        "spatial_system": "strict alignment grid used as tension; project rows are hairlines, not cards",
        "overlap_strategy": "large project numbers and image crops cross the column boundary",
        "depth_strategy": "flat plan geometry over one-point photography; almost no shadow",
        "shape_grammar": "0px corners, 1px hairlines, numbered rules and square plates",
        "material_grammar": "concrete, pale wood, overcast light and drafting ink",
        "typography_behavior": "tight grotesk display + mono metadata + tabular numerals",
        "visual_devices": ["section numbers", "floor plans", "received stamp", "hairline rules"],
        "motion_composition": "short row reveals and image wipes; no ambient movement",
        "density": "airy",
        "avoid": ["rounded project cards", "soft shadows", "generic agency hero"],
    },
    "annual-report-data-story": {
        "name": "数据长卷 · 年报",
        "composition_family": "chapter-route",
        "silhouette": "vertical evidence spine with alternating data ledges and one oversized numeral crossing the fold",
        "anchor_object": "self-drawing charts, count-up numbers and a dot-grid map",
        "spatial_system": "numbered chapters on a long vertical route; sticky chart beside moving claims",
        "overlap_strategy": "figures break the text column and overlap the chapter rules",
        "depth_strategy": "layered charts and one documentary image band; flat print logic elsewhere",
        "shape_grammar": "square-cornered charts, hairline axes and one hard accent rule",
        "material_grammar": "blue-hour photography, newsprint grain and ink",
        "typography_behavior": "Swiss display + tabular numerals + mono captions",
        "visual_devices": ["count-up numbers", "dot grid", "chapter rules", "self-drawing charts"],
        "motion_composition": "scroll-linked chart drawing and number count-up, disabled under reduced motion",
        "density": "medium",
        "avoid": ["dashboard card wall", "decorative gradient hero", "fake live metrics"],
    },
    "cinematic-scroll-product-story": {
        "name": "胶片长镜 · 产品",
        "composition_family": "pinned-film",
        "silhouette": "stacked dusk scenes pinned behind advancing captions, with the product silhouette crossing frames",
        "anchor_object": "hero product against near-black studio light and a route/elevation trace",
        "spatial_system": "vertical film strip with sticky scene windows and typed captions",
        "overlap_strategy": "captions overlap the image edge; the route trace continues across sections",
        "depth_strategy": "cinematic parallax, foreground haze and rim light",
        "shape_grammar": "wide frames, hard cuts and thin amber rules",
        "material_grammar": "wet asphalt, ember metal, haze and film grain",
        "typography_behavior": "condensed uppercase display + mono telemetry",
        "visual_devices": ["typed captions", "route trace", "elevation profile", "light streaks"],
        "motion_composition": "pinned scenes, scroll-scrubbed parallax and typed copy",
        "density": "medium",
        "avoid": ["floating feature cards", "autoplay video wall", "neon gradient stack"],
    },
    "bento-grid-saas-landing-page": {
        "name": "偏心拼块 · SaaS",
        "composition_family": "modular-mosaic",
        "silhouette": "one dominant live tile with smaller proof tiles radiating off-axis and one tile escaping the frame",
        "anchor_object": "live product tiles, command palette and a progress ring",
        "spatial_system": "unequal mosaic with deliberate scale jumps; never a 3×2 equal grid",
        "overlap_strategy": "one tile overlaps the hero edge and the palette floats above the mosaic",
        "depth_strategy": "flat tiles with two lifted layers and a faint dot grid",
        "shape_grammar": "varied radii, one oversized rounded square mark and thin rules",
        "material_grammar": "warm cream paper, ink type and one burnt-orange accent",
        "typography_behavior": "soft serif display + compact sans + mono data",
        "visual_devices": ["command palette", "sparklines", "progress ring", "dot grid"],
        "motion_composition": "short tile reveals and working palette transitions",
        "density": "medium",
        "avoid": ["equal-weight bento", "all tiles same radius", "fake dashboard screenshots"],
    },
    "swiss-design-agency-portfolio": {
        "name": "字体索引墙 · 瑞士",
        "composition_family": "type-index",
        "silhouette": "enormous flush-left type mass with a narrow index rail and one project image wiping across",
        "anchor_object": "project numerals, oversized headlines and a red wipe panel",
        "spatial_system": "strict 12-column grid ruptured by a 15rem hero and full-bleed case numerals",
        "overlap_strategy": "numerals and wipe panels cross column boundaries",
        "depth_strategy": "flat ink and paper with one moving red plane",
        "shape_grammar": "0px everywhere, 1px rules and square image plates",
        "material_grammar": "white paper, black ink and signal red",
        "typography_behavior": "tight grotesk display + mono captions + tabular numerals",
        "visual_devices": ["case numerals", "grid tint", "red wipe", "index rules"],
        "motion_composition": "hard wipes and text transitions; no soft floating",
        "density": "airy",
        "avoid": ["rounded cards", "soft shadows", "decorative gradients"],
    },
    "fashion-lookbook-website": {
        "name": "横向长卷 · 时装",
        "composition_family": "pinned-film",
        "silhouette": "horizontal lookbook track with chapter interludes and one look cropped by the viewport",
        "anchor_object": "garment silhouette, look numbers and spec-card metadata",
        "spatial_system": "vertical scroll translated into a horizontal chapter track; 40vw interludes",
        "overlap_strategy": "chapter titles and spec cards overlap the image frames",
        "depth_strategy": "flat black ground with foreground crops and a single accent plane",
        "shape_grammar": "zero-radius frames, one accent triangle and hairline rules",
        "material_grammar": "near-black paper, bone type, fog hairlines and one hot accent",
        "typography_behavior": "oversized condensed uppercase + tracked sans metadata",
        "visual_devices": ["look numbers", "chapter interludes", "spec cards", "progress line"],
        "motion_composition": "scroll-driven horizontal track with short frame reveals",
        "density": "airy",
        "avoid": ["rounded product cards", "ecommerce grid", "soft lifestyle gradients"],
    },
    "y2k-chrome-fashion-drop-page": {
        "name": "铬面弹窗 · Y2K",
        "composition_family": "poster-stack",
        "silhouette": "three chrome poster planes at different angles, with a liquid-metal wordmark breaking the top edge",
        "anchor_object": "chrome 3D wordmark, countdown capsule and die-cut stickers",
        "spatial_system": "overlapping poster stack with one live product window cut through",
        "overlap_strategy": "stickers, pills and marquee bands overlap every plane",
        "depth_strategy": "liquid-metal reflections, floor grid and strong foreground/background layering",
        "shape_grammar": "999px capsules, cut corners, 28px windows and die-cut sticker edges",
        "material_grammar": "chrome, ultraviolet haze, acid yellow and hot pink",
        "typography_behavior": "wide geometric display + mono countdown + sticker labels",
        "visual_devices": ["liquid wordmark", "countdown", "sticker pack", "marquee"],
        "motion_composition": "drag-to-spin wordmark, marquee and countdown; reduced-motion freezes motion",
        "density": "dense",
        "avoid": ["flat corporate cards", "muted palette", "generic ecommerce grid"],
    },
    "museum-exhibition-website": {
        "name": "观看序列 · 博物馆",
        "composition_family": "salon-hang",
        "silhouette": "gallery-white wall with object plates at different scales, one crop touching the page edge",
        "anchor_object": "zoomable object photography and a floor-plan-like viewing sequence",
        "spatial_system": "shared baseline with deliberate scale jumps and wide pauses",
        "overlap_strategy": "captions hang near some objects and far from others; inspector overlaps the plate",
        "depth_strategy": "flat gallery light and one deep object crop",
        "shape_grammar": "2px chips, square image plates and hairline frames",
        "material_grammar": "gallery white, stone grey and one museum blue",
        "typography_behavior": "oversized serif display + quiet sans + mono object labels",
        "visual_devices": ["object labels", "viewing sequence", "zoom inspector", "hairline frames"],
        "motion_composition": "short zoom and caption transitions; no ambient motion",
        "density": "airy",
        "avoid": ["thumbnail grid", "dark cinematic shell", "audio-guide card stack"],
    },
    "ai-chat-app-interface": {
        "name": "对话样本 · AI 工作区",
        "composition_family": "reference-rail",
        "silhouette": "seeded transcript as the dominant vertical mass, with a narrow history rail and a floating composer",
        "anchor_object": "seeded conversation transcript with code block, comparison table and attachments",
        "spatial_system": "history rail + one transcript column + composer pinned to the viewport edge",
        "overlap_strategy": "composer floats over the transcript; code blocks break the text measure",
        "depth_strategy": "soft warm layers with one floating composer and minimal shadow",
        "shape_grammar": "message radii, square code plates and pill controls",
        "material_grammar": "warm paper, deep plum code and coral controls",
        "typography_behavior": "editorial serif display + neutral sans + mono code",
        "visual_devices": ["seeded transcript", "code block", "comparison table", "attachment chips"],
        "motion_composition": "streaming reveal and short message transitions; no endless typing loop",
        "density": "medium",
        "avoid": ["fake chat bubbles everywhere", "generic sidebar shell", "AI gradient hero"],
    },
    "farm-shop-and-csa-website": {
        "name": "收获拱门 · 农场",
        "composition_family": "storefront-story",
        "silhouette": "arched harvest threshold with produce labels spilling diagonally into the season band",
        "anchor_object": "harvest still life, season calendar and share builder",
        "spatial_system": "diagonal path from harvest image to season ledger to share configurator",
        "overlap_strategy": "produce tags and the season strip overlap the hero crop and the next band",
        "depth_strategy": "documentary depth with one distinctive arched crop and paper layers",
        "shape_grammar": "2px controls, 14px product surfaces and one 160px upper-left arch",
        "material_grammar": "field green, cream paper, terracotta and golden-hour grain",
        "typography_behavior": "expressive serif display + friendly sans + tabular quantities",
        "visual_devices": ["arched harvest crop", "season calendar", "share builder", "field notes"],
        "motion_composition": "short produce reveals and configurator transitions",
        "density": "medium",
        "avoid": ["rustic badge wall", "equal product card grid", "fake live inventory"],
    },
    "plant-shop-website": {
        "name": "陶盆货架 · 植物店",
        "composition_family": "cutout-collage",
        "silhouette": "sunlit shelf of pots at different heights, with one plant breaking the top edge",
        "anchor_object": "potted plant still life, care cards and pot-pairing selector",
        "spatial_system": "free shelf composition with a few alignment anchors; products not in equal rows",
        "overlap_strategy": "leaf shadows, care tags and price pills overlap the plant silhouettes",
        "depth_strategy": "soft window light, leaf shadows and layered paper tags",
        "shape_grammar": "20px cards, pill chips and rounded image frames",
        "material_grammar": "cream paper, terracotta, leaf green and pale wood",
        "typography_behavior": "rounded chunky display + friendly sans + small care labels",
        "visual_devices": ["care tags", "pot pairing", "leaf shadows", "shelf heights"],
        "motion_composition": "gentle hover lift and short filter transitions",
        "density": "medium",
        "avoid": ["uniform product grid", "corporate green palette", "glass cards"],
    },
    "lifestyle-notes-community": {
        "name": "便签瀑布 · 社区",
        "composition_family": "cutout-collage",
        "silhouette": "masonry of tactile notes at different heights, with one hero note spanning two columns",
        "anchor_object": "editorial lifestyle notes, creator portrait and tactile carousels",
        "spatial_system": "masonry feed with a 5/7 discovery split and deliberately uneven note sizes",
        "overlap_strategy": "carousel controls and tags overlap note edges; hero portrait crops into the feed",
        "depth_strategy": "paper layers with minimal shadows and a floating mobile nav",
        "shape_grammar": "20px note cards, 16px image frames and full pills",
        "material_grammar": "warm paper, sage, terracotta and natural grain",
        "typography_behavior": "soft serif note titles + friendly sans metadata",
        "visual_devices": ["masonry notes", "tactile carousel", "creator portrait", "topic pills"],
        "motion_composition": "short card reveals and carousel transitions",
        "density": "medium",
        "avoid": ["equal card grid", "social feed clone", "endless scroll without end state"],
    },
}


def _page_topology(page_count: int) -> str:
    if page_count <= 1:
        return "single-scroll-rich"
    if page_count <= 3:
        return "compact-linked-journey"
    if page_count <= 6:
        return "multi-page-service-map"
    return "deep-multi-page-system"


def _route_roles(source: dict[str, Any], page_count: int) -> list[str]:
    category = str(source.get("category", "") or "")
    roles = CATEGORY_ROUTE_ROLES.get(category)
    if not roles:
        roles = ["overview", "index", "detail", "task"]
    # A single-scroll template still has content roles, but they are sections
    # inside one route rather than separate URLs.
    if page_count <= 1:
        return [f"section:{role}" for role in roles]
    return list(roles[: max(3, min(page_count, len(roles)))])


def _content_depth(prompt: str) -> str:
    length = len(prompt)
    if length >= 16000:
        return "deep"
    if length >= 8000:
        return "rich"
    return "standard"


def make_fingerprint(
    index: int,
    source: dict[str, Any],
    *,
    design: str = "",
    prompt: str = "",
) -> dict[str, Any]:
    """Compile one source template into a compact visual fingerprint."""

    extra = _extract_source(source, design, prompt)
    flags = _flags(source, extra)
    slug = str(source.get("slug", ""))
    anchor, short, shapes = _object_for(source)
    family = _composition_family(source, flags)
    silhouette = _silhouette(family, slug)
    depth = _depth_strategy(flags, family)
    overlap = _overlap_strategy(flags, family)
    name = f"{FAMILY_NAMES.get(family, '构图')} · {short}"
    fingerprint: dict[str, Any] = {
        "id": f"tf-{index:03d}",
        "name": name,
        "composition_family": family,
        "scenario_tags": _scenarios_for(source),
        "job_tags": _jobs_for(source),
        "content_shapes": shapes,
        "tone_tags": _tones_for(source, flags),
        "silhouette": silhouette,
        "anchor_object": anchor,
        "spatial_system": _spatial_system(family, flags),
        "overlap_strategy": overlap,
        "depth_strategy": depth,
        "shape_grammar": _shape_grammar(extra, flags),
        "material_grammar": _material_grammar(extra, flags),
        "typography_behavior": _typography_behavior(extra, flags),
        "visual_devices": _visual_devices(flags, family, slug),
        "motion_composition": _motion_composition(flags),
        "density": _density(flags),
        "page_count": int(source.get("pages", 1) or 1),
        "page_topology": _page_topology(int(source.get("pages", 1) or 1)),
        "route_roles": _route_roles(source, int(source.get("pages", 1) or 1)),
        "content_depth": _content_depth(prompt),
        "avoid": _avoid(flags, family),
        "signature": _signature(family, silhouette, anchor, depth),
        "license_note": LICENSE_NOTE,
    }
    override = OVERRIDES.get(slug)
    if override:
        fingerprint.update(override)
        fingerprint["signature"] = _signature(
            fingerprint["composition_family"],
            fingerprint["silhouette"],
            fingerprint["anchor_object"],
            fingerprint["depth_strategy"],
        )
    return fingerprint


def compile_catalog(templates_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compile all templates into runtime fingerprints plus provenance."""

    fingerprints: list[dict[str, Any]] = []
    provenance: list[dict[str, Any]] = []
    template_dirs = sorted(path for path in templates_root.iterdir() if path.is_dir())
    for index, template_dir in enumerate(template_dirs, start=1):
        readme = template_dir / "README.md"
        if not readme.exists():
            continue
        source = parse_readme(_read(readme), template_dir.name)
        design = _read(template_dir / "DESIGN.md")
        prompt = _read(template_dir / "prompt.md")
        fingerprint = make_fingerprint(index, source, design=design, prompt=prompt)
        fingerprints.append(fingerprint)
        provenance.append(
            {
                "fingerprint_id": fingerprint["id"],
                "source_slug": source["slug"],
                "source_category": source.get("category", ""),
                "source_styles": source.get("styles", []),
                "source_effects": source.get("effects", []),
                "sha1": hashlib.sha1(
                    (design + prompt).encode("utf-8")
                ).hexdigest(),
            }
        )

    runtime = {
        "schema_version": 1,
        "source_license": "CC BY-NC 4.0",
        "provenance_note": (
            "Runtime fingerprints are compact, independent visual abstractions. "
            "They contain no source prose, prompt, palette values, assets, component tree or code. "
            "Source mapping stays in provenance/."
        ),
        "count": len(fingerprints),
        "fingerprints": fingerprints,
    }
    provenance_payload = {
        "schema_version": 1,
        "source": "https://github.com/liyupi/awesome-vibe-coding-websites",
        "source_license": "CC BY-NC 4.0",
        "note": "Development-only 1:1 source mapping. Do not load this file for UI retrieval.",
        "count": len(provenance),
        "sources": provenance,
    }
    return runtime, provenance_payload
