/* Entrega por carpetas de un proyecto con hoja de marca (docs/interfaz/marca.md §2.8, docs/api.md): la tarjeta que sustituye
   a la caja «Entregada» (raíz, aprobadas/, pendiente/, descartes/ con su ruta copiable), el LEEME de solo lectura, la
   confirmación de sustituir la entregada y la de sobrescribir un archivo ajeno (`delivery.foreign_file` → `force`).
   Qué hay en cada carpeta lo dice el servidor (`order.delivery`): aquí solo se pinta. */

import { h } from '../dom.js';
import { t } from '../i18n.js';
import { api, ApiError } from '../api.js';
import { confirmAction } from './confirm.js';
import { comparePair } from './compare-view.js';
import { copyButton } from './copy-button.js';
import { toastError } from './toast.js';

const count = (x) => (Array.isArray(x) ? x.length : x || 0);

/** La tarjeta de entrega de un pedido con `order.delivery`; `chosen` es el intento elegido o undefined. */
export function deliveryCard(ctx, chosen) {
  const d = ctx.order.delivery;
  const folders = [
    ['root', t('ui.delivery.root'), d.root ? 1 : 0, d.root || d.paths.root],
    ['approved', 'aprobadas/', count(d.approved), d.paths.approved],
    ['pending', 'pendiente/', count(d.pending), d.paths.pending],
    ['discards', 'descartes/', count(d.discards), d.paths.discards],
  ];
  const readmeBtn = h('button.btn.btn-ghost', { type: 'button', data: { slot: 'readme' }, onclick: () => showReadme(ctx, readmeBtn) }, t('ui.delivery.readme'));
  return h('section.card.delivery', { class: chosen ? 'delivered' : '', aria: { label: t('ui.delivery.title') } },
    h('div.row', {},
      chosen ? h('span.chip.chip-fill-ok', {}, '★ ', t('ui.state.chosen')) : h('span.chip', {}, t('ui.delivery.none')),
      chosen ? h('b', {}, `q${chosen.id}`) : null,
      h('span.grow'),
      readmeBtn,
      chosen ? h('button.btn', { type: 'button', onclick: ctx.actions.undo }, '↶ ', t('ui.order.undo')) : null),
    h('ul.delivery-folders', {}, folders.map(([id, label, n, path]) => h('li', { data: { folder: id } },
      h('b', {}, label), h('span.n', {}, n), h('code.path', {}, path), copyButton(path, { aria: t('ui.delivery.copyPath', { folder: label }) })))),
    ctx.deliveryProblem ? h('p.notice.notice-bad', { role: 'alert', data: { slot: 'delivery-problem' } }, ctx.deliveryProblem) : null);
}

/** «Ver LEEME»: el LEEME.md que gimg genera, solo lectura. */
export async function showReadme(ctx, opener) {
  let res;
  try { res = await api.deliveryReadme(ctx.project, ctx.profile, ctx.key); } catch (e) { toastError(e.message); return; }
  const close = h('button.btn', { type: 'button', onclick: () => dlg.close() }, t('ui.delivery.close'));
  const dlg = h('dialog.readme', { aria: { labelledby: 'readme-title' } },
    h('h2', { id: 'readme-title' }, t('ui.delivery.readmeTitle')), h('p.hint.mono', {}, res.path),
    res.text ? h('pre', { tabindex: 0 }, res.text) : h('p', {}, t('ui.delivery.readmeEmpty')), h('div.row', {}, close));
  dlg.addEventListener('keydown', (ev) => ev.stopPropagation());
  dlg.addEventListener('close', () => { dlg.remove(); if (opener && opener.isConnected) opener.focus(); });
  document.body.append(dlg);
  dlg.showModal();
  close.focus();
}

/** Sustituir la entregada `old` por `next`: las dos imágenes y sus notas. */
export function confirmReplace(ctx, old, next, opener) {
  return confirmAction({
    title: t('ui.delivery.replaceTitle'), message: t('ui.delivery.replaceMessage', { old: old.id, new: next.id }),
    body: h('div.compare', {}, comparePair(ctx, old, next, ['ui.delivery.current', 'ui.delivery.incoming'])),
    confirmLabel: t('ui.delivery.replaceYes'), danger: false, wide: true, opener,
  });
}

/** `run(force)` y, si la entrega tiene un archivo que gimg no puso (`delivery.foreign_file`), pregunta y lo repite con
    `force`. Devuelve {value}, o null si la persona no confirma (entonces no se ha tocado nada). */
export async function withForce(run, opener) {
  try {
    return { value: await run(false) };
  } catch (e) {
    if (!(e instanceof ApiError && e.code === 'delivery.foreign_file')) throw e;
    const ok = await confirmAction({
      title: t('ui.delivery.foreignTitle'), message: `${e.message} ${t('ui.delivery.foreignAsk', { path: e.params.path || '' })}`,
      confirmLabel: t('ui.delivery.foreignYes'), opener,
    });
    return ok ? { value: await run(true) } : null;
  }
}
