/* Cabecera de una tanda en la galería del pedido (0.8.0 §2.2): «Tanda 3 · sujeto: "…" · 4 intentos», los avisos con los
   que se encoló y, si la tanda falló, su motivo. `s`: {id, rec (el registro de `order.batches`, si está), n (su número,
   por orden de creación), attempts: [intentos], pending: entradas de la cola sin intento aún}.
   Una tanda cuenta como fallo a mano (`rec.failed`, con `rec.reason`) o por nota (`rec.scoreFailed`, 0.9.0: lo decide el
   servidor al terminar un intento con nota baja); la de nota se rotula con la nota más baja de sus intentos. */

import { h } from '../dom.js';
import { t } from '../i18n.js';
import { reasonsText } from './brand-order.js';
import { scoreOf } from './score-chip.js';

const MAX_SUBJECT = 80;

/** El motivo `{trait: 'score', text}` de una tanda fallada por nota: la más baja de sus intentos (sin ninguna, sin texto). */
function scoreReason(attempts) {
  const values = (attempts || []).map(scoreOf).filter(Boolean).map((sc) => sc.value);
  return values.length ? { trait: 'score', text: Math.min(...values).toFixed(1) } : { trait: 'score' };
}

export function batchHead(ctx, s) {
  const rec = s.rec || {};
  const subject = typeof rec.subject === 'string' && rec.subject ? (rec.subject.length > MAX_SUBJECT ? `${rec.subject.slice(0, MAX_SUBJECT).trimEnd()}…` : rec.subject) : '';
  const parts = [t('ui.batch.title', { n: s.n })];
  if (subject) parts.push(t('ui.batch.subject', { subject }));
  parts.push(t('ui.batch.attempts', { n: s.attempts.length }));
  if (s.pending) parts.push(t('ui.batch.pending', { n: s.pending }));
  const warnings = (rec.warnings || []).map((c) => {
    const msg = c.message || {};
    return h('span.chip.chip-warn', { title: c.id || '' }, t(msg.key || c.id, msg.params));
  });
  const reason = rec.failed ? rec.reason || {} : rec.scoreFailed ? scoreReason(s.attempts) : null;
  const failed = reason
    ? h('span.chip.chip-bad', { data: { slot: 'batch-failed' } }, t('ui.batch.failed', { reason: reasonsText([reason], ctx.sheet) }))
    : null;
  return h('div.batch-head', { data: { batch: s.id } },
    h('h3', {}, parts.join(' · ')), failed, warnings.length ? h('div.row', { data: { slot: 'batch-warnings' } }, warnings) : null,
    h('span.grow'), ...(s.actions || []));
}
