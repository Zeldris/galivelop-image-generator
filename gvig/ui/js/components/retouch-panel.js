/* Panel de retoque del pedido: prompt (D19) + estilo del perfil en solo lectura, parámetros (pasos, cfg, sampler,
   semilla con dado, borrador) y las acciones que encolan: «Otra semilla» (semilla + 1, vecindario) y «N seguidas».
   Envía POST …/o/attempts con solo lo que difiere del pedido. «Recrear» y «Variar» de las tarjetas entran por `load()`.
   En un pedido de marca (`order.mode === 'brand'`, 0.8.0) el prompt pasa a sujeto + zona limpia (brand-prompt.js, con el
   prompt montado y su comprobación en vivo en lugar del «estilo del perfil»), las llamadas envían `subject`/`cleanZone` y
   nunca `prompt`, y «Pasar a imagen libre» pide `mode: 'free'` con el prompt montado (POST …/attempts).
   El modelo se elige entre los de GET /api/models (F4d): los que la máquina no permite salen deshabilitados, con su motivo. */

import { h, mmss, replace } from '../dom.js';
import { t } from '../i18n.js';
import { bannedWord, stripStyle } from './attempt-util.js';
import { promptBuilder } from './brand-prompt.js';
import { confirmAction } from './confirm.js';
import { batchSpecOf } from './brand-order.js';
import { trayAsk } from './tray-ask.js';

const MAX_PROMPT = 2000; // tope orientativo; la API responde order.prompt_too_long con el real

