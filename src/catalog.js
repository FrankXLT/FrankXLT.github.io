/**
 * OAW Projects Hub catalog data & top navigation popovers.
 * Pure vanilla Browser ESM with zero external dependencies.
 */

export const THEMES = [
  { id: 'white', label: 'Pure White', scheme: 'light' },
  { id: 'paper', label: 'Warm Paper', scheme: 'light' },
  { id: 'dark', label: 'Dark', scheme: 'dark' },
  { id: 'dark-paper', label: 'Dark Paper', scheme: 'dark' },
];

export const PILLARS = [
  {
    id: 'home',
    title: 'Home',
    href: 'https://oaworkbench.org/',
    svgPaths: ['M2.5 7.5L8 2.5l5.5 5v5.5a1 1 0 0 1-1 1h-3V10H6.5v4h-3a1 1 0 0 1-1-1z'],
    desc: 'Open Agentic Workbench overview',
    status: 'link',
  },
  {
    id: 'learn',
    title: 'Learn',
    href: 'https://learn.oaworkbench.org/',
    svgPaths: [
      'M2.5 3.5h4A1.5 1.5 0 0 1 8 5v8a1.5 1.5 0 0 0-1.5-1.5h-4zm11 0h-4A1.5 1.5 0 0 0 8 5v8a1.5 1.5 0 0 1 1.5-1.5h4z',
    ],
    desc: 'Interactive engineering worlds, chemistry & equations',
    status: 'preview',
    badge: 'Open Preview',
  },
  {
    id: 'projects',
    title: 'Projects',
    href: '/',
    svgPaths: ['M8 2l5 2.8v6.4L8 14l-5-2.8V4.8zM3 4.8L8 7.6l5-2.8M8 7.6V14'],
    desc: 'Open-source developer tools & browser demos',
    status: 'active',
    badge: 'Active',
  },
  {
    id: 'research',
    title: 'Research',
    href: 'https://research.oaworkbench.org/',
    svgPaths: [
      'M2.25 5.75L8 2.5l5.75 3.25H2.25ZM4.5 5.75v6.75M8 5.75v6.75M11.5 5.75v6.75M2.25 12.5h11.5',
    ],
    desc: 'Primary-source manuscript and historical studies',
    status: 'preview',
    badge: 'Preview',
  },
];

export const PROJECT_DROPDOWN_ITEMS = [
  {
    id: 'all-projects',
    title: 'All Projects',
    desc: 'Open-source developer tools & browser demos',
    icon: 'fa-solid fa-layer-group',
    href: '/',
    active: true,
  },
  {
    id: 'agy-nexus-mcp',
    title: 'Antigravity Nexus',
    desc: 'Steer Antigravity IDE, track quota % & route helper models',
    icon: 'fa-solid fa-diagram-project',
    href: 'https://projects.oaworkbench.org/agy-nexus-mcp/',
  },
  {
    id: 'quiet-ui-skills',
    title: 'Quiet User Interface Skills',
    desc: '4-theme design system, SVG compilers & DOM layout audits',
    icon: 'fa-solid fa-palette',
    href: 'https://projects.oaworkbench.org/quiet-ui-skills/',
  },
  {
    id: 'mcp-adv-netutils',
    title: 'Advanced Network Utilities',
    desc: '33-tool diagnostics MCP server, saved destinations & ECharts Studio',
    icon: 'fa-solid fa-network-wired',
    href: 'https://projects.oaworkbench.org/mcp-adv-netutils/',
  },
];

export const PROJECTS = [
  {
    id: 'agy-nexus-mcp',
    slug: 'agy-nexus-mcp',
    title: 'Antigravity Nexus',
    icon: 'fa-solid fa-diagram-project',
    summary:
      'Two-doorway MCP server to steer your local Antigravity IDE from Gemini, track Gemini and Claude quota % left, and route routine edits to helper models.',
    quickstart: 'docker run -i --rm ghcr.io/frankxlt/agy-nexus-mcp:4.2.0 --stdio',
    quickstartNote:
      'Runs the two-doorway MCP server in stdio mode — safe catalog tools work immediately without secrets.',
    urls: {
      overview: 'https://projects.oaworkbench.org/agy-nexus-mcp/',
      demo: 'https://projects.oaworkbench.org/agy-nexus-mcp/demo/',
      docs: 'https://projects.oaworkbench.org/agy-nexus-mcp/docs/',
      github: 'https://github.com/FrankXLT/agy-nexus-mcp',
    },
  },
  {
    id: 'quiet-ui-skills',
    slug: 'quiet-ui-skills',
    title: 'Quiet User Interface Skills',
    icon: 'fa-solid fa-palette',
    summary:
      'Zero-dependency 4-theme design system, deterministic SVG chart and schematic compilers, plain-language audience framing, and automated DOM layout audits.',
    quickstart:
      'git clone https://github.com/FrankXLT/quiet-ui-skills.git && cd quiet-ui-skills && ./install.sh',
    quickstartNote:
      'Installs the Antigravity plugin and portable skills for Claude Code, Cursor, Codex, and Windsurf.',
    urls: {
      overview: 'https://projects.oaworkbench.org/quiet-ui-skills/',
      demo: 'https://projects.oaworkbench.org/quiet-ui-skills/demo/',
      docs: 'https://projects.oaworkbench.org/quiet-ui-skills/docs/',
      github: 'https://github.com/FrankXLT/quiet-ui-skills',
    },
  },
  {
    id: 'mcp-adv-netutils',
    slug: 'mcp-adv-netutils',
    title: 'Advanced Network Utilities',
    icon: 'fa-solid fa-network-wired',
    summary:
      '33-tool pure-Go diagnostics MCP server (~41.5 MB / ~11.4 MB compressed Alpine image), saved destinations & 30d cron archive, and Apache ECharts Network Studio.',
    quickstart: 'docker run -i --rm ghcr.io/frankxlt/mcp-adv-netutils:2.0.0 --stdio',
    quickstartNote:
      'Runs 33 MCP tools (including manage_saved_destinations) over stdio — core diagnostics and Three-Tier ASCII cards work immediately without secrets.',
    urls: {
      overview: 'https://projects.oaworkbench.org/mcp-adv-netutils/',
      demo: 'https://projects.oaworkbench.org/mcp-adv-netutils/demo/',
      docs: 'https://projects.oaworkbench.org/mcp-adv-netutils/docs/',
      github: 'https://github.com/FrankXLT/mcp-adv-netutils',
    },
  },
];

export const USER_PROFILE = {
  handle: '@FrankXLT',
  href: 'https://github.com/FrankXLT',
  sub: 'View repositories on GitHub',
};
