/* Pantalla del pedido (el corazón de F4a, docs/interfaz/propuesta.md): galería de intentos con estados, veredicto,
   elegir/deshacer, comparar, panel de retoque, textos compuestos, chip de medida, vista previa de lo que se genera.
   Carga GET project (config del perfil y marca) + GET order; se refresca cuando la cola cambia (queue-poll) sin perder
   el foco. Los atajos de la galería (←/→/↑/↓, Intro, S, N, E, C, F, G, R) viven aquí. */

import { h, el, closest } from '../dom.js';
import { t } from '../i18n.js';
import { api, describeError, ApiError } from '../api.js';
import { to } from '../router.js';
import * as store from '../store.js';
import * as poll from '../queue-poll.js';
import { attemptCard, queueCard, stateOf } from './attempt-card.js';
import { compareView } from './compare-view.js';
import { openCropEditor } from './crop-editor.js';
import { nextStepStrip } from './next-step.js';
import { stripStyle } from './attempt-util.js';
import { retouchPanel } from './retouch-panel.js';
import { textPanel } from './text-panel.js';
import { invalidateMeasure } from './measure-chip.js';
import { isTyping, oneKeyEnabled } from './shortcuts.js';
import { toast, toastError, toastOk } from './toast.js';
import { confirmAction } from './confirm.js';
import { regradeNotice } from './score-chip.js';
import { batchHead } from './batch-head.js';
import { askReason } from './reason-picker.js';
import { troubleshootForm } from './troubleshoot.js';
import { trayAsk } from './tray-ask.js';
import { discardsSection, proposedIds, proposalActions, markProposed } from './discards.js';
import { deliveryCard, confirmReplace, withForce } from './delivery.js';
import { batchSpecOf, modeBadge, isBrand, isBlocked, blockedReason, failureMarker, failureNotice, modeChangeNotice } from './brand-order.js';

const PENDING = ['queued', 'running'];

