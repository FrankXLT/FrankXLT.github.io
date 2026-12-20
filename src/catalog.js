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
    desc: 'Per-chat Overwatch leases, 8-model quota & Cross-Chat Relay Room',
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
    title: 'Advanced Network Utils w/ MCP',
    desc: '38-tool pure-Go MCP server, 20-view Network Studio & 9-chapter docs',
    icon: 'fa-solid fa-network-wired',
    href: 'https://projects.oaworkbench.org/mcp-adv-netutils/',
  },
  {
    id: 'gemini-gmail-skill',
    title: 'Gmail Management Skill',
    desc: 'Calm Gmail triage, weekly reports & built-in filters for Gemini',
    svgPaths: [
      'M3.35 3.75h9.3a1.6 1.6 0 0 1 1.6 1.6v5.55a1.6 1.6 0 0 1-1.6 1.6h-9.3a1.6 1.6 0 0 1-1.6-1.6V5.35a1.6 1.6 0 0 1 1.6-1.6Z',
      'M2.25 4.75L8 8.85l5.75-4.1',
    ],
    svgFillPaths: [
      'M12.6 1.1l.45 1.15 1.15.45-1.15.45-.45 1.15-.45-1.15-1.15-.45 1.15-.45z',
    ],
    href: 'https://projects.oaworkbench.org/gemini-gmail-skill/',
  },
];

export const PROJECTS = [
  {
    id: 'agy-nexus-mcp',
    slug: 'agy-nexus-mcp',
    title: 'Antigravity Nexus',
    icon: 'fa-solid fa-diagram-project',
    summary:
      'MCP bridge with per-chat Overwatch lease approval, 5-tab Overwatch Studio, 8-model quota and billing, 30-day Cross-Chat Relay Room, and 9-chapter docs.',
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
    title: 'Advanced Network Utils w/ MCP',
    icon: 'fa-solid fa-network-wired',
    summary:
      '38 pure-Go diagnostic MCP tools (Geo-Ping, iPerf3, WAN Bufferbloat & Watcher), a 20-view 4-theme Network Studio, and 9-chapter documentation.',
    urls: {
      overview: 'https://projects.oaworkbench.org/mcp-adv-netutils/',
      demo: 'https://projects.oaworkbench.org/mcp-adv-netutils/demo/',
      docs: 'https://projects.oaworkbench.org/mcp-adv-netutils/docs/',
      github: 'https://github.com/FrankXLT/mcp-adv-netutils',
    },
  },
  {
    id: 'gemini-gmail-skill',
    slug: 'gemini-gmail-skill',
    title: 'Gmail Management Skill for Gemini',
    svgPaths: [
      'M3.35 3.75h9.3a1.6 1.6 0 0 1 1.6 1.6v5.55a1.6 1.6 0 0 1-1.6 1.6h-9.3a1.6 1.6 0 0 1-1.6-1.6V5.35a1.6 1.6 0 0 1 1.6-1.6Z',
      'M2.25 4.75L8 8.85l5.75-4.1',
    ],
    svgFillPaths: [
      'M12.6 1.1l.45 1.15 1.15.45-1.15.45-.45 1.15-.45-1.15-1.15-.45 1.15-.45z',
    ],
    summary:
      'Four Gemini Markdown skills with 12 everyday categories, 9 action tags (Orders, Receipts & Statements), weekly inbox reports, and built-in filter rules.',
    urls: {
      overview: 'https://projects.oaworkbench.org/gemini-gmail-skill/',
      demo: 'https://projects.oaworkbench.org/gemini-gmail-skill/demo/',
      docs: 'https://projects.oaworkbench.org/gemini-gmail-skill/docs/',
      github: 'https://github.com/FrankXLT/gemini-gmail-skill',
    },
  },
];

export const USER_PROFILE = {
  handle: '@FrankXLT',
  href: 'https://github.com/FrankXLT',
  sub: 'View repositories on GitHub',
};
