#!/usr/bin/env python3
"""Browser audit for generated UI sites.

The audit is evidence collection, not a replacement for design review. It
records deterministic checks with screenshots and maps them back to the
acceptance matrix from a DesignSpec.

Python Playwright is preferred.  A bundled Node fallback exists because some
Codex installations have a Node Playwright binding whose browser revision is
compatible with the cached Firefox while a separately installed Python binding
is not.  Both engines emit the same intermediate report shape.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import threading
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterator, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from language_policy import explicit_language_request

DEFAULT_VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "mobile": {"width": 390, "height": 844},
}

MULTIPAGE_CHECKS = (
    "page_coverage",
    "page_content_depth",
    "shared_navigation",
    "no_broken_links",
    "route_scale",
    "route_diversity",
)


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, _format: str, *_args: Any) -> None:
        return


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@contextmanager
def _serve(site_dir: Path, port: int) -> Iterator[str]:
    def handler(*args: Any, **kwargs: Any) -> _QuietHandler:
        return _QuietHandler(*args, directory=str(site_dir), **kwargs)

    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _interactive_names(page: Any) -> list[dict[str, Any]]:
    return page.evaluate(
        """() => {
          const selector = `button, a[href], input:not([type='hidden']), select, textarea,
            [role='button'], [role='link'], [role='checkbox'], [role='tab'],
            [tabindex]:not([tabindex='-1'])`;
          const text = (el) => (el.innerText || el.textContent || '').replace(/\\s+/g, ' ').trim();
          const labelledBy = (el) => {
            const ids = (el.getAttribute('aria-labelledby') || '').split(/\\s+/).filter(Boolean);
            return ids.map(id => {
              const node = document.getElementById(id);
              return node ? text(node) : '';
            }).join(' ').trim();
          };
          return [...document.querySelectorAll(selector)].filter(el => {
            const style = getComputedStyle(el);
            const rect = el.getBoundingClientRect();
            return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
          }).map(el => {
            const name = (
              el.getAttribute('aria-label') ||
              labelledBy(el) ||
              (el.labels && [...el.labels].map(text).join(' ')) ||
              el.getAttribute('alt') ||
              text(el) ||
              el.getAttribute('title') ||
              el.getAttribute('placeholder') ||
              ''
            ).replace(/\\s+/g, ' ').trim();
            return {
              tag: el.tagName.toLowerCase(),
              role: el.getAttribute('role') || '',
              name,
              html: el.outerHTML.slice(0, 220)
            };
          });
        }"""
    )


def _keyboard_check(page: Any) -> dict[str, Any]:
    total = page.evaluate(
        """() => [...document.querySelectorAll(`button, a[href], input:not([type='hidden']), select,
          textarea, [role='button'], [role='link'], [role='checkbox'], [role='tab'],
          [tabindex]:not([tabindex='-1'])`)].filter(el => {
            const s = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0;
          }).length"""
    )
    reached: list[dict[str, Any]] = []
    for _ in range(min(24, max(1, total))):
        page.keyboard.press("Tab")
        info = page.evaluate(
            """() => {
              const el = document.activeElement;
              if (!el || el === document.body || el === document.documentElement) return null;
              const s = getComputedStyle(el);
              const focusVisible = (s.outlineStyle !== 'none' && s.outlineWidth !== '0px') ||
                (s.boxShadow !== 'none') || el.matches(':focus-visible');
              return {
                tag: el.tagName.toLowerCase(),
                name: (el.getAttribute('aria-label') || el.innerText || el.textContent || '').trim().slice(0, 120),
                focusVisible: Boolean(focusVisible)
              };
            }"""
        )
        if info and info not in reached:
            reached.append(info)
    return {
        "total_interactive": total,
        "reached": reached,
        "pass": bool(reached) and all(bool(item.get("focusVisible")) for item in reached),
    }


def _reduced_motion_check(page: Any) -> dict[str, Any]:
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_timeout(50)
    result = page.evaluate(
        """() => {
          const offenders = [];
          for (const el of document.querySelectorAll('*')) {
            const s = getComputedStyle(el);
            const animation = parseFloat(s.animationDuration || '0');
            const transition = parseFloat(s.transitionDuration || '0');
            if ((animation > 0 || transition > 0) && el.getBoundingClientRect().width > 0) {
              offenders.push(el.tagName.toLowerCase() + ':' + (el.className || '').toString().slice(0, 80));
            }
          }
          return {active_animations: offenders.slice(0, 20), count: offenders.length};
        }"""
    )
    return {"pass": result["count"] == 0, **result}


def _viewport_checks(page: Any) -> dict[str, Any]:
    overflow = page.evaluate(
        """() => ({
          innerWidth: window.innerWidth,
          documentWidth: document.documentElement.scrollWidth,
          bodyWidth: document.body ? document.body.scrollWidth : 0
        })"""
    )
    width = max(overflow["documentWidth"], overflow["bodyWidth"])
    return {
        "pass": width <= overflow["innerWidth"] + 1,
        "inner_width": overflow["innerWidth"],
        "content_width": width,
    }


def _language_stats(page: Any) -> dict[str, Any]:
    """Measure visible script balance and the document language declaration."""

    return page.evaluate(
        """() => {
          const text = document.body ? document.body.innerText : '';
          const cjk = (text.match(/[\u3400-\u9fff]/g) || []).length;
          const latin = (text.match(/[A-Za-z]/g) || []).length;
          const total = cjk + latin;
          return {
            lang: (document.documentElement.getAttribute('lang') || '').trim(),
            cjk_chars: cjk,
            latin_letters: latin,
            latin_share: total ? Number((latin / total).toFixed(3)) : 0,
            cjk_share: total ? Number((cjk / total).toFixed(3)) : 0
          };
        }"""
    )


def language_intent_pass(
    stats: Mapping[str, Any],
    expected: str,
    request_text: str = "",
    language_evidence: str = "",
) -> bool:
    """Check that the interface language follows the request and the default policy.

    ``language_lock`` verifies that the page and DesignSpec agree.  This second
    gate enforces the skill's language policy:

    - English is the default for every request, including Chinese requests;
    - ``zh-CN`` requires an explicit Chinese request (or quoted evidence);
    - ``zh-CN+en`` requires an explicit bilingual request;
    - an explicit Chinese/bilingual request must not silently become English.

    The retrieved ``stats`` are accepted for signature compatibility; visible
    language is checked by :func:`language_lock_pass`.
    """

    request_text = str(request_text or "").strip()
    language_evidence = str(language_evidence or "").strip()
    if not request_text and not language_evidence:
        return True
    expected = (expected or "").strip().lower()
    if not expected:
        return True

    requested = explicit_language_request(f"{request_text} {language_evidence}")
    primary = expected.split("-")[0]
    if "+" in expected:
        return requested == "bilingual"
    if primary == "en":
        return requested not in {"zh", "bilingual"}
    if primary == "zh":
        return requested == "zh"
    return True


def language_lock_pass(stats: Mapping[str, Any], expected: str) -> bool:
    """Check that declared and visible language agree with the design spec.

    Chinese pages must be Chinese-dominant.  English pages must be
    English-dominant.  A bilingual expectation uses ``zh-CN+en`` and requires
    meaningful content in both scripts.  Brand names and short editorial labels
    are allowed by the share thresholds rather than by a brittle allow-list.
    """

    expected = (expected or "").strip().lower()
    lang = str(stats.get("lang", "")).strip().lower()
    cjk = int(stats.get("cjk_chars", 0) or 0)
    latin = int(stats.get("latin_letters", 0) or 0)
    latin_share = float(stats.get("latin_share", 0) or 0)
    cjk_share = float(stats.get("cjk_share", 0) or 0)
    if not expected:
        return False
    if "+" in expected:
        return cjk >= 40 and latin >= 40
    primary = expected.split("-")[0]
    if not lang.startswith(primary):
        return False
    if primary == "zh":
        return cjk >= 80 and latin_share <= 0.35
    if primary == "en":
        return latin >= 60 and cjk_share <= 0.10
    return True


def _existing_firefox() -> Path | None:
    roots = (
        Path.home() / "Library" / "Caches" / "ms-playwright",
        Path.home() / ".cache" / "ms-playwright",
    )
    candidates: list[Path] = []
    for root in roots:
        candidates.extend(
            path
            for path in root.glob("firefox-*/firefox/Nightly.app/Contents/MacOS/firefox")
            if path.exists()
        )
        candidates.extend(path for path in root.glob("firefox-*/firefox/firefox") if path.exists())
    return candidates[-1] if candidates else None


def _browser_launch(playwright: Any) -> Any:
    errors: list[str] = []
    attempts: list[dict[str, Any]] = [{}]
    existing = _existing_firefox()
    if existing:
        attempts.append({"executable_path": str(existing)})
    for kwargs in attempts:
        try:
            return playwright.firefox.launch(headless=True, **kwargs)
        except Exception as exc:  # pragma: no cover - depends on installed browsers
            errors.append(f"firefox {kwargs or 'default'}: {exc}")
    try:
        return playwright.webkit.launch(headless=True)
    except Exception as exc:  # pragma: no cover
        errors.append(f"webkit: {exc}")
    raise RuntimeError("No Playwright browser available: " + " | ".join(errors))


def _audit_pages(spec: Mapping[str, Any]) -> list[dict[str, str]]:
    """Return the route contract to crawl, falling back to the root page.

    New DesignSpecs always contain ``pages``.  The fallback keeps the auditor
    useful for legacy single-page fixtures while still making multi-page
    coverage an explicit check whenever a page map is supplied.
    """

    raw_pages = spec.get("pages")
    pages: list[dict[str, str]] = []
    if isinstance(raw_pages, list):
        for index, page in enumerate(raw_pages):
            if not isinstance(page, Mapping):
                continue
            path = str(page.get("path") or "").strip()
            if not path:
                continue
            pages.append(
                {
                    "id": str(page.get("id") or f"page-{index + 1}"),
                    "path": path,
                    "title": str(page.get("title") or path),
                    "role": str(page.get("role") or ""),
                    "purpose": str(page.get("purpose") or ""),
                }
            )
    return pages or [{"id": "home", "path": "/", "title": "Home"}]


def _route_key(value: str) -> str:
    """Normalise local routes so /menu, /menu/ and /menu/index.html compare equally."""

    path = urlparse(value).path or "/"
    path = re.sub(r"/index\.html$", "/", path)
    if not path.startswith("/"):
        path = "/" + path
    last = path.rstrip("/").rsplit("/", 1)[-1]
    if path != "/" and "." not in last and not path.endswith("/"):
        path += "/"
    return path


def _shot_stem(page: Mapping[str, str], index: int) -> str:
    path = str(page.get("path") or "/")
    if path == "/":
        return "home"
    raw = str(page.get("id") or path)
    stem = re.sub(r"[^a-zA-Z0-9]+", "-", raw).strip("-").lower()
    return stem or f"page-{index + 1}"


def _page_structure(page: Any) -> dict[str, Any]:
    """Measure semantic page depth and navigation in the current document."""

    return page.evaluate(
        """() => {
          const clean = (value) => String(value || '').replace(/\\s+/g, ' ').trim();
          const visible = (el) => {
            const style = getComputedStyle(el);
            const rect = el.getBoundingClientRect();
            return style.display !== 'none' && style.visibility !== 'hidden' &&
              rect.width > 0 && rect.height > 0;
          };
          const main = document.querySelector('main');
          const sections = main
            ? [...main.querySelectorAll('section, [data-page-section]')]
            : [];
          const sectionReports = sections.map((section, index) => {
            const text = clean(section.innerText || section.textContent);
            const heading = section.querySelector('h1, h2, h3, h4, [role="heading"]');
            const items = section.querySelectorAll(
              'li, article, tr, [data-item], figure, blockquote'
            ).length;
            const interactive = section.querySelectorAll(
              'a[href], button, input, select, textarea, [role="button"], [role="link"]'
            ).length;
            return {
              index,
              label: clean(heading ? (heading.innerText || heading.textContent) : ''),
              text_length: text.length,
              item_count: items,
              interactive_count: interactive,
              substantive: Boolean(heading) && (text.length >= 100 || (text.length >= 60 && items >= 3)),
            };
          });
          const navs = [...document.querySelectorAll('nav')].filter(visible);
          const navLinks = [];
          for (const nav of navs) {
            for (const anchor of nav.querySelectorAll('a[href]')) {
              const href = anchor.getAttribute('href') || '';
              if (!href || href.startsWith('#') || /^(mailto:|tel:|javascript:|data:)/i.test(href)) continue;
              const url = new URL(anchor.href, document.baseURI);
              if (url.origin === location.origin) navLinks.push(url.pathname + url.search);
            }
          }
          const internalLinks = [];
          for (const anchor of document.querySelectorAll('a[href]')) {
            const href = anchor.getAttribute('href') || '';
            if (!href || href.startsWith('#') || /^(mailto:|tel:|javascript:|data:)/i.test(href)) continue;
            const url = new URL(anchor.href, document.baseURI);
            if (url.origin === location.origin) internalLinks.push(url.pathname + url.search);
          }
          const mainText = clean(main ? (main.innerText || main.textContent) : '');
          return {
            title: clean(document.title),
            lang: document.documentElement.getAttribute('lang') || '',
            has_main: Boolean(main),
            text_length: mainText.length,
            section_count: sectionReports.length,
            substantive_sections: sectionReports.filter((item) => item.substantive).length,
            sections: sectionReports,
            nav_count: navs.length,
            nav_links: [...new Set(navLinks)],
            internal_links: [...new Set(internalLinks)],
          };
        }"""
    )


def _merge_language_stats(items: list[Mapping[str, Any]]) -> dict[str, Any]:
    cjk = sum(int(item.get("cjk_chars", 0) or 0) for item in items)
    latin = sum(int(item.get("latin_letters", 0) or 0) for item in items)
    total = cjk + latin
    return {
        "lang": str(items[0].get("lang", "")) if items else "",
        "cjk_chars": cjk,
        "latin_letters": latin,
        "latin_share": round(latin / total, 3) if total else 0,
        "cjk_share": round(cjk / total, 3) if total else 0,
        "pages": len(items),
    }


def _probe_links(base_url: str, paths: set[str]) -> dict[str, dict[str, Any]]:
    """Fetch local routes without opening another browser context."""

    results: dict[str, dict[str, Any]] = {}
    for path in sorted(paths):
        target = urljoin(base_url, path.lstrip("/"))
        try:
            request = Request(target, method="GET", headers={"User-Agent": "ui-skill-audit/1"})
            with urlopen(request, timeout=10) as response:
                status = int(getattr(response, "status", 200))
            results[path] = {"status": status, "ok": status < 400, "url": target}
        except HTTPError as exc:
            results[path] = {"status": exc.code, "ok": exc.code < 400, "url": target}
        except (URLError, OSError, ValueError) as exc:
            results[path] = {"status": None, "ok": False, "url": target, "error": str(exc)}
    return results


def _python_engine(
    url: str,
    screenshot_dir: Path,
    expected_language: str = "",
    pages: list[dict[str, str]] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    from playwright.sync_api import sync_playwright

    audit_pages = pages or [{"id": "home", "path": "/", "title": "Home"}]
    viewport_reports: dict[str, Any] = {}
    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []
    names: list[dict[str, Any]] = []
    language_items: list[dict[str, Any]] = []
    route_statuses: dict[str, int | None] = {}

    with sync_playwright() as playwright:
        browser = _browser_launch(playwright)
        try:
            for name, viewport in DEFAULT_VIEWPORTS.items():
                context = browser.new_context(
                    viewport=viewport,
                    device_scale_factor=1,
                    reduced_motion="no-preference",
                )
                page_reports: dict[str, Any] = {}
                page_order: list[str] = []
                for index, page_spec in enumerate(audit_pages):
                    page_id = page_spec["id"]
                    route = page_spec["path"]
                    target = urljoin(url, route.lstrip("/")) if route != "/" else url
                    page = context.new_page()
                    page.on(
                        "console",
                        lambda message: console_errors.append(f"{message.type}: {message.text}")
                        if message.type == "error"
                        else None,
                    )
                    page.on("pageerror", lambda error: page_errors.append(str(error)))
                    page.on(
                        "requestfailed",
                        lambda request: failed_requests.append(
                            f"{request.method} {request.url}: {request.failure or 'failed'}"
                        )
                        if not urlparse(request.url).path.endswith("/favicon.ico")
                        else None,
                    )
                    response = page.goto(target, wait_until="load")
                    page.wait_for_timeout(150)
                    status = response.status if response is not None else None
                    route_statuses[route] = status
                    if status is None or status >= 400:
                        page_errors.append(
                            f"navigation status for {route}: {status if status is not None else 'none'}"
                        )
                    structure = _page_structure(page)
                    language = _language_stats(page)
                    if name == "desktop":
                        language_items.append(language)
                    overflow = _viewport_checks(page)
                    interactive = _interactive_names(page)
                    if name == "desktop":
                        names.extend(interactive)
                    stem = _shot_stem(page_spec, index)
                    screenshot = screenshot_dir / f"{stem}-{name}.png"
                    page.screenshot(path=str(screenshot), full_page=True)
                    page_reports[page_id] = {
                        "id": page_id,
                        "path": route,
                        "spec_title": page_spec.get("title", ""),
                        "status": status,
                        "viewport": viewport,
                        "overflow": overflow,
                        "interactive": interactive,
                        "screenshot": str(screenshot),
                        **structure,
                    }
                    page_order.append(page_id)
                    page.close()
                context.close()
                viewport_reports[name] = {
                    "viewport": viewport,
                    "pages": page_reports,
                    "page_order": page_order,
                    "overflow": {"pass": all(item["overflow"]["pass"] for item in page_reports.values())},
                    "interactive": [item for report in page_reports.values() for item in report["interactive"]],
                    "screenshot": str(screenshot_dir / f"home-{name}.png"),
                }

            # Probe every route and every unique local link discovered in the DOM.
            # Plain urllib is deliberate: an extra Playwright request context can
            # trip protocol-version mismatches in older Firefox bindings while the
            # audited site is served over local HTTP anyway.
            desktop_pages = viewport_reports.get("desktop", {}).get("pages", {})
            probe_paths = {_route_key(page_spec["path"]) for page_spec in audit_pages}
            for report in desktop_pages.values():
                probe_paths.update(_route_key(link) for link in report.get("internal_links", []))
            link_results = _probe_links(url, probe_paths)

            first_route = audit_pages[0]["path"]
            root_target = url if first_route == "/" else urljoin(url, first_route.lstrip("/"))
            context = browser.new_context(
                viewport=DEFAULT_VIEWPORTS["desktop"],
                reduced_motion="no-preference",
            )
            page = context.new_page()
            page.goto(root_target, wait_until="load")
            page.wait_for_timeout(100)
            keyboard = _keyboard_check(page)
            reduced = _reduced_motion_check(page)
            context.close()
        finally:
            browser.close()

    expected_routes = {_route_key(page_spec["path"]) for page_spec in audit_pages}
    page_coverage = all(
        report.get("status") is not None
        and int(report.get("status") or 0) < 400
        and report.get("has_main")
        for report in desktop_pages.values()
    ) and {key for key in expected_routes} <= {
        _route_key(report.get("path", "/")) for report in desktop_pages.values()
    }
    page_content_depth = all(
        int(report.get("substantive_sections", 0)) >= 4 and int(report.get("text_length", 0)) >= 700
        for report in desktop_pages.values()
    )
    nav_sets = {
        page_id: {_route_key(link) for link in report.get("nav_links", [])}
        for page_id, report in desktop_pages.items()
    }
    shared_navigation = bool(desktop_pages) and all(
        int(report.get("nav_count", 0)) >= 1 and len(nav_sets.get(page_id, set())) >= 3
        for page_id, report in desktop_pages.items()
    ) and all(expected_routes <= links for links in nav_sets.values())
    no_broken_links = bool(link_results) and all(item.get("ok") for item in link_results.values())
    language = _merge_language_stats(language_items)

    checks = {
        "build": True,
        "no_horizontal_overflow": all(item["overflow"]["pass"] for item in viewport_reports.values()),
        "interactive_names": bool(names) and all(item.get("name") for item in names),
        "keyboard_focus": keyboard.get("pass", False),
        "reduced_motion": reduced.get("pass", False),
        "language_lock": language_lock_pass(language, expected_language),
        "language_details": language,
        "keyboard": keyboard,
        "reduced_motion_details": reduced,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
        "page_coverage": page_coverage,
        "page_content_depth": page_content_depth,
        "shared_navigation": shared_navigation,
        "no_broken_links": no_broken_links,
        "route_statuses": route_statuses,
        "link_results": link_results,
    }
    checks["runtime_clean"] = not (console_errors or page_errors or failed_requests)
    return viewport_reports, checks

def _node_path_roots() -> list[Path]:
    roots: list[Path] = []
    env_path = os.environ.get("NODE_PATH", "")
    roots.extend(Path(item) for item in env_path.split(os.pathsep) if item)
    roots.append(Path.cwd() / "node_modules")
    for base in (
        Path.home() / ".cache" / "codex-runtimes",
        Path.home() / ".codex" / "runtimes",
    ):
        roots.extend(base.glob("*/dependencies/node/node_modules"))
    return [root for root in roots if (root / "playwright").exists()]


def _node_engine(
    url: str,
    screenshot_dir: Path,
    expected_language: str = "",
    pages: list[dict[str, str]] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node is not available for the Playwright fallback")
    script = Path(__file__).resolve().with_name("audit_site.js")
    if not script.exists():
        raise RuntimeError(f"fallback audit script missing: {script}")
    raw_path = screenshot_dir / "raw-audit.json"
    env = os.environ.copy()
    roots = _node_path_roots()
    if roots:
        env["NODE_PATH"] = os.pathsep.join(str(root) for root in [*roots, *(env.get("NODE_PATH", "").split(os.pathsep) if env.get("NODE_PATH") else [])])
    command = [
        node,
        str(script),
        "--url",
        url,
        "--screenshots",
        str(screenshot_dir),
        "--out",
        str(raw_path),
        "--lang",
        expected_language,
        "--pages",
        json.dumps(pages or [], ensure_ascii=False),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180, env=env)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "unknown Node audit failure").strip()
        raise RuntimeError(detail)
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    raw_path.unlink(missing_ok=True)
    return raw["viewports"], raw["checks"]


def _site_scale_contract(spec: Mapping[str, Any], pages: list[Mapping[str, Any]]) -> dict[str, Any]:
    site_map = spec.get("site_map") if isinstance(spec.get("site_map"), Mapping) else {}
    raw_scale = str(site_map.get("scale") or "standard").strip().lower()
    scale = raw_scale if raw_scale in {"standard", "compact"} else raw_scale
    evidence = str(site_map.get("compact_evidence") or "").strip()
    count = len(pages)
    if scale == "standard":
        passed = 6 <= count <= 8
        expected = "6-8 routes"
    elif scale == "compact":
        passed = 4 <= count <= 5 and bool(evidence)
        expected = "4-5 routes with explicit compact evidence"
    else:
        passed = False
        expected = "standard or compact"
    return {
        "pass": passed,
        "scale": scale,
        "route_count": count,
        "expected": expected,
        "compact_evidence": evidence,
    }


def _route_diversity_contract(pages: list[Mapping[str, Any]]) -> bool:
    roles = {
        str(page.get("role") or "").strip().casefold()
        for page in pages
        if str(page.get("role") or "").strip()
    }
    purposes = [
        re.sub(r"[^0-9A-Za-z\u3400-\u9fff]+", "", str(page.get("purpose") or "").casefold())
        for page in pages
        if str(page.get("purpose") or "").strip()
    ]
    return len(roles) >= 4 and len(purposes) == len(set(purposes))


def _result_for_criterion(criterion: Mapping[str, Any], checks: Mapping[str, Any]) -> tuple[str, str]:
    auto = str(criterion.get("auto_check", "manual")).strip()
    if auto == "manual":
        return "manual", "需要人工审阅"
    if auto == "visual_review":
        return "manual", "已生成截图，等待视觉审阅"
    if auto == "no_horizontal_overflow":
        return ("pass" if checks.get("no_horizontal_overflow") else "fail", "两种视口均无横向溢出")
    if auto == "keyboard_focus":
        return ("pass" if checks.get("keyboard_focus") else "fail", "Tab 焦点检查")
    if auto == "reduced_motion":
        return ("pass" if checks.get("reduced_motion") else "fail", "prefers-reduced-motion 检查")
    if auto == "language_lock":
        return ("pass" if checks.get("language_lock") else "fail", "界面语言与可见文案脚本比例检查")
    if auto == "language_intent":
        return ("pass" if checks.get("language_intent", True) else "fail", "界面语言与用户原话的语言意图检查")
    if auto == "interactive_names":
        return ("pass" if checks.get("interactive_names") else "fail", "交互控件可访问名称检查")
    if auto == "build":
        return ("pass" if checks.get("build") else "fail", "存在静态入口或构建产物")
    if auto == "runtime_clean":
        return (
            "pass" if checks.get("runtime_clean") else "fail",
            "无控制台错误、页面错误或失败资源",
        )
    if auto == "page_coverage":
        return (
            "pass" if checks.get("page_coverage") else "fail",
            "所有约定路由均可直接访问并包含 main 内容",
        )
    if auto == "page_content_depth":
        return (
            "pass" if checks.get("page_content_depth") else "fail",
            "每页至少四个有标题和正文深度的实质 section",
        )
    if auto == "shared_navigation":
        return (
            "pass" if checks.get("shared_navigation") else "fail",
            "共享导航覆盖全部页面且每页都有主导航",
        )
    if auto == "route_scale":
        return (
            "pass" if checks.get("route_scale") else "fail",
            "标准构建 6–8 个真实路由；精简构建至少 4 个且有明确用户证据",
        )
    if auto == "route_diversity":
        return (
            "pass" if checks.get("route_diversity") else "fail",
            "页面角色与目的具有可辨认差异",
        )
    if auto == "no_broken_links":
        return (
            "pass" if checks.get("no_broken_links") else "fail",
            "所有页面和发现的内部链接均返回成功状态",
        )
    return "manual", f"未识别的自动检查：{auto}"


def audit_site(
    site_dir: str | Path,
    spec: Mapping[str, Any],
    out: str | Path,
    screenshots: str | Path,
) -> dict[str, Any]:
    """Audit a generated site and write screenshots plus a JSON report."""

    site_path = Path(site_dir).resolve()
    if not (site_path / "index.html").exists():
        raise FileNotFoundError(f"index.html not found in {site_path}")

    out_path = Path(out)
    shot_path = Path(screenshots)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shot_path.mkdir(parents=True, exist_ok=True)
    port = _free_port()
    expected_language = str(spec.get("project", {}).get("language", "") if isinstance(spec.get("project"), dict) else "")
    brief = spec.get("brief") if isinstance(spec.get("brief"), dict) else {}
    request_text = str(brief.get("request", "") or "")
    language_evidence = str(
        spec.get("project", {}).get("language_evidence", "")
        if isinstance(spec.get("project"), dict)
        else ""
    )
    audit_pages = _audit_pages(spec)

    engine = "python"
    with _serve(site_path, port) as url:
        try:
            viewport_reports, checks = _python_engine(
                url, shot_path, expected_language, audit_pages
            )
        except Exception as python_error:
            try:
                viewport_reports, checks = _node_engine(
                    url, shot_path, expected_language, audit_pages
                )
                engine = "node-fallback"
            except Exception as node_error:
                raise RuntimeError(
                    "Browser audit failed with Python Playwright and Node fallback. "
                    f"Python: {python_error} | Node: {node_error}"
                ) from node_error

    checks["language_intent"] = language_intent_pass(
        checks.get("language_details", {}),
        expected_language,
        request_text,
        language_evidence,
    )
    checks["language_intent_details"] = {
        "expected": expected_language,
        "request": request_text,
        "language_evidence": language_evidence,
        "pass": checks["language_intent"],
    }
    checks["multipage_contract"] = isinstance(spec.get("pages"), list) and bool(spec.get("pages"))
    checks["site_scale"] = _site_scale_contract(spec, audit_pages)
    checks["route_scale"] = bool(checks["site_scale"]["pass"])
    checks["route_diversity"] = _route_diversity_contract(audit_pages)

    root_page = next((page for page in audit_pages if page["path"] == "/"), audit_pages[0])
    root_index = audit_pages.index(root_page)
    root_stem = _shot_stem(root_page, root_index)
    for name in DEFAULT_VIEWPORTS:
        route_shot = shot_path / f"{root_stem}-{name}.png"
        if not route_shot.exists():
            raise RuntimeError(f"audit did not produce {route_shot}")
        compatibility_shot = shot_path / f"{name}.png"
        if route_shot != compatibility_shot:
            shutil.copyfile(route_shot, compatibility_shot)

    page_summaries = []
    page_screenshots: dict[str, dict[str, str]] = {}
    for index, page in enumerate(audit_pages):
        page_id = page["id"]
        stem = _shot_stem(page, index)
        shots = {
            viewport: str(shot_path / f"{stem}-{viewport}.png")
            for viewport in DEFAULT_VIEWPORTS
        }
        page_screenshots[page_id] = shots
        desktop = viewport_reports.get("desktop", {}).get("pages", {}).get(page_id, {})
        mobile = viewport_reports.get("mobile", {}).get("pages", {}).get(page_id, {})
        page_summaries.append(
            {
                "id": page_id,
                "path": page["path"],
                "title": page.get("title", ""),
                "document_title": desktop.get("title", ""),
                "status": desktop.get("status"),
                "section_count": desktop.get("section_count", 0),
                "substantive_sections": desktop.get("substantive_sections", 0),
                "text_length": desktop.get("text_length", 0),
                "nav_link_count": len(desktop.get("nav_links", [])),
                "internal_link_count": len(desktop.get("internal_links", [])),
                "desktop_overflow": not desktop.get("overflow", {}).get("pass", False),
                "mobile_overflow": not mobile.get("overflow", {}).get("pass", False),
                "screenshots": shots,
            }
        )

    criteria_report = []
    for criterion in spec.get("acceptance_criteria", []):
        if not isinstance(criterion, Mapping):
            continue
        result, note = _result_for_criterion(criterion, checks)
        criteria_report.append({**dict(criterion), "result": result, "note": note})

    passed = sum(1 for item in criteria_report if item["result"] == "pass")
    failed = sum(1 for item in criteria_report if item["result"] == "fail")
    manual = sum(1 for item in criteria_report if item["result"] == "manual")
    report = {
        "site": str(site_path),
        "engine": engine,
        "viewports": viewport_reports,
        "checks": checks,
        "acceptance_criteria": criteria_report,
        "pages": page_summaries,
        "screenshots": {
            **{name: str(shot_path / f"{name}.png") for name in DEFAULT_VIEWPORTS},
            "routes": page_screenshots,
        },
        "summary": {
            "total": len(criteria_report),
            "passed": passed,
            "failed": failed,
            "manual": manual,
        },
    }
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def audit_passed(report: Mapping[str, Any]) -> bool:
    """Return whether automated verification is clean.

    Acceptance criteria marked ``manual`` are intentionally not converted into
    a pass here.  The caller must inspect screenshots and record that decision
    separately.
    """

    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    checks = report.get("checks") if isinstance(report.get("checks"), dict) else {}
    passed = (
        summary.get("failed", 1) == 0
        and bool(checks.get("runtime_clean"))
        and bool(checks.get("language_intent", True))
    )
    if checks.get("multipage_contract"):
        passed = passed and all(bool(checks.get(key)) for key in MULTIPAGE_CHECKS)
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a browser audit for a generated site.")
    parser.add_argument("--site", required=True)
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", default="verification/report.json")
    parser.add_argument("--screenshots", default="verification/screenshots")
    args = parser.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    report = audit_site(args.site, spec, args.out, args.screenshots)
    print(json.dumps({"engine": report["engine"], **report["summary"]}, ensure_ascii=False))
    return 0 if audit_passed(report) else 1


if __name__ == "__main__":
    raise SystemExit(main())