export async function orderView(host, route) {
  const { project, profile, key } = route;
  host.append(h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
  let info;
  let order;
  let templates = [];
  let models = [];
  try {
    // las plantillas y el catálogo de modelos se piden una vez por vista; si fallan, el pedido sigue sin selector
    [info, order, templates, models] = await Promise.all([api.project(project), api.order(project, profile, key), api.templates(project, profile).catch(() => []), api.models().catch(() => [])]);
  } catch (e) {
    host.replaceChildren(h('h1', {}, key), h('p.notice.notice-bad', { role: 'alert' }, describeError(e, t)),
      h('p', {}, h('a.btn', { href: to.project(project) }, '← ', t('ui.order.backToProject'))));
    return;
  }
  if (!host.isConnected) return; // se navegó a otra pantalla durante la carga: nada que registrar
  const hasSheet = Boolean(((info.config || {}).brand || {}).sheet);
  let sheet = null; // la hoja de marca: motivos de un pedido de marca y versión con la que comparar las notas
  if (isBrand(order) || hasSheet) { try { sheet = await api.brandSheet(project); } catch { sheet = null; } }
  if (!host.isConnected) return;
  const cfg = info.config || {};
  const profileCfg = (cfg.profiles || {})[profile] || {};
  const brand = cfg.brand || {};
  const compose = profileCfg.compose || {};
  const ctx = {
    project, profile, key, order, profileCfg, profiles: cfg.profiles || {}, brand, templates: Array.isArray(templates) ? templates : [], models: Array.isArray(models) ? models : [],
    measure: { zone: compose.zone, textColor: compose.textColor || brand.textColor, paletteMin: brand.paletteMin },
    showRaw: store.get('showRaw'), compare: [], queuedIds: [], estimateMs: estimateFor(profile), sheet, blocked: blockedReason(order),
    actions: {},
  };

  const galleryBar = h('div.gallery-bar', { role: 'toolbar', aria: { label: t('ui.order.galleryTools') } });
  const gallery = h('div.gallery', { role: 'list', aria: { label: t('ui.order.gallery') } });
  const compareHost = h('div');
  const deliveredHost = h('div');
  const panel = h('aside.order-panel', { aria: { label: t('ui.order.panel') } });
  const title = h('div.page-head', {}, h('h1', {}, key), h('span.chip', {}, profile, profileCfg.width ? ` · ${profileCfg.width}×${profileCfg.height}` : ''),
    h('a.btn.btn-ghost', { href: to.project(project) }, '← ', t('ui.order.backToProject')));
  const statusHost = h('div.order-status');
  const discardsHost = h('div', { data: { slot: 'discards-host' } });
  const regrade = hasSheet ? regradeNotice({
    load: () => api.staleScores(project, profile, key), run: () => api.regradeScores(project, profile, key), after: () => reload(),
  }) : null;
  host.replaceChildren(title, statusHost, ...(regrade ? [regrade.node] : []), h('div.order-layout', {}, h('div', {}, deliveredHost, compareHost, galleryBar, gallery, discardsHost), panel));
  ctx.discardsUi = { open: false, errors: {}, toast: null }; // lo que la sección de descartes conserva entre repintados
  ctx.proposal = null; // el descarte propuesto (GET …/discard-proposal): lo decide el servidor, aquí solo se pinta
  const loadProposal = async () => { try { ctx.proposal = await api.discardProposal(project, profile, key); } catch { ctx.proposal = null; } };
  loadProposal().then(() => { if (host.isConnected) paint(); });
  if (regrade) regrade.refresh();

  let retouch;
  let texts;
  const reload = async () => {
    try { ctx.order = await api.order(project, profile, key); } catch (e) { toastError(describeError(e, t)); return false; }
    if (hasSheet) { try { ctx.sheet = await api.brandSheet(project); } catch { /* se queda la que había */ } }
    await loadProposal();
    paint();
    if (regrade) regrade.refresh(); // sin esperarlo: solo pinta su aviso, y quien recarga no puede quedar ocupado por él
    return true;
  };
  const staleForm = () => {
    const slot = panel.querySelector('[data-slot=troubleshoot]');
    if (!slot) return;
    const again = h('button.btn', { type: 'button', onclick: reload }, '⟳ ', t('ui.order.refresh'));
    slot.replaceChildren(h('p.notice.notice-warn', { role: 'alert', data: { slot: 'ts-stale' } }, t('ui.ts.savedStale')), again);
    again.focus();
  };
  const guard = (fn) => async (...args) => { try { await fn(...args); } catch (e) { toastError(describeError(e, t)); } };

  /* Entrega (§2.8): pregunta antes de pisar un archivo ajeno y deja escrito en la tarjeta el error de la entrega, con su ruta.
     Devuelve {value}, o null si la persona no confirma. */
  const deliver = async (run, opener) => {
    try {
      const res = await withForce(run, opener);
      if (res) ctx.deliveryProblem = null;
      return res;
    } catch (e) {
      if (e instanceof ApiError && e.code.startsWith('delivery.') && ctx.order.delivery) { ctx.deliveryProblem = describeError(e, t); paint(); }
      throw e;
    }
  };
  /** Marcar o descartar quedan guardados aunque la entrega no se pueda poner al día (`deliveryError` en la respuesta). */
  const noteSync = (res) => {
    const d = ctx.order.delivery;
    ctx.deliveryProblem = res && res.deliveryError && d ? t('ui.delivery.syncFailed', { path: d.paths.root, code: res.deliveryError, command: `gvig delivery sync ${project} ${key} ${profile}` }) : null;
  };
  let choosing = null; // el id que se está eligiendo
  let chooseNext = null; // el último pulsado mientras tanto: se atiende al acabar, no se pierde
  let undoing = false;
  const chooseOne = async (id) => {
    const a = byId(ctx.order.attempts || [], id);
    if (!a) return;
    const opener = document.activeElement;
    const current = byId(ctx.order.attempts || [], ctx.order.chosen);
    // basta con que haya elegida: un proyecto con entrega por carpetas pregunta aunque la tarjeta no conozca el archivo
    if (ctx.order.delivery && current && current.id !== a.id && !(await confirmReplace(ctx, current, a, opener))) return;
    try {
      if (!(await deliver((force) => api.choose(project, profile, key, a.id, force), opener))) return;
      toastOk(t('ui.order.chosenToast', { id: a.id }));
    } catch (e) {
      if (e instanceof ApiError && e.code && e.code.startsWith('compose.')) toastError(`${describeError(e, t)} — ${t('ui.order.composeFailedHint')}`);
      else throw e;
    }
    invalidateMeasure(`${project}/${profile}/${key}/${a.id}@`);
    await reload();
  };

  Object.assign(ctx.actions, {
    score: guard(async (a) => {
      try { await api.scoreAttempt(project, profile, key, a.id); } catch (e) {
        if (!(e instanceof ApiError && e.code === 'api.heavy_busy')) throw e;
        toastError(t('ui.score.busy'));
        return;
      }
      await reload();
    }),
    mark: guard(async (a, st, opener = null) => {
      let reason;
      if (st === 'discarded' && isBrand(ctx.order)) { // «No» en un pedido de marca: motivo rápido; «sin motivo» o una segunda N descartan igual
        const got = await askReason({ sheet: ctx.sheet, title: t('ui.reason.title', { id: `q${a.id}` }), allowNone: true, opener });
        if (!got) return;
        if (!got.none) reason = got;
      }
      const prev = a.state || 'new';
      const at = [...gallery.querySelectorAll('[data-kind]')].findIndex((c) => c.dataset.attempt === String(a.id));
      noteSync(await api.mark(project, profile, key, a.id, st, reason));
      if (st === 'discarded') { // sale de la galería y entra en «Descartes»: el aviso deja deshacerlo
        if (ctx.discardsUi.toast) ctx.discardsUi.toast.remove();
        ctx.discardsUi.toast = toast(t('ui.discards.discarded', { id: `q${a.id}` }), { action: { label: t('ui.discards.undo'), onclick: () => ctx.actions.restore(a, prev) } });
      }
      await reload();
      if (st === 'discarded' && at >= 0 && !host.contains(document.activeElement)) { // su tarjeta ya no está: el foco, a la que ocupa su puesto
        const cards = [...gallery.querySelectorAll('[data-kind]')];
        const next = cards[Math.min(at, cards.length - 1)] || discardsHost.querySelector('summary');
        if (next) next.focus();
      }
    }),
    /** «Recuperar» (o «Deshacer» del aviso): el intento vuelve a `st` y el servidor devuelve su imagen a `attempts/`.
        Un error se queda escrito en su tarjeta de descartes, con la ruta. */
    restore: async (a, st = 'new') => {
      try { noteSync(await api.mark(project, profile, key, a.id, st)); } catch (e) {
        ctx.discardsUi.errors[a.id] = describeError(e, t);
        ctx.discardsUi.open = true;
        paint();
        return;
      }
      delete ctx.discardsUi.errors[a.id];
      await reload();
      const back = gallery.querySelector(`[data-attempt="${a.id}"]`);
      if (back && !host.contains(document.activeElement)) back.focus(); // el foco sigue a la tarjeta recuperada
    },
    /** «Descartar los N» de una tanda: solo los propuestos de esa tanda (`batch`, el id de su primera entrada). */
    applyProposal: guard(async (batch) => {
      const res = await api.applyDiscardProposal(project, profile, key, batch);
      noteSync(res);
      toastOk(t('ui.proposal.done', { n: res && res.attempts ? res.attempts.length : 0 }));
      await reload();
    }),
    failBatch: guard(async (id, opener = null) => {
      const got = await askReason({ sheet: ctx.sheet, title: t('ui.batch.noneOkTitle'), message: t('ui.batch.noneOkMessage'), confirmLabel: t('ui.batch.noneOkConfirm'), opener });
      if (!got || got.none) return;
      const res = await api.failBatch(project, profile, key, id, got);
      noteSync(res);
      if (res && res.failures) ctx.order.failures = res.failures;
      if (res && res.troubleshooting) ctx.order.troubleshooting = { ...(ctx.order.troubleshooting || {}), ...res.troubleshooting };
      await reload();
    }),
    /* Troubleshooting (5c): `saveRow` y `extend` dejan pasar el error: el formulario lo pinta y conserva lo escrito. */
    saveRow: async (body) => {
      await api.addTroubleshooting(project, body);
      ctx.order.failures = { ...(ctx.order.failures || {}), count: 0, reasons: [] }; // la fila pone el contador a cero
      toastOk(t('ui.ts.saved'));
      if (!(await reload())) { staleForm(); return; } // la fila ya está: sin formulario, otro clic no la duplica
      const subject = document.getElementById('retouch-subject'); // el panel de pieza, con el sujeto vacío
      if (subject) { subject.value = ''; subject.dispatchEvent(new Event('input')); subject.focus(); }
    },
    extend: async () => {
      try { await api.extend(project, profile, key); } catch (e) {
        if (e instanceof ApiError && (e.code === 'order.not_blocked' || e.code === 'order.extend_pending' || e.code === 'order.extend_used')) { await reload(); toastError(describeError(e, t)); return; }
        throw e;
      }
      toastOk(t('ui.ts.extended'));
      await reload();
    },
    note: guard(async (a, text) => { await api.note(project, profile, key, a.id, text); a.note = text; }),
    choose: async (a) => {
      if (choosing !== null) { chooseNext = a.id === choosing ? null : a.id; return; } // repetir la misma (doble clic) no la elige dos veces
      for (let id = a.id; id !== null && host.isConnected; id = chooseNext) {
        chooseNext = null;
        choosing = id;
        try {
          await guard(chooseOne)(id);
          // con datos sin releer la siguiente podría sustituir sin preguntar: se relee, y si no se puede se olvida (reload() ya avisa)
          if (chooseNext !== null && !(await reload())) chooseNext = null;
        } finally { choosing = null; }
      }
    },
    undo: guard(async () => {
      chooseNext = null; // quien deshace ya no quiere la que esperaba turno
      if (undoing) return; // un doble clic desharía dos elecciones: la segunda, cuando ya se ve qué deshace
      undoing = true;
      try {
        const res = await deliver((force) => api.undo(project, profile, key, force), document.activeElement);
        if (!res) return;
        const r = res.value;
        toast(t('ui.order.undone', { id: r && r.new !== null && r.new !== undefined ? `q${r.new}` : '—' }));
        await reload();
      } finally { undoing = false; }
    }),
    /** «Aprobar sin elegir»: a aprobadas/ sin tocar la raíz. */
    approve: guard(async (a) => {
      if (!(await deliver((force) => api.approve(project, profile, key, a.id, force), document.activeElement))) return;
      toastOk(t('ui.delivery.approvedToast', { id: a.id }));
      await reload();
    }),
    compare: (a) => {
      const i = ctx.compare.indexOf(a.id);
      if (i >= 0) ctx.compare.splice(i, 1); else { ctx.compare.push(a.id); if (ctx.compare.length > 2) ctx.compare.shift(); }
      paint();
    },
    recreate: (a) => retouch.load(a),
    vary: (a) => retouch.vary(a),
    copyParams: (a) => copy(JSON.stringify({ seed: a.seed, prompt: a.prompt === null || a.prompt === undefined ? a.prompt : stripStyle(a.prompt, profileCfg.style), ...(a.negative ? { negative: a.negative } : {}), ...(a.params || {}) }, null, 2), t('ui.attempt.copied')),
    copyError: (e) => copy(e.errorText || JSON.stringify(e.error), t('ui.attempt.copied')),
    retry: guard(async (e) => {
      const text = e.prompt === null || e.prompt === undefined ? null : stripStyle(e.prompt, profileCfg.style);
      const brandOrder = isBrand(ctx.order); // en un pedido de marca la API no admite `prompt` (order.brand_prompt): viajan sujeto y zona
      const spec = brandOrder ? batchSpecOf(ctx.order, e) : null; // sujeto y zona de la tanda de la entrada, no los actuales del pedido
      await submit({ count: 1, seed: e.seed, draft: Boolean(e.draft),
        ...(brandOrder ? {} : text !== null && text !== (ctx.order.prompt || '') ? { prompt: text } : {}),
        ...(spec && spec.subject !== (ctx.order.subject || '') ? { subject: spec.subject } : {}),
        ...(spec && spec.cleanZone !== (ctx.order.cleanZone || '') ? { cleanZone: spec.cleanZone } : {}), ...((e.negative || '') !== (ctx.order.negative || '') ? { negative: e.negative || '' } : {}), ...(e.template ? { template: e.template } : {}), ...pick(e.params, ['steps', 'cfg', 'sampler']),
        ...(e.params && e.params.model && e.params.model !== (ctx.order.params || {}).model && e.params.model !== profileCfg.model ? { model: e.params.model } : {}) }); // F4d: el modelo del intento, si no es el del pedido ni el del perfil
    }),
    cancel: guard(async (e) => { await api.cancel(e.id); toast(t('ui.queue.cancelled', { id: e.id })); await poll.refreshNow(); }),
    setTemplate: async (a, id) => {
      try {
        await api.compose(project, profile, key, a.id, { template: id });
        invalidateMeasure(`${project}/${profile}/${key}/${a.id}@`);
        toastOk(t('ui.attempt.templateChanged', { id: a.id, template: id }));
        await reload();
        return true;
      } catch (e) {
        toastError(describeError(e, t));
        await reload(); // el servidor ya cambió el intento (composeError, imagen cruda)
        return false;
      }
    },
    /** El editor de elementos (layout-editor.js): `layout` = solo lo movido; `{}` vuelve a la plantilla. Si falla, recarga
        el pedido (el servidor ya dejó el intento con su composeError) y relanza el error para que el editor lo muestre. */
    setLayout: async (a, layout) => {
      try {
        await api.compose(project, profile, key, a.id, { layout });
        invalidateMeasure(`${project}/${profile}/${key}/${a.id}@`);
        toastOk(t(Object.keys(layout).length ? 'ui.editor.applied' : 'ui.editor.resetDone', { id: a.id }));
        await reload();
      } catch (e) {
        await reload();
        throw e;
      }
    },
    /** El recorte (crop-editor.js): `body` = {box, lockRatio, to?}; `from` = {profile, key} si el intento es de otro pedido. Devuelve la respuesta; si el derivado cayó en este
        pedido, lo recarga. Un error se relanza para que el diálogo lo muestre. */
    crop: async (a, body, from) => {
      const cropPending = (ctx.order.steps || []).some((s) => s.id === 'crop' && s.state !== 'done');
      const res = await api.crop(project, from ? from.profile : profile, from ? from.key : key, a.id, body);
      const id = res.attempt.id;
      const here = res.profile === profile && res.key === key;
      toastOk(here ? t('ui.crop.saved', { id }) : t('ui.crop.savedOther', { id, profile: res.profile, key: res.key }));
      if (here) await reload();
      if (here && cropPending) setTimeout(() => offerDerived(id), 0); // después de que el editor se cierre
      return res;
    },
    /** Plantilla nueva desde un intento (D40); después se piden otra vez las plantillas para que salga en los selectores. */
    saveTemplate: async (a, name, dest) => {
      const entry = await api.saveTemplate(project, profile, { from: { key, attempt: a.id }, name, dest });
      toastOk(t('ui.editor.saved', { name }));
      try { ctx.templates = await api.templates(project, profile); } catch (e) { toastError(describeError(e, t)); }
      paintGalleryOnly();
      return entry;
    },
    recompose: guard(async (a) => {
      try {
        await api.compose(project, profile, key, a.id, {});
        toastOk(t('ui.text.recomposed', { id: a.id }));
      } finally {
        invalidateMeasure(`${project}/${profile}/${key}/${a.id}@`);
        await reload();
      }
    }),
  });

  /** El paso «Recortar» solo se cumple con el derivado elegido: se pregunta y se elige como desde su tarjeta. */
  const offerDerived = guard(async (id) => {
    const a = byId(ctx.order.attempts || [], id);
    if (!a || a.draft || !host.isConnected) return;
    const ok = await confirmAction({ title: t('ui.next.cropped.title', { id }), message: t('ui.next.cropped.message'),
      confirmLabel: t('ui.next.cropped.yes'), danger: false, opener: () => gallery.querySelector(`[data-attempt="${id}"]`) });
    if (ok) await ctx.actions.choose(a);
  });

  async function submit(spec) {
    const res = await api.newAttempts(project, profile, key, spec);
    const n = (res && res.entries && res.entries.length) || spec.count || 1;
    // res.estimateMs es lo que tarda una entrada (la primera): el total del aviso es ese tiempo por n
    toastOk(t('ui.retouch.queued', { n, t: res && Number.isFinite(res.estimateMs) ? ` · ~${Math.round((res.estimateMs * n) / 1000)} s` : '' }));
    if (res && Number.isFinite(res.estimateMs)) ctx.estimateMs = res.estimateMs;
    if (spec.mode) await reload(); // el pedido cambió de modo: el sondeo solo lo relee al acabar una entrada
    await poll.refreshNow();
  }

  /** Reconstruye una zona solo si su firma cambió: un sondeo de la cola sin novedades no toca el DOM (ni el foco). */
  function section(node, sig, build) {
    if (node.dataset.sig === sig) return;
    node.dataset.sig = sig;
    const FOCUSABLE = 'button, a, input, select, summary';
    const active = document.activeElement;
    const idx = node.contains(active) ? [...node.querySelectorAll(FOCUSABLE)].indexOf(active) : -1;
    const card = node.contains(active) ? closest(active, '[data-discard]') : null; // un descarte se busca por su id: por índice caería en el vecino
    node.replaceChildren(...[].concat(build()).filter(Boolean));
    let again = null;
    if (card) {
      const same = node.querySelector(`[data-discard="${card.dataset.discard}"]`);
      again = same && active !== card ? same.querySelector(`[data-action="${active.dataset.action}"]`) : same;
    } else if (idx >= 0) again = node.querySelectorAll(FOCUSABLE)[idx];
    if (again) again.focus();
  }

  function paint() {
    const order = ctx.order;
    const entries = store.queueOf(project, profile, key);
    ctx.queuedIds = store.get('queue').filter((e) => e.state === 'queued').map((e) => e.id);
    const knownAttempts = new Set((order.attempts || []).map((a) => a.id));
    const loose = entries.filter((e) => e.state !== 'done' && (e.attemptId === null || e.attemptId === undefined || !knownAttempts.has(e.attemptId)))
      .sort((a, b) => b.id - a.id);
    const attempts = [...(order.attempts || [])].sort((a, b) => (order.chosen === a.id ? -1 : order.chosen === b.id ? 1 : b.id - a.id));
    ctx.blocked = blockedReason(order);
    // la tira de pasos (§2.7): cada destino es un sitio de esta pantalla (el taller va por enlace)
    const goStep = (step, opener) => {
      const a = byId(ctx.order.attempts || [], step.attempt);
      if (step.id === 'generate' && step.state !== 'done') { if (retouch) retouch.focusPrompt(); return; }
      if (step.id === 'crop' && step.state === 'current' && a) { openCropEditor(ctx, a, opener); return; }
      if (step.id === 'deliver' && step.state === 'current' && a) { ctx.actions.choose(a); return; } // elegir el elegido vuelve a entregarlo
      const box = step.id === 'deliver' ? deliveredHost : gallery;
      const wanted = box === deliveredHost ? 'button, a' : a ? `[data-attempt="${a.id}"]` : '[data-kind=attempt]'; // no la cabecera de tanda
      const rootCopy = box === deliveredHost ? box.querySelector('[data-folder=root] button') : null;
      const target = rootCopy || box.querySelector(wanted) || box;
      if (target === box) box.tabIndex = -1;
      target.focus();
      target.scrollIntoView({ block: 'nearest' });
    };
    section(statusHost, JSON.stringify([order.mode, order.failures, order.troubleshooting, order.modeChanges, ctx.sheet && ctx.sheet.version, order.steps]), () => [
      isBrand(order) ? nextStepStrip(ctx, goStep) : null, modeBadge(order.mode),failureMarker(order), ctx.blocked ? h('span.chip.chip-bad', { data: { slot: 'blocked' } }, t('ui.fail.blockedChip')) : null,
      modeChangeNotice(order), failureNotice(order, ctx.sheet)]);
    ctx.compare = ctx.compare.filter((id) => knownAttempts.has(id));
    ctx.attemptsSorted = attempts;
    ctx.loose = loose;

    // barra de la galería
    const counts = { n: attempts.length, c: attempts.filter((a) => a.state === 'candidate').length, p: loose.filter((e) => PENDING.includes(e.state)).length };
    const askChoice = isBrand(order) && !order.chosen && attempts.filter((a) => a.state !== 'discarded').length >= 2; // elegir entre candidatos: a la bandeja
    section(galleryBar, JSON.stringify([counts, ctx.showRaw, Boolean(compose.template), askChoice]), () => [
      h('span.hint', {}, t('ui.order.counts', counts)),
      askChoice ? trayAsk(ctx.project, 'choice', { order: { key: order.key, profile: order.profile } }) : null,
      h('span.grow'),
      compose.template ? h('button.btn.btn-toggle', { type: 'button', aria: { pressed: ctx.showRaw }, onclick: () => { ctx.showRaw = !ctx.showRaw; store.set('showRaw', ctx.showRaw); paint(); } }, t(ctx.showRaw ? 'ui.order.showingRaw' : 'ui.order.showingComposed'), h('kbd.kbd', { aria: { hidden: true } }, 'F')) : null,
      h('button.btn.btn-ghost', { type: 'button', onclick: reload }, '⟳ ', t('ui.order.refresh'))]);

    // entregada
    const chosen = attempts.find((a) => a.id === order.chosen);
    section(deliveredHost, JSON.stringify([chosen ? chosen.id : null, order.deliveredTo, order.delivery, ctx.deliveryProblem]), () => order.delivery ? deliveryCard(ctx, chosen) : chosen ? h('div.card.delivered', {},
      h('span.chip.chip-fill-ok', {}, '★ ', t('ui.state.chosen')), h('b', {}, `q${chosen.id}`),
      h('span.path', {}, order.deliveredTo || (cfg.delivery && cfg.delivery.root ? `${cfg.delivery.root}/…` : '')),
      h('span.grow'),
      h('button.btn', { type: 'button', onclick: ctx.actions.undo }, '↶ ', t('ui.order.undo'))) : null);

    // comparar
    section(compareHost, JSON.stringify([ctx.compare, ctx.showRaw, ctx.compare.map((id) => byId(attempts, id)), order.chosen]), () => ctx.compare.length === 2 ? compareView(ctx, byId(attempts, ctx.compare[0]), byId(attempts, ctx.compare[1]), {
      onSwap: () => { ctx.compare.reverse(); paint(); }, onClose: () => { ctx.compare = []; paint(); },
    }) : ctx.compare.length === 1 ? h('p.hint', {}, t('ui.compare.pickAnother', { id: ctx.compare[0] })) : null);

    paintGalleryOnly();

    // panel lateral: se reconstruye solo si cambió el prompt o los parámetros del pedido (no `chosen` ni `text`:
    // elegir, deshacer o guardar los textos no debe borrar lo que se está editando ni el foco)
    const sig = JSON.stringify([order.prompt, order.params, order.seed, order.draft, order.mode, Boolean(ctx.blocked), order.troubleshooting && order.troubleshooting.state]);
    if (panel.dataset.sig !== sig) {
      panel.dataset.sig = sig;
      retouch = retouchPanel(ctx, { onSubmit: guard(submit) });
      texts = textPanel(ctx, {
        onSave: async (text) => { try { await api.setText(project, profile, key, text); ctx.order.text = text; toastOk(t('ui.text.saved')); return true; } catch (e) { toastError(describeError(e, t)); return false; } },
        onRecompose: (id) => ctx.actions.recompose({ id }),
      });
      // hueco del formulario de troubleshooting (paso 5c): mientras el pedido está bloqueado, dice por qué no se encola
      const form = ctx.blocked ? troubleshootForm(ctx, { onSave: ctx.actions.saveRow, onExtend: ctx.actions.extend }) : null;
      const extended = order.troubleshooting && order.troubleshooting.state === 'extended';
      panel.replaceChildren(h('div', { data: { slot: 'troubleshoot' } }, form ? form.node : null,
        extended ? h('p.notice.notice-warn', { role: 'status', data: { slot: 'ts-extended' } }, t('ui.ts.extendedNotice')) : null), retouch.node, texts.node);
      if (form) setTimeout(() => form.focus(), 0); // bloqueado: el foco al título (la pantalla puede no estar aún en el documento)
    } else {
      if (texts && texts.setChosen) texts.setChosen(order.chosen);
      if (retouch && retouch.setChosen) retouch.setChosen();
    }
  }

  /** Concilia la galería por clave: solo se rehace la tarjeta cuya firma cambió; el resto (con su foco, su nota a
      medio escribir, su «Más» y su desglose abiertos) no se toca. Una tarjeta con el foco en un campo se deja hasta que lo pierda. */
  const cardsByKey = new Map(); // 'attempt:3' | 'entry:11' -> {sig, node}
  function paintGalleryOnly() {
    const order = ctx.order;
    const attempts = ctx.attemptsSorted || [];
    const loose = ctx.loose || [];
    const wanted = [];
    const proposed = proposedIds(ctx.proposal);
    // los descartados salen de la galería y van a su sección plegada, al final (§2.4), el más reciente primero
    const discarded = attempts.filter((a) => a.state === 'discarded' && a.id !== order.chosen)
      .sort((a, b) => String(b.discardedAt || '').localeCompare(String(a.discardedAt || '')) || b.id - a.id);
    section(discardsHost, JSON.stringify([discarded, ctx.discardsUi.errors, Boolean(ctx.sheet)]), () => discardsSection(ctx, discarded));
    const cardOf = (a) => {
      const { note, ...rest } = a; // la nota la escribe la propia tarjeta: no cuenta como cambio
      const st = stateOf(order, a);
      const compared = ctx.compare.includes(a.id);
      return { k: `attempt:${a.id}`, sig: JSON.stringify([rest, st, compared, order.mode, ctx.showRaw, ctx.templates.map((x) => x.id), ctx.blocked, proposed.has(a.id), Boolean(order.delivery), ctx.sheet && ctx.sheet.version]), make: () => markProposed(attemptCard(ctx, a), proposed.has(a.id)) };
    };
    const entryOf = (e) => ({ k: `entry:${e.id}`, sig: JSON.stringify([e, order.mode, ctx.queuedIds.indexOf(e.id)]), make: () => queueCard(ctx, e) });
    // la elegida, fijada arriba del todo; luego una sección por tanda (la más nueva primero) y, al final, lo que no tiene tanda
    const chosen = attempts.find((a) => a.id === order.chosen);
    if (chosen) wanted.push(cardOf(chosen));
    for (const sec of sectionsOf(order, attempts, loose)) {
      if (sec.id !== null) {
        const head = { id: sec.id, rec: sec.rec, n: sec.n, attempts: sec.attempts, pending: sec.loose.filter((e) => PENDING.includes(e.state)).length };
        // «Ninguno vale»: solo en una tanda de un pedido de marca ya terminada (con intentos, sin entradas en la cola), aún no fallada
        // (ni a mano, `failed`, ni por nota, `scoreFailed`), que no sea de borradores (Q-29) y sin la elegida (el servidor da `order.discard_chosen`)
        const canFail = isBrand(order) && !isBlocked(order) && sec.rec && !sec.rec.failed && !sec.rec.scoreFailed && !head.pending && sec.attempts.length > 0
          && !sec.attempts.every((a) => a.draft) && !sec.attempts.some((a) => a.id === order.chosen);
        head.actions = canFail ? [h('button.btn.btn-danger', { type: 'button', data: { slot: 'batch-fail' }, onclick: (ev) => ctx.actions.failBatch(sec.id, ev.currentTarget) }, t('ui.batch.noneOk'))] : [];
        // descarte propuesto (§2.4): cuántos de la tanda están bajo el umbral y «Descartar los N» de esa tanda (el servidor
        // descarta solo los propuestos de la tanda que se le manda)
        const mine = sec.attempts.filter((a) => proposed.has(a.id) && a.state !== 'discarded').length;
        head.actions.unshift(...proposalActions(mine, () => ctx.actions.applyProposal(sec.id)));
        wanted.push({ k: `batch:${sec.id}`, sig: JSON.stringify([sec.rec, sec.n, sec.attempts.map((a) => [a.id, a.state, a.score && a.score.value]),head.pending, Boolean(ctx.sheet), head.actions.length, mine]), make: () => batchHead(ctx, head) });
      }
      const rest = sec.attempts.filter((a) => a !== chosen); // la elegida ya está fijada arriba
      for (let i = rest.length - 1; i >= 0; i -= 1) if (rest[i].state === 'discarded') rest.splice(i, 1); // los descartados, en su sección
      // dentro de una tanda, por nota descendente (sin nota, al final); a igual nota, el orden que traían (el más nuevo primero)
      const grade = (a) => (a.score && Number.isFinite(a.score.value) ? a.score.value : -1);
      if (sec.id !== null) rest.sort((a, b) => grade(b) - grade(a));
      wanted.push(...sec.loose.map(entryOf), ...rest.map(cardOf));
    }
    if (!wanted.length) {
      const empty = discarded.length ? 'allDiscarded' : 'noAttempts'; // con descartes sí hubo intentos
      if (cardsByKey.size || !gallery.firstChild || gallery.firstChild.dataset.empty !== empty) {
        cardsByKey.clear();
        gallery.replaceChildren(h('div.empty', { data: { empty } }, h('p', {}, t(`ui.order.${empty}`)), h('p.hint', {}, t(`ui.order.${empty}Hint`))));
      }
      return;
    }
    const keep = new Set(wanted.map((w) => w.k));
    for (const [k, rec] of cardsByKey) if (!keep.has(k)) { rec.node.remove(); cardsByKey.delete(k); }
    if (!cardsByKey.size) gallery.replaceChildren();
    const active = document.activeElement;
    let refocus = gallery.contains(active) ? active : null; // recolocar un nodo le quita el foco: se devuelve al final
    wanted.forEach((w, i) => {
      const old = cardsByKey.get(w.k);
      let node = old && old.node;
      if (!old || old.sig !== w.sig) {
        const typing = old && old.node.contains(active) && isTyping(active);
        if (typing) { node = old.node; } else {
          const fresh = w.make();
          fresh.setAttribute('role', 'listitem');
          if (old) {
            const els = [...old.node.querySelectorAll('button, a, input, select, summary')];
            const idx = old.node.contains(active) ? (active === old.node ? -1 : els.indexOf(active)) : -2;
            for (const was of old.node.querySelectorAll('details[data-slot]')) { // «Más» y el desglose, cada uno por su data-slot
              const det = was.open ? fresh.querySelector(`details[data-slot="${was.dataset.slot}"]`) : null;
              if (det) det.open = true;
            }
            old.node.replaceWith(fresh);
            if (idx === -1) refocus = fresh;
            else if (idx >= 0) refocus = [...fresh.querySelectorAll('button, a, input, select, summary')][idx] || fresh;
          }
          node = fresh;
          cardsByKey.set(w.k, { sig: w.sig, node });
        }
      }
      if (gallery.children[i] !== node) gallery.insertBefore(node, gallery.children[i] || null);
    });
    if (refocus && refocus.isConnected && document.activeElement !== refocus) refocus.focus({ preventScroll: true });
  }

  // atajos de la galería
  const onKey = (e) => {
    if (isTyping(e.target) || e.ctrlKey || e.metaKey || e.altKey) return;
    const card = closest(e.target, '[data-kind]');
    const cards = [...gallery.querySelectorAll('[data-kind]')];
    const i = cards.indexOf(card);
    const go = (j) => { const c = cards[Math.max(0, Math.min(cards.length - 1, j))]; if (c) { c.focus(); c.scrollIntoView({ block: 'nearest' }); } };
    // ↑/↓ por posición en pantalla: las cabeceras de tanda parten las filas, así que `i ± columnas` no vale
    const goRow = (dir) => {
      if (i < 0) { go(0); return; }
      const from = cards[i].getBoundingClientRect();
      const beyond = cards.map((c, j) => ({ j, r: c.getBoundingClientRect() })).filter(({ r }) => dir * (r.top - from.top) > 1);
      if (!beyond.length) { go(dir > 0 ? cards.length - 1 : 0); return; }
      const dy = (x) => Math.abs(x.r.top - from.top);
      const row = Math.min(...beyond.map(dy));
      const dx = (x) => Math.abs(x.r.left - from.left);
      go(beyond.filter((x) => dy(x) - row <= 1).sort((a, b) => dx(a) - dx(b))[0].j);
    };
    const k = e.key;
    const letter = k.length === 1 && /[a-z]/i.test(k);
    if (letter && (!oneKeyEnabled() || panel.contains(e.target))) return; // atajos de una tecla: apagados, o el foco está en el panel
    if (k === 'ArrowRight') { e.preventDefault(); go(i < 0 ? 0 : i + 1); }
    else if (k === 'ArrowLeft') { e.preventDefault(); go(i < 0 ? 0 : i - 1); }
    else if (k === 'ArrowDown') { e.preventDefault(); goRow(1); }
    else if (k === 'ArrowUp') { e.preventDefault(); goRow(-1); }
    else if (k === 'f' || k === 'F') { const b = galleryBar.querySelector('.btn-toggle'); if (b) b.click(); }
    else if (k === 'g' || k === 'G') { if (retouch) retouch.another(); }
    else if (k === 'r' || k === 'R') { e.preventDefault(); if (retouch) retouch.focusPrompt(); }
    else if (card && card.dataset.kind === 'attempt') {
      const a = byId(ctx.order.attempts || [], Number(card.dataset.attempt));
      if (!a) return;
      const st = stateOf(ctx.order, a);
      if (k === 'Enter' && e.target === card) { e.preventDefault(); card.querySelector('.open').click(); } // sin keypress: en Firefox caería en el botón que recibe el foco del visor y lo cerraría
      else if (k === 's' || k === 'S') ctx.actions.mark(a, st === 'candidate' ? 'new' : 'candidate');
      else if ((k === 'n' || k === 'N') && st !== 'chosen') ctx.actions.mark(a, st === 'discarded' ? 'new' : 'discarded');
      else if (k === 'e' || k === 'E') { if (st === 'chosen') ctx.actions.undo(); else if (st !== 'discarded' && !a.draft) ctx.actions.choose(a); }
      else if (k === 'c' || k === 'C') ctx.actions.compare(a);
    }
  };
  host.addEventListener('keydown', onKey);

  // refresco con la cola: lo de este pedido
  const mine = (e) => e.project === project && e.profile === profile && e.key === key;
  const offs = [
    poll.on('changed', () => { if (store.queueOf(project, profile, key).length || gallery.querySelector('[data-kind="entry"]')) paint(); }),
    poll.on('finished', (e) => { if (mine(e)) reload(); }),
    poll.on('failed', (e) => { if (mine(e)) reload(); }),
    poll.on('cancelled', (e) => { if (mine(e)) reload(); }),
  ];
  host.cleanup = () => { host.removeEventListener('keydown', onKey); offs.forEach((off) => off()); };

  paint();
  const want = route.query && route.query.a;
  const first = want ? gallery.querySelector(`[data-attempt="${want}"]`) : null;
  (first || gallery.querySelector('[data-kind]') || el('main')).focus();
}

/** Las secciones de la galería, la más nueva arriba: una por tanda y una por cada intento o entrada sin tanda (`id: null`;
    `attempts` lleva también la elegida, que se pinta fija arriba y no en su sección). Antes va lo que tiene algo en la cola.
    `n` es el número de la tanda por orden de creación; sin registro en `order.batches` (un pedido viejo) se numera por su id. */
export function sectionsOf(order, attempts, loose) {
  const recs = [...(order.batches || [])].sort((a, b) => a.id - b.id);
  const ids = new Set(recs.map((r) => r.id));
  const idOf = (x) => (x.batch !== null && x.batch !== undefined && typeof x.batch === 'object' ? x.batch.id : x.batch);
  const has = (x) => { const b = idOf(x); return b !== null && b !== undefined; };
  for (const x of [...attempts, ...loose]) if (has(x)) ids.add(idOf(x));
  const sorted = [...ids].sort((a, b) => a - b);
  const out = sorted.map((id, i) => ({ id, rec: recs.find((r) => r.id === id) || null, n: i + 1,
    attempts: attempts.filter((a) => idOf(a) === id), loose: loose.filter((e) => idOf(e) === id) }));
  // lo que no tiene tanda (un intento de una sola imagen y su tarjeta de cola) va suelto, cada uno en su puesto
  for (const a of attempts.filter((x) => !has(x))) out.push({ id: null, rec: null, n: 0, attempts: [a], loose: [] });
  for (const e of loose.filter((x) => !has(x))) out.push({ id: null, rec: null, n: 0, attempts: [], loose: [e] });
  // el más nuevo arriba: primero lo que tiene algo en la cola (por id de entrada), luego por id de intento más alto
  const newest = (s) => (s.loose.length ? [1, Math.max(...s.loose.map((e) => e.id))] : [0, Math.max(-1, ...s.attempts.map((a) => a.id))]);
  return out.sort((a, b) => { const x = newest(a); const y = newest(b); return y[0] - x[0] || y[1] - x[1]; });
}

function byId(list, id) { return list.find((a) => a.id === id); }
function pick(obj, keys) { const o = {}; for (const k of keys) if (obj && obj[k] !== undefined) o[k] = obj[k]; return o; }

/** Mediana de estimateMs de las entradas recientes del mismo perfil (si el servidor lo da). */
function estimateFor(profile) {
  const xs = store.get('queue').filter((e) => e.profile === profile && Number.isFinite(e.estimateMs)).map((e) => e.estimateMs).sort((a, b) => a - b);
  return xs.length ? xs[Math.floor(xs.length / 2)] : undefined;
}

async function copy(text, okMsg) {
  try { await navigator.clipboard.writeText(text); toast(okMsg); } catch { toastError(t('ui.attempt.copyFailed')); }
}
