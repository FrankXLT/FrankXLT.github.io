"""Runtime tests for src/search.js and src/hub.js executed directly in Node ESM."""
from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NETUTILS_MANIFEST = "/home/FrankXLT/agentic_workspace/projects/mcp-adv-netutils/site/search-index.json"
GMAIL_MANIFEST = "/home/FrankXLT/agentic_workspace/projects/gemini-gmail-skill/docs/search-index.json"


def _run_node_esm(script: str) -> None:
    proc = subprocess.run(["node", "--input-type=module", "-"], input=script, text=True, capture_output=True, cwd=str(ROOT))
    if proc.returncode != 0:
        raise AssertionError(f"Node ESM runtime check failed (exit {proc.returncode}):\n{proc.stderr}\n{proc.stdout}")


class SearchAndHubRuntimeTests(unittest.TestCase):
    """Exercise src/search.js federation/filtering/initSearch and src/hub.js routing in Node."""

    def test_search_normalization_merging_and_filtering(self) -> None:
        script = f"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {{ MAX_VISIBLE_RESULTS, SUBPROJECT_MANIFEST_URLS, filterSearchEntries, mergeSearchManifests, normalizeSearchEntry, searchEntriesWithTotal }} from './src/search.js';

assert.deepEqual([...SUBPROJECT_MANIFEST_URLS], [
  '/agy-nexus-mcp/search-index.json',
  '/quiet-ui-skills/search-index.json',
  '/mcp-adv-netutils/search-index.json',
  '/gemini-gmail-skill/search-index.json',
]);

const norm = normalizeSearchEntry(
  {{ id: 7, title: 'Nexus Guide', section: 'Guide', path: './guide/', summary: 'IDE steering' }},
  'Projects', 'https://projects.oaworkbench.org/agy-nexus-mcp/', 'subproject',
);
assert.equal(norm.pillar, 'projects');
assert.equal(norm.category, 'Guide');
assert.equal(norm.url, 'https://projects.oaworkbench.org/agy-nexus-mcp/guide/');
assert.equal(norm.sourceKind, 'subproject');

const localManifest = JSON.parse(fs.readFileSync('./search-index.json', 'utf8'));
assert.equal(localManifest.version, '1.8.0');
assert.equal(localManifest.entries.length, 26);

const agyItemsPayload = {{
  pillar: 'Projects', sourceKind: 'subproject', baseOrigin: 'https://projects.oaworkbench.org/agy-nexus-mcp/',
  items: [
    {{ id: 'dup-agy', title: 'Duplicate Overview', section: 'Overview', url: 'https://projects.oaworkbench.org/agy-nexus-mcp', keywords: ['extra-kw'] }},
    {{ id: 'agy-ch1', title: 'Nexus Quota Pool Deep Dive', section: 'Guide', path: './docs/#quota', summary: 'Dual pool tracking' }},
  ],
}};
const quietEntriesPayload = {{
  pillar: 'Projects', sourceKind: 'subproject', baseOrigin: 'https://projects.oaworkbench.org/quiet-ui-skills/',
  entries: [{{ id: 'qui-tok', title: 'Design Token Contrast Matrix', category: 'Docs', url: '/quiet-ui-skills/docs/#tokens', summary: 'Four-theme tokens' }}],
}};
const netutilsPath = {NETUTILS_MANIFEST!r};
const rawNetutils = fs.existsSync(netutilsPath)
  ? JSON.parse(fs.readFileSync(netutilsPath, 'utf8'))
  : {{
      pillar: 'projects',
      entries: Array.from({{ length: 123 }}, (_, i) => ({{
        id: `nu-${{i}}`, title: `Netutils Diagnostic Item ${{i}}`, category: 'Docs',
        url: `https://projects.oaworkbench.org/mcp-adv-netutils/docs/#item-${{i}}`,
        summary: 'Pure-Go diagnostic tool reference', keywords: ['diagnostic', 'pure-go'],
      }})),
    }};
