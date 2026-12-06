/* Descartes recuperables, descarte propuesto e interruptor del descarte automático (0.9.0, docs/interfaz/marca.md §2.4
   y §5). Aquí no se decide nada: qué está bajo el umbral lo dice GET …/discard-proposal (solo con `enabled`), descartar
   y recuperar es `mark` (el servidor mueve la imagen entre `attempts/` y `discarded/` y apunta `discardedAt`), y el
   interruptor es GET/POST /api/projects/{p}/auto-discard (`brand.not_calibrated`, 409, si la nota no está calibrada).
   - `discardsSection`: la sección plegada «Descartes (N)» del final de la galería, con tarjetas pequeñas (miniatura,
     q<id>, nota, motivo, cuándo) y «Recuperar» (tecla U; flechas entre tarjetas).
   - `proposedIds`, `proposalActions`, `markProposed`: «N bajo el umbral», «Descartar los N» y el distintivo de la tarjeta.
   - `withAutoDiscard`: el interruptor del proyecto, en la ficha Aceptación de la hoja. */

import { h, when } from '../dom.js';
import { t, lang } from '../i18n.js';
import { get, post, paths, describeError, ApiError } from '../api.js';
import { reasonsText } from './brand-order.js';
import { imageVersion } from './attempt-util.js';
import { isTyping, oneKeyEnabled } from './shortcuts.js';
// `scoreOf` y `traitName` viven en score-chip.js, pero ese módulo registra un listener en `document` al cargarse y la hoja
// (sheet-view.js, que importa este archivo) se carga también sin navegador: aquí van sus dos líneas, sin esa dependencia.
const scoreOf = (attempt) => (attempt && attempt.score && Number.isFinite(attempt.score.value) ? attempt.score : null);
const TRAITS = ['palette', 'luminance', 'saturation', 'frame', 'engraving'];
const traitName = (id) => (TRAITS.includes(id) ? t(`ui.score.trait.${id}`) : String(id));
import { toastError } from './toast.js';

