#!/usr/bin/env python3
"""Build the public showcase from the archived case deliverables.

The source directory is intentionally external to the installable skill. Pass the
deliverables folder that contains the six case directories:

    python3 showcase/build.py --source ../deliverables

The generated demos are committed so GitHub Pages can deploy without a build
step. Root-relative links in each demo are rewritten for subpath hosting, and a
small return link is injected into each route.
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from PIL import Image

CASES = [
    {
        "slug": "healthcare",
        "source": "01-healthcare-clinic",
        "title": "Aster Lane Clinic",
        "sector": "Community healthcare",
        "request": "A quiet community-clinic booking site where neighbours can choose a team and clinician, see available times, and confirm an appointment.",
        "direction": "Poster Stack × Pastel Soft Tech",
        "routes": 4,
    },
    {
        "slug": "logistics",
        "source": "02-logistics-cold-chain",
        "title": "Northline Cold Chain Desk",
        "sector": "Cold-chain operations",
        "request": "A dense cold-chain investigation desk that monitors temperature exceptions, locates containers, and traces the cause of delays.",
        "direction": "Product Pedestal × Control Room",
        "routes": 4,
    },
    {
        "slug": "museum",
        "source": "03-culture-museum",
        "title": "The River Remembers",
        "sector": "Culture & exhibition",
        "request": "A city-museum guide that lets visitors browse objects by room, hear their stories, and plan a route around their interests.",
        "direction": "Salon Hanging × Museum Editorial",
        "routes": 4,
    },
    {
        "slug": "architecture",
        "source": "07-architecture-studio",
        "title": "Harrow Field",
        "sector": "Architecture studio",
        "request": "An architecture practice site that presents adaptive-reuse projects as detailed case files and invites a grounded project inquiry.",
        "direction": "Archive Grid × Quiet Luxury",
        "routes": 4,
    },
    {
        "slug": "finance",
        "source": "08-personal-finance",
        "title": "Tandem",
        "sector": "Personal finance",
        "request": "A personal-finance workspace for reviewing monthly cash flow, checking transactions, and understanding a safe-to-spend number.",
        "direction": "Chapter Route × Neo Swiss",
        "routes": 4,
    },
    {
        "slug": "coffee",
        "source": "09-coffee-roastery",
        "title": "Half Light Coffee",
        "sector": "Specialty coffee",
        "request": "A specialty-coffee roastery site for browsing lots, reading a single-origin dossier, building a subscription, and following a brew guide.",
        "direction": "Product Pedestal × Warm Editorial",
        "routes": 7,
    },
]

ROOT_LINK = re.compile(r'(?P<attr>\b(?:href|src))="/(?P<path>(?!/)[^"]*)"')
JS_LINK = re.compile(
    r'(?P<prefix>\.(?:href|src)\s*=\s*)(?P<quote>["\'`])/(?P<path>[^"\'`]*)(?P=quote)'
)
FAVICON = (
    '<link rel="icon" href="data:image/svg+xml,'
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' fill='%23171713'/%3E"
    "%3Cpath d='M13 18h16v28H13zm22 0h16v11H35zm0 17h16v11H35z' fill='%23c8f13c'/%3E"
    '%3C/svg%3E">'
)
RETURN_STYLE = (
    "position:fixed;left:18px;bottom:18px;z-index:9999;"
    "font:600 11px/1 -apple-system,BlinkMacSystemFont,'Helvetica Neue',sans-serif;"
    "letter-spacing:.08em;text-transform:uppercase;color:#fff;background:#171713;"
    "border:1px solid rgba(255,255,255,.35);padding:10px 13px;text-decoration:none;"
    "box-shadow:0 8px 28px rgba(0,0,0,.22)"
)


def rewrite_html(text: str, route_depth: int) -> str:
    prefix = "../" * route_depth
    marker = f'<html data-demo-root="{prefix or "./"}"'
    text = re.sub(r"<html(?=[\s>])", marker, text, count=1)
    return ROOT_LINK.sub(lambda m: f'{m.group("attr")}="{prefix}{m.group("path")}"', text)


def rewrite_js(text: str) -> str:
    text = "const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';\n" + text
    return JS_LINK.sub(
        lambda m: f'{m.group("prefix")}DEMO_ROOT + {m.group("quote")}/{m.group("path")}{m.group("quote")}',
        text,
    )


def inject_return_link(text: str, up_to_showcase: str) -> str:
    link = (
        f'<a class="ui-skill-back" href="{up_to_showcase}" style="{RETURN_STYLE}">'
        "← ui-skill showcase</a>"
    )
    return text.replace("</body>", f"{link}\n</body>")


def make_thumbnail(source: Path, destination: Path) -> None:
    image = Image.open(source).convert("RGB")
    # Keep the full composition readable while trimming enormous page bottoms.
    max_height = 2400
    if image.height > max_height:
        image = image.crop((0, 0, image.width, max_height))
    image.thumbnail((900, 1800), Image.Resampling.LANCZOS)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, "JPEG", quality=86, optimize=True, progressive=True)


def copy_demo(case: dict, source_root: Path, showcase_root: Path) -> None:
    source = source_root / case["source"]
    demo_root = showcase_root / "demos" / case["slug"]
    shutil.copytree(source / "site", demo_root, ignore=shutil.ignore_patterns(".DS_Store"))

    for html_path in demo_root.rglob("*.html"):
        route_dir = html_path.parent.relative_to(demo_root)
        depth = 0 if route_dir == Path(".") else len(route_dir.parts)
        text = html_path.read_text(encoding="utf-8")
        text = rewrite_html(text, depth)
        text = re.sub(r"</head>", FAVICON + "\n</head>", text, count=1, flags=re.IGNORECASE)
        text = inject_return_link(text, "../" * (depth + 2))
        html_path.write_text(text, encoding="utf-8")

    for js_path in demo_root.rglob("*.js"):
        js_path.write_text(rewrite_js(js_path.read_text(encoding="utf-8")), encoding="utf-8")

    case_root = showcase_root / "cases" / case["slug"]
    case_root.mkdir(parents=True, exist_ok=True)
    for name in ("prompt.md", "DESIGN.md", "direction-selection.md"):
        src = source / name
        if src.exists():
            shutil.copy2(src, case_root / name)

    screenshot = source / "verification" / "screenshots" / "home-desktop.png"
    if screenshot.exists():
        make_thumbnail(screenshot, showcase_root / "assets" / "cases" / f"{case['slug']}.jpg")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True, help="Path containing the case deliverable folders")
    parser.add_argument("--out", type=Path, default=Path(__file__).parent, help="Showcase output directory")
    args = parser.parse_args()

    source_root = args.source.expanduser().resolve()
    showcase_root = args.out.expanduser().resolve()
    for case in CASES:
        if not (source_root / case["source"] / "site" / "index.html").exists():
            raise SystemExit(f"Missing source for {case['slug']}: {source_root / case['source']}")

    shutil.rmtree(showcase_root / "demos", ignore_errors=True)
    shutil.rmtree(showcase_root / "cases", ignore_errors=True)
    (showcase_root / "demos").mkdir(parents=True, exist_ok=True)
    (showcase_root / "cases").mkdir(parents=True, exist_ok=True)
    for case in CASES:
        copy_demo(case, source_root, showcase_root)
    print(f"Built {len(CASES)} demos in {showcase_root}")


if __name__ == "__main__":
    main()