export function retouchPanel(ctx, { onSubmit }) {
  const order = ctx.order;
  const cfg = ctx.profileCfg;
  const params = { ...(order.params || {}) };
  const model = params.model || cfg.model || '—';
  const models = Array.isArray(ctx.models) ? ctx.models : [];
  const blocked = (m) => (m.allowed === false ? t('ui.newOrder.modelBlocked', { id: m.id, reason: (m.reason && m.reason.message) || '' }) : m.id);
  const modelSel = models.length
    ? h('select', { id: 'retouch-model' },
      h('option', { value: '' }, t('ui.retouch.modelCurrent', { id: model })),
      models.map((m) => h('option', { value: m.id, disabled: m.allowed === false }, blocked(m))))
    : null;
  const banned = (ctx.brand && ctx.brand.bannedWords) || [];

  const brandMode = order.mode === 'brand' && Boolean(order.piece) && Boolean(ctx.project);
  const sendable = []; // los botones que encolan: en marca, apagados mientras la comprobación no diga que se puede
  const syncButtons = () => {
    const s = builder ? builder.state() : null;
    const wait = brandMode && (!s || s.status !== 'ready');
    for (const b of sendable) {
      b.disabled = wait || Boolean(ctx.blocked); // un pedido en troubleshooting no encola (ctx.blocked trae el motivo)
      b.title = ctx.blocked || '';
      if (wait && builder) b.setAttribute('aria-describedby', builder.reasonId); else b.removeAttribute('aria-describedby');
    }
    if (toFree) { // el prompt montado solo es el de lo escrito tras la respuesta; si falla, queda la salida con el guardado
      toFree.disabled = !s || !['ready', 'blocked', 'error'].includes(s.status);
      if (toFree.disabled) toFree.setAttribute('aria-describedby', builder.reasonId); else toFree.removeAttribute('aria-describedby');
    }
    dirty.hidden = !brandChanged() && prompt.value === (order.prompt || '') && negative.value.trim() === (order.negative || '');
  };
  const builder = brandMode
    ? promptBuilder({ project: ctx.project, pieceTypes: [{ id: order.piece }], piece: order.piece, subject: order.subject || '', cleanZone: order.cleanZone || '',
      lockPiece: true, prefix: 'retouch', onState: () => syncButtons() })
    : null;
  const brandChanged = () => {
    if (!builder) return false;
    const s = builder.state();
    return s.subject !== (order.subject || '') || s.cleanZone !== (order.cleanZone || '');
  };

  const prompt = h('textarea', { id: 'retouch-prompt', value: order.prompt || '', spellcheck: 'false', aria: { describedby: 'retouch-prompt-hint' } });
  const promptHint = h('div.hint', { id: 'retouch-prompt-hint' });
  const negative = h('textarea', { id: 'retouch-negative', value: order.negative || '', rows: 2, spellcheck: 'false', maxlength: 4000 });
  const steps = h('input', { type: 'number', min: 1, max: 60, value: params.steps ?? cfg.steps ?? '' });
  const cfgScale = h('input', { type: 'number', min: 0, max: 30, step: 0.5, value: params.cfg ?? cfg.cfg ?? '' });
  const sampler = h('input', { type: 'text', value: params.sampler ?? cfg.sampler ?? '' });
  const seed = h('input', { type: 'number', min: 0, value: order.seed ?? lastSeed(order) ?? '' });
  const draft = h('input', { type: 'checkbox', checked: Boolean(order.draft) });
  const count = h('input', { type: 'number', min: 2, max: 20, value: 3, aria: { label: t('ui.retouch.batchCount') } });
  const templates = ctx.templates || [];
  const templateOfChosen = () => {
    const a = (ctx.order.attempts || []).find((x) => x.id === ctx.order.chosen);
    const id = a && ((a.compose && a.compose.templateId) || (a.composeError && a.composeError.templateId));
    return templates.some((x) => x.id === id) ? id : (templates.find((x) => x.default) || {}).id;
  };
  const template = templates.length > 1
    ? h('select', { id: 'retouch-template' }, templates.map((x) => h('option', { value: x.id, selected: x.id === templateOfChosen() }, x.default ? t('ui.attempt.templateDefault', { id: x.id }) : x.id)))
    : null;
  let templateTouched = false;
  if (template) template.addEventListener('change', () => { templateTouched = true; });
  const dirty = h('span.dirty', { hidden: true }, t('ui.retouch.changed'));

  const checkPrompt = () => {
    const text = prompt.value;
    const hit = bannedWord(text, banned);
    replace(promptHint, hit ? h('span.field-error', {}, t('ui.retouch.bannedWord', { w: hit })) : t('ui.retouch.chars', { n: text.length, max: MAX_PROMPT }));
    dirty.hidden = !brandChanged() && text === (order.prompt || '') && negative.value.trim() === (order.negative || '');
  };
  prompt.addEventListener('input', checkPrompt);
  negative.addEventListener('input', checkPrompt);
  checkPrompt();

  const spec = (extra = {}) => {
    const s = { count: 1, ...extra };
    if (builder) {
      const b = s.mode === 'free' ? order : builder.state(); // al pasar a libre no van ni sujeto ni zona
      if (b.subject !== (order.subject || '')) s.subject = b.subject;
      if (b.cleanZone !== (order.cleanZone || '')) s.cleanZone = b.cleanZone;
    } else {
      const text = stripStyle(prompt.value, cfg.style);
      if (text !== (order.prompt || '')) s.prompt = text;
    }
    if (negative.value.trim() !== (order.negative || '')) s.negative = negative.value.trim();
    const num = (el) => (el.value === '' ? undefined : Number(el.value));
    if (num(steps) !== undefined && num(steps) !== params.steps) s.steps = num(steps);
    if (num(cfgScale) !== undefined && num(cfgScale) !== params.cfg) s.cfg = num(cfgScale);
    if (sampler.value && sampler.value !== params.sampler) s.sampler = sampler.value;
    s.draft = draft.checked;
    if (template && template.value) s.template = template.value;
    if (modelSel && modelSel.value) s.model = modelSel.value;
    return s;
  };

  const another = h('button.btn.btn-primary', { type: 'button', onclick: () => {
    const next = seed.value === '' ? randomSeed() : Number(seed.value) + 1;
    seed.value = next;
    onSubmit(spec({ seed: next }));
  } }, h('span', {}, '▶ ', t('ui.retouch.another'), h('kbd.kbd', { aria: { hidden: true } }, 'G')), etaSpan(ctx, 1));
  const batch = h('button.btn', { type: 'button', onclick: () => {
    const n = Math.max(2, Math.min(20, Number(count.value) || 3));
    const base = seed.value === '' ? randomSeed() : Number(seed.value) + 1;
    seed.value = base + n - 1;
    onSubmit(spec({ count: n, seed: base }));
  } }, h('span', {}, '▶▶ ', t('ui.retouch.batch', { n: count.value })), etaSpan(ctx, Number(count.value) || 3));
  const toFree = brandMode
    ? h('button.btn', { type: 'button', data: { slot: 'to-free' }, onclick: async () => {
      const s = builder.state();
      const built = s.status === 'error' ? (order.prompt || '') : s.prompt; // sin comprobación vale el prompt guardado
      if (!built) { builder.focusField('subject'); return; }
      if (!await confirmAction({ title: t('ui.retouch.toFree'), message: t('ui.retouch.toFreeConfirm'), confirmLabel: t('ui.retouch.toFreeDo'), opener: toFree })) return;
      onSubmit(spec({ mode: 'free', prompt: built, ...(seed.value === '' ? {} : { seed: Number(seed.value) }) }));
    } }, t('ui.retouch.toFree'))
    : null;
  sendable.push(another, batch);
  syncButtons();
  count.addEventListener('input', () => { replace(batch, h('span', {}, '▶▶ ', t('ui.retouch.batch', { n: count.value })), etaSpan(ctx, Number(count.value) || 3)); });

  const node = h('section.card', { aria: { labelledby: 'retouch-h' } },
    h('h2', { id: 'retouch-h' }, t('ui.retouch.title'), ' ', dirty),
    builder ? builder.node : h('div.field', {}, h('label', { for: 'retouch-prompt' }, t('ui.retouch.prompt')), prompt, promptHint),
    h('div.field', {}, h('label', { for: 'retouch-negative' }, t('ui.retouch.negative')), negative),
    cfg.style && !builder ? h('div.field', {}, h('span.label', {}, t('ui.retouch.style')), h('div.readonly', {}, cfg.style)) : null,
    h('div.row', {}, h('button.btn', { type: 'button', onclick: () => {
      prompt.value = order.prompt || '';
      negative.value = order.negative || '';
      if (builder) builder.setValues({ subject: order.subject || '', cleanZone: order.cleanZone || '' });
      checkPrompt();
    } }, t('ui.retouch.restore')), toFree,
      builder ? trayAsk(ctx.project, 'subject', { order: { key: order.key, profile: order.profile } }) : null),
    h('h3', {}, t('ui.retouch.params')),
    modelSel
      ? h('div.field', {}, h('label', { for: 'retouch-model' }, t('ui.retouch.model')), modelSel)
      : h('div.field', {}, h('span.label', {}, t('ui.retouch.model')), h('div.readonly.mono', {}, model)),
    h('div.cols-3', {},
      h('div.field', {}, h('label', { for: 'retouch-steps' }, t('ui.retouch.steps')), Object.assign(steps, { id: 'retouch-steps' })),
      h('div.field', {}, h('label', { for: 'retouch-cfg' }, t('ui.retouch.cfg')), Object.assign(cfgScale, { id: 'retouch-cfg' })),
      h('div.field', {}, h('label', { for: 'retouch-sampler' }, t('ui.retouch.sampler')), Object.assign(sampler, { id: 'retouch-sampler' }))),
    h('div.field', {}, h('label', { for: 'retouch-seed' }, t('ui.retouch.seed')), h('div.with-button', {}, Object.assign(seed, { id: 'retouch-seed' }),
      h('button.btn.btn-icon', { type: 'button', title: t('ui.retouch.dice'), aria: { label: t('ui.retouch.dice') }, onclick: () => { seed.value = randomSeed(); } }, '⚄')),
      h('span.hint', {}, t('ui.retouch.seedHint'))),
    template ? h('div.field', {}, h('label', { for: 'retouch-template' }, t('ui.retouch.template')), template) : null,
    h('label.check', {}, draft, h('span', {}, t('ui.retouch.draft'), ' ', h('span.hint', {}, t('ui.retouch.draftHint')))),
    h('div.panel-actions', {}, another, h('div.with-button', {}, batch, count)),
    ctx.limits ? h('p.hint', {}, ctx.limits) : null);

  return {
    node,
    /** Carga los parámetros de un intento (Recrear). */
    load(attempt) {
      const p = attempt.params || {};
      if (builder) {
        // el sujeto y la zona de la tanda del intento (`order.batches[]`); sin tanda o sin sujeto en ella, los del pedido
        builder.setValues(batchSpecOf(ctx.order, attempt));
      } else prompt.value = attempt.prompt ? stripStyle(attempt.prompt, cfg.style) : order.prompt || '';
      negative.value = attempt.negative || '';
      if (p.steps !== undefined) steps.value = p.steps;
      if (p.cfg !== undefined) cfgScale.value = p.cfg;
      if (p.sampler !== undefined) sampler.value = p.sampler;
      seed.value = attempt.seed;
      draft.checked = Boolean(attempt.draft);
      if (modelSel) {
        const opt = [...modelSel.options].find((o) => o.value === p.model && !o.disabled);
        modelSel.value = opt && p.model !== model ? p.model : '';
      }
      const tid = (attempt.compose && attempt.compose.templateId) || (attempt.composeError && attempt.composeError.templateId);
      if (template && templates.some((x) => x.id === tid)) template.value = tid;
      checkPrompt();
      if (builder) builder.focusField('subject'); else prompt.focus();
    },
    /** Encola otra semilla con los parámetros de un intento (Variar). */
    async vary(attempt) {
      this.load(attempt);
      const next = Number(attempt.seed) + 1;
      seed.value = next;
      if (builder) { // en marca, como los botones: solo con la comprobación de lo recién cargado en verde
        await builder.flush();
        if (builder.state().status !== 'ready') return;
      }
      onSubmit(spec({ seed: next }));
    },
    /** Cambió la elegida: el selector de plantilla pasa a la de la elegida, salvo que la persona lo haya tocado. */
    setChosen() { if (template && !templateTouched) template.value = templateOfChosen(); },
    focusPrompt() { if (builder) builder.focusField('subject'); else prompt.focus(); },
    another() { another.click(); },
  };
}

function lastSeed(order) {
  const a = order.attempts && order.attempts[order.attempts.length - 1];
  return a ? a.seed : null;
}

function randomSeed() { return Math.floor(Math.random() * 2 ** 31); }

/** «· ~3:00» a partir de la mediana de las entradas de la cola del mismo perfil (estimateMs), si la hay. */
function etaSpan(ctx, n) {
  const ms = ctx.estimateMs;
  return Number.isFinite(ms) ? h('span.eta', {}, t('ui.retouch.eta', { t: mmss(ms * n) })) : null;
}
