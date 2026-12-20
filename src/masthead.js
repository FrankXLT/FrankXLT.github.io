/**
 * Unified 46px OAW Projects Top Bar controller: All Projects dropdown,
 * 4-pillar switcher, @FrankXLT user menu with 4-color theme switcher, and popovers.
 */

import { PILLARS, PROJECT_DROPDOWN_ITEMS, THEMES, USER_PROFILE } from './catalog.js';

const THEME_STORAGE_KEY = 'oaw_theme_v99';
const THEME_MAP = new Map(THEMES.map((theme) => [theme.id, theme]));
const VIEWPORT_PAD = 8;

const hasNativePopover = () =>
  typeof HTMLElement !== 'undefined' && 'showPopover' in HTMLElement.prototype;

const hasAnchorCss = () =>
  typeof CSS !== 'undefined' &&
  typeof CSS.supports === 'function' &&
  CSS.supports('position-area', 'block-end');

function readStorage(key) {
  try { return window.localStorage.getItem(key); } catch { return null; }
}

function writeStorage(key, value) {
  try { window.localStorage.setItem(key, value); } catch { /* restricted storage */ }
}

function createEl(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'className') node.className = v;
    else if (k === 'textContent') node.textContent = v;
    else if (k === 'hidden') node.hidden = Boolean(v);
    else if (k === 'dataset') Object.assign(node.dataset, v);
    else node.setAttribute(k, String(v));
  }
  for (const child of children) if (child) node.append(child);
  return node;
}

const SVG_NS = 'http://www.w3.org/2000/svg';

function createSvgIcon(paths, fillPaths = []) {
  const svg = document.createElementNS(SVG_NS, 'svg');
  const attrs = {
    width: '14',
    height: '14',
    viewBox: '0 0 16 16',
    fill: 'none',
    stroke: 'currentColor',
    'stroke-width': '1.5',
    'stroke-linecap': 'round',
    'stroke-linejoin': 'round',
    'aria-hidden': 'true',
  };
  for (const [k, v] of Object.entries(attrs)) svg.setAttribute(k, v);
  for (const d of paths) {
    const path = document.createElementNS(SVG_NS, 'path');
    path.setAttribute('d', d);
    svg.append(path);
  }
  if (Array.isArray(fillPaths)) {
    for (const d of fillPaths) {
      const path = document.createElementNS(SVG_NS, 'path');
      path.setAttribute('d', d);
      path.setAttribute('fill', 'currentColor');
      path.setAttribute('stroke', 'none');
      svg.append(path);
    }
  }
  return svg;
}

function buildPopItem(item) {
  const isActive = Boolean(item.active || item.status === 'active');
  const isPreview = Boolean(item.preview || item.status === 'preview');
  const tag = item.href ? 'a' : 'button';
  const attrs = {
    className: `oaw-pop-row${isActive ? ' is-active' : ''}`,
    'aria-current': isActive ? 'page' : null,
    ...(tag === 'a' ? { href: item.href } : { type: 'button' }),
  };
  const iconNode = Array.isArray(item.svgPaths)
    ? createSvgIcon(item.svgPaths, item.svgFillPaths)
    : createEl('i', { className: item.icon });
  const trailing = item.badge
    ? createEl('span', { className: `oaw-pop-badge${isPreview ? ' oaw-pop-badge--preview' : ''}`, textContent: item.badge })
    : isActive
      ? createEl('i', { className: 'fa-solid fa-check oaw-pop-check', 'aria-hidden': 'true' })
      : null;
  return createEl('li', {}, [
    createEl(tag, attrs, [
      createEl('span', { className: 'oaw-pop-icon-well', 'aria-hidden': 'true' }, [iconNode]),
      createEl('span', { className: 'oaw-pop-row-body' }, [
        createEl('span', { className: 'oaw-pop-row-title', textContent: item.title }),
        createEl('span', { className: 'oaw-pop-row-sub', textContent: item.desc }),
      ]),
      trailing,
    ]),
  ]);
}

function renderContextPopover(container) {
  if (!container) return;
  container.replaceChildren(
    createEl('div', { className: 'oaw-pop-kicker', textContent: 'Projects' }),
    createEl('ul', { className: 'oaw-pop-list', role: 'list' }, PROJECT_DROPDOWN_ITEMS.map(buildPopItem)),
  );
}

function renderPillarPopover(container) {
  if (!container) return;
  container.replaceChildren(
    createEl('div', { className: 'oaw-pop-kicker', textContent: 'Open Agentic Workbench' }),
    createEl('ul', { className: 'oaw-pop-list', role: 'list' }, PILLARS.map(buildPopItem)),
  );
}

