import { initMasthead } from './masthead.js';
import { initHub } from './hub.js';
import { initSearch } from './search.js';

function initAll() {
  const masthead = initMasthead();
  initHub();
  initSearch({ onBeforeOpen: () => masthead?.closeAllPopovers?.() });
}

/**
 * Bootstrap top bar, Projects Hub, and scoped search interactions once the DOM is ready.
 */
export function bootstrap() {
  if (document.readyState === 'loading') {
    document.removeEventListener('DOMContentLoaded', initAll);
    document.addEventListener('DOMContentLoaded', initAll, { once: true });
    return;
  }
  initAll();
}

bootstrap();
