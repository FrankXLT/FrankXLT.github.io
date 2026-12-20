/**
 * Projects-first scoped Ctrl+K / `/` search modal controller.
 * Pure Browser ESM: zero external dependencies, safe DOM APIs only, lazy manifest fetch.
 */

export const LOCAL_MANIFEST_URL = '/search-index.json';
export const SUBPROJECT_MANIFEST_URLS = Object.freeze([
  '/agy-nexus-mcp/search-index.json',
  '/quiet-ui-skills/search-index.json',
  '/mcp-adv-netutils/search-index.json',
  '/gemini-gmail-skill/search-index.json',
]);
export const REMOTE_MANIFEST_URLS = Object.freeze([
  'https://oaworkbench.org/search-index.json',
  'https://learn.oaworkbench.org/search-index.json',
  'https://research.oaworkbench.org/search-index.json',
]);
export const MAX_VISIBLE_RESULTS = 40;

const REMOTE_TIMEOUT_MS = 2500;
const REMOTE_SUMMARY_LIMIT = 4;
const SUMMARY_CATEGORY_ORDER = Object.freeze(['overview', 'hub', 'directory', 'guide', 'study']);
const SVG_NS = 'http://www.w3.org/2000/svg';
const FALLBACK_ORIGIN = 'https://projects.oaworkbench.org';
const PILLAR_PATHS = Object.freeze({
  home: ['M2.5 7.5L8 2.5l5.5 5v5.5a1 1 0 0 1-1 1h-3V10H6.5v4h-3a1 1 0 0 1-1-1z'],
  learn: ['M2.5 3.5h4A1.5 1.5 0 0 1 8 5v8a1.5 1.5 0 0 0-1.5-1.5h-4zm11 0h-4A1.5 1.5 0 0 0 8 5v8a1.5 1.5 0 0 1 1.5-1.5h4z'],
  projects: ['M8 2l5 2.8v6.4L8 14l-5-2.8V4.8zM3 4.8L8 7.6l5-2.8M8 7.6V14'],
  research: ['M2.25 5.75L8 2.5l5.75 3.25H2.25ZM4.5 5.75v6.75M8 5.75v6.75M11.5 5.75v6.75M2.25 12.5h11.5'],
});
const EXT_ARROW_PATHS = Object.freeze(['M4.75 11.25 11.25 4.75', 'M6 4.75h5.25V10']);
const PILLAR_LABELS = Object.freeze({ home: 'Home', learn: 'Learn', projects: 'Projects', research: 'Research' });

const asText = (v) => (typeof v === 'string' ? v.trim() : '');
const asId = (v) => (typeof v === 'string' ? v.trim() : typeof v === 'number' && Number.isFinite(v) ? String(v) : '');
const getBaseOrigin = () =>
  typeof window !== 'undefined' && window.location?.origin && window.location.origin !== 'null' ? window.location.origin : FALLBACK_ORIGIN;
const normalizeSourceKind = (v) => {
  const kind = asText(v).toLowerCase();
  return kind === 'subproject' || kind === 'remote' ? kind : 'local';
};
const isAllowedOriginUrl = (parsed) => parsed.protocol === 'https:' || parsed.origin === getBaseOrigin();

function resolveEntryUrl(rawUrl, baseOrigin = '') {
  const trimmed = asText(rawUrl);
  if (!trimmed || trimmed.startsWith('//') || trimmed.startsWith('/\\') || trimmed.startsWith('\\')) return '';
  if (trimmed.startsWith('/')) {
    try {
      const origin = baseOrigin ? new URL(baseOrigin, getBaseOrigin()).origin : FALLBACK_ORIGIN;
      const parsed = new URL(trimmed, origin);
      if (parsed.origin !== origin || !isAllowedOriginUrl(parsed)) return '';
      return baseOrigin ? parsed.href : `${parsed.pathname}${parsed.search}${parsed.hash}`;
    } catch { return ''; }
  }
  if (/^https?:\/\//i.test(trimmed)) {
    try {
      const parsed = new URL(trimmed);
      return isAllowedOriginUrl(parsed) ? (parsed.protocol === 'https:' ? trimmed : parsed.href) : '';
    } catch { return ''; }
  }
  if (!baseOrigin || /^[a-zA-Z][a-zA-Z\d+\-.]*:/.test(trimmed)) return '';
  try {
    const base = new URL(baseOrigin, getBaseOrigin());
    if (!isAllowedOriginUrl(base)) return '';
    const parsed = new URL(trimmed, base);
    return parsed.origin === base.origin && isAllowedOriginUrl(parsed) ? parsed.href : '';
  } catch { return ''; }
}

