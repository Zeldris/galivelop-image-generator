/* Comparar dos intentos lado a lado, al mismo tamaño (decisión 8 de propuesta.md), con intercambiar y cerrar.
   Con nota de marca (0.9.0), cada lado lleva su chip de nota y, si los dos la tienen, se dice el rasgo en el que más difieren. */

import { h, setVars } from '../dom.js';
import { t } from '../i18n.js';
import { paths } from '../api.js';
import { stateOf, measureSlot } from './attempt-card.js';
import { imageVersion } from './attempt-util.js';
import { scoreChip, scoreOf, traitName } from './score-chip.js';

/** El rasgo medido en los dos intentos cuyo valor más se separa: {id, a, b} (valores 0-1), o null. */
function widestGap(a, b) {
  const sa = scoreOf(a);
  const sb = scoreOf(b);
  if (!sa || !sb) return null;
  let best = null;
  for (const ta of sa.traits || []) {
    const tb = (sb.traits || []).find((x) => x && ta && x.id === ta.id);
    if (!tb || !Number.isFinite(ta.value) || !Number.isFinite(tb.value)) continue;
    const gap = Math.abs(ta.value - tb.value);
    if (gap > 0 && (!best || gap > best.gap)) best = { id: ta.id, a: ta.value, b: tb.value, gap };
  }
  return best;
}

/** Las dos imágenes con su rótulo (`labels`), estado y nota. `measure`: con el chip de medida. */
export function comparePair(ctx, a, b, labels = ['ui.compare.a', 'ui.compare.b'], { measure = false } = {}) {
  const fig = (att, side) => {
    const raw = ctx.showRaw && att.raw;
    const src = paths.image(ctx.project, ctx.profile, ctx.key, att.id, { raw, v: imageVersion(att) });
    const f = h('div.figure', {}, h('img', { src, alt: t('ui.attempt.image', { id: att.id, seed: att.seed }) }));
    const p = att.params || {};
    setVars(f, { ar: `${p.width || ctx.profileCfg.width || 2} / ${p.height || ctx.profileCfg.height || 1}` });
    return h('figure', {}, h('figcaption', {}, h('b.mono', {}, `${t(side)}: q${att.id}`), h('span.chip', {}, t('ui.state.' + stateOf(ctx.order, att))),
      h('span', {}, `${t('ui.attempt.seed')} ${att.seed}${p.steps ? ` · ${p.steps} ${t('ui.attempt.steps')}` : ''}`),
      scoreChip(ctx, att),
      measure ? measureSlot(ctx, att) : null), f);
  };
  return h('div.pair', {}, fig(a, labels[0]), fig(b, labels[1]));
}

export function compareView(ctx, a, b, { onSwap, onClose }) {
  const gap = widestGap(a, b);
  const pct = (v) => `${Math.round(v * 100)} %`;
  return h('section.card.compare', { aria: { label: t('ui.compare.title') } },
    h('div.row-between', {}, h('h2', {}, t('ui.compare.title')), h('div.row', {},
      h('button.btn', { type: 'button', onclick: onSwap }, '⇄ ', t('ui.compare.swap')),
      h('button.btn', { type: 'button', onclick: onClose }, t('ui.compare.close')))),
    gap ? h('p.hint', { data: { slot: 'score-gap' } }, t('ui.compare.gap', { trait: traitName(gap.id), a: pct(gap.a), b: pct(gap.b) })) : null,
    comparePair(ctx, a, b, undefined, { measure: true }));
}
