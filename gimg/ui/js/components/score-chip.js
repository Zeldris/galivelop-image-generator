/* Nota de marca de un intento (0.9.0, docs/interfaz/marca.md §2.3): el chip «8,1 / 10 · propuesta» de la tarjeta, siempre
   con número y palabra, y su desglose (`details`, tecla D; Esc lo cierra y devuelve el foco a la tarjeta).
   La nota la calcula el trabajador y viaja en el intento: `score: {value, traits: [{id, value 0-1, weight, score}],
   unmeasured: [ids], sheetVersion?}`. Aquí no se decide nada: el umbral es el `below` de GET …/discard-proposal (una vez
   por pedido) y la nota caducada es la calculada con otra versión de la hoja (`score.sheetVersion` distinta de la actual).
   «No medido» son los rasgos que la hoja deja al criterio de la persona (`acceptance.unmeasured`): una lista, sin nota. */

import { h } from '../dom.js';
import { t, lang } from '../i18n.js';
import { api } from '../api.js';
import { loc } from './sheet-view.js';
import { oneKeyEnabled } from './shortcuts.js';

const thresholds = new Map(); // 'proyecto/perfil/clave' -> Promise<número | null>

function thresholdOf(ctx) {
  const k = `${ctx.project}/${ctx.profile}/${ctx.key}`;
  if (!thresholds.has(k)) {
    thresholds.set(k, api.discardProposal(ctx.project, ctx.profile, ctx.key)
      .then((res) => (res && Number.isFinite(res.below) ? res.below : null))
      .catch(() => { thresholds.delete(k); return null; })); // sin umbral se dice; la próxima tarjeta lo vuelve a pedir
  }
  return thresholds.get(k);
}

