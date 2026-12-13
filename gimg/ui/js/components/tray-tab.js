/* Pestaña Bandeja (0.11.0, paso 4a; docs/interfaz/marca.md §2.9): lo que pide criterio y quién lo tiene. Filtros por
   estado (GET /api/projects/{p}/tray?state=), una tarjeta por tarea (tipo, pedido, pregunta, contexto, estado, quién
   contestó) y la línea de la última lectura (`lastRead`) con la orden `gimg agent todo`. Botones: Aplicar (solo marca
   `applied`: aplicar la respuesta lo hace la persona con los formularios de siempre), Rechazar… (con motivo de 1 a 500
   caracteres; vuelve a pendiente), «Responder yo» y «Editar y aplicar» (en este paso, un JSON a mano: POST …/answer con
   by:"person"). Una tarea caducada (`expired`) dice por qué y no se aplica. */

import { h, replace, when } from '../dom.js';
import { t } from '../i18n.js';
import { api, paths, describeError } from '../api.js';
import { to } from '../router.js';
import { toastError, toastOk } from './toast.js';
import { confirmAction } from './confirm.js';
import { copyButton } from './copy-button.js';

export const FILTERS = ['pending', 'answered', 'closed', 'all'];
const CLOSED = ['applied', 'expired'];
const TYPES = ['subject', 'judgment', 'redesign', 'choice', 'sheet'];
const REASON_MAX = 500;

/** El filtro de la interfaz como `?state=` de la API (`closed` no tiene uno: se pide todo y se filtra aquí). */
export function stateParam(filter) { return filter === 'pending' || filter === 'answered' ? filter : undefined; }

export function keep(filter, task) {
  if (filter === 'closed') return CLOSED.includes(task.state);
  return filter === 'all' || task.state === filter;
}