const isSafeSearchUrl = (rawUrl) => Boolean(resolveEntryUrl(rawUrl));

function inferPillarFromUrl(rawUrl) {
  try {
    const host = new URL(rawUrl, FALLBACK_ORIGIN).hostname.toLowerCase();
    if (host === 'oaworkbench.org') return 'home';
    return ['learn', 'research', 'projects'].find((p) => host === `${p}.oaworkbench.org`) || '';
  } catch { return ''; }
}

export function normalizeUrlKey(rawUrl) {
  const trimmed = asText(rawUrl);
  if (!trimmed || trimmed.startsWith('//') || trimmed.startsWith('/\\')) return '';
  try {
    const parsed = new URL(trimmed, getBaseOrigin());
    if (parsed.protocol !== 'https:' && parsed.protocol !== 'http:') return '';
    const path = (parsed.pathname.replace(/\/+$/, '') || '/').replace(/\/index\.html$/i, '') || '/';
    return `${parsed.origin.toLowerCase()}${path}${parsed.search}${parsed.hash}`;
  } catch { return ''; }
}

function dedupeKeywords(rawKeywords, extra = []) {
  const list = Array.isArray(rawKeywords) ? rawKeywords : typeof rawKeywords === 'string' ? rawKeywords.split(',') : [];
  const seen = new Map();
  for (const item of [...list, ...extra]) {
    const kw = asText(item);
    if (kw && !seen.has(kw.toLowerCase())) seen.set(kw.toLowerCase(), kw);
  }
  return Array.from(seen.values());
}

export function normalizeSearchEntry(rawEntry, fallbackPillar = '', baseOrigin = '', sourceKind = 'local') {
  if (!rawEntry || typeof rawEntry !== 'object') return null;
  const title = asText(rawEntry.title) || asText(rawEntry.name);
  const url = resolveEntryUrl(asText(rawEntry.url) || asText(rawEntry.href) || asText(rawEntry.path), baseOrigin);
  if (!title || !url) return null;
  const pillar = (asText(rawEntry.pillar) || asText(fallbackPillar) || inferPillarFromUrl(url) || 'projects').toLowerCase();
  const category = asText(rawEntry.category) || asText(rawEntry.section) || asText(rawEntry.kind) || asText(rawEntry.type);
  const summary = asText(rawEntry.summary) || asText(rawEntry.description) || asText(rawEntry.excerpt);
  const project = asText(rawEntry.project);
  return {
    id: asId(rawEntry.id), pillar, title, category, summary, url,
    keywords: dedupeKeywords(rawEntry.keywords, project ? [project] : []),
    sourceKind: normalizeSourceKind(asText(rawEntry.sourceKind) || sourceKind),
  };
}

function extractPayloadEntries(payload, defaultPillar = '', baseOrigin = '', sourceKind = 'local') {
  if (Array.isArray(payload)) return payload.map((item) => normalizeSearchEntry(item, defaultPillar, baseOrigin, sourceKind)).filter(Boolean);
  if (payload && typeof payload === 'object') {
    const rawList = Array.isArray(payload.entries) ? payload.entries : Array.isArray(payload.items) ? payload.items : null;
    if (rawList) {
      const pillar = (asText(payload.pillar) || asText(defaultPillar)).toLowerCase();
      const origin = asText(baseOrigin) || asText(payload.baseOrigin) || asText(payload.site_url);
      const kind = normalizeSourceKind(asText(payload.sourceKind) || sourceKind);
      return rawList.map((item) => normalizeSearchEntry(item, pillar, origin, kind)).filter(Boolean);
    }
  }
  return [];
}