function renderUserMenuPopover(container, activeThemeId, onSelectTheme) {
  if (!container) return;
  const themeBtns = THEMES.map((theme) => {
    const active = theme.id === activeThemeId;
    const btn = createEl(
      'button',
      {
        type: 'button',
        className: `oaw-theme-opt${active ? ' is-active' : ''}`,
        dataset: { themeOpt: theme.id, swatch: theme.id },
        'aria-pressed': String(active),
      },
      [
        createEl('span', { className: 'oaw-swatch-dot', dataset: { swatch: theme.id }, 'aria-hidden': 'true' }),
        createEl('span', { textContent: theme.label }),
      ],
    );
    btn.addEventListener('click', () => onSelectTheme(theme.id));
    return btn;
  });

  const profileLink = createEl(
    'a',
    {
      className: 'oaw-pop-row',
      href: USER_PROFILE.href,
      target: '_blank',
      rel: 'noopener noreferrer',
    },
    [
      createEl('span', { className: 'oaw-pop-icon-well', 'aria-hidden': 'true' }, [createEl('i', { className: 'fa-brands fa-github' })]),
      createEl('span', { className: 'oaw-pop-row-body' }, [
        createEl('span', { className: 'oaw-pop-row-title', textContent: USER_PROFILE.handle }),
        createEl('span', { className: 'oaw-pop-row-sub', textContent: USER_PROFILE.sub }),
      ]),
      createEl('i', { className: 'fa-solid fa-arrow-up-right-from-square oaw-pop-ext', 'aria-hidden': 'true' }),
    ],
  );

  container.replaceChildren(
    createEl('div', { className: 'oaw-user-section' }, [
      createEl('div', { className: 'oaw-pop-kicker', textContent: 'Color Theme' }),
      createEl('div', { className: 'oaw-theme-grid', role: 'group', 'aria-label': 'Surface Color Theme' }, themeBtns),
    ]),
    createEl('div', { className: 'oaw-user-section oaw-user-profile-wrap' }, [
      createEl('div', { className: 'oaw-pop-kicker', textContent: 'GitHub Profile' }),
      profileLink,
    ]),
  );
}

function clearInlinePos(popEl) {
  popEl.style.removeProperty('position-anchor');
  popEl.style.removeProperty('position-area');
  Object.assign(popEl.style, { position: '', margin: '', inset: '', top: '', left: '' });
}

function clampPopover(popEl, triggerEl, alignRight) {
  if (!popEl || !triggerEl) return;
  clearInlinePos(popEl);
  const rect = popEl.getBoundingClientRect();
  const trig = triggerEl.getBoundingClientRect();
  const anchored = hasAnchorCss();
  const overflows =
    rect.right > window.innerWidth - VIEWPORT_PAD ||
    rect.left < VIEWPORT_PAD ||
    rect.bottom > window.innerHeight - VIEWPORT_PAD ||
    rect.top < VIEWPORT_PAD;
  if (anchored && !overflows) return;

  const maxLeft = Math.max(VIEWPORT_PAD, window.innerWidth - rect.width - VIEWPORT_PAD);
  const maxTop = Math.max(VIEWPORT_PAD, window.innerHeight - rect.height - VIEWPORT_PAD);
  const rawLeft = alignRight ? trig.right - rect.width : trig.left;
  const rawTop = Math.min(trig.bottom + 6, maxTop);
  popEl.style.setProperty('position-anchor', 'none');
  popEl.style.setProperty('position-area', 'none');
  Object.assign(popEl.style, {
    position: 'fixed',
    margin: '0',
    inset: 'auto',
    top: `${Math.round(Math.max(VIEWPORT_PAD, rawTop))}px`,
    left: `${Math.round(Math.min(Math.max(VIEWPORT_PAD, rawLeft), maxLeft))}px`,
  });
}

function createThemeController(paramTheme) {
  let currentThemeId = 'white';

  const setTheme = (themeId, persist = true) => {
    const theme = THEME_MAP.get(themeId) || THEME_MAP.get('white');
    currentThemeId = theme.id;
    document.documentElement.dataset.theme = theme.id;
    document.querySelector('meta[name="color-scheme"]')?.setAttribute('content', theme.scheme);
    for (const btn of document.querySelectorAll('[data-theme-opt]')) {
      const isActive = btn.dataset.themeOpt === theme.id;
      btn.setAttribute('aria-pressed', String(isActive));
      btn.classList.toggle('is-active', isActive);
    }
    if (persist) writeStorage(THEME_STORAGE_KEY, theme.id);
  };

  window.addEventListener('storage', (e) => {
    if (e.key === THEME_STORAGE_KEY && THEME_MAP.has(e.newValue)) setTheme(e.newValue, false);
  });

  const validParam = paramTheme && THEME_MAP.has(paramTheme) ? paramTheme : null;
  const stored = readStorage(THEME_STORAGE_KEY);
  const validStored = stored && THEME_MAP.has(stored) ? stored : null;
  setTheme(validParam || validStored || 'white', Boolean(validParam));
  return { setTheme, getTheme: () => currentThemeId };
}

