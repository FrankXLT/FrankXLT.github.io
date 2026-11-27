"""Contract tests for the OAW Projects Hub landing page, top bar, 404 recovery, and workflows."""
from __future__ import annotations

import html
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


class HubContractTests(unittest.TestCase):
    """Verify static markup, styles, JS modules, workflows, and forbidden legacy terms."""

    REQUIRED_FILES = (
        "index.html",
        "404.html",
        "CNAME",
        ".nojekyll",
        "robots.txt",
        "sitemap.xml",
        "search-index.json",
        "README.md",
        "docs/WORKFLOWS.md",
        "assets/icon.svg",
        "styles/tokens.css",
        "styles/masthead.css",
        "styles/search.css",
        "styles/projects-hub.css",
        "src/app.js",
        "src/catalog.js",
        "src/masthead.js",
        "src/search.js",
        "src/hub.js",
    )

    FORBIDDEN_STRINGS = (
        "masthead",
        "oaw front door",
        "physical systems archive",
        "interactive demo",
        "bar-preview-strip",
        "preview-state-btn",
    )

    def test_required_files_and_line_budgets(self) -> None:
        for rel in self.REQUIRED_FILES:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"Missing required file: {rel}")
            if rel.endswith((".js", ".css")):
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertLessEqual(len(lines), 500, f"{rel} exceeds 500 lines ({len(lines)})")

        self.assertEqual(_read("CNAME").strip(), "projects.oaworkbench.org")

    def test_workflows_baseline(self) -> None:
        wf = _read("docs/WORKFLOWS.md")
        for needle in (
            "workflow_delta=v1.2",
            "WF-01",
            "WF-02",
            "WF-03",
            "OAW Projects",
            "All Projects",
            "Antigravity Nexus",
            "Quiet User Interface Skills",
            "Advanced Network Utilities",
            "Home",
            "Learn",
            "Projects",
            "Research",
            "@FrankXLT",
            "Pure White",
            "Warm Paper",
            "Dark",
            "Dark Paper",
            "Overview",
            "Demo",
            "Docs",
            "GitHub",
            "https://learn.oaworkbench.org/sitemap.xml",
            "https://oaworkbench.org/",
            "https://research.oaworkbench.org/",
            "mcp-adv-netutils",
            "10",
            "760px",
            "960px",
            "subgrid",
            "2x2",
            "Open Preview",
            "Preview",
            "Search",
            "Ctrl+K",
            "All OAW",
            "search-index.json",
            "Primary-source manuscript and historical studies",
        ):
            self.assertIn(needle, wf, f"Missing '{needle}' in docs/WORKFLOWS.md")

        wf_lower = wf.lower()
        for banned in self.FORBIDDEN_STRINGS:
            self.assertNotIn(banned, wf_lower, f"Forbidden string '{banned}' found in docs/WORKFLOWS.md")

    def test_index_and_404_parity_and_clean_copy(self) -> None:
        for page in ("index.html", "404.html"):
            raw = _read(page)
            decoded = html.unescape(raw)
            decoded_lower = decoded.lower()

            self.assertNotRegex(raw, r"<hr\b", f"<hr> found in {page}")
            self.assertNotIn("www.oaworkbench.org", decoded_lower, f"Legacy www.oaworkbench.org found in {page}")
            self.assertNotIn("is-soon", raw, f"Legacy is-soon found in {page}")
            self.assertNotIn('aria-disabled="true"', raw, f"Disabled aria-disabled='true' found in {page}")
            expected_oaw_home = 2 if page == "index.html" else 3
            self.assertGreaterEqual(
                raw.count('href="https://oaworkbench.org/"'),
                expected_oaw_home,
                f"Expected >= {expected_oaw_home} canonical oaworkbench.org links in {page}",
            )
            self.assertIn('href="https://learn.oaworkbench.org/"', raw, f"Missing learn.oaworkbench.org link in {page}")

            visible_and_labels = re.sub(r"<[^>]+>", " ", decoded)
            label_attrs = " ".join(re.findall(r'(?:aria-label|title)="([^"]*)"', decoded))
            page_text = f"{visible_and_labels} {label_attrs}".lower()
            for banned in self.FORBIDDEN_STRINGS:
                target = page_text if banned == "masthead" else decoded_lower
                self.assertNotIn(banned, target, f"Forbidden '{banned}' found in {page}")

            for needle in (
                '<header class="oaw-topbar" role="banner">',
                "OAW Projects",
                "All Projects",
                "Antigravity Nexus",
                "Quiet User Interface Skills",
                "Advanced Network Utilities",
                "Home",
                "Learn",
                "Projects",
                "Research",
                "@FrankXLT",
                "Pure White",
                "Warm Paper",
                "Dark",
                "Dark Paper",
                'id="btnContextSwitcher"',
                'id="btnGlobalSearch"',
                'id="btnPillarSwitcher"',
                'id="btnUserMenu"',
                'id="userMenuPopover"',
                'id="oawSearchDialog"',
                'id="oawSearchInput"',
                '<label for="oawSearchInput"',
                'data-search-scope="projects"',
                'data-search-scope="all"',
                'id="oawSearchExpandBtn"',
                "oaw-pop-badge--preview",
                "Open Preview",
                "Primary-source manuscript and historical studies",
            ):
                self.assertIn(needle, decoded, f"Missing '{needle}' in {page}")

            self.assertRegex(
                raw,
                re.compile(
                    r'<div class="oaw-topbar-right">\s*'
                    r'<button\b[^>]*\bid="btnGlobalSearch"[^>]*>(?:(?!</button>).)*?</button>\s*'
                    r'<div class="oaw-pillar-launcher">',
                    re.DOTALL,
                ),
                f"#btnGlobalSearch must sit immediately before .oaw-pillar-launcher inside .oaw-topbar-right in {page}",
            )
            self.assertRegex(
                raw,
                r'<dialog\b[^>]*\bid="oawSearchDialog"[^>]*\bclosedby="any"[^>]*>',
                f"#oawSearchDialog must declare closedby='any' in {page}",
            )
            self.assertRegex(
                raw,
                re.compile(
                    r'<footer\b[^>]*>.*?<nav\b[^>]*class="oaw-footer-links"[^>]*>.*?'
                    r'href="https://research\.oaworkbench\.org/".*?</nav>.*?</footer>',
                    re.DOTALL,
                ),
                f"footer .oaw-footer-links must include research.oaworkbench.org in {page}",
            )

            pillar_match = re.search(
                r'<div[^>]*\bid="pillarPopover"[^>]*>.*?</ul>',
                raw,
                re.DOTALL,
            )
            self.assertIsNotNone(pillar_match, f"Missing #pillarPopover list in {page}")
            pillar_html = pillar_match.group(0) if pillar_match else ""
            for pillar_title in ("Home", "Learn", "Projects", "Research"):
                self.assertRegex(
                    pillar_html,
                    re.compile(
                        r'<a\b[^>]*class="oaw-pop-row[^"]*"[^>]*>'
                        r"(?:(?!</a>).)*?<svg\b"
                        r"(?:(?!</a>).)*?"
                        + re.escape(pillar_title)
                        + r"(?:(?!</a>).)*?</a>",
                        re.DOTALL,
                    ),
                    f"Expected inline <svg> icon on {pillar_title} row inside #pillarPopover in {page}",
                )

            learn_badge_re = re.compile(
                r'<a\b[^>]*href="https://learn\.oaworkbench\.org/"[^>]*>'
                r"(?:(?!</a>).)*?"
                r"Learn"
                r"(?:(?!</a>).)*?"
                r'<span class="oaw-pop-badge oaw-pop-badge--preview">Open Preview</span>'
                r"(?:(?!</a>).)*?</a>",
                re.DOTALL,
            )
            self.assertRegex(
                pillar_html,
                learn_badge_re,
                f"Expected Open Preview badge on Learn row inside #pillarPopover in {page}",
            )

            research_row_re = re.compile(
                r'<a\b(?=[^>]*\bclass="oaw-pop-row")(?=[^>]*\bhref="https://research\.oaworkbench\.org/")[^>]*>'
                r"(?:(?!</a>).)*?Research"
                r"(?:(?!</a>).)*?Primary-source manuscript and historical studies"
                r"(?:(?!</a>).)*?"
                r'<span class="oaw-pop-badge oaw-pop-badge--preview">Preview</span>'
                r"(?:(?!</a>).)*?</a>",
                re.DOTALL,
            )
            self.assertRegex(
                pillar_html,
                research_row_re,
                f"Expected upgraded Research row inside #pillarPopover in {page}",
            )

            self.assertNotIn("oaw-swatch-group", raw, f"Exposed swatch dots should not appear in {page}")

        index_decoded = html.unescape(_read("index.html"))
        for needle in (
            "OPEN-SOURCE DEVELOPER TOOLS",
            "Tools Built for Calm Multi-Model Engineering",
            "> agy-nexus-mcp",
            "> quiet-ui-skills",
            "> mcp-adv-netutils",
            "1 — Pick a Tool",
            "2 — Try the Browser Demo",
            "3 — Run in One Command",
            "Try the interactive dashboard and component gallery right in your browser with zero setup.",
            "Open-source developer tools you can run in one command or explore right in your browser.",
            "https://projects.oaworkbench.org/mcp-adv-netutils/",
            "https://github.com/FrankXLT/mcp-adv-netutils",
            "Overview",
            "Demo",
            "Docs",
            "GitHub",
        ):
            self.assertIn(needle, index_decoded, f"Missing '{needle}' in index.html")

        not_found = _read("404.html")
        for asset_ref in (
            'href="/styles/tokens.css"',
            'href="/styles/masthead.css"',
            'href="/styles/search.css"',
            'src="/src/app.js"',
        ):
            self.assertIn(asset_ref, not_found, f"404.html must use root-relative asset {asset_ref}")

    def test_css_and_js_hygiene(self) -> None:
        for css_rel in ("styles/tokens.css", "styles/masthead.css", "styles/search.css", "styles/projects-hub.css"):
            css = _read(css_rel)
            self.assertNotIn("!important", css, f"!important found in {css_rel}")
            self.assertNotIn("bar-preview-strip", css, f"Stale preview class in {css_rel}")

        search_css = _read("styles/search.css")
        self.assertNotRegex(search_css, r"#[0-9a-fA-F]{3,8}", "Raw hex color found in styles/search.css")
        for needle in ("@media (min-width: 960px)", "overscroll-behavior: contain", "dialog.oaw-search-dialog"):
            self.assertIn(needle, search_css, f"Missing '{needle}' in styles/search.css")

        masthead_css = _read("styles/masthead.css")
        self.assertIn("height: 46px;", masthead_css)
        self.assertIn(".oaw-user-btn", masthead_css)
        self.assertIn(".oaw-theme-grid", masthead_css)
        self.assertIn(".oaw-pop-badge--preview", masthead_css)
        self.assertEqual(masthead_css.count(":is(:popover-open, .\\:popover-open, .is-open)"), 3)

        hub_css = _read("styles/projects-hub.css")
        for needle in (
            "@media (min-width: 760px)",
            "repeat(3, minmax(0, 1fr))",
            "grid-template-rows: auto auto 1fr auto;",
            "grid-template-rows: subgrid;",
            "grid-row: span 4;",
            "grid-template-columns: repeat(2, minmax(0, 1fr));",
            "@container card-top",
            "@container card-actions",
        ):
            self.assertIn(needle, hub_css, f"Missing '{needle}' in styles/projects-hub.css")

        for js_rel in ("src/app.js", "src/catalog.js", "src/masthead.js", "src/search.js", "src/hub.js"):
            js = _read(js_rel)
            self.assertNotIn("innerHTML", js, f"innerHTML forbidden in {js_rel}")
            js_lower = js.lower()
            self.assertNotIn("www.oaworkbench.org", js_lower, f"Legacy www.oaworkbench.org found in {js_rel}")
            for banned in self.FORBIDDEN_STRINGS:
                if banned == "masthead" and js_rel in ("src/app.js", "src/masthead.js"):
                    continue  # internal initMasthead symbol in masthead.js/app.js
                self.assertNotIn(banned, js_lower, f"Forbidden '{banned}' in {js_rel}")

        search_js = _read("src/search.js")
        for needle in (
            "export function initSearch",
            "/search-index.json",
            "https://oaworkbench.org/search-index.json",
            "https://learn.oaworkbench.org/search-index.json",
            "https://research.oaworkbench.org/search-index.json",
            "isComposing",
        ):
            self.assertIn(needle, search_js, f"Missing '{needle}' in src/search.js")

        catalog_js = _read("src/catalog.js")
        self.assertIn("title: 'Antigravity Nexus'", catalog_js)
        self.assertIn("title: 'Quiet User Interface Skills'", catalog_js)
        self.assertIn("title: 'Advanced Network Utilities'", catalog_js)
        self.assertIn("slug: 'mcp-adv-netutils'", catalog_js)
        self.assertIn("title: 'Home'", catalog_js)
        self.assertIn("title: 'Learn'", catalog_js)
        self.assertIn("title: 'Projects'", catalog_js)
        self.assertIn("title: 'Research'", catalog_js)
        self.assertIn("href: 'https://oaworkbench.org/'", catalog_js)
        self.assertIn("href: 'https://learn.oaworkbench.org/'", catalog_js)
        self.assertIn("href: 'https://research.oaworkbench.org/'", catalog_js)
        self.assertIn("status: 'preview'", catalog_js)
        self.assertIn("badge: 'Open Preview'", catalog_js)
        self.assertIn("badge: 'Preview'", catalog_js)
        self.assertIn("Primary-source manuscript and historical studies", catalog_js)
        self.assertIn("svgPaths:", catalog_js)
        self.assertNotRegex(catalog_js, r"soon:\s*true")
        self.assertRegex(
            catalog_js,
            re.compile(
                r"id:\s*'research'.*?"
                r"href:\s*'https://research\.oaworkbench\.org/'.*?"
                r"svgPaths:\s*\[.*?\].*?"
                r"Primary-source manuscript and historical studies.*?"
                r"status:\s*'preview'.*?"
                r"badge:\s*'Preview'",
                re.DOTALL,
            ),
        )

        masthead_js = _read("src/masthead.js")
        self.assertIn("oaw-pop-badge--preview", masthead_js)

    def test_search_index_manifest_schema(self) -> None:
        manifest = json.loads(_read("search-index.json"))
        self.assertIsInstance(manifest, dict)

        version = manifest.get("version")
        self.assertIsInstance(version, str)
        self.assertTrue(version.strip(), "search-index.json version must be non-empty")

        updated_at = manifest.get("updated_at")
        self.assertIsInstance(updated_at, str)
        self.assertRegex(updated_at, r"^\d{4}-\d{2}-\d{2}$")

        self.assertEqual(manifest.get("pillar"), "projects")

        entries = manifest.get("entries")
        self.assertIsInstance(entries, list)
        self.assertGreaterEqual(len(entries), 13)

        seen_ids: set[str] = set()
        seen_urls: set[str] = set()

        for entry in entries:
            self.assertIsInstance(entry, dict)
            for field in ("id", "title", "category", "summary"):
                val = entry.get(field)
                self.assertIsInstance(val, str, f"Entry {entry!r} field {field} must be str")
                self.assertTrue(val.strip(), f"Entry {entry!r} field {field} must be non-empty")

            self.assertEqual(entry.get("pillar"), "projects")

            keywords = entry.get("keywords")
            self.assertIsInstance(keywords, list)
            self.assertGreater(len(keywords), 0, f"Entry {entry['id']} keywords must be non-empty")
            for kw in keywords:
                self.assertIsInstance(kw, str)
                self.assertTrue(kw.strip(), f"Entry {entry['id']} contains blank keyword")

            url = entry.get("url")
            self.assertIsInstance(url, str)
            self.assertTrue(
                url.startswith("https://projects.oaworkbench.org/"),
                f"Unexpected entry url: {url}",
            )

            entry_id = entry["id"]
            self.assertNotIn(entry_id, seen_ids, f"Duplicate entry id: {entry_id}")
            seen_ids.add(entry_id)

            parts = urlsplit(url)
            norm_url = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), parts.query, parts.fragment))
            self.assertNotIn(norm_url, seen_urls, f"Duplicate normalized url: {norm_url}")
            seen_urls.add(norm_url)

        self.assertTrue(any(e["title"] == "OAW Projects Hub" for e in entries))
        categories = {e["category"] for e in entries}
        for required_cat in ("Overview", "Demo", "Docs", "Capability"):
            self.assertIn(required_cat, categories)

        for project_name in (
            "Antigravity Nexus",
            "Quiet User Interface Skills",
            "Advanced Network Utilities",
        ):
            project_entries = [e for e in entries if project_name in e["title"]]
            project_cats = {e["category"] for e in project_entries}
            for required_cat in ("Overview", "Demo", "Docs", "Capability"):
                self.assertIn(
                    required_cat,
                    project_cats,
                    f"Missing {required_cat} entry for {project_name} in search-index.json",
                )

    def test_robots_sitemap_and_indexing_hygiene(self) -> None:
        robots = _read("robots.txt")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertNotIn("Disallow: /", robots)
        self.assertIn("Sitemap: https://projects.oaworkbench.org/sitemap.xml", robots)
        self.assertIn("Sitemap: https://oaworkbench.org/sitemap.xml", robots)
        self.assertIn("Sitemap: https://learn.oaworkbench.org/sitemap.xml", robots)
        self.assertNotIn("www.oaworkbench.org", robots)

        sitemap_raw = _read("sitemap.xml")
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        root = ET.fromstring(sitemap_raw)
        self.assertEqual(root.tag, f"{ns}urlset")
        self.assertEqual(len(list(root)), 10)

        expected_locs = [
            "https://projects.oaworkbench.org/",
            "https://projects.oaworkbench.org/agy-nexus-mcp/",
            "https://projects.oaworkbench.org/agy-nexus-mcp/demo/",
            "https://projects.oaworkbench.org/agy-nexus-mcp/docs/",
            "https://projects.oaworkbench.org/quiet-ui-skills/",
            "https://projects.oaworkbench.org/quiet-ui-skills/demo/",
            "https://projects.oaworkbench.org/quiet-ui-skills/docs/",
            "https://projects.oaworkbench.org/mcp-adv-netutils/",
            "https://projects.oaworkbench.org/mcp-adv-netutils/demo/",
            "https://projects.oaworkbench.org/mcp-adv-netutils/docs/",
        ]
        locs: list[str] = []
        for url_el in root.findall(f"{ns}url"):
            loc_el = url_el.find(f"{ns}loc")
            lastmod_el = url_el.find(f"{ns}lastmod")
            self.assertIsNotNone(loc_el)
            self.assertIsNotNone(lastmod_el)
            loc_text = (loc_el.text or "").strip() if loc_el is not None else ""
            lastmod_text = (lastmod_el.text or "").strip() if lastmod_el is not None else ""
            self.assertRegex(lastmod_text, r"^\d{4}-\d{2}-\d{2}$")
            locs.append(loc_text)

        self.assertEqual(len(locs), 10)
        self.assertEqual(len(set(locs)), 10)
        self.assertEqual(locs, expected_locs)

        index_html = _read("index.html")
        self.assertIn('<link rel="canonical" href="https://projects.oaworkbench.org/" />', index_html)
        self.assertEqual(len(re.findall(r'<link\b[^>]*rel=["\']canonical["\']', index_html, re.I)), 1)

        not_found_html = _read("404.html")
        self.assertIn('<meta name="robots" content="noindex" />', not_found_html)
        self.assertNotIn('rel="canonical"', not_found_html)
        self.assertNotRegex(not_found_html, r'rel=["\']canonical["\']')


if __name__ == "__main__":
    unittest.main()
