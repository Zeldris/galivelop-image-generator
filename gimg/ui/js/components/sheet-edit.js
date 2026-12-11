/* Edición de la hoja de marca desde sus fichas (0.10.0 §2.12), sobre `POST /api/projects/{p}/brand/sheet` y
   `…/sheet/undo`. Una ficha se hace editable con `attachEditor(section, viewBody, spec, ctx)`:
   - `spec = { id, title, units() }`; cada unidad es lo que se hereda o se vuelve a heredar de una vez:
     `{ unit: 'palette.paper', title, fields: [{ path, kind, label, value, optional?, min?, max? }], note? }`.
     `path` es la ruta con puntos que se manda en `set`; `unit`, la que se manda en `unset` con «Volver a heredado».
   - `kind` es una clave de `KINDS` (texto, área, hex, número, lista, mínimo-máximo, excepciones): otra ficha (tipos de
     pieza, aceptación) se enchufa con su lista de unidades y, si le hace falta, un tipo de campo más en `KINDS`.
   - `ctx = { project, view, many, reload(mensaje) }`; `view` es la respuesta de `GET …/brand/sheet`. En `ctx.editor`
     queda la ficha en edición: solo hay una a la vez, y abrir otra (o deshacer) pregunta antes de perder lo escrito.
   Guardar hace primero un `dryRun` (valida el servidor: sus errores salen junto al campo), enseña la confirmación
   (cambios antes → después, archivos, proyectos que heredan, notas desactualizadas) y solo entonces escribe. Un 409
   `brandsheet.changed` ofrece recargar. Esc cancela la edición de la ficha. No hay editor de JSON crudo. */

import { h, replace, when } from '../dom.js';
import { t } from '../i18n.js';
import { api, describeError, ApiError } from '../api.js';
import { confirmAction } from './confirm.js';
import { swatch } from './brand-facts.js';

const HEX = /^#[0-9A-Fa-f]{6}$/;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const textInput = (id, value) => h('input', { id, type: 'text', spellcheck: 'false', autocomplete: 'off', value: value ?? '' });
const numberInput = (id, value, f) => h('input', { id, type: 'number', step: f.step ?? '1', min: f.min ?? null, max: f.max ?? null, value: value ?? '' });
const asNumber = (el) => (el.value.trim() === '' ? null : Number(el.value));

