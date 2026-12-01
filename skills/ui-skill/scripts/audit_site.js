#!/usr/bin/env node
'use strict';

/*
 * Playwright fallback audit engine.  The Python entrypoint prefers its native
 * Playwright binding and uses this file only when the local Python binding and
 * cached browser revisions are incompatible.  Both engines emit the same
 * intermediate report shape and crawl every DesignSpec route.
 */

const fs = require('fs');
const path = require('path');

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i += 1) {
    if (argv[i].startsWith('--')) {
      args[argv[i].slice(2)] = argv[i + 1];
      i += 1;
    }
  }
  return args;
}

function existingFirefox() {
  const home = process.env.HOME || process.env.USERPROFILE || '';
  const roots = [
    path.join(home, 'Library', 'Caches', 'ms-playwright'),
    path.join(home, '.cache', 'ms-playwright'),
  ];
  const candidates = [];
  for (const root of roots) {
    if (!fs.existsSync(root)) continue;
    for (const entry of fs.readdirSync(root)) {
      if (!entry.startsWith('firefox-')) continue;
      const mac = path.join(root, entry, 'firefox', 'Nightly.app', 'Contents', 'MacOS', 'firefox');
      const linux = path.join(root, entry, 'firefox', 'firefox');
      if (fs.existsSync(mac)) candidates.push(mac);
      if (fs.existsSync(linux)) candidates.push(linux);
    }
  }
  candidates.sort();
  return candidates.length ? candidates[candidates.length - 1] : null;
}

async function launchBrowser(playwright) {
  const errors = [];
  const attempts = [{}];
  const fallback = existingFirefox();
  if (fallback) attempts.push({ executablePath: fallback });
  for (const options of attempts) {
    try {
      return await playwright.firefox.launch({ headless: true, ...options });
    } catch (error) {
      errors.push(`firefox ${JSON.stringify(options)}: ${error.message}`);
    }
  }
  try {
    return await playwright.webkit.launch({ headless: true });
  } catch (error) {
    errors.push(`webkit: ${error.message}`);
  }
  throw new Error(`No Playwright browser available: ${errors.join(' | ')}`);
}

function routeKey(value) {
  let pathname;
  try {
    pathname = new URL(value, 'http://audit.local').pathname || '/';
  } catch (_error) {
    pathname = '/';
  }
  pathname = pathname.replace(/\/index\.html$/, '/');
  if (!pathname.startsWith('/')) pathname = `/${pathname}`;
  const last = pathname.replace(/\/+$/, '').split('/').pop() || '';
  if (pathname !== '/' && !last.includes('.') && !pathname.endsWith('/')) pathname += '/';
  return pathname;
}

function shotStem(pageSpec, index) {
  if (pageSpec.path === '/') return 'home';
  const raw = String(pageSpec.id || pageSpec.path || `page-${index + 1}`);
  const slug = raw.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  return slug || `page-${index + 1}`;
}

async function interactiveNames(page) {
  return page.evaluate(() => {
    const selector = `button, a[href], input:not([type='hidden']), select, textarea,
      [role='button'], [role='link'], [role='checkbox'], [role='tab'],
      [tabindex]:not([tabindex='-1'])`;
    const text = (el) => (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
    const labelledBy = (el) => {
      const ids = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean);
      return ids.map((id) => {
        const node = document.getElementById(id);
        return node ? text(node) : '';
      }).join(' ').trim();
    };
    return [...document.querySelectorAll(selector)].filter((el) => {
      const style = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    }).map((el) => {
      const name = (
        el.getAttribute('aria-label') ||
        labelledBy(el) ||
        (el.labels && [...el.labels].map(text).join(' ')) ||
        el.getAttribute('alt') ||
        text(el) ||
        el.getAttribute('title') ||
        el.getAttribute('placeholder') ||
        ''
      ).replace(/\s+/g, ' ').trim();
      return {
        tag: el.tagName.toLowerCase(),
        role: el.getAttribute('role') || '',
        name,
        html: el.outerHTML.slice(0, 220),
      };
    });
  });
}