export function mergeSearchManifests(localEntries, remoteOrSubprojectPayloads = []) {
  const byUrl = new Map();
  const ingest = (entries) => {
    for (const entry of entries) {
      const key = normalizeUrlKey(entry.url);
      if (!key) continue;
      const existing = byUrl.get(key);
      if (!existing) byUrl.set(key, { ...entry, keywords: [...entry.keywords] });
      else if (entry.keywords.length) existing.keywords = dedupeKeywords([...existing.keywords, ...entry.keywords]);
    }
  };
  ingest(extractPayloadEntries(localEntries, 'projects', '', 'local'));
  for (const payload of Array.isArray(remoteOrSubprojectPayloads) ? remoteOrSubprojectPayloads : []) {
    const kind = payload && typeof payload === 'object' && !Array.isArray(payload) ? asText(payload.sourceKind) || 'remote' : 'remote';
    ingest(extractPayloadEntries(payload, '', '', kind));
  }
  return Array.from(byUrl.values());
}

function scoreEntry(entry, tokens, fullQuery) {
  const title = entry.title.toLowerCase(), cat = entry.category.toLowerCase(), kw = entry.keywords.join(' ').toLowerCase();
  const summary = entry.summary.toLowerCase(), pillar = entry.pillar.toLowerCase(), url = entry.url.toLowerCase();
  const haystack = `${title} ${cat} ${pillar} ${summary} ${kw} ${url}`;
  if (tokens.some((token) => !haystack.includes(token))) return -1;
  let score = title === fullQuery ? 120 : title.startsWith(fullQuery) ? 70 : title.includes(fullQuery) ? 45 : 0;
  if (kw.includes(fullQuery) || cat.includes(fullQuery)) score += 25;
  for (const t of tokens) score += (title.includes(t) ? 12 : 0) + (kw.includes(t) ? 8 : 0) + (cat.includes(t) || pillar.includes(t) ? 6 : 0) + (summary.includes(t) || url.includes(t) ? 3 : 0);
  return score;
}

function dedupeEntriesByUrl(entries) {
  const seen = new Set(), out = [];
  for (const entry of entries) {
    const key = normalizeUrlKey(entry?.url);
    if (key) { if (seen.has(key)) continue; seen.add(key); }
    out.push(entry);
  }
  return out;
}

function selectCuratedRemoteEntries(remoteEntries) {
  const buckets = new Map();
  for (const entry of remoteEntries) {
    const pillar = asText(entry?.pillar).toLowerCase() || inferPillarFromUrl(entry?.url) || 'remote';
    if (!buckets.has(pillar)) buckets.set(pillar, []);
    buckets.get(pillar).push(entry);
  }
  const rank = (e) => {
    const cat = asText(e?.category).toLowerCase();
    const idx = SUMMARY_CATEGORY_ORDER.findIndex((c) => cat === c || cat.includes(c));
    return idx === -1 ? 99 : idx;
  };
  return Array.from(buckets.values()).flatMap((list) => [...list].sort((a, b) => rank(a) - rank(b)).slice(0, REMOTE_SUMMARY_LIMIT));
}

export function searchEntriesWithTotal(entries, query = '', scope = 'projects') {
  if (!Array.isArray(entries)) return { items: [], totalCount: 0 };
  const fullQuery = asText(query).toLowerCase(), tokens = fullQuery ? fullQuery.split(/\s+/).filter(Boolean) : [];
  if (!tokens.length) {
    const nonSub = entries.filter((item) => normalizeSourceKind(item?.sourceKind) !== 'subproject');
    const curated = scope === 'all'
      ? [...nonSub.filter((i) => normalizeSourceKind(i?.sourceKind) === 'local'), ...selectCuratedRemoteEntries(nonSub.filter((i) => normalizeSourceKind(i?.sourceKind) === 'remote'))]
      : nonSub.filter((i) => normalizeSourceKind(i?.sourceKind) === 'local' && asText(i?.pillar).toLowerCase() === 'projects');
    const deduped = dedupeEntriesByUrl(curated);
    return { items: deduped.slice(0, MAX_VISIBLE_RESULTS), totalCount: deduped.length };
  }
  const scoped = scope === 'all' ? entries : entries.filter((item) => asText(item?.pillar).toLowerCase() === 'projects');
  const ranked = [];
  for (const entry of scoped) {
    const isNorm = entry && typeof entry.title === 'string' && typeof entry.pillar === 'string' && typeof entry.category === 'string' && typeof entry.summary === 'string' && typeof entry.url === 'string' && Array.isArray(entry.keywords);
    const norm = isNorm ? entry : normalizeSearchEntry(entry);
    const score = norm ? scoreEntry(norm, tokens, fullQuery) : -1;
    if (score >= 0) ranked.push({ entry, score, isLocal: normalizeSourceKind(norm.sourceKind) === 'local' ? 1 : 0 });
  }
  ranked.sort((a, b) => (b.score !== a.score ? b.score - a.score : b.isLocal - a.isLocal));
  const deduped = dedupeEntriesByUrl(ranked.map((item) => item.entry));
  return { items: deduped.slice(0, MAX_VISIBLE_RESULTS), totalCount: deduped.length };
}