const netutilsPayload = {{ ...rawNetutils, sourceKind: 'subproject', baseOrigin: 'https://projects.oaworkbench.org/mcp-adv-netutils/' }};
const gmailPath = {GMAIL_MANIFEST!r};
const rawGmail = fs.existsSync(gmailPath)
  ? JSON.parse(fs.readFileSync(gmailPath, 'utf8'))
  : {{
      pillar: 'projects',
      items: [
        {{ id: 'gm-dup', title: 'Gmail Overview Dup', section: 'Overview', path: './', url: 'https://projects.oaworkbench.org/gemini-gmail-skill/', keywords: ['gmail-extra'] }},
        {{ id: 'gm-hyg', title: 'Receipt Spotter & 90-Day Mailing-List Check', section: 'Hygiene', path: './docs/#hygiene-trials', summary: 'Paperless archive tag check', keywords: ['receipt spotter'] }},
      ],
    }};
const gmailPayload = {{ ...rawGmail, pillar: 'projects', sourceKind: 'subproject', baseOrigin: 'https://projects.oaworkbench.org/gemini-gmail-skill/' }};
const remotePayload = {{
  pillar: 'learn', sourceKind: 'remote', baseOrigin: 'https://learn.oaworkbench.org',
  entries: [
    {{ id: 'l-ov', title: 'Learn Overview', category: 'Overview', url: 'https://learn.oaworkbench.org/', summary: 'Learn portal' }},
    ...[1, 2, 3, 4, 5].map((i) => ({{ id: `l-${{i}}`, title: `Learn Topic ${{i}}`, category: 'Guide', url: `https://learn.oaworkbench.org/t${{i}}/`, summary: `Topic ${{i}}` }})),
  ],
}};

const merged = mergeSearchManifests(localManifest, [agyItemsPayload, quietEntriesPayload, netutilsPayload, gmailPayload, remotePayload]);
const agyOverview = merged.find((e) => e.url === 'https://projects.oaworkbench.org/agy-nexus-mcp/');
assert.equal(agyOverview.sourceKind, 'local', 'Local curated entry must win URL dedupe');
assert.ok(agyOverview.keywords.includes('extra-kw'), 'Deduped entry merges keywords');

const gmailOverview = merged.find((e) => e.url === 'https://projects.oaworkbench.org/gemini-gmail-skill/');
assert.equal(gmailOverview.sourceKind, 'local', 'Local gmail overview must win URL dedupe');

const receiptHits = searchEntriesWithTotal(merged, 'Receipt Spotter', 'projects');
assert.ok(receiptHits.items.some((e) => e.sourceKind === 'subproject' && e.url.includes('/gemini-gmail-skill/docs/#hygiene-trials')), 'Federated gmail manifest must match #hygiene-trials');

const emptyProjects = searchEntriesWithTotal(merged, '', 'projects');
assert.equal(emptyProjects.items.length, localManifest.entries.length);
assert.ok(emptyProjects.items.every((e) => e.sourceKind === 'local'));

const emptyAll = searchEntriesWithTotal(merged, '', 'all');
assert.ok(emptyAll.items.every((e) => e.sourceKind !== 'subproject'));
assert.ok(emptyAll.items.some((e) => e.sourceKind === 'remote'));
assert.ok(emptyAll.items.filter((e) => e.sourceKind === 'remote').length <= 4);
assert.ok(emptyAll.items.length <= MAX_VISIBLE_RESULTS);

const syntheticFlood = Array.from({{ length: 55 }}, (_, i) => ({{
  id: `flood-${{i}}`, pillar: 'projects', sourceKind: 'subproject',
  title: `Flood Probe Result ${{i}}`, category: 'Tool',
  summary: 'floodprobe federated diagnostic', keywords: ['floodprobe'],
  url: `https://projects.oaworkbench.org/mcp-adv-netutils/docs/#flood-${{i}}`,
}}));
const capped = searchEntriesWithTotal([...merged, ...syntheticFlood], 'floodprobe', 'projects');
assert.equal(MAX_VISIBLE_RESULTS, 40);
assert.equal(capped.items.length, 40);
assert.equal(capped.totalCount, 55);
assert.equal(filterSearchEntries([...merged, ...syntheticFlood], 'floodprobe', 'projects').length, 40);
"""
        _run_node_esm(script)

    def test_init_search_live_update_and_silent_subproject_fallback(self) -> None:
        script = """