/** Tipos de campo: `(campo, id) → { node, inputs, get() }`. El `id` es el del control que lleva la etiqueta. */
export const KINDS = {
  text(f, id) {
    const el = textInput(id, f.value);
    return { node: el, inputs: [el], get: () => el.value.trim() };
  },
  area(f, id) {
    const el = h('textarea', { id, rows: 4, spellcheck: 'false', value: f.value ?? '' });
    return { node: el, inputs: [el], get: () => el.value.trim() };
  },
  hex(f, id) {
    const el = textInput(id, f.value);
    el.maxLength = 7;
    const sample = h('span.swatch-item', {}, HEX.test(el.value) ? swatch(el.value) : null);
    el.addEventListener('input', () => replace(sample, HEX.test(el.value.trim()) ? swatch(el.value.trim()) : null));
    return { node: h('span.row', {}, sample, el), inputs: [el], get: () => el.value.trim() };
  },
  number(f, id) {
    const el = numberInput(id, f.value, f);
    return { node: el, inputs: [el], get: () => asNumber(el) };
  },
  /** `{min, max}` en un solo valor (p. ej. `promptWords`). */
  minmax(f, id) {
    const v = f.value || {};
    const min = numberInput(id, v.min, f);
    min.setAttribute('aria-label', t('ui.sheet.edit.min'));
    const max = numberInput(`${id}-max`, v.max, f);
    return {
      node: h('span.row', {}, h('span.hint', {}, t('ui.sheet.edit.min')), min, h('label.hint', { for: `${id}-max` }, t('ui.sheet.edit.max')), max),
      inputs: [min, max], get: () => ({ min: asNumber(min), max: asNumber(max) }),
    };
  },
  /** Lista de textos, con añadir y quitar. Lo escrito sin añadir cuenta al guardar. */
  list(f, id) {
    const items = [...(f.value || [])];
    const ul = h('ul.edit-list', {});
    const input = textInput(id, '');
    const paint = () => replace(ul, items.map((w, i) => h('li.chip', { data: { item: w } }, w, ' ',
      h('button.chip-x', { type: 'button', aria: { label: t('ui.sheet.edit.remove', { item: w }) }, onclick: () => { items.splice(i, 1); paint(); input.focus(); } }, '×'))));
    const add = () => {
      const w = input.value.trim();
      if (!w) return;
      if (!items.includes(w)) items.push(w);
      input.value = '';
      paint();
    };
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); add(); } });
    paint();
    return {
      node: h('div.stack', {}, ul, h('span.row', {}, input, h('button.btn', { type: 'button', data: { add: 'item' }, onclick: () => { add(); input.focus(); } }, t('ui.sheet.edit.add')))),
      inputs: [input], get: () => { add(); return [...items]; },
    };
  },
  /** Excepciones de vetos propias: término y las piezas a las que se limita (ids separados por comas). */
  exceptions(f, id) {
    const rows = [];
    const host = h('div.stack', {});
    const split = (s) => s.split(',').map((x) => x.trim()).filter(Boolean);
    const addRow = (x = { term: '', pieces: [] }, focus = false) => {
      const n = rows.length ? `${id}-${Date.now()}-${rows.length}` : id;
      const row = { term: textInput(n, x.term), pieces: textInput(`${n}-pieces`, (x.pieces || []).join(', ')) };
      row.term.setAttribute('aria-label', t('ui.sheet.edit.term'));
      row.pieces.setAttribute('aria-label', t('ui.sheet.edit.pieces'));
      row.pieces.placeholder = t('ui.sheet.edit.pieces');
      row.term.placeholder = t('ui.sheet.edit.term');
      row.node = h('span.row', { data: { exception: 'row' } }, row.term, row.pieces,
        h('button.btn', { type: 'button', aria: { label: t('ui.sheet.edit.remove', { item: x.term || t('ui.sheet.edit.term') }) }, onclick: () => { rows.splice(rows.indexOf(row), 1); row.node.remove(); } }, '×'));
      rows.push(row);
      host.append(row.node);
      if (focus) row.term.focus();
    };
    for (const x of f.value || []) addRow(x);
    return {
      node: h('div.stack', {}, host, h('span.row', {}, h('button.btn', { type: 'button', data: { add: 'exception' }, onclick: () => addRow(undefined, true) }, t('ui.sheet.edit.addException')))),
      inputs: [], get: () => rows.filter((r) => r.term.value.trim() || r.pieces.value.trim()).map((r) => ({ term: r.term.value.trim(), pieces: split(r.pieces.value) })),
    };
  },
  /** Uno de `f.options` (ids); `optional` añade «sin valor». Un valor que no está entre las opciones se conserva. */
  select(f, id) {
    const current = f.value ?? '';
    const options = f.options || [];
    const values = [...(f.optional ? [''] : []), ...options, ...(current && !options.includes(current) ? [current] : [])];
    const el = h('select', { id }, values.map((v) => h('option', { value: v }, v || t('ui.sheet.edit.unset'))));
    el.value = current;
    return { node: el, inputs: [el], get: () => el.value };
  },
  /** Lista de `{id, label: {es, en}}` (rasgos no medibles), con añadir y quitar. */
  labelled(f, id) {
    const rows = [];
    const host = h('div.stack', {});
    const input = (n, value, key) => {
      const el = textInput(n, value);
      el.setAttribute('aria-label', t(key));
      el.placeholder = t(key);
      return el;
    };
    const addRow = (x = {}, focus = false) => {
      const n = rows.length ? `${id}-${Date.now()}-${rows.length}` : id;
      const label = x.label && typeof x.label === 'object' ? x.label : {};
      const row = { id: input(n, x.id, 'ui.sheet.edit.id'), es: input(`${n}-es`, label.es, 'ui.sheet.edit.labelEs'), en: input(`${n}-en`, label.en, 'ui.sheet.edit.labelEn') };
      row.node = h('span.row', { data: { labelled: 'row' } }, row.id, row.es, row.en,
        h('button.btn', { type: 'button', aria: { label: t('ui.sheet.edit.remove', { item: x.id || t('ui.sheet.edit.id') }) }, onclick: () => { rows.splice(rows.indexOf(row), 1); row.node.remove(); } }, '×'));
      rows.push(row);
      host.append(row.node);
      if (focus) row.id.focus();
    };
    for (const x of f.value || []) addRow(x);
    return {
      node: h('div.stack', {}, host, h('span.row', {}, h('button.btn', { type: 'button', data: { add: 'labelled' }, onclick: () => addRow(undefined, true) }, t('ui.sheet.edit.addUnmeasured')))),
      inputs: [], get: () => rows.filter((r) => r.id.value.trim() || r.es.value.trim() || r.en.value.trim()).map((r) => ({ id: r.id.value.trim(), label: { es: r.es.value.trim(), en: r.en.value.trim() } })),
    };
  },
};