export const filterSearchEntries = (entries, query = '', scope = 'projects') => searchEntriesWithTotal(entries, query, scope).items;

function createEl(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'className') node.className = v;
    else if (k === 'textContent') node.textContent = v;
    else if (k === 'hidden') node.hidden = Boolean(v);
    else node.setAttribute(k, String(v));
  }
  for (const child of children) if (child) node.append(child);
  return node;
}

function createSvgIcon(paths) {
  const svg = document.createElementNS(SVG_NS, 'svg');
  const attrs = { width: '14', height: '14', viewBox: '0 0 16 16', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.5', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true' };
  for (const [k, v] of Object.entries(attrs)) svg.setAttribute(k, v);
  for (const d of paths) { const p = document.createElementNS(SVG_NS, 'path'); p.setAttribute('d', d); svg.append(p); }
  return svg;
}

function isExternalSearchUrl(rawUrl) {
  if (!rawUrl || rawUrl.startsWith('/')) return false;
  try {
    const origin = getBaseOrigin(), parsed = new URL(rawUrl, origin);
    if (origin.startsWith('http://localhost') || origin.startsWith('http://127.0.0.1')) {
      return parsed.origin !== FALLBACK_ORIGIN && parsed.origin !== origin;
    }
    return parsed.origin !== origin;
  } catch { return false; }
}

function buildResultItem(entry, isSelected) {
  const p = asText(entry.pillar).toLowerCase();
  const pLabel = Object.hasOwn(PILLAR_LABELS, p) ? PILLAR_LABELS[p] : (p ? `${p[0].toUpperCase()}${p.slice(1)}` : '');
  const metaText = pLabel && entry.category && pLabel.toLowerCase() !== entry.category.toLowerCase() ? `${pLabel} · ${entry.category}` : entry.category || pLabel;
  const iconPaths = Object.hasOwn(PILLAR_PATHS, p) ? PILLAR_PATHS[p] : PILLAR_PATHS.projects;
  return createEl('li', {}, [
    createEl('a', { className: `oaw-search-result${isSelected ? ' is-selected' : ''}`, href: entry.url, 'aria-selected': String(isSelected) }, [
      createEl('span', { className: 'oaw-search-result-icon', 'aria-hidden': 'true' }, [createSvgIcon(iconPaths)]),
      createEl('span', { className: 'oaw-search-result-body' }, [
        createEl('span', { className: 'oaw-search-result-head' }, [
          createEl('span', { className: 'oaw-search-result-title', textContent: entry.title }),
          metaText ? createEl('span', { className: 'oaw-search-result-meta', textContent: metaText }) : null,
        ]),
        entry.summary ? createEl('span', { className: 'oaw-search-result-summary', textContent: entry.summary }) : null,
      ]),
      isExternalSearchUrl(entry.url) ? createEl('span', { className: 'oaw-search-result-ext', 'aria-hidden': 'true' }, [createSvgIcon(EXT_ARROW_PATHS)]) : null,
    ]),
  ]);
}

