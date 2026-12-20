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
        "index.html", "404.html", "CNAME", ".nojekyll", "robots.txt", "sitemap.xml",
        "search-index.json", "README.md", "docs/WORKFLOWS.md", "assets/icon.svg",
        "styles/tokens.css", "styles/masthead.css", "styles/search.css", "styles/projects-hub.css",
        "src/app.js", "src/catalog.js", "src/masthead.js", "src/search.js", "src/hub.js",
    )

    FORBIDDEN_STRINGS = (
        "masthead", "oaw front door", "physical systems archive",
        "interactive demo", "bar-preview-strip", "preview-state-btn",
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
            "workflow_delta=v1.5", "WF-01", "WF-02", "WF-03", "OAW Projects", "All Projects",
            "Antigravity Nexus", "Quiet User Interface Skills", "Advanced Network Utils w/ MCP",
            "Gmail Management Skill for Gemini", "Gmail Management Skill",
            "Home", "Learn", "Projects", "Research", "@FrankXLT",
            "Pure White", "Warm Paper", "Dark", "Dark Paper",
            "Overview", "Demo", "Docs", "GitHub",
            "https://learn.oaworkbench.org/sitemap.xml", "https://oaworkbench.org/", "https://research.oaworkbench.org/",
            "mcp-adv-netutils", "gemini-gmail-skill", "13", "38", "40", "720px", "960px", "subgrid", "2x2",
            "v1.8.0", "2.7.0", "1.1.0", "26", "six quick-recovery pills",
            "Open Preview", "Preview", "Search", "Ctrl+K", "All OAW",
            "Curated Default Search List", "Sub-Project Search Federation",
            "search-index.json", "Primary-source manuscript and historical studies",
            "Overwatch", "Cross-Chat Relay Room", "5-tab Overwatch Studio", "8-model", "9-chapter",
            "12 everyday categories", "9 action tags", "Orders", "Receipts", "Statements",
        ):
            self.assertIn(needle, wf, f"Missing '{needle}' in docs/WORKFLOWS.md")

        wf_lower = wf.lower()
        for banned in self.FORBIDDEN_STRINGS:
            self.assertNotIn(banned, wf_lower, f"Forbidden string '{banned}' found in docs/WORKFLOWS.md")
        self.assertNotIn("two-doorway", wf_lower, "Retired 'two-doorway' found in docs/WORKFLOWS.md")
        self.assertNotIn("two-doorway", _read("README.md").lower(), "Retired 'two-doorway' found in README.md")

    def test_index_and_404_parity_and_clean_copy(self) -> None:
        for page in ("index.html", "404.html"):
            raw = _read(page)
            decoded = html.unescape(raw)
            decoded_lower = decoded.lower()

            self.assertNotRegex(raw, r"<hr\b", f"<hr> found in {page}")
            self.assertNotIn("www.oaworkbench.org", decoded_lower, f"Legacy www.oaworkbench.org found in {page}")
            self.assertNotIn("advanced network utilities", decoded_lower, f"Legacy title 'Advanced Network Utilities' found in {page}")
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
                "Advanced Network Utils w/ MCP",
                "Gmail Management Skill",
                "Calm Gmail triage, weekly reports & built-in filters for Gemini",
                "https://projects.oaworkbench.org/gemini-gmail-skill/",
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
                "Per-chat Overwatch leases, 8-model quota & Cross-Chat Relay Room",
                "38-tool pure-Go MCP server, 20-view Network Studio & 9-chapter docs",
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
            "> gemini-gmail-skill",
            "Gmail Management Skill for Gemini",
            "Four Gemini Markdown skills with 12 everyday categories, 9 action tags (Orders, Receipts & Statements), weekly inbox reports, and built-in filter rules.",
            "Open-source developer tools you can run in one command or explore right in your browser.",
            "https://projects.oaworkbench.org/mcp-adv-netutils/",
            "https://github.com/FrankXLT/mcp-adv-netutils",
            "https://projects.oaworkbench.org/gemini-gmail-skill/demo/",
            "https://projects.oaworkbench.org/gemini-gmail-skill/docs/",
            "https://github.com/FrankXLT/gemini-gmail-skill",
            "38 pure-Go diagnostic MCP tools",
            "Geo-Ping",
            "iPerf3",
            "WAN Bufferbloat",
            "Watcher",
            "20-view 4-theme Network Studio",
            "9-chapter documentation",
            "MCP bridge with per-chat Overwatch lease approval, 5-tab Overwatch Studio, 8-model quota and billing, 30-day Cross-Chat Relay Room, and 9-chapter docs.",
            "Overview",
            "Demo",
            "Docs",
            "GitHub",
        ):
            self.assertIn(needle, index_decoded, f"Missing '{needle}' in index.html")

        retired_or_stale = (
            "hero-cmd-strip", "hero-cmd-pill", "how-it-works-section", "quickstart-box",
            "1 — Pick a Tool", "33-tool", "33 MCP", "41.5 MB", "11.4 MB", "two-doorway", "v2.5.0",
        )
        for rel in ("index.html", "404.html", "src/catalog.js", "src/hub.js", "search-index.json"):
            content = html.unescape(_read(rel)) if rel.endswith(".html") else _read(rel)
            content_lower = content.lower()
            for banned in retired_or_stale:
                self.assertNotIn(banned.lower(), content_lower, f"Retired or stale '{banned}' found in {rel}")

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
            "@media (min-width: 720px)", "repeat(2, minmax(0, 1fr))", "grid-template-rows: auto auto 1fr auto auto auto 1fr auto;",
            "grid-template-rows: subgrid;", "grid-row: span 4;", "grid-template-columns: repeat(2, minmax(0, 1fr));",
            "@container card-top", "@container card-actions", ".project-hub-card.is-selected", "scroll-margin-top: 64px",
        ):
            self.assertIn(needle, hub_css, f"Missing '{needle}' in styles/projects-hub.css")
        for retired_css in (".hero-cmd-strip", ".how-it-works-section", ".quickstart-box", "repeat(3, minmax(0, 1fr))"):
            self.assertNotIn(retired_css, hub_css, f"Retired '{retired_css}' found in styles/projects-hub.css")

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
            "export function initSearch", "/search-index.json", "SUBPROJECT_MANIFEST_URLS", "MAX_VISIBLE_RESULTS = 40",
            "/agy-nexus-mcp/search-index.json", "/quiet-ui-skills/search-index.json",
            "/mcp-adv-netutils/search-index.json", "/gemini-gmail-skill/search-index.json",
            "https://oaworkbench.org/search-index.json", "https://learn.oaworkbench.org/search-index.json",
            "https://research.oaworkbench.org/search-index.json", "searchEntriesWithTotal", "isComposing",
        ):
            self.assertIn(needle, search_js, f"Missing '{needle}' in src/search.js")

        hub_js = _read("src/hub.js")
        for needle in ("prefers-reduced-motion: reduce", "scrollIntoView", "tool"):
            self.assertIn(needle, hub_js, f"Missing '{needle}' in src/hub.js")
        for retired_js in ("execCommand", "btnCopyQuickstart"):
            self.assertNotIn(retired_js, hub_js, f"Retired '{retired_js}' found in src/hub.js")

        catalog_js = _read("src/catalog.js")
        for needle in (
            "title: 'Antigravity Nexus'", "title: 'Quiet User Interface Skills'", "title: 'Advanced Network Utils w/ MCP'",
            "title: 'Gmail Management Skill'", "title: 'Gmail Management Skill for Gemini'",
            "slug: 'mcp-adv-netutils'", "slug: 'gemini-gmail-skill'",
            "title: 'Home'", "title: 'Learn'", "title: 'Projects'", "title: 'Research'",
            "href: 'https://oaworkbench.org/'", "href: 'https://learn.oaworkbench.org/'", "href: 'https://research.oaworkbench.org/'",
            "href: 'https://projects.oaworkbench.org/gemini-gmail-skill/'",
            "Calm Gmail triage, weekly reports & built-in filters for Gemini",
            "status: 'preview'", "badge: 'Open Preview'", "badge: 'Preview'", "svgPaths:", "svgFillPaths:",
            "Primary-source manuscript and historical studies",
            "Per-chat Overwatch leases, 8-model quota & Cross-Chat Relay Room",
            "MCP bridge with per-chat Overwatch lease approval, 5-tab Overwatch Studio, 8-model quota and billing, 30-day Cross-Chat Relay Room, and 9-chapter docs.",
            "38-tool pure-Go MCP server, 20-view Network Studio & 9-chapter docs",
            "38 pure-Go diagnostic MCP tools (Geo-Ping, iPerf3, WAN Bufferbloat & Watcher), a 20-view 4-theme Network Studio, and 9-chapter documentation.",
        ):
            self.assertIn(needle, catalog_js, f"Missing '{needle}' in src/catalog.js")
        for banned_cat in ("quickstart", ":2.0.0", "33", "two-doorway", "advanced network utilities"):
            self.assertNotIn(banned_cat, catalog_js.lower(), f"Stale '{banned_cat}' found in src/catalog.js")
        self.assertNotRegex(catalog_js, r"soon:\s*true")
        self.assertRegex(
            catalog_js,
            re.compile(
                r"id:\s*'research'.*?href:\s*'https://research\.oaworkbench\.org/'.*?svgPaths:\s*\[.*?\].*?"
                r"Primary-source manuscript and historical studies.*?status:\s*'preview'.*?badge:\s*'Preview'",
                re.DOTALL,
            ),
        )

        masthead_js = _read("src/masthead.js")
        self.assertIn("oaw-pop-badge--preview", masthead_js)
        self.assertIn("svgFillPaths", masthead_js)

    def test_search_index_manifest_schema(self) -> None:
        manifest = json.loads(_read("search-index.json"))
        self.assertIsInstance(manifest, dict)
        self.assertEqual(manifest.get("version"), "1.8.0")
        self.assertRegex(manifest.get("updated_at", ""), r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(manifest.get("pillar"), "projects")

        entries = manifest.get("entries")
        self.assertIsInstance(entries, list)
        self.assertEqual(len(entries), 26)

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
            self.assertTrue(isinstance(url, str) and url.startswith("https://projects.oaworkbench.org/"), f"Unexpected entry url: {url}")
            self.assertNotIn(entry["id"], seen_ids, f"Duplicate entry id: {entry['id']}")
            seen_ids.add(entry["id"])
            parts = urlsplit(url)
            norm_url = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), parts.query, parts.fragment))
            self.assertNotIn(norm_url, seen_urls, f"Duplicate normalized url: {norm_url}")
            seen_urls.add(norm_url)

        self.assertTrue(any(e["title"] == "OAW Projects Hub" for e in entries))
        for project_name in ("Antigravity Nexus", "Quiet User Interface Skills", "Advanced Network Utils w/ MCP", "Gmail Management Skill for Gemini"):
            project_cats = {e["category"] for e in entries if project_name in e["title"]}
            for required_cat in ("Overview", "Demo", "Docs", "Capability"):
                self.assertIn(required_cat, project_cats, f"Missing {required_cat} entry for {project_name} in search-index.json")

        netutils_blob = json.dumps([e for e in entries if "mcp-adv-netutils" in e["url"] or "Advanced Network Utils w/ MCP" in e["title"]])
        for stale in ("33", "2.5.0"):
            self.assertNotIn(stale, netutils_blob)
        for needle in ("2.7.0", "38", "Geo-Ping", "iPerf3", "Bufferbloat", "Watcher", "20-view", "9-chapter", "123"):
            self.assertIn(needle, netutils_blob, f"Missing '{needle}' across mcp-adv-netutils search-index.json entries")

        gmail_entries = [e for e in entries if "gemini-gmail-skill" in e["url"]]
        gmail_blob = json.dumps(gmail_entries)
        for needle in ("1.1.0", "MIT", "12 everyday categories", "9 action tags", "Orders", "Receipts", "Statements", "Receipt Spotter", "filter"):
            self.assertIn(needle, gmail_blob, f"Missing '{needle}' across gemini-gmail-skill search-index.json entries")
        gmail_urls = {e["url"] for e in gmail_entries}
        for req_url in (
            "https://projects.oaworkbench.org/gemini-gmail-skill/#skills-heading",
            "https://projects.oaworkbench.org/gemini-gmail-skill/docs/#glossary",
            "https://projects.oaworkbench.org/gemini-gmail-skill/docs/#schedules-observing",
            "https://projects.oaworkbench.org/gemini-gmail-skill/docs/#decisions",
        ):
            self.assertIn(req_url, gmail_urls, f"Missing '{req_url}' in gemini-gmail-skill search-index.json entries")

        nexus_entries = [e for e in entries if "agy-nexus-mcp" in e["url"] or "Antigravity Nexus" in e["title"]]
        nexus_blob = json.dumps(nexus_entries)
        self.assertNotIn("two-doorway", nexus_blob.lower())
        for needle in ("Overwatch", "lease", "5-tab", "8-model", "billing", "Cross-Chat Relay Room", "30-day", "9-chapter"):
            self.assertIn(needle, nexus_blob, f"Missing '{needle}' across agy-nexus-mcp search-index.json entries")
        nexus_urls = {e["url"] for e in nexus_entries}
        for required_url in (
            "https://projects.oaworkbench.org/agy-nexus-mcp/#capabilities",
            "https://projects.oaworkbench.org/agy-nexus-mcp/#studio-preview",
            "https://projects.oaworkbench.org/agy-nexus-mcp/demo/#relays",
        ):
            self.assertIn(required_url, nexus_urls, f"Missing '{required_url}' in agy-nexus-mcp search-index.json entries")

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
        self.assertEqual(len(list(root)), 13)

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
            "https://projects.oaworkbench.org/gemini-gmail-skill/",
            "https://projects.oaworkbench.org/gemini-gmail-skill/demo/",
            "https://projects.oaworkbench.org/gemini-gmail-skill/docs/",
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

        self.assertEqual(len(locs), 13)
        self.assertEqual(len(set(locs)), 13)
        self.assertEqual(locs, expected_locs)

        index_html = _read("index.html")
        self.assertIn('<link rel="canonical" href="https://projects.oaworkbench.org/" />', index_html)
        self.assertEqual(len(re.findall(r'<link\b[^>]*rel=["\']canonical["\']', index_html, re.I)), 1)

        not_found_html = _read("404.html")
        self.assertIn('<meta name="robots" content="noindex" />', not_found_html)
        self.assertNotIn('rel="canonical"', not_found_html)
        self.assertNotRegex(not_found_html, r'rel=["\']canonical["\']')
        actions_match = re.search(r'<div class="not-found-actions">.*?</div>', not_found_html, re.DOTALL)
        self.assertIsNotNone(actions_match, "Missing .not-found-actions in 404.html")
        actions_html = actions_match.group(0) if actions_match else ""
        self.assertEqual(len(re.findall(r'<a class="project-card-btn\b', actions_html)), 6)
        self.assertIn('href="https://projects.oaworkbench.org/gemini-gmail-skill/"', actions_html)
        self.assertIn("<svg ", actions_html)


if __name__ == "__main__":
    unittest.main()
