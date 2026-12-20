#!/usr/bin/env python3
"""DOM geometry, responsive grid, console, and badge assertions for OAW Projects Hub."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from selenium import webdriver
from selenium.webdriver.common.by import By

EXPECTED_CARD_TITLES = [
    "Antigravity Nexus",
    "Quiet User Interface Skills",
    "Advanced Network Utils w/ MCP",
    "Gmail Management Skill for Gemini",
]


def assert_layout_clean(driver: webdriver.Chrome, label: str) -> None:
    """Verify zero horizontal overflow, 46px masthead, and bounded popovers."""
    res = driver.execute_script(
        r"""
        const vw = window.innerWidth, vh = window.innerHeight;
        const overflow = Math.round(document.documentElement.scrollWidth) - vw;
        const mast = document.querySelector('.oaw-topbar');
        const mastH = mast ? Math.round(mast.getBoundingClientRect().height) : 0;
        const openPops = [...document.querySelectorAll('[popover]')].filter((p) => {
          try { return p.matches(':popover-open'); } catch { return false; }
        });
        const popBounds = openPops.map((p) => {
          const r = p.getBoundingClientRect();
          return { id: p.id, left: r.left, right: r.right, top: r.top, bottom: r.bottom, vw, vh };
        });
        return { overflow, mastH, openCount: openPops.length, popBounds };
        """
    )
    assert res["overflow"] <= 0, f"[{label}] Horizontal overflow detected: {res['overflow']}px"
    assert res["mastH"] == 46, f"[{label}] Masthead height expected 46px, got {res['mastH']}px"
    assert res["openCount"] <= 1, f"[{label}] Multiple popovers open simultaneously: {res['openCount']}"
    for pb in res["popBounds"]:
        assert pb["left"] >= 0 and pb["right"] <= pb["vw"] + 0.5, f"[{label}] Popover #{pb['id']} clipped horizontally: {pb}"
        assert pb["top"] >= 0 and pb["bottom"] <= pb["vh"] + 0.5, f"[{label}] Popover #{pb['id']} clipped vertically: {pb}"


def assert_no_severe_console(
    driver: webdriver.Chrome,
    label: str,
    allow_404: bool = False,
    allowed_404_paths: tuple[str, ...] | list[str] = (),
) -> None:
    """Assert no SEVERE browser console messages exist (optionally allowing expected 404 routes)."""
    bad = []
    for entry in driver.get_log("browser"):
        if str(entry.get("level", "")).upper() != "SEVERE":
            continue
        msg = str(entry.get("message", ""))
        is_404 = "404 (File not found)" in msg or "404 (Not Found)" in msg
        if is_404 and allow_404 and "/missing/subpath/check" in msg:
            continue
        if is_404 and allowed_404_paths and any(path in msg for path in allowed_404_paths):
            continue
        bad.append(msg)
    assert not bad, f"[{label}] SEVERE console errors: {bad}"


def assert_canonical_links(driver: webdriver.Chrome, label: str, is_404: bool = False) -> None:
    """Verify canonical OAW links in pillar popover, footer, and 404 recovery actions."""
    res = driver.execute_script(
        """
        const is404 = arguments[0];
        const q = (sel) => document.querySelector(sel);
        const pHome = q('#pillarPopover a[href="https://oaworkbench.org/"]');
        const pLearn = q('#pillarPopover a[href="https://learn.oaworkbench.org/"]');
        const pResearch = q('#pillarPopover a[href="https://research.oaworkbench.org/"]');
        return {
          legacyCount: document.querySelectorAll('a[href*="www.oaworkbench.org"]').length,
          pillarHomeOk: Boolean(pHome && pHome.textContent.includes('Home')),
          pillarLearnOk: Boolean(pLearn && pLearn.textContent.includes('Learn')),
          pillarResearchOk: Boolean(pResearch && pResearch.textContent.includes('Research')),
          footerHomeOk: Boolean(q('footer .oaw-footer-links a[href="https://oaworkbench.org/"]')),
          footerLearnOk: Boolean(q('footer .oaw-footer-links a[href="https://learn.oaworkbench.org/"]')),
          footerResearchOk: Boolean(q('footer .oaw-footer-links a[href="https://research.oaworkbench.org/"]')),
          notFoundHomeOk: !is404 || Boolean(q('.not-found-actions a[href="https://oaworkbench.org/"]')),
        };
        """,
        is_404,
    )
    assert res["legacyCount"] == 0, f"[{label}] Legacy www.oaworkbench.org links found: {res['legacyCount']}"
    for key in (
        "pillarHomeOk", "pillarLearnOk", "pillarResearchOk",
        "footerHomeOk", "footerLearnOk", "footerResearchOk", "notFoundHomeOk",
    ):
        assert res[key], f"[{label}] Canonical link check failed ({key}): {res}"


def _collect_explore_grid_metrics(driver: webdriver.Chrome) -> dict[str, Any]:
    return driver.execute_script(
        r"""
        const path = window.location.pathname || '/';
        if (path !== '/' && path !== '/index.html') return { skip: true };
        const grid = document.querySelector('.explore-projects-grid');
        if (!grid) return { skip: false, missingGrid: true };
        const vis = (el) => {
          if (!el) return false;
          const cs = getComputedStyle(el), r = el.getBoundingClientRect();
          return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0;
        };
        const box = (el) => {
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return {
            left: r.left, right: r.right, top: r.top, bottom: r.bottom,
            width: r.width, height: r.height,
            scrollWidth: el.scrollWidth, clientWidth: el.clientWidth,
            text: (el.textContent || '').trim(),
          };
        };
        const countDescLines = (el) => {
          if (!el) return 0;
          const range = document.createRange();
          range.selectNodeContents(el);
          const tops = new Set();
          for (const rect of range.getClientRects()) {
            if (rect.width > 0 && rect.height > 0) tops.add(Math.round(rect.top));
          }
          return tops.size;
        };
        const cards = [...grid.querySelectorAll('.project-hub-card')].filter(vis).map((c) => {
          const cr = box(c);
          const descEl = c.querySelector('.project-hub-desc');
          return {
            ...cr,
            gridTemplateRows: getComputedStyle(c).gridTemplateRows,
            cardTop: box(c.querySelector('.project-hub-card-top')),
            icon: box(c.querySelector('.subject-card-icon-wrap')),
            slug: box(c.querySelector('.cmd-slug')),
            title: box(c.querySelector('.project-hub-title')),
            desc: box(descEl),
            descLines: countDescLines(descEl),
            links: box(c.querySelector('.project-card-links')),
            btns: [...c.querySelectorAll('.project-card-links a.project-card-btn')].filter(vis).map(box),
          };
        });
        return { skip: false, gridWidth: grid.getBoundingClientRect().width, cards };
        """
    )


def _assert_card_buttons(card: dict[str, Any], vw: int, label: str, idx: int) -> None:
    btns = card["btns"]
    assert len(btns) == 4, f"[{label}] Card {idx} expected 4 visible buttons, got {len(btns)}"
    rows: dict[int, list[dict[str, Any]]] = {}
    for b in btns:
        rk = next((k for k in rows if abs(b["top"] - k) <= 1.5), round(b["top"]))
        rows.setdefault(rk, []).append(b)
    ordered = [sorted(rows[k], key=lambda item: item["left"]) for k in sorted(rows)]
    assert [len(r) for r in ordered] == [2, 2], f"[{label}] Card {idx} buttons not 2x2: {[len(r) for r in ordered]}"
    assert [b["text"] for b in ordered[0]] == ["Overview", "Demo"], f"[{label}] Card {idx} row 1 mismatch: {ordered[0]}"
    assert [b["text"] for b in ordered[1]] == ["Docs", "GitHub"], f"[{label}] Card {idx} row 2 mismatch: {ordered[1]}"
    max_h = 46 if vw <= 679 else 40
    for b in btns:
        assert b["right"] <= card["right"] + 0.5, f"[{label}] Card {idx} btn '{b['text']}' overflowed card right"
        assert b["scrollWidth"] <= b["clientWidth"] + 1, f"[{label}] Card {idx} btn '{b['text']}' text overflow"
        assert b["height"] <= max_h, f"[{label}] Card {idx} btn '{b['text']}' height {b['height']} > {max_h}"
        if vw <= 679:
            assert b["height"] >= 44, f"[{label}] Card {idx} btn '{b['text']}' height {b['height']} < 44"


def assert_explore_grid_and_buttons(driver: webdriver.Chrome, label: str, vw: int) -> None:
    """Verify homepage .explore-projects-grid 2x2 card layout, 4-track subgrid alignment, slug bounds, and 2x2 buttons."""
    data = _collect_explore_grid_metrics(driver)
    if data.get("skip"):
        return
    assert not data.get("missingGrid"), f"[{label}] Missing .explore-projects-grid on homepage"
    cards = data["cards"]
    assert len(cards) == 4, f"[{label}] Expected 4 visible .project-hub-card items, got {len(cards)}"
    titles = [c["title"]["text"] for c in cards if c["title"]]
    assert titles == EXPECTED_CARD_TITLES, f"[{label}] Unexpected card titles: {titles}"

    if vw >= 720:
        rows = ((cards[0], cards[1]), (cards[2], cards[3]))
        for r_idx, (left_c, right_c) in enumerate(rows):
            assert abs(right_c["top"] - left_c["top"]) <= 1.5, f"[{label}] Row {r_idx} top misaligned"
            assert abs(right_c["height"] - left_c["height"]) <= 2.5, f"[{label}] Row {r_idx} height mismatch"
            assert abs(right_c["width"] - left_c["width"]) <= 2.0, f"[{label}] Row {r_idx} width mismatch"
            assert left_c["right"] < right_c["left"], f"[{label}] Row {r_idx} cards overlap horizontally"
            for field, check_bottom in (("cardTop", True), ("title", False), ("desc", False), ("links", True)):
                assert left_c[field] is not None and right_c[field] is not None, f"[{label}] Row {r_idx} missing {field}"
                assert abs(right_c[field]["top"] - left_c[field]["top"]) <= 1.5, f"[{label}] Row {r_idx} {field} top misaligned"
                if check_bottom:
                    assert abs(right_c[field]["bottom"] - left_c[field]["bottom"]) <= 1.5, f"[{label}] Row {r_idx} {field} bottom misaligned"
            if vw >= 1400:
                assert left_c["descLines"] == right_c["descLines"] and 2 <= left_c["descLines"] <= 3, (
                    f"[{label}] Row {r_idx} descLines mismatch or out of range: {left_c['descLines']} vs {right_c['descLines']}"
                )
        for col_idx in range(2):
            top_c, bot_c = cards[col_idx], cards[col_idx + 2]
            assert abs(bot_c["left"] - top_c["left"]) <= 1.5, f"[{label}] Column {col_idx} left misaligned"
            assert bot_c["top"] >= top_c["bottom"] - 1, f"[{label}] Column {col_idx} rows overlap vertically"
        for idx, c in enumerate(cards):
            assert str(c.get("gridTemplateRows", "")).startswith("subgrid"), f"[{label}] Card {idx} subgrid inactive: {c.get('gridTemplateRows')}"
            icon, slug = c["icon"], c["slug"]
            assert icon and slug, f"[{label}] Card {idx} missing icon or .cmd-slug"
            assert slug["left"] >= icon["right"] + 4, f"[{label}] Card {idx} .cmd-slug too close to icon"
            assert slug["right"] <= c["right"] - 8, f"[{label}] Card {idx} .cmd-slug clipped right"
            assert slug["scrollWidth"] <= slug["clientWidth"] + 1, f"[{label}] Card {idx} .cmd-slug overflow"
            assert slug["height"] <= 32, f"[{label}] Card {idx} .cmd-slug wrapped (>32px): {slug['height']}"
    else:
        grid_w = data["gridWidth"]
        for i, c in enumerate(cards):
            assert abs(c["left"] - cards[0]["left"]) <= 1.5, f"[{label}] Mobile card {i} left misaligned"
            assert c["width"] >= grid_w * 0.95, f"[{label}] Mobile card {i} width {c['width']} < 95% of {grid_w}"
            if i > 0:
                assert c["top"] >= cards[i - 1]["bottom"] - 1, f"[{label}] Mobile card {i} overlaps previous card"

    for idx, c in enumerate(cards):
        _assert_card_buttons(c, vw, label, idx)


def _assert_preview_badge(badge: dict[str, Any] | None, pop_right: float, expected_text: str, label: str, name: str) -> None:
    assert badge and badge["visible"] and badge["text"] == expected_text, f"[{label}] Invalid {name} badge: {badge}"
    assert badge["height"] <= 26, f"[{label}] {name} badge wrapped (>26px): {badge['height']}"
    assert badge["scrollWidth"] <= badge["clientWidth"] + 1, f"[{label}] {name} badge overflow: {badge}"
    assert badge["right"] <= pop_right - 8, f"[{label}] {name} badge outside popover right bound: {badge} vs {pop_right}"


def assert_pillar_open_preview_badge(driver: webdriver.Chrome, label: str) -> None:
    """Open or verify #pillarPopover: Learn 'Open Preview', Projects 'Active', live Research 'Preview', 4 SVG wells."""
    if not driver.execute_script("return Boolean(document.getElementById('pillarPopover')?.matches(':popover-open'));"):
        driver.find_element(By.ID, "btnPillarSwitcher").click()
        time.sleep(0.2)
    res = driver.execute_script(
        r"""
        const pop = document.getElementById('pillarPopover');
        if (!pop || !pop.matches(':popover-open')) return { open: false };
        const badgeInfo = (el) => {
          if (!el) return null;
          const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
          return {
            visible: cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0,
            text: (el.textContent || '').trim(),
            height: r.height, right: r.right,
            scrollWidth: el.scrollWidth, clientWidth: el.clientWidth,
          };
        };
        const rows = [...pop.querySelectorAll('a.oaw-pop-row')];
        const svgWells = rows.filter((row) => {
          const svg = row.querySelector('.oaw-pop-icon-well svg');
          if (!svg) return false;
          const r = svg.getBoundingClientRect();
          return r.width > 0 && r.height > 0;
        }).length;
        const learnRow = pop.querySelector('a[href="https://learn.oaworkbench.org/"]');
        const projRow = rows.find((a) => (a.textContent || '').includes('Projects'));
        const resRow = pop.querySelector('a[href="https://research.oaworkbench.org/"]');
        return {
          open: true,
          popRight: pop.getBoundingClientRect().right,
          soonCount: pop.querySelectorAll('.oaw-pop-row.is-soon').length,
          disabledCount: pop.querySelectorAll('[aria-disabled="true"]').length,
          rowCount: rows.length,
          svgWells,
          resText: (resRow?.textContent || '').trim(),
          learnBadge: badgeInfo(learnRow?.querySelector('.oaw-pop-badge.oaw-pop-badge--preview')),
          projectsBadge: badgeInfo(projRow?.querySelector('.oaw-pop-badge')),
          researchBadge: badgeInfo(resRow?.querySelector('.oaw-pop-badge.oaw-pop-badge--preview')),
        };
        """
    )
    assert res["open"], f"[{label}] #pillarPopover is not open"
    assert res["soonCount"] == 0, f"[{label}] Unexpected .is-soon rows in #pillarPopover: {res['soonCount']}"
    assert res["disabledCount"] == 0, f"[{label}] Unexpected [aria-disabled='true'] in #pillarPopover: {res['disabledCount']}"
    assert res["rowCount"] == 4 and res["svgWells"] == 4, (
        f"[{label}] Expected 4 pillar rows with inline SVG icon wells, got rows={res['rowCount']} svg={res['svgWells']}"
    )
    assert "Research" in res["resText"], f"[{label}] Live Research link missing Research title: {res['resText']!r}"
    _assert_preview_badge(res["learnBadge"], res["popRight"], "Open Preview", label, "Learn")
    _assert_preview_badge(res["researchBadge"], res["popRight"], "Preview", label, "Research")
    pb = res["projectsBadge"]
    assert pb and pb["visible"] and pb["text"] == "Active", f"[{label}] Invalid Projects badge: {pb}"