async function keyboardCheck(page) {
  const total = await page.evaluate(() => {
    const selector = `button, a[href], input:not([type='hidden']), select, textarea,
      [role='button'], [role='link'], [role='checkbox'], [role='tab'],
      [tabindex]:not([tabindex='-1'])`;
    return [...document.querySelectorAll(selector)].filter((el) => {
      const style = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    }).length;
  });
  const reached = [];
  const attempts = Math.min(24, Math.max(1, total));
  for (let i = 0; i < attempts; i += 1) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body || el === document.documentElement) return null;
      const style = getComputedStyle(el);
      const focusVisible =
        (style.outlineStyle !== 'none' && style.outlineWidth !== '0px') ||
        style.boxShadow !== 'none' ||
        el.matches(':focus-visible');
      return {
        tag: el.tagName.toLowerCase(),
        name: (el.getAttribute('aria-label') || el.innerText || el.textContent || '').trim().slice(0, 120),
        focusVisible: Boolean(focusVisible),
      };
    });
    if (info && !reached.some((item) => JSON.stringify(item) === JSON.stringify(info))) reached.push(info);
  }
  return {
    total_interactive: total,
    reached,
    pass: reached.length > 0 && reached.every((item) => item.focusVisible),
  };
}

async function reducedMotionCheck(page) {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.waitForTimeout(50);
  const result = await page.evaluate(() => {
    const offenders = [];
    for (const el of document.querySelectorAll('*')) {
      const style = getComputedStyle(el);
      const animation = parseFloat(style.animationDuration || '0');
      const transition = parseFloat(style.transitionDuration || '0');
      if ((animation > 0 || transition > 0) && el.getBoundingClientRect().width > 0) {
        offenders.push(`${el.tagName.toLowerCase()}:${String(el.className || '').slice(0, 80)}`);
      }
    }
    return { active_animations: offenders.slice(0, 20), count: offenders.length };
  });
  return { pass: result.count === 0, ...result };
}

async function viewportChecks(page) {
  const sizes = await page.evaluate(() => ({
    innerWidth: window.innerWidth,
    documentWidth: document.documentElement.scrollWidth,
    bodyWidth: document.body ? document.body.scrollWidth : 0,
  }));
  const width = Math.max(sizes.documentWidth, sizes.bodyWidth);
  return { pass: width <= sizes.innerWidth + 1, inner_width: sizes.innerWidth, content_width: width };
}

async function languageStats(page) {
  return page.evaluate(() => {
    const text = document.body ? document.body.innerText : '';
    const cjk = (text.match(/[\u3400-\u9fff]/g) || []).length;
    const latin = (text.match(/[A-Za-z]/g) || []).length;
    const total = cjk + latin;
    return {
      lang: (document.documentElement.getAttribute('lang') || '').trim(),
      cjk_chars: cjk,
      latin_letters: latin,
      latin_share: total ? Number((latin / total).toFixed(3)) : 0,
      cjk_share: total ? Number((cjk / total).toFixed(3)) : 0,
    };
  });
}

