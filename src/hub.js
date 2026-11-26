import { PROJECTS } from './catalog.js';

const COPY_RESET_DELAY_MS = 1800;

const resolveCommand = (p) => p.quickstart ?? p.quickstartCommand ?? p.command ?? '';
const resolveCaption = (p) => p.quickstartNote ?? p.quickstartCaption ?? p.caption ?? p.summary ?? '';
const getToggleSlug = (btn) => btn?.dataset.quickstartSlug || btn?.dataset.projectSlug || '';

function findLinkHref(project, key, labelFragment) {
  const direct = project.urls?.[key] ?? project[`${key}Url`] ?? project[key];
  if (typeof direct === 'string' && direct) return direct;
  if (Array.isArray(project.links)) {
    const match = project.links.find((item) => item?.label?.toLowerCase().includes(labelFragment));
    if (match?.href) return match.href;
  }
  return project.links?.[key] ?? '#';
}

function renderQuickstartLinks(container, project) {
  if (!container) return;
  const overviewHref = findLinkHref(project, 'overview', 'overview');
  const demoHref = findLinkHref(project, 'demo', 'demo');
  const docsHref = findLinkHref(project, 'docs', 'docs');

  const overviewLink = container.querySelector('#quickstartOverviewLink');
  const demoLink = container.querySelector('#quickstartDemoLink');
  const docsLink = container.querySelector('#quickstartDocsLink');
  if (demoLink || docsLink || overviewLink) {
    if (overviewLink) overviewLink.href = overviewHref;
    if (demoLink) demoLink.href = demoHref;
    if (docsLink) docsLink.href = docsHref;
    return;
  }

  const specs = [
    { label: 'Demo', href: demoHref },
    { label: 'Docs', href: docsHref },
  ];
  container.replaceChildren(
    ...specs.map(({ label, href }) => Object.assign(document.createElement('a'), { href, textContent: label }))
  );
}

function copyWithExecCommand(text) {
  const textarea = document.createElement('textarea');
  textarea.value = text;
  textarea.setAttribute('readonly', '');
  textarea.setAttribute('aria-hidden', 'true');
  Object.assign(textarea.style, { position: 'fixed', left: '-9999px', top: '0', opacity: '0' });
  document.body.appendChild(textarea);
  textarea.select();
  let copied = false;
  try {
    copied = document.execCommand('copy');
  } catch {
    copied = false;
  }
  textarea.remove();
  return copied;
}

async function copyTextToClipboard(text) {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      return copyWithExecCommand(text);
    }
  }
  return copyWithExecCommand(text);
}

function queryHubElements() {
  const toggleSelector = '.quickstart-toggle-btn[data-quickstart-slug], .quickstart-toggle-btn[data-project-slug]';
  const els = {
    commandTextEl: document.querySelector('#quickstartCommandText'),
    captionEl: document.querySelector('#quickstartCaption'),
    copyBtn: document.querySelector('#btnCopyQuickstart'),
    copyBtnLabelEl: document.querySelector('#copyBtnLabel'),
    copyStatusEl: document.querySelector('#quickstartCopyStatus'),
    boxLinksEl: document.querySelector('.quickstart-box-links'),
    quickstartBox: document.querySelector('.quickstart-box'),
    toggleBtns: Array.from(document.querySelectorAll(toggleSelector)),
    heroPills: Array.from(document.querySelectorAll('.hero-cmd-pill[data-project-slug]')),
  };
  const hasDom =
    els.commandTextEl || els.captionEl || els.copyBtn || els.boxLinksEl || els.toggleBtns.length || els.heroPills.length;
  return hasDom ? els : null;
}

function createCopyController({ copyBtn, copyBtnLabelEl, copyStatusEl, commandTextEl }) {
  let resetTimer = null;
  let copyToken = 0;

  function clear() {
    copyToken += 1;
    if (resetTimer !== null) {
      window.clearTimeout(resetTimer);
      resetTimer = null;
    }
    copyBtn?.classList.remove('is-copied');
    if (copyBtnLabelEl) copyBtnLabelEl.textContent = 'Copy';
    if (copyStatusEl) copyStatusEl.textContent = '';
  }

  function showCopied() {
    clear();
    copyBtn?.classList.add('is-copied');
    if (copyBtnLabelEl) copyBtnLabelEl.textContent = 'Copied!';
    if (copyStatusEl) copyStatusEl.textContent = 'Command copied to clipboard';
    resetTimer = window.setTimeout(clear, COPY_RESET_DELAY_MS);
  }

  async function copyQuickstart() {
    const text = (commandTextEl?.textContent ?? '').trim();
    if (!text) return false;
    const token = ++copyToken;
    const copied = await copyTextToClipboard(text);
    if (!copied || token !== copyToken) return false;
    showCopied();
    return true;
  }

  return { clear, copyQuickstart };
}

/**
 * Initialize Projects Hub quickstart switcher, hero pill triggers, and copy feedback.
 * Returns null cleanly on pages without the quickstart section (e.g. 404.html).
 */
export function initHub({ onSelectProjectPreview } = {}) {
  const els = queryHubElements();
  if (!els) return null;

  const copyCtrl = createCopyController(els);

  function selectProject(slug, { scrollToBox = false } = {}) {
    const project = Array.isArray(PROJECTS) ? PROJECTS.find((entry) => entry?.slug === slug) : null;
    if (!project) return null;

    els.toggleBtns.forEach((btn) => {
      const isActive = getToggleSlug(btn) === project.slug;
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      btn.classList.toggle('is-active', isActive);
    });
    els.heroPills.forEach((pill) => {
      const isSelected = pill.dataset.projectSlug === project.slug;
      pill.classList.toggle('is-selected', isSelected);
      pill.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
    });

    if (els.commandTextEl) els.commandTextEl.textContent = resolveCommand(project);
    if (els.captionEl) els.captionEl.textContent = resolveCaption(project);
    renderQuickstartLinks(els.boxLinksEl, project);
    copyCtrl.clear();

    if (scrollToBox && els.quickstartBox?.scrollIntoView) {
      const prefersReduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
      els.quickstartBox.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth', block: 'center' });
    }

    onSelectProjectPreview?.(project);
    return project;
  }

  els.toggleBtns.forEach((btn) => {
    btn.addEventListener('click', () => selectProject(getToggleSlug(btn), { scrollToBox: false }));
  });
  els.heroPills.forEach((pill) => {
    pill.addEventListener('click', () => selectProject(pill.dataset.projectSlug, { scrollToBox: true }));
  });
  els.copyBtn?.addEventListener('click', () => void copyCtrl.copyQuickstart());

  const initialTool = new URLSearchParams(window.location.search).get('tool');
  if (initialTool) selectProject(initialTool, { scrollToBox: false });

  return { selectProject, copyQuickstart: copyCtrl.copyQuickstart };
}