const number = (v) => Number(v).toLocaleString(lang(), { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const plain = (v) => Number(v).toLocaleString(lang(), { maximumFractionDigits: 1 });

/** La nota del intento (`attempt.score`) si tiene valor, o null. */
export function scoreOf(attempt) {
  const s = attempt && attempt.score;
  return s && Number.isFinite(s.value) ? s : null;
}

/** La nota ya trae el ajuste a paleta: el chip D31 no lo repite. */
export function paletteInScore(attempt) {
  const s = scoreOf(attempt);
  return Boolean(s) && (s.traits || []).some((tr) => tr && tr.id === 'palette');
}

const isStale = (ctx, s) => Boolean(s.sheetVersion && ctx.sheet && ctx.sheet.version && s.sheetVersion !== ctx.sheet.version);

/** Rótulo de un rasgo medido de la nota (el propio id si no se conoce). */
export function traitName(id) {
  const names = {
    palette: t('ui.score.trait.palette'), luminance: t('ui.score.trait.luminance'), saturation: t('ui.score.trait.saturation'),
    frame: t('ui.score.trait.frame'), engraving: t('ui.score.trait.engraving'),
  };
  return names[id] || String(id);
}

/**
 * El chip de nota de la fila de metadatos. ctx: {project, profile, key, order, sheet}. Sin nota: «sin nota» en un intento
 * de marca y nada en uno libre. `data-level`: ok (≥ umbral) | bad | stale | unknown (el umbral no llegó) | pending | none.
 */
export function scoreChip(ctx, attempt) {
  const s = scoreOf(attempt);
  if (!s) {
    const brand = (ctx.order && ctx.order.mode === 'brand') || attempt.mode === 'brand';
    return brand ? h('span.chip', { title: t('ui.score.noneHint'), data: { slot: 'score-chip', level: 'none' } }, t('ui.score.none')) : null;
  }
  const value = number(s.value);
  const chip = h('span.chip', { data: { slot: 'score-chip', level: 'pending' } }, t('ui.score.chip', { score: value, word: '…' }));
  const say = (level, word, cls, title) => {
    chip.dataset.level = level;
    chip.className = cls ? `chip ${cls}` : 'chip';
    chip.title = title;
    chip.textContent = t('ui.score.chip', { score: value, word });
  };
  if (isStale(ctx, s)) {
    say('stale', t('ui.score.word.stale'), '', t('ui.score.staleHint'));
    return chip;
  }
  thresholdOf(ctx).then((below) => {
    if (below === null) say('unknown', t('ui.score.word.unknown'), '', t('ui.score.unknownHint'));
    else if (s.value >= below) say('ok', t('ui.score.word.ok'), 'chip-ok', t('ui.score.title', { score: value, below: plain(below) }));
    else say('bad', t('ui.score.word.bad'), 'chip-bad', t('ui.score.title', { score: value, below: plain(below) }));
  });
  return chip;
}

/** El desglose de la nota (o null sin nota): una fila por rasgo medido, lo que la nota no pudo medir y lo que se juzga a ojo. */
export function scoreBreakdown(ctx, attempt) {
  const s = scoreOf(attempt);
  if (!s) return null;
  const rows = (s.traits || []).filter((tr) => tr && Number.isFinite(tr.value)).map((tr) => {
    const name = traitName(tr.id);
    const pct = `${Math.round(tr.value * 100)} %`;
    const weight = Number.isFinite(tr.weight) ? tr.weight : 1;
    return h('tr', { data: { trait: tr.id } },
      h('th', { scope: 'row' }, name),
      h('td', {}, pct, ' ', h('progress', { value: tr.value, max: 1, aria: { label: `${name}: ${pct}` } })),
      h('td', {}, `${plain(tr.value * weight)} / ${plain(weight)}`));
  });
  const table = h('table.score-table', { tabindex: -1, aria: { label: t('ui.score.breakdownOf', { id: `q${attempt.id}` }) } },
    h('thead', {}, h('tr', {},
      h('th', { scope: 'col' }, t('ui.score.col.trait')), h('th', { scope: 'col' }, t('ui.score.col.value')), h('th', { scope: 'col' }, t('ui.score.col.points')))),
    h('tbody', {}, rows));
  const missing = (s.unmeasured || []).map(traitName);
  const byEye = ((ctx.sheet && ctx.sheet.acceptance && ctx.sheet.acceptance.unmeasured) || []).filter((u) => u && u.id);
  const details = h('details.score-details', { data: { slot: 'score-details' } },
    h('summary', {}, t('ui.score.breakdown'), h('kbd.kbd', { aria: { hidden: true } }, 'D')),
    isStale(ctx, s) ? h('p.hint', {}, t('ui.score.staleHint')) : null,
    table,
    missing.length ? h('p.hint', { data: { slot: 'score-partial' } }, t('ui.score.partial', { traits: missing.join(', ') })) : null,
    byEye.length ? h('div', { data: { slot: 'score-unmeasured' } },
      h('b.small', {}, t('ui.score.unmeasured')), h('ul.small', {}, byEye.map((u) => h('li', {}, loc(u.label) || u.id))),
      h('p.hint', {}, t('ui.score.byEye'))) : null);
  details.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || !details.open) return;
    e.preventDefault();
    e.stopPropagation();
    details.open = false;
    (details.closest('.attempt') || details.querySelector('summary')).focus();
  });
  return details;
}

/* D sobre una tarjeta (o dentro de ella, fuera de un campo): abre el desglose y lleva el foco a la tabla; otra D lo cierra. */
document.addEventListener('keydown', (e) => {
  if ((e.key !== 'd' && e.key !== 'D') || e.ctrlKey || e.metaKey || e.altKey || !oneKeyEnabled()) return;
  const target = e.target instanceof Element ? e.target : null;
  if (!target || target.closest('input, textarea, select, [contenteditable], dialog')) return;
  const card = target.closest('.attempt');
  const details = card && card.querySelector('details.score-details');
  if (!details) return;
  e.preventDefault();
  details.open = !details.open;
  if (details.open) details.querySelector('table').focus();
  else card.focus();
});
