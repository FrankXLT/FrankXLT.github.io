# Open Agentic Workbench — Projects Hub

Static entry portal for [`projects.oaworkbench.org`](https://projects.oaworkbench.org/) built with zero-dependency HTML, layered Quiet UI CSS tokens, and native Browser ESM (`popover="auto"` + `CSS Anchor Positioning` with viewport-clamped fallback).

## Features

- **Unified 46px Top Navigation Bar**:
  - Far-left `OAW Projects` brand link + `[ All Projects ▾ ]` menu (`All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`).
  - Upper-right responsive **Search (`Ctrl+K` / `Cmd+K` / `/`)** trigger (`#btnGlobalSearch`, collapsing to a `32x32` magnifier `< 960px`) opening a lazy-loaded `Projects`-first scoped search dialog (`#oawSearchDialog`) with `Projects` vs `All OAW` toggle backed by `search-index.json` (plus `oaworkbench.org`, `learn.oaworkbench.org`, and `research.oaworkbench.org` manifests).
  - Upper-right **4-Pillar App Launcher (`⊞`)** (`Home`, `Learn` [`Open Preview`], `Projects` [`Active`], `Research` [`Preview`]) and **`@FrankXLT ▾` User Menu** housing the **4-Color Theme Switcher** (`Pure White`, `Warm Paper`, `Dark`, `Dark Paper`) alongside the `@FrankXLT` GitHub profile link.
- **Projects Hub Landing Page**:
  - `Newsreader` editorial serif hero headline, tracked `JetBrains Mono` blue kickers, and breathing-cursor command slug pills (`> agy-nexus-mcp _`, `> quiet-ui-skills _`, `> mcp-adv-netutils _`).
  - Interactive 3-step showcase with quickstart command toggle between `Antigravity Nexus`, `Quiet User Interface Skills`, and `Advanced Network Utilities` and clipboard copy feedback.
  - **Explore Projects** directory cards in a symmetric `760px` 3-column CSS subgrid layout with balanced `2x2` card action buttons (`Overview`, `Demo`, `Docs`, `GitHub`) and footer navigation (`Home`, `Learn`, `Research`, `GitHub @FrankXLT`).
- **Resilient Subpath Recovery (`404.html`)**: Consistent `46px` top bar, `Ctrl+K` scoped search, footer (`Home`, `Learn`, `Research`, `GitHub @FrankXLT`), and direct navigation back to `All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`, and `Home`.

## Verification

```bash
python3 -B -m unittest discover -s tests -v
/home/FrankXLT/.local/share/gemini-web-automation/bin/python scripts/verify_projects_hub.py
```

See [docs/WORKFLOWS.md](./docs/WORKFLOWS.md) for the living workflow contracts (`WF-01`, `WF-02`, `WF-03`).