async function fetchJsonWithTimeout(url, timeoutMs) {
  const controller = typeof AbortController === 'function' ? new AbortController() : null;
  const timer = controller ? globalThis.setTimeout(() => controller.abort(), timeoutMs) : null;
  try {
    const res = await fetch(url, { headers: { Accept: 'application/json' }, ...(controller ? { signal: controller.signal } : {}) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } finally { if (timer !== null) globalThis.clearTimeout(timer); }
}

function createManifestStore(onSubprojectsReady) {
  let localEntries = null, localPromise = null, localError = false;
  let subprojectPayloads = null, subprojectPromise = null;
  let remotePayloads = null, remotePromise = null, remoteAllFailed = false;
  const getEntriesForScope = (scope) => {
    const local = localEntries || [], subs = subprojectPayloads || [];
    return scope === 'all' ? mergeSearchManifests(local, [...subs, ...(remotePayloads || [])]) : mergeSearchManifests(local, subs);
  };
  const ensureLocal = () => (localPromise ??= fetchJsonWithTimeout(LOCAL_MANIFEST_URL, REMOTE_TIMEOUT_MS)
    .then((p) => { localError = false; localEntries = mergeSearchManifests(p, []); return localEntries; })
    .catch(() => { localPromise = null; localEntries = null; localError = true; return []; }));
  const ensureSubprojects = () => {
    if (subprojectPayloads) return Promise.resolve(subprojectPayloads);
    if (!subprojectPromise) {
      subprojectPromise = Promise.allSettled(
        SUBPROJECT_MANIFEST_URLS.map((url) =>
          fetchJsonWithTimeout(url, REMOTE_TIMEOUT_MS).then((p) => {
            const resolved = new URL(url, getBaseOrigin()).href;
            if (Array.isArray(p)) return { pillar: 'projects', sourceKind: 'subproject', baseOrigin: resolved, entries: p };
            return p && typeof p === 'object'
              ? { ...p, pillar: asText(p.pillar) || 'projects', sourceKind: 'subproject', baseOrigin: asText(p.baseOrigin) || asText(p.site_url) || resolved }
              : null;
          })),
      ).then((settled) => {
        const payloads = settled.filter((r) => r.status === 'fulfilled' && r.value).map((r) => r.value);
        if (payloads.length === 0) { subprojectPromise = null; subprojectPayloads = null; return []; }
        subprojectPayloads = payloads;
        onSubprojectsReady?.();
        return subprojectPayloads;
      }).catch(() => { subprojectPromise = null; subprojectPayloads = null; return []; });
    }
    return subprojectPromise;
  };
  const ensureRemote = () => (remotePromise ??= Promise.allSettled(
    REMOTE_MANIFEST_URLS.map((url) =>
      fetchJsonWithTimeout(url, REMOTE_TIMEOUT_MS).then((p) => {
        const baseOrigin = new URL(url).origin, pillar = inferPillarFromUrl(url);
        if (Array.isArray(p)) return { pillar, sourceKind: 'remote', baseOrigin, entries: p };
        return p && typeof p === 'object' ? { ...p, pillar: asText(p.pillar) || pillar, sourceKind: 'remote', baseOrigin } : null;
      })),
  ).then((settled) => {
    const payloads = settled.filter((r) => r.status === 'fulfilled' && r.value).map((r) => r.value);
    if (payloads.length === 0) { remoteAllFailed = true; remotePromise = null; remotePayloads = null; return []; }
    remoteAllFailed = false; remotePayloads = payloads; return remotePayloads;
  }).catch(() => { remoteAllFailed = true; remotePromise = null; remotePayloads = null; return []; }));
  return {
    async loadScope(scope) {
      try {
        void ensureSubprojects();
        if (scope !== 'all') {
          await ensureLocal();
          return { entries: getEntriesForScope('projects'), failed: localError };
        }
        await Promise.all([ensureLocal(), ensureRemote()]);
        return { entries: getEntriesForScope('all'), failed: localError && remoteAllFailed };
      } catch {
        return { entries: [], failed: true };
      }
    },
    getEntriesForScope,
    hasScopeCached: (scope) => (scope === 'all' ? Boolean(localEntries && remotePayloads) : Boolean(localEntries)),
  };
}

function isEditableElement(el) {
  if (!(el instanceof Element)) return false;
  if (el.matches('input, textarea, select, [contenteditable]')) return el.getAttribute('contenteditable') !== 'false';
  return Boolean(el.closest('[contenteditable]:not([contenteditable="false"])'));
}

function updateSelection(resultsEl, nextIndex) {
  const items = Array.from(resultsEl.querySelectorAll('a.oaw-search-result'));
  if (!items.length) return -1;
  const normalized = ((nextIndex % items.length) + items.length) % items.length;
  items.forEach((item, i) => { item.classList.toggle('is-selected', i === normalized); item.setAttribute('aria-selected', String(i === normalized)); });
  items[normalized].scrollIntoView?.({ block: 'nearest' });
  return normalized;
}

function setupBackdropClose(dialog) {
  if ('closedBy' in HTMLDialogElement.prototype) return;
  let downOnBackdrop = false;
  dialog.addEventListener('pointerdown', (e) => { downOnBackdrop = e.target === dialog; });
  dialog.addEventListener('pointerup', (e) => { if (downOnBackdrop && e.target === dialog && dialog.open) dialog.close(); downOnBackdrop = false; });
  dialog.addEventListener('pointercancel', () => { downOnBackdrop = false; });
}

function renderSearchState(els, state) {
  const { clearBtn, statusEl, resultsEl, emptyEl, emptyMsgEl, expandBtn } = els;
  const scopeLabel = state.scope === 'all' ? 'All OAW' : 'Projects';
  const trimmed = state.query.trim();
  if (clearBtn) clearBtn.hidden = state.query.length === 0;
  if (state.loading) {
    if (statusEl) statusEl.textContent = `Loading ${scopeLabel}...`;
    resultsEl.replaceChildren(); resultsEl.hidden = true;
    if (emptyEl) emptyEl.hidden = true;
    return;
  }
  const { items: matches, totalCount } = searchEntriesWithTotal(state.entries, state.query, state.scope);
  if (!matches.length) {
    state.selectedIndex = -1;
    resultsEl.replaceChildren(); resultsEl.hidden = true;
    if (statusEl) statusEl.textContent = state.failed ? `${scopeLabel} unavailable` : '0 results';
    if (emptyEl) emptyEl.hidden = false;
    if (emptyMsgEl) emptyMsgEl.textContent = state.failed ? `${scopeLabel} search index is temporarily unavailable.` : trimmed ? `No ${scopeLabel} matches for "${trimmed}".` : `No ${scopeLabel} entries available.`;
    if (expandBtn) expandBtn.hidden = state.scope !== 'projects';
    return;
  }
  state.selectedIndex = Math.max(0, Math.min(state.selectedIndex, matches.length - 1));
  if (emptyEl) emptyEl.hidden = true;
  resultsEl.hidden = false;
  resultsEl.replaceChildren(...matches.map((entry, idx) => buildResultItem(entry, idx === state.selectedIndex)));
  if (statusEl) {
    statusEl.textContent = totalCount > matches.length
      ? `Showing ${matches.length} of ${totalCount} results`
      : trimmed
        ? `${matches.length} ${matches.length === 1 ? 'result' : 'results'}`
        : `${matches.length} ${scopeLabel} ${matches.length === 1 ? 'entry' : 'entries'}`;
  }
}

function bindSearchEvents(els, state, actions) {
  const { dialog, inputEl, resultsEl, triggerBtn, clearBtn, closeBtn, expandBtn, resetBtn, scopeBtns } = els;
  const clearQuery = () => { inputEl.value = ''; state.query = ''; state.selectedIndex = 0; actions.render(); inputEl.focus({ preventScroll: true }); };
  triggerBtn?.addEventListener('click', () => (dialog.open ? actions.close() : actions.open()));
  closeBtn?.addEventListener('click', actions.close);
  clearBtn?.addEventListener('click', clearQuery);
  resetBtn?.addEventListener('click', clearQuery);
  expandBtn?.addEventListener('click', () => void actions.setScope('all', true));
  for (const btn of scopeBtns) btn.addEventListener('click', () => void actions.setScope(btn.dataset.searchScope, true));
  inputEl.addEventListener('input', () => { state.query = inputEl.value; state.selectedIndex = 0; actions.render(); });
  inputEl.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' || e.isComposing || e.keyCode === 229) return;
    const items = Array.from(resultsEl.querySelectorAll('a.oaw-search-result'));
    const href = (items[state.selectedIndex] || items[0])?.getAttribute('href') || '';
    if (!href || !isSafeSearchUrl(href)) return;
    e.preventDefault(); actions.close(); window.location.assign(href);
  });
  dialog.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.isComposing || e.keyCode === 229) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); state.selectedIndex = updateSelection(resultsEl, state.selectedIndex + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); state.selectedIndex = updateSelection(resultsEl, state.selectedIndex - 1); }
  });
  resultsEl.addEventListener('click', (e) => {
    const link = e.target instanceof Element ? e.target.closest('a.oaw-search-result') : null;
    if (link && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) actions.close();
  });
  dialog.addEventListener('close', () => { dialog.returnValue = ''; triggerBtn?.setAttribute('aria-expanded', 'false'); });
  setupBackdropClose(dialog);
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k') {
      e.preventDefault(); if (dialog.open) actions.close(); else actions.open();
    } else if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.isComposing && e.keyCode !== 229) {
      if (dialog.open || document.querySelector('dialog[open]') || isEditableElement(e.target) || isEditableElement(document.activeElement)) return;
      e.preventDefault(); actions.open();
    }
  });
}

