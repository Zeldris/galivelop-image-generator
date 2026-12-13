/* Pastilla «Bandeja n» de la cabecera (0.11.0, paso 4a): suma las tareas pendientes de todos los proyectos
   (`store.tray`, que trae queue-poll.js con el mismo sondeo de 3 s) y se esconde a 0. Enlaza a la bandeja del proyecto
   que se está viendo si tiene pendientes; si no, a la del único proyecto con pendientes; con varios y ninguno a la
   vista, a la lista de proyectos. La tecla `B` va al mismo sitio. */

import { h, replace } from '../dom.js';
import { t } from '../i18n.js';
import * as store from '../store.js';
import * as router from '../router.js';
import { to } from '../router.js';

/** Destino de la pastilla y de `B`: la bandeja del proyecto actual (con pendientes o no, si se está en uno) o la única con tareas. */
export function trayTarget(tray = store.get('tray'), current = router.parse().project) {
  const names = Object.keys((tray && tray.projects) || {});
  if (current && (names.includes(current) || !names.length)) return to.project(current, 'bandeja');
  if (names.length === 1) return to.project(names[0], 'bandeja');
  return current ? to.project(current, 'bandeja') : to.projects();
}

export function initTrayPill(host) {
  const paint = () => {
    const tray = store.get('tray');
    host.hidden = !(tray && tray.total > 0);
    if (host.hidden) { replace(host); return; }
    const label = t('ui.tray.pill', { n: tray.total });
    replace(host, h('a.queue-pill', { href: trayTarget(tray), data: { slot: 'tray-pill' }, aria: { label: t('ui.tray.pillAria', { n: tray.total }) } },
      h('span.dot', { aria: { hidden: true } }), h('span', {}, label)));
  };
  store.subscribe('tray', paint);
  router.onChange(paint); // el destino depende del proyecto a la vista
  paint();
  return paint;
}