function createPopoverManager(popovers) {
  const native = hasNativePopover();
  const isOpen = (el) => Boolean(el) && (native ? el.matches(':popover-open') : el.classList.contains('is-open'));
  const closeAll = (exceptEl = null) => {
    for (const { el, trigger } of popovers) {
      if (el === exceptEl) continue;
      if (native) { if (el.matches(':popover-open')) el.hidePopover(); continue; }
      if (el.classList.contains('is-open')) {
        el.classList.remove('is-open');
        el.hidden = true;
        clearInlinePos(el);
        trigger?.setAttribute('aria-expanded', 'false');
      }
    }
  };
  const openPopover = (entry) => {
    if (!entry?.el) return;
    if (native) { if (!entry.el.matches(':popover-open')) entry.el.showPopover(); return; }
    closeAll(entry.el);
    entry.el.hidden = false;
    entry.el.classList.add('is-open');
    entry.trigger?.setAttribute('aria-expanded', 'true');
    clampPopover(entry.el, entry.trigger, entry.alignRight);
  };
  for (const entry of popovers) {
    if (!entry.el.hasAttribute('popover')) entry.el.setAttribute('popover', 'auto');
    if (!native) {
      entry.el.hidden = true;
      entry.trigger?.addEventListener('click', () => (isOpen(entry.el) ? closeAll() : openPopover(entry)));
    }
    entry.el.addEventListener('toggle', (e) => {
      const open = e.newState === 'open';
      entry.trigger?.setAttribute('aria-expanded', String(open));
      if (open) clampPopover(entry.el, entry.trigger, entry.alignRight);
      else clearInlinePos(entry.el);
    });
  }
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const openEntry = popovers.find((entry) => isOpen(entry.el));
    if (!openEntry) return;
    if (!native) closeAll();
    requestAnimationFrame(() => openEntry.trigger?.focus({ preventScroll: true }));
  });
  if (!native) {
    document.addEventListener('click', (e) => {
      const path = typeof e.composedPath === 'function' ? e.composedPath() : [e.target];
      if (!popovers.some(({ el, trigger }) => path.includes(el) || path.includes(trigger))) closeAll();
    });
  }
  window.addEventListener('resize', () => {
    for (const entry of popovers) if (isOpen(entry.el)) clampPopover(entry.el, entry.trigger, entry.alignRight);
  });
  return { isOpen, openPopover, closeAll };
}

/**
 * Initialize top bar popovers (All Projects, 4-Pillar switcher, @FrankXLT user menu) and theme state.
 */
export function initMasthead() {
  const params = new URLSearchParams(window.location.search);
  const ctxPopover = document.getElementById('contextPopover');
  const pillarPopover = document.getElementById('pillarPopover');
  const userPopover = document.getElementById('userMenuPopover');
  const ctxTrigger = document.querySelector('[popovertarget="contextPopover"]') || document.getElementById('btnContextSwitcher');
  const pillarTrigger = document.querySelector('[popovertarget="pillarPopover"]') || document.getElementById('btnPillarSwitcher');
  const userTrigger = document.querySelector('[popovertarget="userMenuPopover"]') || document.getElementById('btnUserMenu');

  const popovers = [
    { id: 'contextPopover', el: ctxPopover, trigger: ctxTrigger, alignRight: false },
    { id: 'pillarPopover', el: pillarPopover, trigger: pillarTrigger, alignRight: true },
    { id: 'userMenuPopover', el: userPopover, trigger: userTrigger, alignRight: true },
  ].filter((entry) => entry.el);

  const { setTheme, getTheme } = createThemeController(params.get('theme'));
  const { openPopover, closeAll: closeAllPopovers } = createPopoverManager(popovers);

  renderContextPopover(ctxPopover);
  renderPillarPopover(pillarPopover);
  renderUserMenuPopover(userPopover, getTheme(), (themeId) => setTheme(themeId, true));

  const openParam = params.get('open');
  const openMap = { context: 'contextPopover', pillar: 'pillarPopover', user: 'userMenuPopover' };
  const targetId = Object.hasOwn(openMap, openParam) ? openMap[openParam] : null;
  if (targetId) {
    const target = popovers.find((entry) => entry.id === targetId);
    if (target) requestAnimationFrame(() => { try { openPopover(target); } catch { /* detached */ } });
  }

  return { setTheme, closeAllPopovers };
}
