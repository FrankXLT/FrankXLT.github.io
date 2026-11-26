import { initMasthead } from './masthead.js';
import { initHub } from './hub.js';

function initAll() {
  initMasthead();
  initHub();
}

/**
 * Bootstrap masthead and Projects Hub interactions once the DOM is ready.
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
