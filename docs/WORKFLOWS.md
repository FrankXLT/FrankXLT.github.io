# Living Workflows Baseline — OAW Projects Hub (`projects.oaworkbench.org`)

`workflow_delta=v1.1`

## Common Terms Glossary

- **`OAW Projects` Brand Link**: Bold brand anchor on the far left of the `46px` top bar (`href="/"`) that returns the visitor directly to the Projects Home landing page.
- **`All Projects ▾` Dropdown**: Rounded `32px` context switcher pill placed beside `OAW Projects`. Opens `#contextPopover` listing `All Projects` (with active checkmark), `Antigravity Nexus`, `Quiet User Interface Skills`, and `Advanced Network Utilities`.
- **9-Dot Pillar Switcher (`⊞`)**: Compact `32px` ecosystem app launcher button in the upper-right cluster opening `#pillarPopover` with one-word pillar titles: `Home`, `Learn` (`Open Preview`), `Projects` (`Active`), and `Research` (`Soon`, disabled).
- **`@FrankXLT ▾` User Menu**: Upper-right profile and appearance trigger (`#btnUserMenu`, collapsing to a `32px` GitHub icon at `<= 640px` mobile width). Opens `#userMenuPopover` containing the **4-Color Theme Switcher** (`Pure White` default, `Warm Paper`, `Dark`, `Dark Paper`) and the `@FrankXLT` GitHub profile link.
- **Command Slug Pill**: Monospace pill (`> agy-nexus-mcp _`, `> quiet-ui-skills _`, and `> mcp-adv-netutils _`) with a blue leading caret and a gentle breathing underscore cursor (`prefers-reduced-motion` static fallback).
- **Spelled-Out Project Names & Action Links**: Body headings, quickstart toggles, and project directory cards spell out `Antigravity Nexus`, `Quiet User Interface Skills`, and `Advanced Network Utilities` in full inside the **Symmetric 760px Three-Column Explore Grid** (`< 760px` single-column stack, `>= 760px` three equal-width columns via CSS subgrid with an explicit four-track cascade fallback and container-aware header/slug sizing) and a **Balanced 2x2 Action Button Footer** (`Overview` and `Demo` on row 1, `Docs` and `GitHub` on row 2).

---

## Bound Workflows

### WF-01 — Projects Hub Landing Page & Three-Project Quickstart Toggle
- **Trigger**: Visitor loads `/` (`index.html`), optionally with `?tool=agy-nexus-mcp`, `?tool=quiet-ui-skills`, or `?tool=mcp-adv-netutils`, or clicks a hero Command Slug Pill or showcase toggle button.
- **Expected UI Behavior**:
  1. Centered `1080px` editorial hero displays the tracked blue mono kicker (`OPEN-SOURCE DEVELOPER TOOLS`), `Newsreader` serif headline (*"Tools Built for Calm Multi-Model Engineering"*), plain-language subtitle, and centered `> agy-nexus-mcp _`, `> quiet-ui-skills _`, and `> mcp-adv-netutils _` pills.
  2. Directly below the hero pills, the soft-tinted 3-step showcase (`1 — Pick a Tool`, `2 — Try the Browser Demo` with plain browser demo description, `3 — Run in One Command`) renders the crisp quickstart panel (`src/hub.js`) toggling cleanly between `Antigravity Nexus`, `Quiet User Interface Skills`, and `Advanced Network Utilities` commands with `Copy` -> `Copied!` feedback and `Overview · Demo · Docs` links.
  3. Below the showcase frame, **Explore Projects** renders a responsive `760px` 3-column CSS subgrid (with an explicit four-track cascade fallback) aligning each card's top icon-and-slug bar (`36x36` icon well top-left, breathing slug pill top-right with container-aware sizing), spelled-out project title, plain-language summary description, and balanced `2x2` action button footer (`Overview` and `Demo` on row 1, `Docs` and `GitHub` on row 2) across `760px`, `860px` unfolded foldable, `900px` tablet, and `1440px` desktop widths, collapsing cleanly to 1 column below `760px`.

