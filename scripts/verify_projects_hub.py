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
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

try:
    from hub_dom_audit import (
        assert_canonical_links, assert_explore_grid_and_buttons, assert_layout_clean,
        assert_no_severe_console, assert_pillar_open_preview_badge,
    )
except ImportError:
    from scripts.hub_dom_audit import (
        assert_canonical_links, assert_explore_grid_and_buttons, assert_layout_clean,
        assert_no_severe_console, assert_pillar_open_preview_badge,
    )

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ARTIFACT_DIR = Path("/home/FrankXLT/.gemini/antigravity/brain/f11f8896-3702-4f69-94e8-520cd04d8ae4")
AUDIT_QUIET_SCRIPT = Path("/home/FrankXLT/.gemini/config/plugins/quiet-ui-skills/skills/quiet-ui/scripts/audit_quiet_html.py")
VISUAL_CONTRACT_SCRIPT = Path("/home/FrankXLT/.gemini/config/skills/visual-architecture-system/scripts/verify_visual_contract.py")
VENV_PY = Path("/home/FrankXLT/.local/share/gemini-web-automation/bin/python")
EXPECTED_SITEMAP_URLS = tuple(
    f"https://projects.oaworkbench.org/{p}"
    for p in (
        "", "agy-nexus-mcp/", "agy-nexus-mcp/demo/", "agy-nexus-mcp/docs/",
        "quiet-ui-skills/", "quiet-ui-skills/demo/", "quiet-ui-skills/docs/",
        "mcp-adv-netutils/", "mcp-adv-netutils/demo/", "mcp-adv-netutils/docs/",
    )
)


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

    driver.find_element(By.CSS_SELECTOR, '.hero-cmd-pill[data-project-slug="quiet-ui-skills"]').click()
    time.sleep(0.15)
    cmd_txt = driver.find_element(By.ID, "quickstartCommandText").text
    assert "quiet-ui-skills" in cmd_txt and "./install.sh" in cmd_txt
    assert driver.find_element(By.ID, "quickstartDemoLink").text.strip() == "Demo"
    driver.find_element(By.ID, "btnCopyQuickstart").click()
    time.sleep(0.15)
    assert driver.find_element(By.ID, "copyBtnLabel").text == "Copied!"

    driver.find_element(By.CSS_SELECTOR, '.hero-cmd-pill[data-project-slug="mcp-adv-netutils"]').click()
    time.sleep(0.15)
    net_cmd_txt = driver.find_element(By.ID, "quickstartCommandText").text
    assert "mcp-adv-netutils" in net_cmd_txt and "--stdio" in net_cmd_txt
    return captures


def _verify_popovers_and_mobile(driver: webdriver.Chrome, out_dir: Path) -> list[dict[str, Any]]:
    captures: list[dict[str, Any]] = []
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(0.15)
    driver.find_element(By.ID, "btnContextSwitcher").click()
    time.sleep(0.25)
    assert driver.execute_script("return document.getElementById('contextPopover').matches(':popover-open')")
    ctx_pop_text = driver.find_element(By.ID, "contextPopover").text
    for expected in ("All Projects", "Antigravity Nexus", "Quiet User Interface Skills", "Advanced Network Utilities"):
        assert expected in ctx_pop_text, f"Missing '{expected}' in contextPopover"
    assert "Front Door" not in ctx_pop_text
    assert driver.execute_script(
        "return Boolean(document.querySelector('#contextPopover a.oaw-pop-row.is-active .oaw-pop-check'));"
    ), "Active checkmark missing in contextPopover"
    _snap(driver, out_dir, captures, "projects_home_projects_open_1440x900.png", 1440, 900)

    driver.find_element(By.ID, "btnPillarSwitcher").click()
    time.sleep(0.25)
    assert driver.execute_script("return !document.getElementById('contextPopover').matches(':popover-open')")
    assert driver.execute_script("return document.getElementById('pillarPopover').matches(':popover-open')")
    pillar_pop_text = driver.find_element(By.ID, "pillarPopover").text
    for expected in ("Home", "Learn", "Open Preview", "Projects", "Active", "Research", "Soon"):
        assert expected in pillar_pop_text, f"Missing '{expected}' in pillarPopover"
    assert "Front Door" not in pillar_pop_text
    assert driver.execute_script(
        "return document.querySelector('#pillarPopover .oaw-pop-row.is-soon')?.getAttribute('aria-disabled') === 'true'"
    )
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
        "return Boolean(p?.matches(':popover-open')) && vis('a[href=\"https://oaworkbench.org/\"]') "
        "&& vis('a[href=\"https://learn.oaworkbench.org/\"]');"
    ), "404 pillarPopover Home/Learn links not open/visible"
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
    assert len(driver.find_elements(By.CSS_SELECTOR, ".project-hub-card")) == 3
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
    viewports = ((390, 844), (760, 900), (860, 1000), (900, 1000), (1440, 900))
    home_caps = {
        ("white", 760, 900): ("projects_home_760x900.png", True),
        ("white", 860, 1000): ("projects_home_foldable_860x1000.png", True),
        ("white", 900, 1000): ("projects_home_foldable_900x1000.png", True),
        ("dark", 390, 844): ("projects_home_dark_390x844.png", True),
        ("dark", 860, 1000): ("projects_home_dark_860x1000.png", True),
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
                if not is_404:
                    assert_explore_grid_and_buttons(driver, label, w)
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
            subprocess.run([py_exe, "-B", str(AUDIT_QUIET_SCRIPT), f"{base_url}/", "--cdp", "--context", str(ROOT / ".quiet-ui.md"), "--allow-showcase-chrome"], check=True, timeout=60)
            for target_url, extra in ((f"{base_url}/", []), (f"{base_url}/missing/subpath/check", ["--ignore-console-regex", "404"])):
                subprocess.run([py_exe, str(VISUAL_CONTRACT_SCRIPT), "--url", target_url, "--viewports", "390x844,760x900,860x1000,900x1000,1440x900", "--capture-mode", "audit_only", *extra], check=True, timeout=60)
            subprocess.run([py_exe, str(VISUAL_CONTRACT_SCRIPT), "--url", f"{base_url}/", "--capture-mode", "paired_1904x971", "--out-dir", str(out_dir), "--prefix", "projects_hub"], check=True, timeout=60)
            with tempfile.TemporaryDirectory(prefix="oaw_proj_prof_") as prof:
                driver = _make_driver(prof)
                try:
                    captures = _verify_desktop_and_themes(driver, base_url, out_dir)
                    captures.extend(_verify_popovers_and_mobile(driver, out_dir))
                    captures.extend(_verify_404_and_nojs(driver, base_url, out_dir))
                    captures.extend(_verify_indexing_and_responsive_layouts(driver, base_url, out_dir))
                finally:
                    driver.quit()
        finally:
            srv.shutdown()

    print(json.dumps({"ok": True, "captures": captures}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
