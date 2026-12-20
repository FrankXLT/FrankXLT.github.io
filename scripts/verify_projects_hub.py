#!/usr/bin/env python3
"""End-to-end visual geometry, interactive click-through, and Quiet UI verification for OAW Projects Hub."""
from __future__ import annotations

import base64
import functools
import http.server
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

try:
    from hub_dom_audit import (
        assert_above_fold_cards, assert_canonical_links, assert_explore_grid_and_buttons,
        assert_gmail_v11_copy, assert_layout_clean, assert_nexus_v52_copy, assert_no_severe_console,
        assert_pillar_open_preview_badge, assert_search_trigger_responsive, assert_tool_highlight, build_search_cdp_mocks,
    )
except ImportError:
    from scripts.hub_dom_audit import (
        assert_above_fold_cards, assert_canonical_links, assert_explore_grid_and_buttons,
        assert_gmail_v11_copy, assert_layout_clean, assert_nexus_v52_copy, assert_no_severe_console,
        assert_pillar_open_preview_badge, assert_search_trigger_responsive, assert_tool_highlight, build_search_cdp_mocks,
    )

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ARTIFACT_DIR = Path("/home/FrankXLT/.gemini/antigravity/brain/67b3d050-bb79-4e1d-920b-4463516ac158")
AUDIT_QUIET_SCRIPT = Path("/home/FrankXLT/.gemini/config/plugins/quiet-ui-skills/skills/quiet-ui/scripts/audit_quiet_html.py")
VISUAL_CONTRACT_SCRIPT = Path("/home/FrankXLT/.gemini/config/skills/visual-architecture-system/scripts/verify_visual_contract.py")
VENV_PY = Path("/home/FrankXLT/.local/share/gemini-web-automation/bin/python")
NETUTILS_SEARCH_INDEX = Path("/home/FrankXLT/agentic_workspace/projects/mcp-adv-netutils/site/search-index.json")
SUBPROJECT_404_PATHS = (
    "/agy-nexus-mcp/search-index.json", "/quiet-ui-skills/search-index.json",
    "/mcp-adv-netutils/search-index.json", "/gemini-gmail-skill/search-index.json",
)
EXPECTED_SITEMAP_URLS = tuple(f"https://projects.oaworkbench.org/{p}" for p in (
    "", "agy-nexus-mcp/", "agy-nexus-mcp/demo/", "agy-nexus-mcp/docs/",
    "quiet-ui-skills/", "quiet-ui-skills/demo/", "quiet-ui-skills/docs/",
    "mcp-adv-netutils/", "mcp-adv-netutils/demo/", "mcp-adv-netutils/docs/",
    "gemini-gmail-skill/", "gemini-gmail-skill/demo/", "gemini-gmail-skill/docs/",
))


