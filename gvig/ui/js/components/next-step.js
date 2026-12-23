/* La tira de pasos del taller enlazado (docs/interfaz/marca.md §2.7): pinta `steps` del GET del pedido. Un solo botón
   primario (el paso del taller en curso gana a «Entregar»), los hechos con ✓ y enlace a su resultado, los bloqueados
   con su motivo. Quitar fondo y SVG enlazan a Marca › Taller; los demás destinos los resuelve `onGo` en order-view.js. */

import { h } from '../dom.js';
import { t } from '../i18n.js';
import { to } from '../router.js';

const WORKSHOP_ROUTE = new Set(['matte', 'trace']);

export function mainStep(steps) {
  return steps.find((s) => s.state === 'current' && s.id !== 'deliver') || steps.find((s) => s.state === 'current') || null;
}

export function workshopHref(ctx, step) {
  const q = [['src', `${ctx.profile}|${ctx.key}|${step.attempt}`], ['piece', ctx.order.piece], ['name', step.name || '']];
  return `${to.project(ctx.project, 'marca')}?${q.map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&')}`;
}

/** ←/→ entre pasos; no llega a los atajos de la galería. */
function onArrows(e) {
  if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
  e.preventDefault();
  e.stopPropagation();
  const all = [...e.currentTarget.querySelectorAll('[data-go]:not([disabled])')];
  const i = all.indexOf(e.target) + (e.key === 'ArrowRight' ? 1 : -1);
  if (all[i]) all[i].focus();
}

export function nextStepStrip(ctx, onGo) {
  const steps = ctx.order.steps;
  if (!steps || !steps.length) return null;
  const main = mainStep(steps);
  const piece = ((ctx.sheet && ctx.sheet.pieceTypes) || []).find((p) => p.id === ctx.order.piece);
  const item = (s) => {
    const blocked = s.state === 'blocked';
    const primary = s === main;
    const label = primary ? t(`ui.next.go.${s.id}`) : `${s.state === 'done' ? '✓ ' : ''}${t(`ui.next.step.${s.id}`)}`;
    const why = blocked && s.reason ? h('span.hint', { id: `next-why-${s.id}` }, t(s.reason.key, s.reason.params)) : null;
    const attrs = { class: primary ? 'btn-primary' : s.state === 'done' ? 'btn-ghost' : '', data: { go: s.id } };
    const control = !blocked && WORKSHOP_ROUTE.has(s.id)
      ? h('a.btn', { ...attrs, href: workshopHref(ctx, s) }, label)
      : h('button.btn', { ...attrs, type: 'button', disabled: blocked, ...(why ? { aria: { describedby: why.id } } : {}), onclick: (ev) => onGo(s, ev.currentTarget) }, label);
    const halo = s.id === 'matte' && s.state !== 'done' && piece && !piece.chroma
      ? h('span.notice.notice-warn', { data: { slot: 'halo' } }, t('ui.next.halo')) : null;
    return h('li', { data: { step: s.id, state: s.state } }, control, why, halo);
  };
  return h('ol.next-steps', { aria: { label: t('ui.next.label') }, onkeydown: onArrows }, steps.map(item));
}