const number = (v) => Number(v).toLocaleString(lang(), { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** El motivo de un descarte: «nota 5,2: Ajuste a paleta 41 %» (por nota: su rasgo más flojo, si lo hay) o «a mano: horizonte». */
export function discardReason(ctx, attempt) {
  const r = attempt.reason;
  if (r && r.trait === 'score') {
    const base = reasonsText([r], ctx.sheet);
    const s = scoreOf(attempt);
    const worst = s ? (s.traits || []).filter((x) => x && Number.isFinite(x.score) && Number.isFinite(x.value)).sort((x, y) => x.score - y.score)[0] : null;
    return worst ? t('ui.discards.byScore', { reason: base, trait: traitName(worst.id), percent: Math.round(worst.value * 100) }) : base;
  }
  const text = r ? reasonsText([r], ctx.sheet) : '';
  return text ? t('ui.discards.byHand', { reason: text }) : t('ui.discards.byHandNoReason');
}

function discardCard(ctx, attempt) {
  const id = `q${attempt.id}`;
  const s = scoreOf(attempt);
  const error = ctx.discardsUi.errors[attempt.id];
  return h('article.card.discard', { tabindex: 0, role: 'listitem', data: { discard: attempt.id }, aria: { label: `${id}, ${t('ui.state.discarded')}` } },
    h('img', { src: paths.image(ctx.project, ctx.profile, ctx.key, attempt.id, { v: imageVersion(attempt) }), alt: '', loading: 'lazy', width: 160 }),
    h('div.meta', {}, h('span.id', {}, id),
      h('span.chip', { data: { slot: 'discard-grade' } }, s ? number(s.value) : t('ui.score.none')),
      attempt.discardedAt ? h('span', { data: { slot: 'discard-when' } }, when(attempt.discardedAt)) : null),
    h('p.hint', { data: { slot: 'discard-reason' } }, discardReason(ctx, attempt)),
    error ? h('p.notice.notice-bad.small', { role: 'alert', data: { slot: 'restore-error' } }, t('ui.discards.restoreFailed', { reason: error }), ' ', h('code.mono', {}, attempt.image || attempt.raw || '')) : null,
    h('button.btn', { type: 'button', data: { action: 'restore' }, onclick: () => ctx.actions.restore(attempt) }, '↺ ', t('ui.discards.restore'), h('kbd.kbd', { aria: { hidden: true } }, 'U')));
}

/** Flechas entre tarjetas y U (recuperar) dentro de la sección; lo demás sigue hacia los atajos de la galería. */
function onKey(e) {
  if (isTyping(e.target) || e.ctrlKey || e.metaKey || e.altKey) return;
  const section = e.currentTarget;
  const card = e.target instanceof Element ? e.target.closest('[data-discard]') : null;
  const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
  if (step && section.open) {
    const cards = [...section.querySelectorAll('[data-discard]')];
    const i = cards.indexOf(card);
    e.preventDefault();
    e.stopPropagation();
    const next = cards[Math.max(0, Math.min(cards.length - 1, i < 0 ? 0 : i + step))];
    if (next) { next.focus(); next.scrollIntoView({ block: 'nearest' }); }
  } else if ((e.key === 'u' || e.key === 'U') && card && oneKeyEnabled()) {
    e.preventDefault();
    e.stopPropagation();
    card.querySelector('[data-action=restore]').click();
  }
}

/**
 * La sección «Descartes (N)», o null si no hay ninguno (vacío: no se pinta). ctx: el de la pantalla del pedido, con
 * `discardsUi: {open, errors: {id: texto}}` (lo que sobrevive a un repintado) y `actions.restore(attempt)`.
 */
export function discardsSection(ctx, discarded) {
  if (!discarded.length) return null;
  const ui = ctx.discardsUi;
  const node = h('details.discards', { open: ui.open, data: { slot: 'discards' }, ontoggle: (e) => { ui.open = e.currentTarget.open; } },
    h('summary', {}, t('ui.discards.title', { n: discarded.length })),
    h('div.row', { role: 'list', aria: { label: t('ui.discards.list') } }, discarded.map((a) => discardCard(ctx, a))));
  node.addEventListener('keydown', onKey);
  return node;
}

/** Los ids del descarte propuesto; vacío mientras el servidor no lo dé por encendido (`enabled`). */
export function proposedIds(proposal) {
  return new Set(proposal && proposal.enabled ? (proposal.attempts || []).map((x) => x.id) : []);
}

/** Lo que la cabecera de una tanda añade: «N bajo el umbral» (`mine`, los de esa tanda) y, si `total`, «Descartar los N». */
export function proposalActions(mine, total, onApply) {
  if (!mine) return [];
  return [h('span.chip.chip-warn', { data: { slot: 'proposal-count' } }, t('ui.proposal.below', { n: mine })),
    total ? h('button.btn', { type: 'button', data: { slot: 'proposal-apply' }, onclick: onApply }, t('ui.proposal.apply', { n: total })) : null].filter(Boolean);
}

/** El distintivo «Descarte propuesto» de una tarjeta de intento. */
export function markProposed(card, on) {
  if (on) (card.querySelector('.badges') || card).append(h('span.chip.chip-warn', { data: { slot: 'proposed' } }, t('ui.proposal.badge')));
  return card;
}

/** POST …/discard-proposal: descarta lo propuesto y devuelve `{enabled, below, attempts}` con lo descartado. */
export const applyProposal = (p, profile, key) => post(`${paths.order(p, profile, key)}/discard-proposal`, {});

const autoDiscardPath = (p) => `/api/projects/${encodeURIComponent(p)}/auto-discard`;

/** El interruptor del descarte automático del proyecto, añadido a la ficha `card`. Deshabilitado, con el motivo, mientras
    la nota no esté calibrada (`calibrated: false`, o el 409 `brand.not_calibrated` al encenderlo). */
export function withAutoDiscard(card, project) {
  const why = h('p.hint', { id: 'auto-discard-why', data: { slot: 'auto-discard-why' } });
  const input = h('input', { type: 'checkbox', role: 'switch', disabled: true, data: { slot: 'auto-discard' }, aria: { describedby: 'auto-discard-why' } });
  const notCalibrated = () => { input.checked = false; input.disabled = true; why.textContent = t('ui.autoDiscard.notCalibrated'); };
  const show = (st) => {
    if (!st || !st.calibrated) { notCalibrated(); return; }
    input.checked = Boolean(st.enabled);
    input.disabled = false;
    why.textContent = t('ui.autoDiscard.hint', { below: number(st.below) });
  };
  input.addEventListener('change', async () => {
    const want = input.checked;
    input.disabled = true;
    try { show(await post(autoDiscardPath(project), { enabled: want })); } catch (e) {
      if (e instanceof ApiError && e.code === 'brand.not_calibrated') { notCalibrated(); return; }
      input.checked = !want;
      input.disabled = false;
      toastError(describeError(e, t));
    }
  });
  get(autoDiscardPath(project)).then(show, (e) => { why.textContent = describeError(e, t); });
  card.append(h('div.stack', { data: { slot: 'auto-discard-box' } }, h('label.check', {}, input, h('span', {}, t('ui.autoDiscard.label'))), why));
  return card;
}