def assert_search_trigger_responsive(driver: webdriver.Chrome, label: str, vw: int) -> None:
    """Verify #btnGlobalSearch geometry, placement before #btnPillarSwitcher, and >=960px / <960px collapse."""
    res = driver.execute_script(
        r"""
        const search = document.getElementById('btnGlobalSearch');
        const pillar = document.getElementById('btnPillarSwitcher');
        if (!search || !pillar) return { present: false };
        const vis = (el) => {
          if (!el) return false;
          const cs = getComputedStyle(el), r = el.getBoundingClientRect();
          return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0;
        };
        const box = (el) => {
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return {
            left: r.left, right: r.right, top: r.top, bottom: r.bottom,
            width: r.width, height: r.height, text: (el.textContent || '').trim(),
          };
        };
        return {
          present: true,
          searchVisible: vis(search),
          pillarVisible: vis(pillar),
          precedesDom: Boolean(search.nextElementSibling?.contains(pillar) || search.nextElementSibling === pillar),
          search: box(search),
          pillar: box(pillar),
          label: box(search.querySelector('.oaw-search-trigger-label')),
          kbd: box(search.querySelector('.oaw-search-kbd')),
        };
        """
    )
    assert res["present"] and res["searchVisible"] and res["pillarVisible"], f"[{label}] Missing or hidden search/pillar trigger: {res}"
    assert res["precedesDom"], f"[{label}] #btnGlobalSearch must immediately precede #btnPillarSwitcher launcher"
    s, p, lbl, kbd = res["search"], res["pillar"], res["label"], res["kbd"]
    assert round(s["height"]) == 32, f"[{label}] #btnGlobalSearch height expected 32px, got {s['height']}"
    assert s["right"] < p["left"], f"[{label}] #btnGlobalSearch overlaps or follows #btnPillarSwitcher: {s} vs {p}"
    assert abs(s["top"] - p["top"]) <= 1.5 and abs(s["bottom"] - p["bottom"]) <= 1.5, (
        f"[{label}] #btnGlobalSearch vertically misaligned with #btnPillarSwitcher: {s} vs {p}"
    )
    assert lbl and kbd, f"[{label}] Missing .oaw-search-trigger-label or .oaw-search-kbd"
    if vw >= 960:
        assert lbl["width"] > 0 and lbl["height"] > 0 and lbl["text"] == "Search", f"[{label}] Search label hidden/invalid at {vw}px: {lbl}"
        assert kbd["width"] > 0 and kbd["height"] > 0 and kbd["text"] == "Ctrl+K", f"[{label}] Search kbd hidden/invalid at {vw}px: {kbd}"
    else:
        assert s["width"] <= 34, f"[{label}] #btnGlobalSearch expected <= 34px at {vw}px, got {s['width']}"
        assert round(lbl["width"]) == 0 and round(kbd["width"]) == 0, (
            f"[{label}] Expected search label/kbd collapsed at {vw}px, got lbl={lbl} kbd={kbd}"
        )


