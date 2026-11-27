#!/usr/bin/env python3
"""DOM geometry, responsive grid, console, and badge assertions for OAW Projects Hub."""
from __future__ import annotations

import time
from typing import Any

from selenium import webdriver
from selenium.webdriver.common.by import By

EXPECTED_CARD_TITLES = [
    "Antigravity Nexus",
    "Quiet User Interface Skills",
    "Advanced Network Utilities",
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


def assert_no_severe_console(driver: webdriver.Chrome, label: str, allow_404: bool = False) -> None:
    """Assert no SEVERE browser console messages exist (optionally allowing expected 404 test route)."""
    bad = []
    for entry in driver.get_log("browser"):
        if str(entry.get("level", "")).upper() != "SEVERE":
            continue
        msg = str(entry.get("message", ""))
        if allow_404 and "/missing/subpath/check" in msg and ("404 (File not found)" in msg or "404 (Not Found)" in msg):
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
        return {
          legacyCount: document.querySelectorAll('a[href*="www.oaworkbench.org"]').length,
          pillarHomeOk: Boolean(pHome && pHome.textContent.includes('Home')),
          pillarLearnOk: Boolean(pLearn && pLearn.textContent.includes('Learn')),
          footerHomeOk: Boolean(q('footer .oaw-footer-links a[href="https://oaworkbench.org/"]')),
          footerLearnOk: Boolean(q('footer .oaw-footer-links a[href="https://learn.oaworkbench.org/"]')),
          notFoundHomeOk: !is404 || Boolean(q('.not-found-actions a[href="https://oaworkbench.org/"]')),
        };
        """,
        is_404,
    )
    assert res["legacyCount"] == 0, f"[{label}] Legacy www.oaworkbench.org links found: {res['legacyCount']}"
    for key in ("pillarHomeOk", "pillarLearnOk", "footerHomeOk", "footerLearnOk", "notFoundHomeOk"):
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
        const cards = [...grid.querySelectorAll('.project-hub-card')].filter(vis).map((c) => {
          const cr = box(c);
          return {
            ...cr,
            gridTemplateRows: getComputedStyle(c).gridTemplateRows,
            cardTop: box(c.querySelector('.project-hub-card-top')),
            icon: box(c.querySelector('.subject-card-icon-wrap')),
            slug: box(c.querySelector('.cmd-slug')),
            title: box(c.querySelector('.project-hub-title')),
            desc: box(c.querySelector('.project-hub-desc')),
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


def assert_explore_grid_and_buttons(driver: webdriver.Chrome, label: str, vw: int) -> None:
    """Verify homepage .explore-projects-grid card layout, 4-track alignment, slug bounds, and 2x2 buttons."""
    data = _collect_explore_grid_metrics(driver)
    if data.get("skip"):
        return
    assert not data.get("missingGrid"), f"[{label}] Missing .explore-projects-grid on homepage"
    cards = data["cards"]
    assert len(cards) == 3, f"[{label}] Expected 3 visible .project-hub-card items, got {len(cards)}"
    titles = [c["title"]["text"] for c in cards if c["title"]]
    assert titles == EXPECTED_CARD_TITLES, f"[{label}] Unexpected card titles: {titles}"

    if vw >= 760:
        for i in range(1, 3):
            assert abs(cards[i]["top"] - cards[0]["top"]) <= 1.5, f"[{label}] Card {i} top misaligned"
            assert abs(cards[i]["height"] - cards[0]["height"]) <= 2.5, f"[{label}] Card {i} height mismatch"
            assert abs(cards[i]["width"] - cards[0]["width"]) <= 2.0, f"[{label}] Card {i} width mismatch"
            assert cards[i - 1]["right"] < cards[i]["left"], f"[{label}] Card {i} overlaps previous card"
        for field, check_bottom in (("cardTop", True), ("title", False), ("desc", False), ("links", True)):
            for i in range(3):
                assert cards[i][field] is not None, f"[{label}] Card {i} missing {field}"
            for i in range(1, 3):
                assert abs(cards[i][field]["top"] - cards[0][field]["top"]) <= 1.5, f"[{label}] {field} top misaligned"
                if check_bottom:
                    assert abs(cards[i][field]["bottom"] - cards[0][field]["bottom"]) <= 1.5, f"[{label}] {field} bottom misaligned"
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


def assert_pillar_open_preview_badge(driver: webdriver.Chrome, label: str) -> None:
    """Open or verify open #pillarPopover and validate Learn 'Open Preview', Projects 'Active', Research 'Soon' badges."""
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
        const learnRow = pop.querySelector('a[href="https://learn.oaworkbench.org/"]');
        const projRow = [...pop.querySelectorAll('a.oaw-pop-row')].find((a) => (a.textContent || '').includes('Projects'));
        const resRow = [...pop.querySelectorAll('.oaw-pop-row.is-soon')].find((a) => (a.textContent || '').includes('Research'));
        return {
          open: true,
          popRight: pop.getBoundingClientRect().right,
          learnBadge: badgeInfo(learnRow?.querySelector('.oaw-pop-badge.oaw-pop-badge--preview')),
          projectsBadge: badgeInfo(projRow?.querySelector('.oaw-pop-badge')),
          researchBadge: badgeInfo(resRow?.querySelector('.oaw-pop-badge')),
        };
        """
    )
    assert res["open"], f"[{label}] #pillarPopover is not open"
    lb = res["learnBadge"]
    assert lb and lb["visible"] and lb["text"] == "Open Preview", f"[{label}] Invalid Learn badge: {lb}"
    assert lb["height"] <= 26, f"[{label}] Learn badge wrapped (>26px): {lb['height']}"
    assert lb["scrollWidth"] <= lb["clientWidth"] + 1, f"[{label}] Learn badge overflow: {lb}"
    assert lb["right"] <= res["popRight"] - 8, f"[{label}] Learn badge outside popover right bound: {lb} vs {res['popRight']}"
    pb, rb = res["projectsBadge"], res["researchBadge"]
    assert pb and pb["visible"] and pb["text"] == "Active", f"[{label}] Invalid Projects badge: {pb}"
    assert rb and rb["visible"] and rb["text"] == "Soon", f"[{label}] Invalid Research badge: {rb}"