import assert from 'node:assert/strict';
import { initSearch } from './src/search.js';

function createDomHarness() {
  class FakeElement {
    constructor(tag = 'div') {
      this.tag = tag; this.attrs = {}; this.children = []; this.listeners = {};
      this.hidden = false; this.textContent = ''; this.className = ''; this.dataset = {}; this.classes = new Set();
      this.classList = { toggle: (c, f) => (f ? this.classes.add(c) : this.classes.delete(c)), contains: (c) => this.classes.has(c) };
    }
    setAttribute(k, v) { this.attrs[k] = String(v); }
    getAttribute(k) { return this.attrs[k] ?? null; }
    removeAttribute(k) { delete this.attrs[k]; }
    addEventListener(t, fn) { (this.listeners[t] ??= []).push(fn); }
    dispatch(t, extra = {}) { const ev = { type: t, target: this, preventDefault() {}, ...extra }; for (const fn of this.listeners[t] || []) fn(ev); }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren(...nodes) { this.children = nodes; }
    focus() {} matches() { return false; } closest() { return null; }
  }
  class FakeDialog extends FakeElement {
    constructor() { super('dialog'); this.open = false; this.returnValue = ''; }
    showModal() { this.open = true; }
    close() { this.open = false; this.dispatch('close'); }
  }
  FakeDialog.prototype.closedBy = 'any';

  const ids = ['oawSearchInput', 'oawSearchResults', 'btnGlobalSearch', 'oawSearchClearBtn', 'oawSearchCloseBtn',
    'oawSearchStatus', 'oawSearchEmpty', 'oawSearchEmptyMsg', 'oawSearchExpandBtn', 'oawSearchResetBtn'];
  const els = Object.fromEntries(ids.map((id) => [id, new FakeElement(id)]));
  els.oawSearchDialog = new FakeDialog();
  const [sp, sa] = ['projects', 'all'].map((s) => { const b = new FakeElement('button'); b.dataset.searchScope = s; return b; });
  els.oawSearchDialog.querySelectorAll = () => [sp, sa];
  els.oawSearchResults.querySelectorAll = () => els.oawSearchResults.children.map((li) => li.children[0]).filter(Boolean);

  globalThis.Element = FakeElement; globalThis.HTMLDialogElement = FakeDialog;
  globalThis.window = { location: { origin: 'https://projects.oaworkbench.org', assign() {} } };
  globalThis.document = {
    activeElement: null, getElementById: (id) => els[id] || null, querySelector: () => null, addEventListener() {},
    createElement: (tag) => new FakeElement(tag), createElementNS: (_ns, tag) => new FakeElement(tag),
  };
  return els;
}

const flush = () => new Promise((r) => setTimeout(r, 0));
const localPayload = {
  pillar: 'projects',
  entries: [
    { id: 'loc-1', pillar: 'projects', title: 'Local Hub Entry', category: 'Overview', summary: 'Curated local', keywords: ['hub'], url: 'https://projects.oaworkbench.org/' },
    { id: 'loc-2', pillar: 'projects', title: 'Local Docs Entry', category: 'Docs', summary: 'Curated docs', keywords: ['docs'], url: 'https://projects.oaworkbench.org/mcp-adv-netutils/docs/' },
  ],
};

// Scenario A: local renders while subprojects are pending, then live-updates non-empty query
const elsA = createDomHarness();
let resolveSub;
const pendingSub = new Promise((res) => { resolveSub = res; });
globalThis.fetch = async (url) => (
  url === '/search-index.json' ? { ok: true, json: async () => localPayload }
    : url === '/gemini-gmail-skill/search-index.json' ? pendingSub : { ok: false, status: 404 }
);
const ctrlA = initSearch();
ctrlA.open();
await flush();
assert.equal(elsA.oawSearchResults.children.length, 2, 'Local entries render before subprojects settle');
assert.equal(elsA.oawSearchEmpty.hidden, true);