class _PagesHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static site with GitHub Pages style 404.html fallback and quiet logging."""

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        if code == 404 and (ROOT / "404.html").is_file():
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def log_message(self, format: str, *args: Any) -> None:
        return


def _make_driver(profile_dir: str) -> webdriver.Chrome:
    os.environ["PATH"] = "/usr/local/bin:/usr/bin:/bin"
    os.environ.pop("DISPLAY", None)
    os.environ.pop("WAYLAND_DISPLAY", None)
    opts = Options()
    for arg in (
        "--headless=new", "--ozone-platform=headless", "--disable-gpu", "--disable-vulkan",
        "--use-gl=angle", "--use-angle=swiftshader-webgl", "--no-sandbox", "--disable-dev-shm-usage",
        "--force-device-scale-factor=1", "--hide-scrollbars", "--remote-debugging-port=0",
        f"--user-data-dir={profile_dir}",
    ):
        opts.add_argument(arg)
    opts.set_capability("goog:loggingPrefs", {"browser": "SEVERE"})
    driver = webdriver.Chrome(options=opts)
    driver.set_page_load_timeout(15)
    return driver


def _set_vp(driver: webdriver.Chrome, width: int, height: int) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width <= 500},
    )
    time.sleep(0.12)


def _capture_png(driver: webdriver.Chrome, out_path: Path, full_page: bool = False) -> tuple[int, int]:
    if full_page:
        sh = int(driver.execute_script("return document.documentElement.scrollHeight;"))
        vw = int(driver.execute_script("return window.innerWidth;"))
        vh = int(driver.execute_script("return window.innerHeight;"))
        if sh > vh:
            _set_vp(driver, vw, sh)
        res = driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        if sh > vh:
            _set_vp(driver, vw, vh)
    else:
        res = driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    raw = base64.b64decode(res["data"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw)
    return Image.open(io.BytesIO(raw)).size


def _snap(
    driver: webdriver.Chrome, out_dir: Path, captures: list[dict[str, Any]],
    name: str, w: int, h: int, full_page: bool = False,
) -> None:
    _set_vp(driver, w, h)
    assert_layout_clean(driver, name)
    path = out_dir / name
    size = _capture_png(driver, path, full_page=full_page)
    captures.append({"file": str(path), "viewport": f"{w}x{h}", "size": list(size)})


def _verify_desktop_and_themes(driver: webdriver.Chrome, base_url: str, out_dir: Path) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    driver.get(f"{base_url}/")
    time.sleep(0.35)
    assert driver.execute_script("return document.documentElement.dataset.theme") == "white"
    assert driver.execute_script(
        "return !document.querySelector('.bar-preview-strip') && !document.querySelector('.oaw-swatch-group');"
    ), "Legacy preview strip or exposed swatch group still present"
    assert_canonical_links(driver, "home")
    _snap(driver, out_dir, captures, "projects_home_white_1440x900.png", 1440, 900, full_page=True)
    assert_explore_grid_and_buttons(driver, "home_white_1440x900", 1440)

    driver.find_element(By.ID, "btnUserMenu").click()
    time.sleep(0.25)
    assert driver.execute_script("return document.getElementById('userMenuPopover').matches(':popover-open')")
    user_pop_text = driver.find_element(By.ID, "userMenuPopover").text
    for expected in ("Pure White", "Warm Paper", "Dark", "Dark Paper", "@FrankXLT"):
        assert expected in user_pop_text, f"Missing '{expected}' in userMenuPopover"
    _snap(driver, out_dir, captures, "projects_home_usermenu_open_1440x900.png", 1440, 900)

    for tid, expected_scheme in (("paper", "light"), ("dark-paper", "dark"), ("dark", "dark")):
        driver.find_element(By.CSS_SELECTOR, f'.oaw-theme-opt[data-theme-opt="{tid}"]').click()
        time.sleep(0.12)
        assert driver.execute_script("return document.documentElement.dataset.theme") == tid
        assert driver.execute_script("return document.querySelector('meta[name=\"color-scheme\"]').content") == expected_scheme

    driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    time.sleep(0.2)
    assert driver.execute_script("return !document.getElementById('userMenuPopover').matches(':popover-open')")
    _snap(driver, out_dir, captures, "projects_home_dark_1440x900.png", 1440, 900, full_page=True)

    driver.find_element(By.ID, "btnUserMenu").click()
    time.sleep(0.2)
    driver.find_element(By.CSS_SELECTOR, '.oaw-theme-opt[data-theme-opt="white"]').click()
    time.sleep(0.12)
    driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    time.sleep(0.2)

    assert driver.execute_script(
        "return ['.hero-cmd-strip', '.hero-cmd-pill', '.how-it-works-section', '.quickstart-box']"
        ".every((sel) => document.querySelectorAll(sel).length === 0);"
    ), "Retired quickstart/how-it-works elements still present"
    net_card_text = driver.find_element(By.CSS_SELECTOR, '.project-hub-card[data-project-slug="mcp-adv-netutils"]').text
    for expected in ("38", "Geo-Ping", "iPerf3", "Bufferbloat", "Watcher", "20-view", "9-chapter"):
        assert expected in net_card_text, f"Missing '{expected}' in netutils card copy: {net_card_text!r}"
    for stale in ("33-tool", "41.5 MB", "11.4 MB"):
        assert stale not in net_card_text, f"Stale '{stale}' in netutils card copy: {net_card_text!r}"
    assert_nexus_v52_copy(driver)
    assert_gmail_v11_copy(driver)

    for vw, vh, slug in ((390, 844, "mcp-adv-netutils"), (1440, 900, "gemini-gmail-skill")):
        _set_vp(driver, vw, vh)
        driver.get(f"{base_url}/?tool={slug}")
        _wait_until(
            lambda: driver.execute_script(
                "const el = document.querySelector('.project-hub-card.is-selected');"
                "if (!el) return false; const r = el.getBoundingClientRect();"
                "return r.bottom > 46 && r.top < window.innerHeight;"
            ),
            err=f"?tool={slug} did not highlight & scroll into view at {vw}x{vh}",
        )
        assert_tool_highlight(driver, f"tool_{slug}_{vw}x{vh}", slug)

    driver.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    try:
        driver.get(f"{base_url}/?tool=quiet-ui-skills")
        time.sleep(0.25)
        assert_tool_highlight(driver, "tool_quiet_ui_reduced", "quiet-ui-skills")
    finally:
        driver.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": []})

    driver.get(f"{base_url}/?tool=unknown-tool")
    time.sleep(0.25)
    assert_tool_highlight(driver, "tool_unknown", None)
    assert_no_severe_console(driver, "tool_query_params")
    return captures


def _verify_popovers_and_mobile(driver: webdriver.Chrome, out_dir: Path) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(0.15)
    driver.find_element(By.ID, "btnContextSwitcher").click()
    time.sleep(0.25)
    assert driver.execute_script("return document.getElementById('contextPopover').matches(':popover-open')")
    ctx_pop_text = driver.find_element(By.ID, "contextPopover").text
    for expected in (
        "All Projects", "Antigravity Nexus", "Quiet User Interface Skills", "Advanced Network Utils w/ MCP",
        "Gmail Management Skill", "Calm Gmail triage, weekly reports & built-in filters for Gemini",
        "Per-chat Overwatch leases, 8-model quota & Cross-Chat Relay Room",
        "38-tool pure-Go MCP server, 20-view Network Studio & 9-chapter docs",
    ):
        assert expected in ctx_pop_text, f"Missing '{expected}' in contextPopover"
    assert "Front Door" not in ctx_pop_text
    assert driver.execute_script(
        "return Boolean(document.querySelector('#contextPopover a[href*=\"gemini-gmail-skill\"] .oaw-pop-icon-well svg'));"
    ), "Envelope-and-sparkle SVG missing in contextPopover"
    assert driver.execute_script(
        "return Boolean(document.querySelector('#contextPopover a.oaw-pop-row.is-active .oaw-pop-check'));"
    ), "Active checkmark missing in contextPopover"
    _snap(driver, out_dir, captures, "projects_home_projects_open_1440x900.png", 1440, 900)

    driver.find_element(By.ID, "btnPillarSwitcher").click()
    time.sleep(0.25)
    assert driver.execute_script("return !document.getElementById('contextPopover').matches(':popover-open')")
    assert driver.execute_script("return document.getElementById('pillarPopover').matches(':popover-open')")
    pillar_pop_text = driver.find_element(By.ID, "pillarPopover").text
    for expected in ("Home", "Learn", "Open Preview", "Projects", "Active", "Research", "Preview"):
        assert expected in pillar_pop_text, f"Missing '{expected}' in pillarPopover"
    assert "Front Door" not in pillar_pop_text
    assert driver.execute_script(
        "const r = document.querySelector('#pillarPopover a[href=\"https://research.oaworkbench.org/\"]');"
        "return Boolean(r && r.querySelector('.oaw-pop-badge--preview')?.textContent?.trim() === 'Preview');"
    ), "Missing live Research link or Preview badge in pillarPopover"
    assert_pillar_open_preview_badge(driver, "home_pillars_1440x900")
    _snap(driver, out_dir, captures, "projects_home_pillars_open_1440x900.png", 1440, 900)

    driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    time.sleep(0.2)
    assert driver.execute_script("return !document.getElementById('pillarPopover').matches(':popover-open')")

    _set_vp(driver, 390, 844)
    user_btn_w = driver.execute_script("return Math.round(document.getElementById('btnUserMenu').getBoundingClientRect().width)")
    assert user_btn_w <= 36, f"Expected compact <=36px icon button at 390px, got {user_btn_w}px"
    assert driver.execute_script(
        "const c = document.querySelector('.oaw-user-chevron'); return Boolean(c) && Math.round(c.getBoundingClientRect().width) === 0;"
    ), "Expected .oaw-user-chevron to hide cleanly at 390px"
    _snap(driver, out_dir, captures, "projects_home_mobile_closed_390x844.png", 390, 844)

    driver.find_element(By.ID, "btnContextSwitcher").click()
    time.sleep(0.25)
    _snap(driver, out_dir, captures, "projects_home_mobile_projects_open_390x844.png", 390, 844)

    driver.find_element(By.ID, "btnPillarSwitcher").click()
    time.sleep(0.25)
    assert_pillar_open_preview_badge(driver, "home_mobile_pillars_390x844")
    _snap(driver, out_dir, captures, "projects_home_mobile_pillars_390x844.png", 390, 844)

    driver.find_element(By.ID, "btnUserMenu").click()
    time.sleep(0.25)
    _snap(driver, out_dir, captures, "projects_home_mobile_usermenu_390x844.png", 390, 844)
    driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    time.sleep(0.15)
    assert_no_severe_console(driver, "interactive_flows")
    return captures


def _verify_404_and_nojs(
    driver: webdriver.Chrome, base_url: str, out_dir: Path
) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    driver.get(f"{base_url}/missing/subpath/check")
    time.sleep(0.25)
    _set_vp(driver, 1440, 900)
    assert_layout_clean(driver, "404_desktop")
    assert_canonical_links(driver, "404_desktop", is_404=True)
    assert "404" in driver.find_element(By.CSS_SELECTOR, ".not-found-stage").text
    assert driver.execute_script(
        "return document.querySelector('#contextPopover a.oaw-pop-row.is-active')?.getAttribute('href') === '/' "
        "&& document.querySelector('#pillarPopover a.oaw-pop-row.is-active')?.getAttribute('href') === '/'"
    )
    driver.find_element(By.ID, "btnPillarSwitcher").click()
    time.sleep(0.2)
    assert_pillar_open_preview_badge(driver, "404_pillars_open")
    assert driver.execute_script(
        "const p = document.getElementById('pillarPopover');"
        "const vis = (s) => { const r = p?.querySelector(s)?.getBoundingClientRect();"
        " return Boolean(r && r.width > 0 && r.height > 0); };"
        "const resLink = p?.querySelector('a[href=\"https://research.oaworkbench.org/\"]');"
        "return Boolean(p?.matches(':popover-open')) && vis('a[href=\"https://oaworkbench.org/\"]') "
        "&& vis('a[href=\"https://learn.oaworkbench.org/\"]') && vis('a[href=\"https://research.oaworkbench.org/\"]') "
        "&& resLink?.querySelector('.oaw-pop-badge--preview')?.textContent?.trim() === 'Preview';"
    ), "404 pillarPopover Home/Learn/Research Preview links not open/visible"
    _snap(driver, out_dir, captures, "404_pillars_open_1440x900.png", 1440, 900)

    driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    time.sleep(0.15)
    assert driver.execute_script("return !document.getElementById('pillarPopover')?.matches(':popover-open')")
    assert_no_severe_console(driver, "404_page", allow_404=True)

    driver.execute_script("localStorage.setItem('oaw_theme_v99', 'paper');")
    driver.get(f"{base_url}/?theme=bogus&open=toString")
    time.sleep(0.2)
    assert driver.execute_script("return document.documentElement.dataset.theme") == "paper"
    assert driver.execute_script("return localStorage.getItem('oaw_theme_v99')") == "paper"
    assert driver.find_element(By.CSS_SELECTOR, "#btnContextSwitcher .oaw-pill-label").text.strip() == "All Projects"
    assert driver.execute_script("return document.querySelectorAll('[popover]:popover-open').length === 0")
    driver.execute_script("localStorage.setItem('oaw_theme_v99', 'white');")
    assert_no_severe_console(driver, "invalid_query_params")

    driver.execute_cdp_cmd("Emulation.setScriptExecutionDisabled", {"value": True})
    driver.get(f"{base_url}/")
    time.sleep(0.2)
    _set_vp(driver, 390, 844)
    assert_layout_clean(driver, "no_js_mobile")
    assert "Tools Built for Calm Multi-Model Engineering" in driver.find_element(By.TAG_NAME, "h1").text
    assert len(driver.find_elements(By.CSS_SELECTOR, ".project-hub-card")) == 4
    driver.execute_cdp_cmd("Emulation.setScriptExecutionDisabled", {"value": False})
    return captures


def _assert_indexing_endpoints(base_url: str) -> None:
    with urllib.request.urlopen(f"{base_url}/robots.txt", timeout=5) as resp:
        assert resp.status == 200, f"Expected 200 for robots.txt, got {resp.status}"
        robots = resp.read().decode("utf-8")
    for required in (
        "User-agent: *", "Allow: /",
        "Sitemap: https://projects.oaworkbench.org/sitemap.xml",
        "Sitemap: https://oaworkbench.org/sitemap.xml",
        "Sitemap: https://learn.oaworkbench.org/sitemap.xml",
    ):
        assert required in robots, f"Missing '{required}' in robots.txt"
    assert "Disallow: /" not in robots and "www.oaworkbench.org" not in robots

    with urllib.request.urlopen(f"{base_url}/sitemap.xml", timeout=5) as resp:
        assert resp.status == 200, f"Expected 200 for sitemap.xml, got {resp.status}"
        sitemap_raw = resp.read().decode("utf-8")
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    root = ET.fromstring(sitemap_raw)
    assert root.tag == f"{ns}urlset", f"Unexpected sitemap root tag: {root.tag}"
    locs = [(el.text or "").strip() for el in root.findall(f"{ns}url/{ns}loc")]
    assert locs == list(EXPECTED_SITEMAP_URLS), f"Unexpected sitemap <loc> entries: {locs}"


def _assert_search_index_endpoint(base_url: str) -> None:
    with urllib.request.urlopen(f"{base_url}/search-index.json", timeout=5) as resp:
        assert resp.status == 200, f"Expected 200 for search-index.json, got {resp.status}"
        payload = json.loads(resp.read().decode("utf-8"))
    assert isinstance(payload, dict), f"Unexpected search-index.json type: {type(payload)}"
    assert payload.get("pillar") == "projects", f"Unexpected pillar: {payload.get('pillar')!r}"
    assert isinstance(payload.get("version"), str) and payload["version"].strip(), "Missing search-index.json version"
    assert isinstance(payload.get("updated_at"), str) and payload["updated_at"].strip(), "Missing updated_at"
    entries = payload.get("entries")
    assert isinstance(entries, list) and len(entries) >= 3, f"Invalid search-index.json entries: {entries}"
    for entry in entries:
        for field in ("id", "pillar", "title", "category", "summary", "url"):
            assert isinstance(entry.get(field), str) and entry[field].strip(), f"Invalid {field} in {entry}"
        assert isinstance(entry.get("keywords"), list) and all(isinstance(k, str) and k.strip() for k in entry["keywords"]), (
            f"Invalid keywords in {entry}"
        )


def _wait_until(predicate: Any, timeout: float = 3.0, err: str = "Condition timed out") -> Any:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        val = predicate()
        if val:
            return val
        time.sleep(0.05)
    raise AssertionError(err)


def _verify_cross_pillar_search_cdp(driver: webdriver.Chrome) -> None:
    mocks, sub_mocks = build_search_cdp_mocks(NETUTILS_SEARCH_INDEX)
    devtools, conn = driver.start_devtools()

    def _on_paused(event: Any) -> None:
        url = str(getattr(event.request, "url", ""))
        payload = mocks.get(url) or sub_mocks.get(urllib.parse.urlparse(url).path)
        if payload:
            b64 = base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")
            conn.send_cmd("Fetch.fulfillRequest", {
                "requestId": str(event.request_id), "responseCode": 200,
                "responseHeaders": [{"name": "Content-Type", "value": "application/json"}, {"name": "Access-Control-Allow-Origin", "value": "*"}],
                "body": b64,
            })
        else:
            conn.send_cmd("Fetch.continueRequest", {"requestId": str(event.request_id)})

    cb_id = conn.on(devtools.fetch.RequestPaused, _on_paused)
    conn.send_cmd("Fetch.enable", {"patterns": [
        {"urlPattern": "https://oaworkbench.org/search-index.json", "requestStage": "Request"},
        {"urlPattern": "https://*.oaworkbench.org/search-index.json", "requestStage": "Request"},
        *({"urlPattern": f"http://127.0.0.1:*{p}", "requestStage": "Request"} for p in SUBPROJECT_404_PATHS),
    ]})
    try:
        driver.find_element(By.ID, "oawSearchExpandBtn").click()
        _wait_until(
            lambda: driver.execute_script(
                "return document.querySelector('#oawSearchDialog [data-search-scope=\"all\"]')?.getAttribute('aria-pressed') === 'true' "
                "&& document.getElementById('oawSearchResults')?.textContent?.includes('Primary-Source Manuscripts Archive');"
            ),
            err="Cross-pillar All OAW expansion did not render Research manuscript result",
        )
        driver.find_element(By.ID, "oawSearchClearBtn").click()
        merged = _wait_until(
            lambda: driver.execute_script(
                "const links = [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')];"
                "const text = document.getElementById('oawSearchResults')?.textContent || '';"
                "if (!text.includes('Open Agentic Workbench') || !text.includes('Interactive Engineering Equations') "
                "|| !text.includes('Primary-Source Manuscripts Archive') || !text.includes('Antigravity Nexus')) return null;"
                "return links.map((a) => a.getAttribute('href') || '');"
            ),
            err="Merged All OAW clear-query state missing one or more pillars",
        )
        assert len(merged) <= 40, f"All OAW clear-query exceeded 40 items: {len(merged)}"
        norm_urls = [u.rstrip("/").removesuffix("/index.html") for u in merged]
        assert len(norm_urls) == len(set(norm_urls)), f"Duplicate normalized URLs found: {norm_urls}"
        assert norm_urls.count("https://projects.oaworkbench.org/agy-nexus-mcp") == 1, f"Expected deduplicated agy-nexus-mcp URL: {norm_urls}"

        driver.find_element(By.CSS_SELECTOR, '#oawSearchDialog [data-search-scope="projects"]').click()
        inp = driver.find_element(By.ID, "oawSearchInput")
        inp.send_keys("bufferbloat")
        _wait_until(
            lambda: driver.execute_script(
                "return [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')]"
                ".some((a) => /\\/mcp-adv-netutils\\/(docs|demo)\\/#/.test(a.getAttribute('href') || '') "
                "&& /lag under load|bufferbloat|wan speed/i.test(a.textContent || ''));"
            ),
            err="Federated mcp-adv-netutils bufferbloat entry did not appear",
        )
        driver.find_element(By.ID, "oawSearchClearBtn").click()
        inp.send_keys("Receipt Spotter")
        _wait_until(
            lambda: driver.execute_script("return [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')].some((a) => (a.getAttribute('href') || '').includes('/gemini-gmail-skill/docs/#hygiene-trials'));"),
            err="Federated gemini-gmail-skill #hygiene-trials entry did not appear",
        )
        driver.find_element(By.ID, "oawSearchClearBtn").click()
        inp.send_keys("a")
        capped = _wait_until(
            lambda: driver.execute_script(
                "const st = document.getElementById('oawSearchStatus')?.textContent || '';"
                "return st.includes('Showing 40 of') ? [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')].map((a) => a.getAttribute('href') || '') : null;"
            ),
            err="Broad match 'a' did not render capped 40 items with 'Showing 40 of' status",
        )
        assert len(capped) == 40, f"Expected 40 capped search results, got {len(capped)}"
        cap_norms = [u.rstrip("/").removesuffix("/index.html") for u in capped]
        assert len(cap_norms) == len(set(cap_norms)), f"Duplicate normalized URLs: {cap_norms}"
        driver.find_element(By.ID, "oawSearchClearBtn").click()
        inp.send_keys(Keys.ESCAPE)
        _wait_until(lambda: driver.execute_script("return !document.getElementById('oawSearchDialog').open"), err="Escape did not close dialog")
        driver.find_element(By.ID, "btnGlobalSearch").click()
        reopened = _wait_until(
            lambda: driver.execute_script("const d = document.getElementById('oawSearchDialog'), l = document.querySelectorAll('#oawSearchResults a.oaw-search-result'); return d?.open && l.length ? l.length : null;"),
            err="Re-opening Projects scope failed to render curated default list",
        )
        assert 1 <= reopened <= 30, f"Re-opened empty Projects scope flooded with {reopened} items"
        assert_no_severe_console(driver, "search_flows", allowed_404_paths=SUBPROJECT_404_PATHS)
    finally:
        conn.remove_callback(devtools.fetch.RequestPaused, cb_id)
        conn.send_cmd("Fetch.disable", {})


def _verify_search_flows(driver: webdriver.Chrome, base_url: str, out_dir: Path) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    driver.get(f"{base_url}/")
    _set_vp(driver, 1440, 900)
    assert driver.execute_script("return performance.getEntriesByType('resource').filter((e) => e.name.includes('search-index.json')).length;") == 0

    driver.find_element(By.ID, "btnGlobalSearch").click()
    _wait_until(
        lambda: driver.execute_script(
            "const d = document.getElementById('oawSearchDialog'), r = document.getElementById('oawSearchResults')?.textContent || '';"
            "return Boolean(d?.open) && r.includes('Antigravity Nexus') && r.includes('Quiet User Interface Skills') "
            "&& r.includes('Advanced Network Utils w/ MCP') && r.includes('Gmail Management Skill for Gemini');"
        ),
        err="Search dialog failed to open or lazily render all 4 Projects results",
    )
    assert driver.execute_script(
        "return document.querySelector('#oawSearchDialog [data-search-scope=\"projects\"]')?.getAttribute('aria-pressed') === 'true' "
        "&& performance.getEntriesByType('resource').some((e) => e.name.includes('/search-index.json')) "
        "&& document.querySelectorAll('#oawSearchResults a.oaw-search-result').length === 26 "
        "&& (document.getElementById('oawSearchStatus')?.textContent || '').includes('26 Projects entries');"
    ), "Projects scope inactive, /search-index.json missing, or curated default list != 26 entries"
    _snap(driver, out_dir, captures, "projects_search_open_1440x900.png", 1440, 900)
    _snap(driver, out_dir, captures, "projects_search_mobile_390x844.png", 390, 844)
    _set_vp(driver, 1440, 900)
    assert_no_severe_console(driver, "search_unmounted_404", allowed_404_paths=SUBPROJECT_404_PATHS)

    inp = driver.find_element(By.ID, "oawSearchInput")
    inp.send_keys("Quiet User Interface")
    _wait_until(
        lambda: driver.execute_script(
            "const t = document.getElementById('oawSearchResults')?.textContent || '';"
            "return t.includes('Quiet User Interface Skills') && !t.includes('Advanced Network Utils w/ MCP');"
        ),
        err="Search filtering failed for 'Quiet User Interface'",
    )
    assert driver.execute_script("return [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')].findIndex((a) => a.classList.contains('is-selected')) === 0;")
    inp.send_keys(Keys.ARROW_DOWN)
    assert driver.execute_script("return [...document.querySelectorAll('#oawSearchResults a.oaw-search-result')].findIndex((a) => a.classList.contains('is-selected')) === 1;")
    driver.find_element(By.ID, "oawSearchClearBtn").click()
    assert inp.get_attribute("value") == "" and "Advanced Network Utils w/ MCP" in driver.find_element(By.ID, "oawSearchResults").text

    inp.send_keys(Keys.ESCAPE)
    _wait_until(lambda: driver.execute_script("return !document.getElementById('oawSearchDialog').open"), err="Escape did not close search")
    driver.execute_script("document.activeElement?.blur?.();")
    driver.switch_to.active_element.send_keys("/")
    _wait_until(lambda: driver.execute_script("return Boolean(document.getElementById('oawSearchDialog').open)"), err="'/' shortcut failed")
    ActionChains(driver).key_down(Keys.CONTROL).send_keys("k").key_up(Keys.CONTROL).perform()
    _wait_until(lambda: driver.execute_script("return !document.getElementById('oawSearchDialog').open"), err="Ctrl+K did not toggle closed")
    ActionChains(driver).key_down(Keys.CONTROL).send_keys("k").key_up(Keys.CONTROL).perform()
    _wait_until(lambda: driver.execute_script("return Boolean(document.getElementById('oawSearchDialog').open)"), err="Ctrl+K did not toggle open")

    driver.find_element(By.ID, "oawSearchInput").send_keys("manuscripts")
    _wait_until(
        lambda: driver.execute_script(
            "const e = document.getElementById('oawSearchEmpty'), b = document.getElementById('oawSearchExpandBtn');"
            "return Boolean(e && !e.hidden && b && !b.hidden && b.textContent.trim() === 'Search All OAW');"
        ),
        err="Empty state or Search All OAW button did not appear for 'manuscripts'",
    )
    _verify_cross_pillar_search_cdp(driver)

    driver.get(f"{base_url}/missing/subpath/check")
    _set_vp(driver, 1440, 900)
    driver.find_element(By.ID, "btnGlobalSearch").click()
    _wait_until(
        lambda: driver.execute_script(
            "return Boolean(document.getElementById('oawSearchDialog')?.open) "
            "&& (document.getElementById('oawSearchResults')?.textContent || '').includes('Gmail Management Skill for Gemini');"
        ),
        err="Search dialog failed on 404.html",
    )
    driver.find_element(By.ID, "oawSearchInput").send_keys(Keys.ESCAPE)
    assert_no_severe_console(driver, "search_404", allow_404=True, allowed_404_paths=SUBPROJECT_404_PATHS)
    return captures


def _apply_theme(driver: webdriver.Chrome, tid: str, scheme: str) -> None:
    driver.execute_script(
        "const btn = document.querySelector(`.oaw-theme-opt[data-theme-opt=\"${arguments[0]}\"]`);"
        "if (btn) btn.click();"
        "else { localStorage.setItem('oaw_theme_v99', arguments[0]); document.documentElement.dataset.theme = arguments[0];"
        " const m = document.querySelector('meta[name=\"color-scheme\"]'); if (m) m.content = arguments[1]; }",
        tid, scheme,
    )


def _verify_indexing_and_responsive_layouts(driver: webdriver.Chrome, base_url: str, out_dir: Path) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    themes = (("white", "light"), ("paper", "light"), ("dark", "dark"), ("dark-paper", "dark"))
    viewports = ((390, 844), (720, 900), (860, 900), (900, 1000), (960, 900), (1440, 900))
    home_caps = {
        ("white", 720, 900): ("projects_home_720x900.png", True),
        ("white", 860, 900): ("projects_home_foldable_860x900.png", True),
        ("white", 900, 1000): ("projects_home_foldable_900x1000.png", True),
        ("dark", 390, 844): ("projects_home_dark_390x844.png", True),
        ("paper", 1440, 900): ("projects_home_paper_1440x900.png", True),
        ("dark-paper", 1440, 900): ("projects_home_dark_paper_1440x900.png", True),
    }
    not_found_caps = {("white", 1440, 900): ("404_fallback_1440x900.png", False)}

    for route, is_404, caps in (("/", False, home_caps), ("/missing/subpath/check", True, not_found_caps)):
        driver.execute_script("localStorage.setItem('oaw_theme_v99', 'white');")
        driver.get(f"{base_url}{route}")
        time.sleep(0.25)
        assert driver.execute_script("return document.documentElement.dataset.theme") == "white"
        if not is_404:
            canonical = driver.execute_script("return document.querySelector('link[rel=\"canonical\"]')?.href || '';")
            assert canonical == "https://projects.oaworkbench.org/", f"Unexpected canonical: {canonical}"
        else:
            robots_meta = driver.execute_script("return document.querySelector('meta[name=\"robots\"]')?.content || '';")
            assert "noindex" in robots_meta.lower(), f"Expected noindex on 404 page, got {robots_meta!r}"
            assert driver.execute_script("return !document.querySelector('link[rel=\"canonical\"]');")

        prefix = "404_" if is_404 else ""
        for tid, scheme in themes:
            _apply_theme(driver, tid, scheme)
            time.sleep(0.08)
            assert driver.execute_script("return document.documentElement.dataset.theme") == tid
            assert driver.execute_script("return document.querySelector('meta[name=\"color-scheme\"]')?.content || ''") == scheme
            for w, h in viewports:
                label = f"{prefix}{tid}_{w}x{h}"
                _set_vp(driver, w, h)
                assert_layout_clean(driver, label)
                assert_canonical_links(driver, label, is_404=is_404)
                assert_search_trigger_responsive(driver, label, w)
                if not is_404:
                    assert_explore_grid_and_buttons(driver, label, w)
                    assert_above_fold_cards(driver, label, w, h)
                if cap := caps.get((tid, w, h)):
                    _snap(driver, out_dir, captures, cap[0], w, h, full_page=cap[1])

    _apply_theme(driver, "white", "light")
    assert_no_severe_console(driver, "indexing_and_viewports", allow_404=True)
    return captures


def main() -> int:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ARTIFACT_DIR
    py_exe = str(VENV_PY) if VENV_PY.is_file() else sys.executable

    subprocess.run([py_exe, "-B", str(AUDIT_QUIET_SCRIPT), str(ROOT), "--context", str(ROOT / ".quiet-ui.md"), "--strict-drift", "--allow-showcase-chrome"], check=True, timeout=60)
    handler = functools.partial(_PagesHandler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("0.0.0.0", 0), handler) as srv:
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base_url = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            _assert_indexing_endpoints(base_url)
            _assert_search_index_endpoint(base_url)
            subprocess.run([py_exe, "-B", str(AUDIT_QUIET_SCRIPT), f"{base_url}/", "--cdp", "--context", str(ROOT / ".quiet-ui.md"), "--allow-showcase-chrome"], check=True, timeout=60)
            for target_url, extra in ((f"{base_url}/", []), (f"{base_url}/missing/subpath/check", ["--ignore-console-regex", "404"])):
                subprocess.run([py_exe, str(VISUAL_CONTRACT_SCRIPT), "--url", target_url, "--viewports", "390x844,720x900,860x900,900x1000,960x900,1440x900", "--capture-mode", "audit_only", *extra], check=True, timeout=60)
            subprocess.run([py_exe, str(VISUAL_CONTRACT_SCRIPT), "--url", f"{base_url}/", "--capture-mode", "paired_1904x971", "--out-dir", str(out_dir), "--prefix", "projects_hub"], check=True, timeout=60)
            with tempfile.TemporaryDirectory(prefix="oaw_proj_prof_") as prof:
                driver = _make_driver(prof)
                try:
                    captures = _verify_desktop_and_themes(driver, base_url, out_dir)
                    captures.extend(_verify_popovers_and_mobile(driver, out_dir))
                    captures.extend(_verify_404_and_nojs(driver, base_url, out_dir))
                    captures.extend(_verify_search_flows(driver, base_url, out_dir))
                    captures.extend(_verify_indexing_and_responsive_layouts(driver, base_url, out_dir))
                finally:
                    driver.quit()
        finally:
            srv.shutdown()

    print(json.dumps({"ok": True, "captures": captures}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
