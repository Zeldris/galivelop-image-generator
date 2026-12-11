/* Subpestaña «Recursos» de Marca (0.10.0, paso 6c; docs/interfaz/marca.md §2.11): lo ya generado y aprobado, para usarlo
   como referencia de la nota o como capa sin tocar archivos a mano. La lista la calcula gimg
   (GET …/brand/resources): lo entregado, lo aprobado, lo del taller, las referencias de la hoja (propias o heredadas)
   y los intentos elegidos sin entregar («fuera del proyecto»: se entregan primero). Aquí no se sube ningún archivo.
   - Filtro por origen; en cada tarjeta, la ruta copiable, el origen, la nota y si es referencia.
   - «Usar como referencia», «Quitar de referencias» y «Volver a heredadas» pasan por POST …/brand/resources/references:
     primero un `dryRun`, luego la confirmación con el plan del guardado de la hoja (§2.12) y, en un hijo con la lista
     heredada, el aviso de que deja de usar las del padre (Q-47). El 409 `brandsheet.changed` ofrece recargar.
   - «Usar como capa» (solo intentos) abre el «Guardar como plantilla» del editor de capas.
   - «Añadir por ruta»: un archivo de dentro de la raíz; el error de la API (con la ruta) sale junto al campo.
   Tras cada acción el foco vuelve a la tarjeta del recurso (o al campo, o al título si la tarjeta ya no está). */

import { h, replace } from '../dom.js';
import { t, lang } from '../i18n.js';
import { api, paths, describeError, ApiError } from '../api.js';
import { to } from '../router.js';
import { confirmAction } from './confirm.js';
import { copyButton } from './copy-button.js';
import { toastOk, toastError } from './toast.js';
import { planBody } from './sheet-edit.js';
import { askTemplate } from './layout-editor.js';
import { withForce } from './delivery.js';

const FIELD = 'acceptance.references';
const MATCH = {
  all: () => true,
  delivered: (r) => r.source === 'delivered',
  approved: (r) => r.source === 'approved',
  workshop: (r) => r.source === 'workshop',
  reference: (r) => Boolean(r.reference),
  file: (r) => r.source === 'reference', // un archivo que solo está por ser referencia (añadido por su ruta)
};
export const FILTERS = Object.keys(MATCH);

/** Una referencia heredada vive en la raíz de su dueño: su imagen y su clave llevan ese proyecto. */
const foreign = (r) => (r.source === 'reference' && r.reference === 'inherited' ? r.referenceProject : '');

export function resourceKey(r) {
  if (r.path) return `${foreign(r) ? foreign(r) + ':' : ''}${r.path}`;
  if (r.workshop) return `workshop:${r.workshop.slug}:${r.workshop.file}`;
  return `chosen:${r.order.profile}:${r.order.key}`;
}

function imageOf(project, r) {
  if (!r.exists) return null;
  if (r.path) return paths.brandResourceImage(project, r.path, foreign(r));
  if (r.workshop) return paths.brandFile(project, r.workshop.slug, r.workshop.file);
  if (r.order && r.order.attempt !== null && r.order.attempt !== undefined) return paths.image(project, r.order.profile, r.order.key, r.order.attempt);
  return null;
}