/** ¿Tiene el padre algo en esa unidad? (`inheritable` de `GET …/brand/sheet`: las rutas de la hoja resuelta del padre). */
function parentHas(view, unit) {
  return (view.inheritable || []).some((p) => p === unit || p.startsWith(`${unit}.`));
}

function isOwn(view, unit) {
  return Object.entries(view.origin || {}).some(([p, o]) => (p === unit || p.startsWith(`${unit}.`)) && o.origin === 'own');
}

/** Ruta con puntos de la primera ruta de esquema (`/palette/paper/$value`) que trae una línea de error. */
function errorPath(line) {
  const m = /(?:^|\s)(\/[^\s:,;«»"']+)/.exec(String(line));
  return m ? m[1].split('/').slice(1).map((s) => s.replace(/~1/g, '/').replace(/~0/g, '~')).join('.') : null;
}

function show(v, emptyKey) {
  if (v === null || v === undefined) return t(emptyKey);
  return typeof v === 'string' ? v : JSON.stringify(v);
}

/** Cuerpo de la confirmación: cambios, archivos, proyectos que heredan y notas que quedan desactualizadas. Lo que se
    quita de la hoja propia y el padre sí tiene no desaparece: vuelve al heredado. */
export function planBody(plan, project, view) {
  const kids = plan.children || [];
  const none = plan.noMarkdown || [];
  const gone = (path) => (parentHas(view, path) ? 'ui.sheet.save.reverted' : 'ui.sheet.save.removed');
  return h('div.stack.sheet-plan', { data: { sheet: 'plan' } },
    h('h3', {}, t('ui.sheet.save.changes')),
    h('ul', { data: { plan: 'changes' } }, (plan.changes || []).map((c) => h('li', { data: { change: c.path } },
      h('code.mono', {}, c.path), ' ', h('span.plan-before', {}, show(c.before, 'ui.sheet.save.none')), ' → ', h('b.plan-after', {}, show(c.after, gone(c.path)))))),
    h('h3', {}, t('ui.sheet.save.files')),
    h('ul', { data: { plan: 'files' } }, (plan.files || []).map((f) => h('li', {},
      h('code.mono', {}, `${f.project}: ${f.path}`), ' ', h('span.hint', {}, t(`ui.sheet.save.kind.${f.kind === 'markdown' ? 'markdown' : 'sheet'}`))))),
    none.length ? h('p.hint', { data: { plan: 'no-markdown' } }, t('ui.sheet.save.noMarkdown', { projects: none.join(', ') }), ' ', h('code.mono', {}, 'gimg brand md --write')) : null,
    kids.length ? [h('h3', {}, t('ui.sheet.save.children')),
      h('ul', { data: { plan: 'children' } }, kids.map((k) => h('li', { data: { child: k.name } }, h('b', {}, k.name), ' ',
        h('span.hint', {}, t(k.direct ? 'ui.sheet.save.direct' : 'ui.sheet.save.indirect')))))] : null,
    h('p.notice.notice-warn', { data: { plan: 'stale' } }, t('ui.sheet.save.stale', { projects: [project, ...kids.map((k) => k.name)].join(', ') })));
}

/** Aviso de un fallo de guardar o deshacer; el 409 `brandsheet.changed` trae «Recargar». */
function failure(e, ctx) {
  if (e instanceof ApiError && e.code === 'brandsheet.changed') {
    return h('div.notice.notice-warn', { role: 'alert', data: { sheet: 'changed' } }, h('span', {}, t('ui.sheet.changed')), ' ',
      h('button.btn', { type: 'button', data: { sheet: 'reload' }, onclick: () => ctx.reload() }, t('ui.sheet.reload')));
  }
  const lines = e instanceof ApiError && e.errors ? e.errors : [];
  return h('div.notice.notice-bad', { role: 'alert', data: { sheet: 'save-error' } }, h('div', {}, describeError(e, t).split('\n')[0],
    lines.length ? h('ul', {}, lines.map((l) => h('li', {}, l))) : null));
}

/** Cierra la ficha en edición antes de repintarla o de abrir otra; con cambios, pregunta. `false`: se queda como está. */
async function leaveEditor(ctx, opener) {
  const current = ctx.editor;
  if (!current) return true;
  if (current.busy()) return false;
  if (current.dirty()) {
    const yes = await confirmAction({ title: t('ui.sheet.discard.title'), message: t('ui.sheet.discard.message', { card: current.title }), confirmLabel: t('ui.sheet.discard.confirm'), opener: () => opener });
    if (!yes) return false;
  }
  current.close(false);
  return true;
}

/** Pone «Editar» en la ficha y, al pulsarlo, cambia su contenido (`viewBody`) por el formulario. */
export function attachEditor(section, viewBody, spec, ctx) {
  const actions = h('div.sheet-actions', {});
  const editBtn = h('button.btn', { type: 'button', data: { edit: spec.id }, aria: { label: t('ui.sheet.edit.aria', { card: spec.title }) }, onclick: async () => { if (await leaveEditor(ctx, editBtn)) open(); } }, t('ui.sheet.edit.button'));
  actions.append(editBtn);
  section.insertBefore(actions, viewBody);
  let form = null;

  function close(focus = true) {
    if (form) form.remove();
    form = null;
    if (ctx.editor && ctx.editor.close === close) ctx.editor = null;
    viewBody.hidden = false;
    editBtn.hidden = false;
    if (focus) editBtn.focus();
  }

  function open() {
    const units = spec.units();
    const alert = h('div', { aria: { live: 'assertive' } });
    const saveBtn = h('button.btn.btn-primary', { type: 'submit', data: { sheet: 'save' } }, t('ui.sheet.edit.save'));
    const cancelBtn = h('button.btn', { type: 'button', data: { sheet: 'cancel' }, onclick: () => close() }, t('ui.newOrder.cancel'));
    let n = 0;
    const blocks = units.map((u) => {
      const fields = h('fieldset.sheet-fields', {});
      for (const f of u.fields) {
        const id = `se-${spec.id}-${n++}`;
        f.ctl = KINDS[f.kind](f, id);
        f.initial = f.ctl.get();
        f.error = h('p.field-error.notice.notice-bad', { id: `${id}-error`, hidden: true, data: { error: f.path } });
        for (const el of f.ctl.inputs) el.setAttribute('aria-describedby', `${id}-error`);
        fields.append(h('div.field', { data: { field: f.path } }, h('label', { for: id }, f.label || u.title), f.ctl.node, f.error));
      }
      const own = ctx.many && isOwn(ctx.view, u.unit);
      const mark = !ctx.many ? null : own
        ? h('span.chip.chip-accent', { data: { origin: 'own' } }, t('ui.sheet.own'))
        : h('span.chip', { data: { origin: 'inherited' } }, t('ui.sheet.inheritedPlain'));
      const note = h('span.hint', { hidden: true, data: { reverting: u.unit } }, t('ui.sheet.edit.reverting'));
      const revert = own && parentHas(ctx.view, u.unit)
        ? h('button.btn', { type: 'button', data: { revert: u.unit }, aria: { pressed: 'false' }, onclick: () => {
          u.reverted = !u.reverted;
          revert.setAttribute('aria-pressed', u.reverted ? 'true' : 'false');
          fields.disabled = u.reverted;
          note.hidden = !u.reverted;
        } }, t('ui.sheet.edit.revert'))
        : null;
      return h('div.sheet-unit', { data: { unit: u.unit } },
        h('div.row', {}, h('h3', {}, u.title), mark, revert, note),
        u.note ? h('p.hint', {}, u.note) : null, fields);
    });

    function busy(on) {
      form.setAttribute('aria-busy', on ? 'true' : 'false');
      saveBtn.disabled = on;
      cancelBtn.disabled = on;
      replace(saveBtn, on ? [h('span.spin', { aria: { hidden: true } }), ' ', t('ui.sheet.edit.saving')] : t('ui.sheet.edit.save'));
    }

    function clearErrors() {
      replace(alert);
      for (const u of units) for (const f of u.fields) {
        f.error.hidden = true;
        f.error.textContent = '';
        for (const el of f.ctl.inputs) el.removeAttribute('aria-invalid');
      }
    }

    function fieldError(f, text) {
      f.error.textContent = f.error.textContent ? `${f.error.textContent} ${text}` : text;
      f.error.hidden = false;
      for (const el of f.ctl.inputs) el.setAttribute('aria-invalid', 'true');
    }

    /** Los errores del servidor, junto a su campo; lo que no es de ningún campo, en el aviso de la ficha. */
    function showError(e) {
      const all = units.flatMap((u) => u.fields);
      const loose = [];
      let first = null;
      const lines = e instanceof ApiError && e.code !== 'brandsheet.changed' ? (e.errors || []) : [];
      const put = (path, text) => {
        const f = path && (all.find((x) => x.path === path) || all.find((x) => path.startsWith(`${x.path}.`)) || all.find((x) => x.path.startsWith(`${path}.`)));
        if (!f) return false;
        fieldError(f, text);
        first = first || f;
        return true;
      };
      for (const line of lines) if (!put(errorPath(line), line)) loose.push(line);
      if (!lines.length && e instanceof ApiError && typeof e.params.field === 'string' && put(e.params.field, describeError(e, t))) return focusField(first);
      if (!lines.length || loose.length) {
        const shown = e instanceof ApiError && lines.length ? Object.assign(Object.create(e), { errors: loose }) : e;
        replace(alert, failure(shown, ctx));
      }
      focusField(first);
    }
    function focusField(f) { if (f && f.ctl.inputs[0]) f.ctl.inputs[0].focus(); }

    async function save() {
      clearErrors();
      const set = {};
      const unset = [];
      const stuck = []; // vaciados que la hoja propia no tiene: no hay nada que quitar
      for (const u of units) {
        if (u.reverted) { unset.push(u.unit); continue; }
        for (const f of u.fields) {
          const v = f.ctl.get();
          if (same(v, f.initial)) continue;
          // un opcional vaciado (texto o número) se quita de la hoja propia; con `empty` (croma: null), se escribe ese valor
          if (!(f.optional && (v === '' || v === null))) set[f.path] = v;
          else if (f.empty !== undefined) set[f.path] = f.empty;
          else if (isOwn(ctx.view, f.path)) unset.push(f.path);
          else stuck.push(f);
        }
      }
      if (stuck.length) {
        for (const f of stuck) fieldError(f, t('ui.sheet.edit.cannotEmpty'));
        focusField(stuck[0]);
        return;
      }
      if (!Object.keys(set).length && !unset.length) {
        replace(alert, h('p.notice', { role: 'status', data: { sheet: 'no-changes' } }, t('ui.sheet.edit.noChanges')));
        return;
      }
      const body = { base: ctx.view.fileVersion, set, unset };
      busy(true);
      let plan;
      try { plan = await api.editBrandSheet(ctx.project, { ...body, dryRun: true }); } catch (e) { busy(false); showError(e); return; }
      busy(false);
      const yes = await confirmAction({
        title: t('ui.sheet.save.title'), message: t('ui.sheet.save.message', { project: ctx.project }), confirmLabel: t('ui.sheet.save.confirm'),
        body: planBody(plan, ctx.project, ctx.view), danger: false, wide: true, opener: () => saveBtn,
      });
      if (!yes || !form) return;
      busy(true);
      try { await api.editBrandSheet(ctx.project, body); } catch (e) { busy(false); showError(e); return; }
      await ctx.reload(t('ui.sheet.saved'));
    }

    form = h('form.sheet-form.stack', { novalidate: true, data: { editing: spec.id }, aria: { label: t('ui.sheet.edit.aria', { card: spec.title }), busy: 'false' },
      onsubmit: (e) => { e.preventDefault(); if (!saveBtn.disabled) save(); },
      onkeydown: (e) => {
        if (e.key !== 'Escape' || saveBtn.disabled) return;
        e.preventDefault();
        e.stopPropagation();
        close();
      } }, blocks, alert, h('div.row', {}, saveBtn, cancelBtn));
    viewBody.hidden = true;
    editBtn.hidden = true;
    section.insertBefore(form, viewBody);
    ctx.editor = {
      title: spec.title, close, busy: () => saveBtn.disabled,
      dirty: () => units.some((u) => u.reverted || u.fields.some((f) => !same(f.ctl.get(), f.initial))),
    };
    const firstInput = form.querySelector('input, textarea, select');
    if (firstInput) firstInput.focus();
  }
}

/** «Deshacer el último guardado», con su fecha (ficha Ficha); null si no hay copias. */
export function undoControl(ctx) {
  const info = ctx.view.undo || {};
  if (!info.available) return null;
  const date = info.last ? when(info.last) : '';
  const alert = h('div', { aria: { live: 'assertive' } });
  const btn = h('button.btn', { type: 'button', data: { sheet: 'undo' }, onclick: async () => {
    const yes = await confirmAction({ title: t('ui.sheet.undo.title'), message: t('ui.sheet.undo.message', { date }), confirmLabel: t('ui.sheet.undo.confirm'), opener: () => btn });
    if (!yes || !(await leaveEditor(ctx, btn))) return;
    btn.disabled = true;
    try { await api.undoBrandSheet(ctx.project, ctx.view.fileVersion); } catch (e) {
      btn.disabled = false;
      replace(alert, failure(e, ctx));
      return;
    }
    await ctx.reload(t('ui.sheet.undone'));
  } }, t('ui.sheet.undo.button'));
  return h('div.stack', { data: { sheet: 'undo-box' } },
    h('span.row', {}, btn, h('span.hint', { data: { sheet: 'undo-date' } }, h('time', { datetime: info.last || '' }, t('ui.sheet.undo.last', { date })))), alert);
}