def assert_above_fold_cards(driver: webdriver.Chrome, label: str, vw: int, vh: int) -> None:
    """Verify #exploreHeading and .explore-projects-grid cards sit above the fold."""
    res = driver.execute_script(
        r"""
        const h = document.getElementById('exploreHeading');
        const hr = h ? h.getBoundingClientRect() : null;
        const cards = [...document.querySelectorAll('.explore-projects-grid .project-hub-card')].map((c) => {
          const r = c.getBoundingClientRect();
          return { top: r.top, bottom: r.bottom };
        });
        return { heading: hr ? { top: hr.top, bottom: hr.bottom } : null, cards };
        """
    )
    heading, cards = res.get("heading"), res.get("cards") or []
    assert heading is not None, f"[{label}] Missing #exploreHeading"
    assert len(cards) == 4, f"[{label}] Expected 4 .project-hub-card items, got {len(cards)}"
    if vw >= 860:
        assert heading["top"] >= 46, f"[{label}] #exploreHeading top {heading['top']} < 46"
        assert all(c["bottom"] <= vh + 1 for c in cards), f"[{label}] Cards extend below {vh}px fold: {cards}"
    elif vw <= 640:
        assert heading["bottom"] <= vh, f"[{label}] Mobile #exploreHeading bottom {heading['bottom']} > {vh}"
        assert cards[0]["top"] < vh - 60, f"[{label}] Mobile card 1 top {cards[0]['top']} >= {vh - 60}"