export async function trayTab(panel, project, query = {}) {
  let filter = FILTERS.includes(query.f) ? query.f : 'pending';
  const status = h('p.hint', { data: { slot: 'last-read' } });
  const list = h('div.tray-list', { aria: { live: 'polite', busy: 'true' } });
  const tabs = h('div.row', { role: 'group', aria: { label: t('ui.tray.filters') } });
  let seq = 0;

  const paintTabs = () => replace(tabs, FILTERS.map((f) => h('button.btn', {
    type: 'button', class: f === filter ? 'btn-primary' : 'btn-ghost', data: { filter: f }, aria: { pressed: f === filter ? 'true' : 'false' },
    onclick: () => { filter = f; paintTabs(); load(); },
  }, t(`ui.tray.filter.${f}`))));

  const load = async () => {
    const mine = ++seq; // dos cambios seguidos de filtro: solo vale la respuesta del último
    list.setAttribute('aria-busy', 'true');
    list.replaceChildren(h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
    try {
      const res = await api.tray(project, stateParam(filter));
      if (mine !== seq) return;
      const tasks = ((res && res.tasks) || []).filter((x) => keep(filter, x)).sort((a, b) => b.id - a.id);
      replace(status, lastRead(res && res.lastRead));
      replace(list, tasks.length ? tasks.map((x) => card(project, x, load)) : h('div.empty', {}, h('p', {}, t('ui.tray.empty'))));
    } catch (e) {
      if (mine !== seq) return;
      list.replaceChildren(h('p.notice.notice-bad', { role: 'alert' }, describeError(e, t)));
    }
    list.setAttribute('aria-busy', 'false');
  };
  paintTabs();
  panel.append(h('p.hint', {}, t('ui.tray.hint')), status, tabs, list);
  await load();
}

function lastRead(read) {
  const cmd = 'gimg agent todo';
  return h('span.row', {}, read
    ? h('span', {}, t('ui.tray.lastRead', { when: when(read.at), by: byLabel(read.by) }))
    : h('span', {}, t('ui.tray.nobodyRead')),
  h('code.mono', {}, cmd), copyButton(cmd, { aria: t('ui.tray.copyCommand') }));
}

function byLabel(by) { return by ? t(`ui.tray.by.${by}`) : ''; }

function thumbs(project, task, attempts) {
  const order = task.order;
  return h('ul.tray-thumbs.row', {}, attempts.map((a) => h('li', {},
    order ? h('img.thumb', { src: paths.image(project, order.profile, order.key, a.id), alt: t('ui.tray.attemptAlt', { id: a.id }), loading: 'lazy' }) : null,
    h('span.hint', {}, `q${a.id}`, a.note ? ` · ${a.note}` : ''))));
}

function contextOf(project, task) {
  const { stamp, attempts, ...rest } = task.context || {}; // el sello es de la máquina: no se enseña
  const shown = Array.isArray(attempts) ? attempts.filter((a) => a && Number.isInteger(a.id)) : [];
  const hasRest = Object.keys(rest).length > 0;
  if (!shown.length && !hasRest) return null;
  return h('div.stack', { data: { slot: 'context' } },
    shown.length ? thumbs(project, task, shown) : null,
    hasRest ? h('details', {}, h('summary', {}, t('ui.tray.context')), h('pre.mono', {}, JSON.stringify(rest, null, 2))) : null);
}

function stateChip(task) {
  const kind = { pending: 'chip-accent', answered: 'chip-warn', applied: 'chip-ok', expired: 'chip-bad' }[task.state] || '';
  return h('span.chip', { class: kind, data: { slot: 'state' } }, t(`ui.tray.state.${task.state}`));
}

function card(project, task, reload) {
  const expired = task.state === 'expired';
  const answered = task.state === 'answered';
  const pending = task.state === 'pending';
  const answer = answered || task.state === 'applied';
  const body = h('div.stack');
  const run = async (fn, doneText) => {
    try { await fn(); toastOk(doneText); await reload(); } catch (e) { toastError(describeError(e, t)); }
  };
  const buttons = [];
  if (answered) {
    buttons.push(
      h('button.btn.btn-primary', { type: 'button', data: { act: 'apply' }, onclick: () => run(() => api.trayApply(project, task.id), t('ui.tray.applied')) }, t('ui.tray.apply')),
      h('button.btn', { type: 'button', data: { act: 'edit' }, onclick: () => openEditor(body, project, task, task.answer, reload) }, t('ui.tray.editApply')),
      h('button.btn.btn-danger', { type: 'button', data: { act: 'reject' }, onclick: (ev) => reject(project, task, ev.currentTarget, reload) }, t('ui.tray.reject')));
  }
  if (pending) {
    buttons.push(h('button.btn', { type: 'button', data: { act: 'answer' }, onclick: () => openEditor(body, project, task, null, reload) }, t('ui.tray.answerMyself')));
  }
  return h('article.card.tray-card', { data: { task: task.id, state: task.state, type: task.type }, aria: { label: t('ui.tray.cardAria', { id: task.id }) } },
    h('div.row-between', {},
      h('h2', {}, `#${task.id} · `, TYPES.includes(task.type) ? t(`ui.tray.type.${task.type}`) : task.type),
      h('span.row', {}, stateChip(task), answer && task.answeredBy ? h('span.chip', { data: { slot: 'by' } }, t('ui.tray.answeredBy', { by: byLabel(task.answeredBy) }), task.answeredAt ? ` · ${when(task.answeredAt)}` : '') : null)),
    task.order
      ? h('p', {}, t('ui.tray.order'), ' ', h('a', { href: to.order(project, task.order.profile, task.order.key) }, `${task.order.key} @ ${task.order.profile}`))
      : h('p.hint', {}, t('ui.tray.projectLevel')),
    h('p', { data: { slot: 'question' } }, task.question),
    contextOf(project, task),
    task.rejection ? h('p.notice', { data: { slot: 'rejection' } }, t('ui.tray.rejected', { reason: task.rejection })) : null,
    answer && task.answer ? h('details', { open: answered, data: { slot: 'answer' } }, h('summary', {}, t('ui.tray.proposal')), h('pre.mono', {}, JSON.stringify(task.answer, null, 2))) : null,
    expired ? h('p.notice.notice-bad', { data: { slot: 'expired' }, role: 'status' }, t('ui.tray.expiredWhy')) : null,
    h('div.row', {}, buttons), body);
}

async function reject(project, task, opener, reload) {
  const input = h('textarea', { id: `tray-reason-${task.id}`, rows: 3, maxlength: REASON_MAX, aria: { label: t('ui.tray.reasonLabel') } });
  const ok = await confirmAction({ title: t('ui.tray.rejectTitle'), message: t('ui.tray.rejectMessage', { max: REASON_MAX }), confirmLabel: t('ui.tray.reject'), opener, body: input });
  if (!ok) return;
  const reason = input.value.trim();
  if (!reason || reason.length > REASON_MAX) { toastError(t('ui.tray.reasonInvalid', { max: REASON_MAX })); return; }
  try { await api.trayReject(project, task.id, reason); toastOk(t('ui.tray.rejectedDone')); await reload(); } catch (e) { toastError(describeError(e, t)); }
}

/** Editor de la respuesta en JSON a mano (paso 4a): `answer` es el cuerpo según el tipo (docs/api.md, tabla de respuestas). */
function openEditor(host, project, task, answer, reload) {
  const area = h('textarea.mono', { rows: 10, spellcheck: 'false', id: `tray-answer-${task.id}`, aria: { label: t('ui.tray.answerLabel') }, value: answer ? JSON.stringify(answer.payload !== undefined ? answer.payload : answer, null, 2) : '' });
  const send = async () => {
    let parsed;
    try { parsed = JSON.parse(area.value); } catch { toastError(t('ui.tray.badJson')); return; }
    if (parsed === null || typeof parsed !== 'object' || Array.isArray(parsed)) { toastError(t('ui.tray.badJson')); return; }
    try {
      // una tarea contestada ya no admite otra respuesta (`tray.not_pending`): editar la devuelve a pendiente (rechazo con
      // motivo fijo), contesta la persona y, en «Editar y aplicar», se marca aplicada
      if (task.state === 'answered') await api.trayReject(project, task.id, t('ui.tray.editedReason'));
      await api.trayAnswer(project, task.id, parsed);
      if (task.state === 'answered') await api.trayApply(project, task.id);
      toastOk(task.state === 'answered' ? t('ui.tray.applied') : t('ui.tray.answeredDone'));
      await reload();
    } catch (e) { toastError(describeError(e, t)); if (task.state === 'answered') await reload(); } // varios pasos: puede haber quedado a medias
  };
  replace(host, h('div.stack', { data: { slot: 'editor' } },
    h('label', { for: area.id }, t('ui.tray.answerLabel')), area,
    h('p.hint', {}, t('ui.tray.editorHint')),
    h('span.row', {}, h('button.btn.btn-primary', { type: 'button', data: { act: 'send' }, onclick: send }, t('ui.tray.send')),
      h('button.btn', { type: 'button', onclick: () => replace(host) }, t('ui.newOrder.cancel')))));
  area.focus();
}