async function pageStructure(page) {
  return page.evaluate(() => {
    const clean = (value) => String(value || '').replace(/\s+/g, ' ').trim();
    const visible = (el) => {
      const style = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0;
    };
    const main = document.querySelector('main');
    const sections = main ? [...main.querySelectorAll('section, [data-page-section]')] : [];
    const sectionReports = sections.map((section, index) => {
      const text = clean(section.innerText || section.textContent);
      const heading = section.querySelector('h1, h2, h3, h4, [role="heading"]');
      const items = section.querySelectorAll('li, article, tr, [data-item], figure, blockquote').length;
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
  });
}

function mergeLanguageStats(items) {
  const cjk = items.reduce((sum, item) => sum + Number(item.cjk_chars || 0), 0);
  const latin = items.reduce((sum, item) => sum + Number(item.latin_letters || 0), 0);
  const total = cjk + latin;
  return {
    lang: items.length ? String(items[0].lang || '') : '',
    cjk_chars: cjk,
    latin_letters: latin,
    latin_share: total ? Number((latin / total).toFixed(3)) : 0,
    cjk_share: total ? Number((cjk / total).toFixed(3)) : 0,
    pages: items.length,
  };
}

function languageLockPass(stats, expected) {
  const want = String(expected || '').trim().toLowerCase();
  const lang = String(stats.lang || '').toLowerCase();
  if (!want) return false;
  if (want.includes('+')) return stats.cjk_chars >= 40 && stats.latin_letters >= 40;
  const primary = want.split('-')[0];
  if (!lang.startsWith(primary)) return false;
  if (primary === 'zh') return stats.cjk_chars >= 80 && stats.latin_share <= 0.35;
  if (primary === 'en') return stats.latin_letters >= 60 && stats.cjk_share <= 0.10;
  return true;
}

function targetFor(base, route) {
  return new URL(route.startsWith('/') ? route.slice(1) : route, base).href;
}

async function probeLinks(base, paths) {
  const results = {};
  for (const route of [...paths].sort()) {
    const target = targetFor(base, route);
    try {
      const response = await fetch(target, { redirect: 'follow' });
      results[route] = { status: response.status, ok: response.status < 400, url: target };
    } catch (error) {
      results[route] = { status: null, ok: false, url: target, error: String(error) };
    }
  }
  return results;
}

async function main() {
  const args = parseArgs(process.argv);
  if (!args.url || !args.screenshots || !args.out) {
    throw new Error('usage: audit_site.js --url URL --screenshots DIR --out FILE [--lang LANG] [--pages JSON]');
  }
  const { firefox, webkit } = require('playwright');
  const playwright = { firefox, webkit };
  const screenshotDir = path.resolve(args.screenshots);
  fs.mkdirSync(screenshotDir, { recursive: true });

  let pages = [];
  try {
    pages = args.pages ? JSON.parse(args.pages) : [];
  } catch (error) {
    throw new Error(`invalid --pages JSON: ${error.message}`);
  }
  if (!Array.isArray(pages) || !pages.length) pages = [{ id: 'home', path: '/', title: 'Home' }];

  const viewports = {
    desktop: { width: 1440, height: 900 },
    mobile: { width: 390, height: 844 },
  };
  const viewportReports = {};
  const consoleErrors = [];
  const pageErrors = [];
  const failedRequests = [];
  const languageItems = [];
  const routeStatuses = {};
  let names = [];

  const browser = await launchBrowser(playwright);
  try {
    for (const [name, viewport] of Object.entries(viewports)) {
      const context = await browser.newContext({ viewport, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
      const pageReports = {};
      const pageOrder = [];
      let homeScreenshot = '';
      for (let index = 0; index < pages.length; index += 1) {
        const pageSpec = pages[index];
        const target = targetFor(args.url, pageSpec.path || '/');
        const page = await context.newPage();
        page.on('console', (message) => {
          if (message.type() === 'error') consoleErrors.push(`${message.type()}: ${message.text()}`);
        });
        page.on('pageerror', (error) => pageErrors.push(String(error)));
        page.on('requestfailed', (request) => {
          if (!new URL(request.url()).pathname.endsWith('/favicon.ico')) {
            failedRequests.push(`${request.method()} ${request.url()}: ${(request.failure() || {}).errorText || 'failed'}`);
          }
        });
        let response = null;
        try {
          response = await page.goto(target, { waitUntil: 'load' });
        } catch (error) {
          pageErrors.push(`navigation failed for ${pageSpec.path}: ${error.message}`);
        }
        await page.waitForTimeout(150);
        const status = response ? response.status() : null;
        routeStatuses[pageSpec.path] = status;
        if (status === null || status >= 400) {
          pageErrors.push(`navigation status for ${pageSpec.path}: ${status === null ? 'none' : status}`);
        }
        const structure = await pageStructure(page);
        const overflow = await viewportChecks(page);
        const interactive = await interactiveNames(page);
        if (name === 'desktop') {
          names = names.concat(interactive);
          languageItems.push(await languageStats(page));
        }
        const stem = shotStem(pageSpec, index);
        const screenshot = path.join(screenshotDir, `${stem}-${name}.png`);
        await page.screenshot({ path: screenshot, fullPage: true });
        if (pageSpec.path === '/') homeScreenshot = screenshot;
        pageReports[pageSpec.id || `page-${index + 1}`] = {
          id: pageSpec.id || `page-${index + 1}`,
          path: pageSpec.path || '/',
          spec_title: pageSpec.title || '',
          status,
          viewport,
          overflow,
          interactive,
          screenshot,
          ...structure,
        };
        pageOrder.push(pageSpec.id || `page-${index + 1}`);
        await page.close();
      }
      if (!homeScreenshot) homeScreenshot = path.join(screenshotDir, `home-${name}.png`);
      viewportReports[name] = {
        viewport,
        pages: pageReports,
        page_order: pageOrder,
        overflow: { pass: Object.values(pageReports).every((item) => item.overflow.pass) },
        interactive: Object.values(pageReports).flatMap((item) => item.interactive),
        screenshot: homeScreenshot,
      };
      await context.close();
    }

    const desktopPages = (viewportReports.desktop && viewportReports.desktop.pages) || {};
    const probePaths = new Set(pages.map((item) => routeKey(item.path || '/')));
    for (const report of Object.values(desktopPages)) {
      for (const link of report.internal_links || []) probePaths.add(routeKey(link));
    }
    const linkResults = await probeLinks(args.url, probePaths);

    const context = await browser.newContext({ viewport: viewports.desktop, reducedMotion: 'no-preference' });
    const first = pages[0];
    const page = await context.newPage();
    await page.goto(targetFor(args.url, first.path || '/'), { waitUntil: 'load' });
    await page.waitForTimeout(100);
    const keyboard = await keyboardCheck(page);
    const reduced = await reducedMotionCheck(page);
    await context.close();

    const language = mergeLanguageStats(languageItems);
    const expectedRoutes = new Set(pages.map((item) => routeKey(item.path || '/')));
    const expectedList = [...expectedRoutes];
    const pageCoverage =
      Object.values(desktopPages).length > 0 &&
      Object.values(desktopPages).every((report) => report.status !== null && report.status < 400 && report.has_main) &&
      expectedList.every((route) => Object.values(desktopPages).some((report) => routeKey(report.path) === route));
    const pageContentDepth = Object.values(desktopPages).length > 0 &&
      Object.values(desktopPages).every((report) => report.substantive_sections >= 4 && report.text_length >= 700);
    const navSets = Object.fromEntries(
      Object.entries(desktopPages).map(([id, report]) => [id, new Set((report.nav_links || []).map(routeKey))])
    );
    const sharedNavigation =
      Object.keys(desktopPages).length > 0 &&
      Object.values(desktopPages).every((report) => report.nav_count >= 1 && (report.nav_links || []).length >= 3) &&
      Object.values(navSets).every((links) => expectedList.every((route) => links.has(route)));
    const noBrokenLinks = Object.keys(linkResults).length > 0 && Object.values(linkResults).every((item) => item.ok);

    const checks = {
      build: true,
      no_horizontal_overflow: Object.values(viewportReports).every((report) => report.overflow.pass),
      interactive_names: names.length > 0 && names.every((item) => item.name),
      keyboard_focus: keyboard.pass,
      reduced_motion: reduced.pass,
      language_lock: languageLockPass(language, args.lang || ''),
      language_details: language,
      keyboard,
      reduced_motion_details: reduced,
      console_errors: consoleErrors,
      page_errors: pageErrors,
      failed_requests: failedRequests,
      page_coverage: pageCoverage,
      page_content_depth: pageContentDepth,
      shared_navigation: sharedNavigation,
      no_broken_links: noBrokenLinks,
      route_statuses: routeStatuses,
      link_results: linkResults,
    };
    checks.runtime_clean = !(consoleErrors.length || pageErrors.length || failedRequests.length);
    fs.writeFileSync(path.resolve(args.out), JSON.stringify({ viewports: viewportReports, checks }, null, 2) + '\n');
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error.stack || String(error));
  process.exit(1);
});
