# Open Agentic Workbench — Projects Hub

Static entry portal for [`projects.oaworkbench.org`](https://projects.oaworkbench.org/) built with zero-dependency HTML, layered Quiet UI CSS tokens, and native Browser ESM (`popover="auto"` + `CSS Anchor Positioning` with viewport-clamped fallback).

## Features

- **Unified 46px Top Navigation Bar**:
  - Far-left `OAW Projects` brand link + `[ All Projects ▾ ]` menu (`All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`).
  - Upper-right responsive **Search (`Ctrl+K` / `Cmd+K` / `/`)** trigger (`#btnGlobalSearch`, collapsing to a `32x32` magnifier `< 960px`) opening a lazy-loaded `Projects`-first scoped search dialog (`#oawSearchDialog`) with `Projects` vs `All OAW` toggle, **Curated Default Search List** when the query is empty, and **Sub-Project Search Federation** merging `/agy-nexus-mcp/search-index.json`, `/quiet-ui-skills/search-index.json`, and the 119-entry `/mcp-adv-netutils/search-index.json` manifest (plus `oaworkbench.org`, `learn.oaworkbench.org`, and `research.oaworkbench.org` manifests in `All OAW`) with normalized-URL deduplication and a `40`-item visible cap once the visitor types a query.
  - Upper-right **4-Pillar App Launcher (`⊞`)** (`Home`, `Learn` [`Open Preview`], `Projects` [`Active`], `Research` [`Preview`]) and **`@FrankXLT ▾` User Menu** housing the **4-Color Theme Switcher** (`Pure White`, `Warm Paper`, `Dark`, `Dark Paper`) alongside the `@FrankXLT` GitHub profile link.
- **Streamlined Hero-to-Cards Landing Page**:
  - `Newsreader` editorial serif hero headline and tracked `JetBrains Mono` blue kicker transitioning directly into **Explore Projects** (all three cards visible above the fold on desktop and foldable widths, and immediately visible on mobile).
  - Symmetric `760px` 3-column CSS `subgrid` directory cards featuring upper-right monospace **Command Slug Badges** (`> agy-nexus-mcp _`, `> quiet-ui-skills _`, `> mcp-adv-netutils _`), spelled-out titles (`Antigravity Nexus` v5.2.0 featuring per-chat Overwatch lease approval, 5-tab Overwatch Studio, 8-model Gemini & Claude quota and billing telemetry, 30-day Cross-Chat Relay Room, staged IDE handoffs, and 9-chapter documentation; `Quiet User Interface Skills`; and `Advanced Network Utilities` v2.5.0 featuring 38 pure-Go diagnostic MCP tools, a 20-view 4-theme Network Studio, and 9-chapter documentation), balanced `2x2` card action buttons (`Overview`, `Demo`, `Docs`, `GitHub`), and footer navigation (`Home`, `Learn`, `Research`, `GitHub @FrankXLT`).
  - `?tool=` deep-link support (`?tool=agy-nexus-mcp`, `?tool=quiet-ui-skills`, `?tool=mcp-adv-netutils`) highlighting the matching card (`.is-selected`) and scrolling to it cleanly (with instant scroll under `prefers-reduced-motion: reduce` and silent fallback for unknown values).
- **Resilient Subpath Recovery (`404.html`)**: Consistent `46px` top bar, `Ctrl+K` scoped search, footer (`Home`, `Learn`, `Research`, `GitHub @FrankXLT`), and direct navigation back to `All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`, and `Home`.

## Verification

```bash
python3 -B -m unittest discover -s tests -v
/home/FrankXLT/.local/share/gemini-web-automation/bin/python scripts/verify_projects_hub.py
```

See [docs/WORKFLOWS.md](./docs/WORKFLOWS.md) for the living workflow contracts (`WF-01`, `WF-02`, `WF-03`).