export function initSearch({ onBeforeOpen } = {}) {
  const byId = (id) => document.getElementById(id);
  const dialog = byId('oawSearchDialog'), inputEl = byId('oawSearchInput'), resultsEl = byId('oawSearchResults');
  if (!dialog || !inputEl || !resultsEl) return null;
  const els = {
    dialog, inputEl, resultsEl, triggerBtn: byId('btnGlobalSearch'), clearBtn: byId('oawSearchClearBtn'),
    closeBtn: byId('oawSearchCloseBtn'), statusEl: byId('oawSearchStatus'), emptyEl: byId('oawSearchEmpty'),
    emptyMsgEl: byId('oawSearchEmptyMsg'), expandBtn: byId('oawSearchExpandBtn'), resetBtn: byId('oawSearchResetBtn'),
    scopeBtns: Array.from(dialog.querySelectorAll('[data-search-scope]')),
  };
  const state = { scope: 'projects', query: '', selectedIndex: 0, loading: false, failed: false, entries: [] };
  const store = createManifestStore(() => {
    if (state.loading) return;
    state.entries = store.getEntriesForScope(state.scope);
    if (dialog.open && state.query.trim()) render();
  });
  let scopeToken = 0;
  const syncScopeUi = () => {
    inputEl.placeholder = state.scope === 'all' ? 'Search All OAW...' : 'Search Projects...';
    for (const btn of els.scopeBtns) { const a = btn.dataset.searchScope === state.scope; btn.classList.toggle('is-active', a); btn.setAttribute('aria-pressed', String(a)); }
  };
  const render = () => renderSearchState(els, state);
  const setScope = async (nextScope, focusInput = false) => {
    state.scope = nextScope === 'all' ? 'all' : 'projects'; state.selectedIndex = 0; syncScopeUi();
    const token = ++scopeToken, targetScope = state.scope;
    state.loading = !store.hasScopeCached(targetScope);
    if (state.loading) render();
    try {
      const { entries, failed } = await store.loadScope(targetScope);
      if (token !== scopeToken) return;
      state.entries = entries; state.failed = failed;
    } catch {
      if (token !== scopeToken) return;
      state.entries = []; state.failed = true;
    } finally {
      if (token === scopeToken) {
        state.loading = false; render();
        if (focusInput) inputEl.focus({ preventScroll: true });
      }
    }
  };
  const open = () => {
    onBeforeOpen?.(); syncScopeUi();
    if (!dialog.open) { if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', ''); }
    els.triggerBtn?.setAttribute('aria-expanded', 'true'); inputEl.focus({ preventScroll: true }); void setScope(state.scope, false);
  };
  const close = () => {
    if (!dialog.open) return;
    if (typeof dialog.close === 'function') dialog.close(); else { dialog.removeAttribute('open'); dialog.dispatchEvent(new Event('close')); }
  };
  bindSearchEvents(els, state, { open, close, setScope, render });
  syncScopeUi();
  return { open, close, setScope };
}