def assert_tool_highlight(driver: webdriver.Chrome, label: str, expected_slug: str | None = None) -> None:
    """Verify .project-hub-card.is-selected count, data-project-slug, and [46, innerHeight] intersection."""
    res = driver.execute_script(
        r"""
        const vh = window.innerHeight;
        const selected = [...document.querySelectorAll('.project-hub-card.is-selected')].map((el) => {
          const r = el.getBoundingClientRect();
          return { slug: el.dataset.projectSlug || '', top: r.top, bottom: r.bottom };
        });
        return { vh, selected };
        """
    )
    selected = res["selected"]
    if expected_slug is None:
        assert len(selected) == 0, f"[{label}] Expected 0 selected cards, got {selected}"
        return
    assert len(selected) == 1, f"[{label}] Expected 1 selected card for '{expected_slug}', got {selected}"
    card = selected[0]
    assert card["slug"] == expected_slug, f"[{label}] Expected slug '{expected_slug}', got '{card['slug']}'"
    assert card["bottom"] > 46 and card["top"] < res["vh"], (
        f"[{label}] Selected card '{expected_slug}' rect [{card['top']}, {card['bottom']}] does not intersect [46, {res['vh']}]"
    )


def build_search_cdp_mocks(netutils_index_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return remote pillar and 4-way federated sub-project search-index mock payloads for CDP interception."""
    remote_mocks = {
        "https://oaworkbench.org/search-index.json": {"version": "1.0.0", "updated_at": "2026-11-27", "pillar": "home", "entries": [
            {"id": "home-hub", "pillar": "home", "title": "Open Agentic Workbench", "category": "Overview", "summary": "Unified workbench front door across Learn, Projects, and Research.", "keywords": ["oaw", "home", "workbench"], "url": "https://oaworkbench.org/"},
            {"id": "dup-agy-nexus", "pillar": "projects", "title": "Antigravity Nexus (Duplicate)", "category": "Overview", "summary": "Duplicate normalized URL test entry.", "keywords": ["duplicate", "nexus"], "url": "https://projects.oaworkbench.org/agy-nexus-mcp/"},
        ]},
        "https://learn.oaworkbench.org/search-index.json": {"version": "1.0.0", "updated_at": "2026-11-27", "pillar": "learn", "entries": [
            {"id": "learn-equations", "pillar": "learn", "title": "Interactive Engineering Equations", "category": "Guide", "summary": "Visual calculus, chemistry, and engineering worlds.", "keywords": ["learn", "equations", "chemistry"], "url": "https://learn.oaworkbench.org/equations/"},
        ]},
        "https://research.oaworkbench.org/search-index.json": {"version": "1.0.0", "updated_at": "2026-11-27", "pillar": "research", "entries": [
            {"id": "research-manuscripts", "pillar": "research", "title": "Primary-Source Manuscripts Archive", "category": "Study", "summary": "Curated manuscripts and historical source analyses.", "keywords": ["manuscripts", "research", "history"], "url": "https://research.oaworkbench.org/manuscripts/"},
        ]},
    }
    if netutils_index_path.is_file():
        netutils_payload = json.loads(netutils_index_path.read_text(encoding="utf-8"))
    else:
        entries = [{"id": "net-bb", "title": "5. WAN Speed & Loaded Bufferbloat", "category": "Docs", "summary": "v2.7.0 WAN Bufferbloat grading.", "keywords": ["bufferbloat", "v2.7.0", "a"], "url": "https://projects.oaworkbench.org/mcp-adv-netutils/docs/#5-wan-speed-loaded-bufferbloat"}]
        entries.extend({"id": f"net-{i}", "title": f"Netutils Tool {i}", "category": "Tool", "summary": "Pure-Go diagnostic tool.", "keywords": ["a", f"tool-{i}"], "url": f"https://projects.oaworkbench.org/mcp-adv-netutils/docs/#tool-{i}"} for i in range(122))
        netutils_payload = {"version": "2.7.0", "pillar": "projects", "entries": entries}
    gmail_index_path = Path("/home/FrankXLT/agentic_workspace/projects/gemini-gmail-skill/docs/search-index.json")
    if gmail_index_path.is_file():
        gmail_payload = json.loads(gmail_index_path.read_text(encoding="utf-8"))
    else:
        gmail_payload = {"version": "1", "release": "1.1.0", "pillar": "projects", "items": [
            {"id": "gmail-hyg", "title": "Receipt Spotter & 90-Day Mailing-List Check", "section": "Hygiene", "path": "./docs/#hygiene-trials", "summary": "Optional Paperless archive check and 90-day check.", "keywords": ["receipt spotter", "paperless", "a"], "url": "https://projects.oaworkbench.org/gemini-gmail-skill/docs/#hygiene-trials"},
        ]}
    sub_mocks = {
        "/agy-nexus-mcp/search-index.json": {"pillar": "Projects", "items": [
            {"id": "agy-dup", "title": "Antigravity Nexus (Dup)", "category": "Overview", "summary": "Duplicate root URL.", "keywords": ["nexus"], "url": "https://projects.oaworkbench.org/agy-nexus-mcp/"},
            {"id": "agy-sub", "title": "Antigravity Quota Routing Matrix", "category": "Docs", "summary": "Federated agy-nexus-mcp docs entry.", "keywords": ["routing", "quota", "a"], "url": "https://projects.oaworkbench.org/agy-nexus-mcp/docs/#routing"},
        ]},
        "/quiet-ui-skills/search-index.json": {"pillar": "projects", "entries": [
            {"id": "qui-sub", "title": "Quiet UI Design Tokens Reference", "category": "Docs", "summary": "Federated quiet-ui-skills tokens.", "keywords": ["tokens", "a"], "url": "https://projects.oaworkbench.org/quiet-ui-skills/docs/#tokens"},
        ]},
        "/mcp-adv-netutils/search-index.json": netutils_payload,
        "/gemini-gmail-skill/search-index.json": gmail_payload,
    }
    return remote_mocks, sub_mocks


def assert_nexus_v52_copy(driver: webdriver.Chrome) -> None:
    """Verify the agy-nexus-mcp hub card shows v5.2.0 copy and excludes retired two-doorway copy."""
    text = driver.execute_script(
        """
        const card = document.querySelector('.project-hub-card[data-project-slug="agy-nexus-mcp"]');
        return card ? (card.textContent || '') : null;
        """
    )
    assert text is not None, "Missing .project-hub-card[data-project-slug='agy-nexus-mcp']"
    for needle in ("Overwatch", "5-tab Overwatch Studio", "8-model", "Cross-Chat Relay Room", "9-chapter"):
        assert needle in text, f"Missing '{needle}' in agy-nexus-mcp card copy: {text!r}"
    assert "two-doorway" not in text.lower(), f"Retired 'two-doorway' copy found in agy-nexus-mcp card: {text!r}"


def assert_gmail_v11_copy(driver: webdriver.Chrome) -> None:
    """Verify the gemini-gmail-skill hub card shows v1.1.0 copy and inline envelope-and-sparkle SVG."""
    res = driver.execute_script(
        """
        const card = document.querySelector('.project-hub-card[data-project-slug="gemini-gmail-skill"]');
        if (!card) return null;
        const svg = card.querySelector('.subject-card-icon-wrap svg');
        const r = svg ? svg.getBoundingClientRect() : null;
        return { text: card.textContent || '', hasSvg: Boolean(r && r.width > 0 && r.height > 0) };
        """
    )
    assert res is not None, "Missing .project-hub-card[data-project-slug='gemini-gmail-skill']"
    assert res["hasSvg"], "Missing rendered inline SVG icon in gemini-gmail-skill card"
    for needle in ("Gmail Management Skill for Gemini", "gemini-gmail-skill", "12 everyday categories", "9 action tags", "Orders, Receipts & Statements", "weekly inbox reports", "filter rules"):
        assert needle in res["text"], f"Missing '{needle}' in gemini-gmail-skill card copy: {res['text']!r}"


