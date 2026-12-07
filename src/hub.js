import { PROJECTS } from './catalog.js';

/**
 * Initialize Projects Hub card selection and `?tool=` query routing.
 * Returns null cleanly on pages without project hub cards (e.g. 404.html).
 */
export function initHub({ onSelectProjectPreview } = {}) {
  const cards = Array.from(document.querySelectorAll('.project-hub-card[data-project-slug]'));
  if (cards.length === 0) return null;

  function selectProject(slug, { scroll = true } = {}) {
    const project = Array.isArray(PROJECTS) ? PROJECTS.find((entry) => entry?.slug === slug) : null;
    if (!project) return null;

    let targetCard = null;
    cards.forEach((card) => {
      const isSelected = card.dataset.projectSlug === project.slug;
      card.classList.toggle('is-selected', isSelected);
      if (isSelected) targetCard = card;
    });

    if (scroll && targetCard?.scrollIntoView) {
      const prefersReduced = Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches);
      targetCard.scrollIntoView({ behavior: prefersReduced ? 'instant' : 'smooth', block: 'center' });
    }

    onSelectProjectPreview?.(project);
    return project;
  }

  const initialTool = new URLSearchParams(window.location.search).get('tool');
  if (initialTool) {
    selectProject(initialTool, { scroll: true });
  }

  return { selectProject };
}