### WF-02 — Unified `46px` Top Bar, Left Context Pill, Pillar Switcher & User Theme Menu
- **Trigger**: Visitor interacts with `#btnContextSwitcher`, `#btnPillarSwitcher`, or `#btnUserMenu` on desktop (`1440px`), foldable (`900px`), or mobile (`390px`), or loads `?theme=` / `?open=`.
- **Expected UI Behavior**:
  1. Left cluster displays `OAW Projects` + `[ All Projects ▾ ]` opening a single clean list (`All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`).
  2. Right cluster displays only two `32px` controls: the **9-Dot Pillar Switcher (`⊞`)** (`#pillarPopover`, where `Home` opens canonical `https://oaworkbench.org/` directly with zero `www.` redirect hop, `Learn` displays the `Open Preview` badge and opens `https://learn.oaworkbench.org/`, alongside `Projects` [`Active`] and `Research` [`Soon`]) and **`@FrankXLT ▾`** (`#btnUserMenu`), which opens the 4-color theme grid (`Pure White`, `Warm Paper`, `Dark`, `Dark Paper`) synced to `localStorage` (`oaw_theme_v99`) and cross-tab `storage` events above the `@FrankXLT` GitHub profile link.
  3. At `<= 640px` (`390px` phone width), the `@FrankXLT` label and chevron collapse so `#btnUserMenu` becomes a crisp `32px` icon button and the single-row `46px` top bar maintains `0px` horizontal overflow; native `popover="auto"` handles mutual exclusion and `Escape`, and `clampPopover` keeps open popovers strictly inside the viewport with `>= 8px` edge padding.

### WF-03 — Static GitHub Pages Fallback (`404.html`) & Accessibility Contracts
- **Trigger**: Visitor hits an unmapped subpath (rendered by `404.html`) or browses with reduced motion or JavaScript disabled.
- **Expected UI Behavior**:
  1. `404.html` renders the identical `46px` top bar (`OAW Projects`, `[ All Projects ▾ ]`, `⊞` including the `Open Preview` badge on `Learn` inside `#pillarPopover`, `@FrankXLT ▾`) and footer (`Home` pointing directly to canonical `https://oaworkbench.org/` with zero `www.` redirect hop, `Learn` pointing to `https://learn.oaworkbench.org/`, and `GitHub @FrankXLT`) using root-relative `/styles/...`, `/src/...`, and `/assets/...` paths so nested missing paths recover without broken assets.
  2. Recovery actions guide visitors back to `All Projects`, `Antigravity Nexus`, `Quiet User Interface Skills`, `Advanced Network Utilities`, or `Home` (opening canonical `https://oaworkbench.org/` directly with zero `www.` redirect hop).
  3. Zero `<hr>` horizontal dividers, zero `!important` rules in stylesheets, `>= 11px` font floor, and no preview scaffolding or insider jargon anywhere in visible text.

---

## Crawler & Indexing Hygiene

- **`robots.txt`**: Declares `Allow: /` alongside all three `Sitemap:` directives for `https://projects.oaworkbench.org/sitemap.xml`, `https://oaworkbench.org/sitemap.xml`, and `https://learn.oaworkbench.org/sitemap.xml`.
- **`sitemap.xml`**: Lists the 10 live `200` routes: `/` plus the trailing-slash `Overview`, `Demo`, and `Docs` URLs for `Antigravity Nexus` (`agy-nexus-mcp`), `Quiet User Interface Skills` (`quiet-ui-skills`), and `Advanced Network Utilities` (`mcp-adv-netutils`).
- **Canonical & Noindex Metadata**: Homepage `index.html` declares `<link rel="canonical" href="https://projects.oaworkbench.org/" />`, `404.html` declares `<meta name="robots" content="noindex" />` without a canonical tag, and all `Home` links point directly to `https://oaworkbench.org/`.