export async function resourcesPanel(host, project, cfg, info = {}, { onChanged = () => {}, unsaved = () => null, expose = () => {} } = {}) {
  const state = { filter: 'all', data: null };
  const hasParent = ((info.sheet || {}).extends || []).length > 0;
  const title = h('h2', { id: 'resources-h', tabindex: '-1' }, t('ui.resources.title'));
  const notice = h('div.stack', { data: { resources: 'notice' } });
  const body = h('div.stack', { data: { resources: 'body' } });
  const reload = h('button.btn', { type: 'button', data: { resources: 'reload' }, onclick: async () => { replace(notice); await load(); reload.focus(); } }, '↻ ', t('ui.sheet.reload'));

  // «Añadir por ruta»: el campo se crea una vez y conserva lo escrito entre repintados
  const input = h('input', { type: 'text', id: 'resources-path', autocomplete: 'off', spellcheck: 'false', aria: { describedby: 'resources-path-hint resources-path-error' } });
  const problem = h('p.field-error.notice.notice-bad', { id: 'resources-path-error', role: 'alert', hidden: true });
  const form = h('form.resources-add', { novalidate: true, data: { resources: 'add' } },
    h('div.field', {}, h('label', { for: 'resources-path' }, t('ui.resources.add.label')), input,
      h('p.hint', { id: 'resources-path-hint' }, t('ui.resources.add.hint')), problem),
    h('button.btn.btn-primary', { type: 'submit' }, t('ui.resources.use')));
  const fieldError = (message) => { problem.textContent = message || ''; problem.hidden = !message; if (message) input.focus(); };
  form.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const path = input.value.trim();
    if (!path) { fieldError(t('ui.resources.add.empty')); return; }
    fieldError('');
    if (await change('add', path, path, (e) => fieldError(describeError(e, t)))) input.value = '';
  });

  host.append(h('section.card.resources', { aria: { labelledby: 'resources-h' } },
    h('div.row-between', {}, title, reload), h('p.hint', {}, t('ui.resources.hint')), notice, body));

  function refocus(key) {
    const card = key ? [...body.querySelectorAll('[data-resource]')].find((n) => n.dataset.resource === key) : null;
    const target = (card && (card.querySelector('button[data-act]') || card)) || (input.isConnected ? input : title);
    target.focus();
    return target;
  }

  async function load(focusKey) {
    replace(body, h('p.empty', { role: 'status' }, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
    try { state.data = await api.brandResources(project); } catch (e) {
      state.data = null;
      replace(body, h('p.notice.notice-bad', { role: 'alert', data: { resources: 'error' } }, describeError(e, t)));
      return;
    }
    paint();
    if (focusKey !== undefined) refocus(focusKey);
  }

  /** Fallo de una acción; el 409 `brandsheet.changed` trae «Recargar». */
  function fail(e) {
    if (e instanceof ApiError && e.code === 'brandsheet.changed') {
      replace(notice, h('div.notice.notice-warn', { role: 'alert', data: { resources: 'changed' } }, h('span', {}, t('ui.sheet.changed')), ' ',
        h('button.btn', { type: 'button', onclick: () => { replace(notice); load(null); } }, t('ui.sheet.reload'))));
    } else replace(notice, h('p.notice.notice-bad', { role: 'alert', data: { resources: 'failure' } }, describeError(e, t)));
  }

  /** Cambia la lista de referencias: `dryRun`, confirmación con el plan y el aviso de Q-47, guardado. `true` si se guardó. */
  async function change(action, path, focusKey, onError = fail) {
    const data = state.data;
    const body_ = { action, base: data.fileVersion, ...(path ? { path } : {}) };
    replace(notice);
    let plan;
    try { plan = await api.changeReference(project, { ...body_, dryRun: true }); } catch (e) { onError(e); return false; }
    const lost = data.resources.filter((r) => r.reference === 'inherited').length;
    const leaves = action !== 'inherit' && !data.references.own && lost > 0;
    const card = unsaved(); // guardar la referencia repinta la Hoja
    const yes = await confirmAction({
      title: t(`ui.resources.confirm.${action}.title`), message: t(`ui.resources.confirm.${action}.message`, { path, project }),
      confirmLabel: t(`ui.resources.confirm.${action}.yes`), danger: action === 'remove', opener: () => refocus(focusKey),
      body: h('div.stack', {},
        card ? h('p.notice.notice-warn', { data: { resources: 'unsaved' } }, t('ui.resources.unsaved', { card })) : null,
        leaves ? h('p.notice.notice-warn', { data: { resources: 'leaves' } }, t('ui.resources.leaves', { count: lost, project: data.references.project })) : null,
        planBody(plan, project, { inheritable: action === 'inherit' ? [FIELD] : [] })),
    });
    if (!yes) return false;
    try { await api.changeReference(project, body_); } catch (e) { onError(e); return false; }
    toastOk(t(`ui.resources.changed.${action}`, { path }));
    onChanged();
    await load(focusKey);
    return true;
  }

  /** «Usar como capa»: el diálogo «Guardar como plantilla», con el intento del recurso como origen. */
  async function layer(r, opener) {
    const { profile, key, attempt } = r.order;
    let templates = [];
    try { templates = await api.templates(project, profile); } catch { /* sin lista, el servidor valida el nombre */ }
    const answer = await askTemplate({ profileCfg: (cfg.profiles || {})[profile] || {}, templates: Array.isArray(templates) ? templates : [] }, opener);
    if (!answer) return;
    try {
      await api.saveTemplate(project, profile, { from: { key, attempt }, name: answer.name, dest: answer.dest });
      toastOk(t('ui.resources.layerSaved', { name: answer.name, attempt }));
    } catch (e) { toastError(describeError(e, t)); }
    if (opener.isConnected) opener.focus();
  }

  /** «Entrégalo primero»: elegir el elegido vuelve a entregarlo; ya dentro del proyecto, se puede usar. */
  async function deliver(r) {
    const back = () => refocus(resourceKey(r));
    const { profile, key, attempt } = r.order;
    replace(notice);
    try {
      if (!await withForce((force) => api.choose(project, profile, key, attempt, force), back)) return;
    } catch (e) { fail(e); back(); return; }
    toastOk(t('ui.resources.delivered', { key }));
    await load(resourceKey(r));
  }

  function card(r, sheet) {
    const key = resourceKey(r);
    const src = imageOf(project, r);
    const name = r.path || (r.workshop ? `${r.workshop.slug}/${r.workshop.file}` : `${r.order.key} @ ${r.order.profile}`);
    const img = src ? h('img', { src, alt: name, loading: 'lazy' }) : null;
    if (img) img.addEventListener('error', () => { img.hidden = true; });
    const hasAttempt = r.order && r.order.attempt !== null && r.order.attempt !== undefined;
    const composes = r.order && Boolean(((cfg.profiles || {})[r.order.profile] || {}).compose);
    return h('li.card.resource', { class: r.exists ? '' : 'is-missing', tabindex: '-1', data: { resource: key, source: r.source, reference: r.reference || '' } },
      src ? h('a.resource-thumb', { href: src, target: '_blank', rel: 'noopener', aria: { label: t('ui.resources.open', { name }) } }, img)
        : h('div.resource-thumb.is-missing', {}, t('ui.resources.missing')),
      h('div.row', {},
        h('span.chip', { class: r.source === 'chosen' ? 'chip-warn' : '' }, t(`ui.resources.source.${r.source}`)),
        r.reference ? h('span.chip.chip-ok', { data: { chip: 'reference' } }, r.reference === 'own' ? t('ui.resources.isReference') : t('ui.resources.referenceOf', { project: r.referenceProject })) : null,
        r.exists ? null : h('span.chip.chip-bad', {}, t('ui.resources.missing')),
        typeof r.score === 'number' ? h('span.chip', { data: { chip: 'score' } }, t('ui.resources.score', { score: r.score.toLocaleString(lang(), { minimumFractionDigits: 1, maximumFractionDigits: 1 }) })) : null),
      r.path ? h('div.row', {}, h('code.mono.path', {}, r.path), copyButton(r.path, { aria: t('ui.resources.copyPath', { path: r.path }) })) : h('code.mono.path', {}, name),
      r.order ? h('a', { href: to.order(project, r.order.profile, r.order.key, hasAttempt ? r.order.attempt : undefined) },
        hasAttempt ? t('ui.resources.order', { key: r.order.key, profile: r.order.profile, attempt: r.order.attempt }) : `${r.order.key} @ ${r.order.profile}`) : null,
      r.source === 'chosen' ? h('p.hint', { data: { resources: 'deliver-first' } }, t('ui.resources.deliverFirst')) : null,
      h('div.row.resource-actions', {},
        sheet && r.referable && !r.reference ? h('button.btn', { type: 'button', data: { act: 'use' }, onclick: () => change('add', r.path, key) }, t('ui.resources.use')) : null,
        sheet && r.reference ? h('button.btn', { type: 'button', data: { act: 'remove' }, onclick: () => change('remove', r.path, key) }, t('ui.resources.remove')) : null,
        r.source === 'chosen' && hasAttempt ? h('button.btn', { type: 'button', data: { act: 'deliver' }, onclick: () => deliver(r) }, t('ui.resources.deliver')) : null,
        hasAttempt && composes ? h('button.btn', { type: 'button', data: { act: 'layer' }, onclick: (ev) => layer(r, ev.currentTarget) }, t('ui.resources.layer')) : null));
  }

  function paint() {
    const data = state.data;
    const list = Array.isArray(data.resources) ? data.resources : [];
    const shown = list.filter(MATCH[state.filter]);
    const refs = data.references || {};
    const inheritedCount = list.filter((r) => r.reference === 'inherited').length;
    const filters = h('div.row', { role: 'group', aria: { label: t('ui.resources.filter.label') } }, FILTERS.map((f) => h('button.btn.btn-toggle', {
      type: 'button', data: { filter: f }, aria: { pressed: state.filter === f ? 'true' : 'false' },
      onclick: () => { state.filter = f; paint(); body.querySelector(`[data-filter="${f}"]`).focus(); },
    }, t(`ui.resources.filter.${f}`), ' ', h('span.hint', {}, String(list.filter(MATCH[f]).length)))));
    replace(body,
      data.sheet ? form : h('div.notice.notice-warn', { role: 'status', data: { resources: 'no-sheet' } }, h('b', {}, t('ui.brand.noSheet.title')), ' ', t('ui.resources.noSheet')),
      data.sheet && !refs.own && inheritedCount ? h('p.hint', { data: { resources: 'inherited' } }, t('ui.resources.inheritedNote', { count: inheritedCount, project: refs.project })) : null,
      data.sheet && refs.own && hasParent ? h('div.row', { data: { resources: 'own' } }, h('span.hint', {}, t('ui.resources.ownNote')),
        h('button.btn', { type: 'button', data: { act: 'inherit' }, onclick: () => change('inherit', null, null) }, t('ui.resources.inherit'))) : null,
      list.length ? [filters, shown.length ? h('ul.resource-grid', {}, shown.map((r) => card(r, data.sheet))) : h('p.hint', { data: { resources: 'empty-filter' } }, t('ui.resources.emptyFilter'))]
        : h('p.empty', { data: { resources: 'empty' } }, t('ui.resources.empty')));
  }

  expose(() => { replace(notice); return load(); });
  await load();
}