elsA.oawSearchInput.value = 'rfc8058-unique';
elsA.oawSearchInput.dispatch('input');
assert.equal(elsA.oawSearchResults.children.length, 0);
assert.equal(elsA.oawSearchEmpty.hidden, false);

resolveSub({
  ok: true,
  json: async () => ({ pillar: 'projects', items: [{ id: 'sub-gm-1', title: '90-Day Unsubscribe Gate', section: 'Skill', path: './release/skills/nexus-inbox-hygiene.md', summary: 'rfc8058-unique safe check', keywords: ['rfc8058-unique'] }] }),
});
await flush();
assert.equal(elsA.oawSearchResults.children.length, 1, 'Live re-render adds gemini-gmail-skill hit when ready');
assert.equal(elsA.oawSearchEmpty.hidden, true);

// Scenario B: all subproject fetches 404 or reject -> silent fallback with local entries intact
const elsB = createDomHarness();
globalThis.fetch = async (url) => {
  if (url === '/search-index.json') return { ok: true, json: async () => localPayload };
  if (url === '/agy-nexus-mcp/search-index.json') throw new Error('network down');
  return { ok: false, status: 404 };
};
const ctrlB = initSearch();
ctrlB.open();
await flush();
assert.equal(elsB.oawSearchEmpty.hidden, true, 'Fallback must not trigger unavailable empty state');
assert.equal(elsB.oawSearchResults.children.length, 2);
assert.ok(!elsB.oawSearchStatus.textContent.includes('unavailable'));
"""
        _run_node_esm(script)

    def test_init_hub_tool_selection_and_reduced_motion(self) -> None:
        script = """
import assert from 'node:assert/strict';
import { initHub } from './src/hub.js';

function setupHubEnv(search, reducedMotion) {
  const cards = ['agy-nexus-mcp', 'quiet-ui-skills', 'mcp-adv-netutils', 'gemini-gmail-skill'].map((slug) => {
    const classes = new Set(), scrollCalls = [];
    return {
      dataset: { projectSlug: slug }, scrollCalls,
      classList: { toggle: (c, f) => (f ? classes.add(c) : classes.delete(c)), contains: (c) => classes.has(c) },
      scrollIntoView(opts) { scrollCalls.push(opts); },
    };
  });
  globalThis.document = { querySelectorAll: () => cards };
  globalThis.window = { location: { search }, matchMedia: (q) => ({ matches: Boolean(reducedMotion && q === '(prefers-reduced-motion: reduce)') }) };
  return cards;
}

const smoothCards = setupHubEnv('?tool=mcp-adv-netutils', false);
initHub();
assert.deepEqual(smoothCards.map((c) => c.classList.contains('is-selected')), [false, false, true, false]);
assert.deepEqual(smoothCards[2].scrollCalls, [{ behavior: 'smooth', block: 'center' }]);

const gmailCards = setupHubEnv('?tool=gemini-gmail-skill', false);
initHub();
assert.deepEqual(gmailCards.map((c) => c.classList.contains('is-selected')), [false, false, false, true]);
assert.deepEqual(gmailCards[3].scrollCalls, [{ behavior: 'smooth', block: 'center' }]);

const reducedCards = setupHubEnv('?tool=gemini-gmail-skill', true);
initHub();
assert.deepEqual(reducedCards[3].scrollCalls, [{ behavior: 'instant', block: 'center' }]);

const unknownCards = setupHubEnv('?tool=unknown-tool', false);
initHub();
assert.ok(unknownCards.every((c) => !c.classList.contains('is-selected') && c.scrollCalls.length === 0));
"""
        _run_node_esm(script)


if __name__ == "__main__":
    unittest.main()
