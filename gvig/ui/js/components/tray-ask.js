/* «Pedir … a la bandeja» (0.11.0, paso 4b; docs/interfaz/marca.md §2.9): el botón que crea la tarea (POST …/tray) y, en
   su lugar, el chip «en la bandeja» (enlace a la pestaña) cuando ya hay una tarea pendiente del mismo tipo y pedido.
   `trayAsk(project, type, {order, label})` devuelve el nodo; `order` es `{key, profile}` (ausente en `sheet`).
   Las pendientes se leen una vez por proyecto y se reutilizan 2 s (varios botones en la misma pantalla = una lectura);
   si la lectura falla se deja el botón: crear otra igual devuelve la que ya hay. */

import { h, replace } from '../dom.js';
import { t } from '../i18n.js';
import { api, describeError } from '../api.js';
import { to } from '../router.js';
import * as poll from '../queue-poll.js';
import { toastError, toastOk } from './toast.js';

const TTL_MS = 2000;
const cache = new Map();

function pendingOf(project) {
  const hit = cache.get(project);
  if (hit && Date.now() - hit.at < TTL_MS) return hit.promise;
  const promise = api.tray(project, 'pending').then((r) => (r && r.tasks) || [], () => []);
  cache.set(project, { at: Date.now(), promise });
  return promise;
}

export const sameTask = (task, type, order) => task.type === type && task.state === 'pending'
  && (order ? Boolean(task.order) && task.order.key === order.key && task.order.profile === order.profile : !task.order);

function chip(project, type) {
  return h('a.chip.chip-accent', { href: to.project(project, 'bandeja'), data: { slot: 'in-tray', type }, title: t('ui.tray.ask.inTrayHint') },
    '✓ ', t('ui.tray.ask.inTray'));
}

export function trayAsk(project, type, { order = null, label = t(`ui.tray.ask.${type}`) } = {}) {
  const host = h('span', { data: { slot: 'tray-ask', type } });
  const button = h('button.btn', { type: 'button', data: { act: 'tray-ask', type }, onclick: async () => {
    button.disabled = true;
    try {
      await api.trayAsk(project, order ? { type, order: { key: order.key, profile: order.profile } } : { type });
      cache.delete(project);
      toastOk(t('ui.tray.ask.done'));
      poll.refreshNow();
      replace(host, chip(project, type));
    } catch (e) { toastError(describeError(e, t)); button.disabled = false; }
  } }, label);
  replace(host, button);
  pendingOf(project).then((tasks) => {
    if (button.parentNode === host && tasks.some((x) => sameTask(x, type, order))) replace(host, chip(project, type));
  });
  return host;
}
