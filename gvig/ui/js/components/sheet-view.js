/* Subpestaña Hoja de la pestaña Marca (0.7.0 §2.10): la hoja de marca resuelta (`GET /api/projects/{p}/brand/sheet`,
   `extends` aplicado) en fichas de solo lectura: Ficha, Paleta por papeles, Registros y cierre, Vetos, Tipos de pieza
   y Aceptación. Cada valor lleva su procedencia (`origin`): «propio» o «heredado (proyecto)»; la marca solo sale si
   la hoja hereda de otra. Estados: cargando, error, hoja con errores (los de `GET /api/projects/{p}`, arriba, y lo
   que se pueda leer) y padre de `extends` no encontrado. Desde la 0.10.0 (§2.12) las fichas Ficha (palabras del
   prompt), Paleta, Registros, Vetos, Tipos de pieza y Aceptación llevan «Editar» (sheet-edit.js: cada ficha da sus
   unidades en `*Units`), y la Ficha, «Deshacer el último guardado»; tras guardar o deshacer, la hoja se vuelve a pedir
   y se repinta. La hoja se pide con `?edit=1`: una con errores de contenido llega como la hoja propia sin resolver
   (`valid: false`) y se edita igual (el guardado se niega mientras queden errores de esquema). Sin vista (padre no
   encontrado, archivo ilegible) no hay edición: solo la ruta copiable. */

import { h, replace } from '../dom.js';
import { t, lang } from '../i18n.js';
import { api, describeError, ApiError } from '../api.js';
import { newOrderButton } from './slots.js';
import { copyButton } from './copy-button.js';
import { brandFacts, swatch } from './brand-facts.js';
import { withAutoDiscard } from './discards.js';
import { attachEditor, undoControl } from './sheet-edit.js';

const ROLES = ['paper', 'ink', 'accent', 'halo', 'grid'];
const EXTENDS_CODES = ['brandsheet.extends_missing', 'brandsheet.extends_broken', 'brandsheet.extends_cycle'];

/** Texto de un `{es, en}` (o de una cadena) en el idioma de la interfaz. */
export const loc = (x) => (x && typeof x === 'object' ? x[lang()] || x.es || x.en || '' : x == null ? '' : String(x));

/** Procedencia de un campo (o de todo lo que cuelga de él): `{origin: 'own'|'inherited', project}` o null. Propio si
    alguna parte lo es; si no, el proyecto del que hereda. */
export function originOf(origin, prefix) {
  let found = null;
  for (const [field, o] of Object.entries(origin || {})) {
    if (field !== prefix && !field.startsWith(`${prefix}.`)) continue;
    if (o.origin === 'own') return { origin: 'own', project: o.project };
    found = found || { origin: 'inherited', project: o.project };
  }
  return found;
}

export async function sheetView(host, project, cfg, info, onChange = () => {}, expose = () => {}) {
  const sheet = info.sheet || {};
  const body = h('div.stack', { aria: { live: 'polite', busy: 'true' } });
  host.append(body);
  let live = null; // el `ctx` de las fichas pintadas
  // el título de la ficha con algo escrito sin guardar, o null: quien repinte la Hoja desde fuera lo pregunta antes
  expose(() => (live && live.editor && live.editor.dirty() ? live.editor.title : null));
  await load();

  /** Pide la hoja y pinta las fichas; `message` es el aviso de lo que se acaba de hacer (guardar, deshacer). */
  async function load(message) {
    body.setAttribute('aria-busy', 'true');
    replace(body, h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
    const notice = (lines) => ((lines || []).length
      ? h('div.notice.notice-bad', { role: 'alert', data: { sheet: 'errors' } }, h('div', {}, h('b', {}, t('ui.sheet.errors')),
        h('ul', {}, lines.map((line) => h('li', {}, line)))))
      : null);
    let view;
    try { view = await api.brandSheet(project, { edit: true }); } catch (e) {
      body.setAttribute('aria-busy', 'false');
      const parent = e instanceof ApiError && EXTENDS_CODES.includes(e.code);
      replace(body, notice(sheet.errors),
        h('p.notice.notice-bad', { role: 'alert', data: { sheet: parent ? 'extends' : 'error' } }, parent ? [h('b', {}, t('ui.sheet.extendsMissing')), ' ', describeError(e, t)] : describeError(e, t)),
        sheetFile(sheet), h('p.hint', {}, t('ui.sheet.readOnly')),
        (info.pieceTypes || []).length ? pieceTypesCard(project, cfg, info.pieceTypes, null, false) : null);
      return;
    }
    body.setAttribute('aria-busy', 'false');
    const many = (view.chain || []).length > 1;
    const facts = brandFacts(project, cfg, { title: false });
    const ctx = { project, view, many, reload: (text) => { onChange(); return load(text); } };
    live = ctx;
    const done = message ? h('p.notice.notice-ok', { role: 'status', tabindex: '-1', data: { sheet: 'done' } }, message) : null;
    // hoja con errores (§2.12): la vista es la hoja propia sin resolver (`valid: false`) y se edita igual; sus errores
    // son los de esta respuesta, no los de `info` (de antes del último guardado)
    const broken = view.valid === false;
    replace(body, broken ? notice(view.errors) : null,
      broken ? h('p.hint', { data: { sheet: 'broken' } }, t('ui.sheet.brokenEditable')) : null, done,
      editable(identityCard(view, sheet, many, ctx), 'identity', t('ui.sheet.identity'), () => identityUnits(view), ctx),
      editable(paletteCard(view, many, facts), 'palette', t('ui.project.palette'), () => paletteUnits(view), ctx),
      editable(registersCard(view, many), 'registers', t('ui.sheet.registers'), () => registersUnits(view), ctx),
      editable(vetoesCard(view, many), 'vetoes', t('ui.sheet.vetoes'), () => vetoesUnits(view), ctx),
      editable(pieceTypesCard(project, cfg, view.pieceTypes || [], view.origin, many), 'pieces', t('ui.sheet.pieceTypes'), () => pieceTypesUnits(view), ctx),
      // el interruptor del descarte automático (§5) va en la ficha Aceptación, fuera de lo que se edita
      withAutoDiscard(editable(acceptanceCard(view, many), 'acceptance', t('ui.sheet.acceptance'), () => acceptanceUnits(view), ctx), project));
    if (done) done.focus();
    await facts.load();
  }
}

/** Etiqueta de un número con el rango que le da el esquema. */
const ranged = (label, min, max) => t('ui.sheet.edit.range', { label, min, max });

/** Un tipo de pieza es una unidad: sus campos del esquema (`pieceTypes.<id>.*`); `promptWords` del tipo no se edita aquí. */
function pieceTypesUnits(view) {
  const registers = Object.keys(view.registers || {});
  return (view.pieceTypes || []).map((p) => {
    const at = (key) => `pieceTypes.${p.id}.${key}`;
    const label = p.label && typeof p.label === 'object' ? p.label : {};
    return { unit: `pieceTypes.${p.id}`, title: loc(p.label) || p.id, fields: [
      { path: at('label.es'), kind: 'text', label: t('ui.sheet.edit.labelEs'), value: label.es },
      { path: at('label.en'), kind: 'text', label: t('ui.sheet.edit.labelEn'), value: label.en },
      { path: at('profile'), kind: 'text', label: t('ui.sheet.col.profile'), value: p.profile },
      { path: at('register'), kind: 'select', label: t('ui.sheet.col.register'), value: p.register, options: registers },
      { path: at('chroma'), kind: 'hex', label: t('ui.sheet.edit.chroma'), value: p.chroma, optional: true, empty: null },
      { path: at('seed'), kind: 'number', label: ranged(t('ui.sheet.col.seed'), 0, 4294967295), value: p.seed, optional: true, min: 0, max: 4294967295 },
      { path: at('count'), kind: 'number', label: ranged(t('ui.sheet.col.count'), 1, 50), value: p.count, optional: true, min: 1, max: 50 },
      { path: at('workshop'), kind: 'list', label: t('ui.sheet.edit.workshop'), value: p.workshop },
      { path: at('cleanZone'), kind: 'select', label: t('ui.sheet.edit.cleanZone'), value: p.cleanZone, optional: true, options: ['beforeRegister', 'afterClosing'] },
      { path: at('closing'), kind: 'area', label: t('ui.sheet.edit.pieceClosing'), value: p.closing, optional: true },
      { path: at('paletteSentence'), kind: 'area', label: t('ui.sheet.edit.piecePalette'), value: p.paletteSentence, optional: true },
      { path: at('delivery'), kind: 'text', label: t('ui.sheet.edit.delivery'), value: p.delivery, optional: true }] };
  });
}

/** Aceptación: el peso de cada rasgo medible y la lista de los no medibles. Las referencias son de Recursos (§2.11) y
    el descarte automático, de su interruptor. */
function acceptanceUnits(view) {
  const a = view.acceptance || {};
  return [
    ...Object.entries(a.traits || {}).map(([id, weight]) => ({ unit: `acceptance.traits.${id}`, title: t('ui.sheet.edit.trait', { id }),
      fields: [{ path: `acceptance.traits.${id}`, kind: 'number', label: ranged(t('ui.sheet.edit.weight'), 0, 100), value: weight, min: 0, max: 100, step: 'any' }] })),
    { unit: 'acceptance.unmeasured', title: t('ui.sheet.unmeasured'), note: t('ui.sheet.edit.acceptanceNote'),
      fields: [{ path: 'acceptance.unmeasured', kind: 'labelled', value: a.unmeasured }] },
  ];
}

/** Hace editable una ficha (§2.12): `units` da sus unidades con los valores de la vista. */
function editable(section, id, title, units, ctx) {
  attachEditor(section, section.querySelector('.sheet-card-body'), { id, title, units }, ctx);
  return section;
}

function identityUnits(view) {
  return [{ unit: 'promptWords', title: t('ui.sheet.words'), fields: [{ path: 'promptWords', kind: 'minmax', value: view.promptWords, min: 1, max: 1000 }] }];
}

function paletteUnits(view) {
  const roles = view.roles || {};
  return [
    ...ROLES.filter((r) => roles[r]).map((r) => ({ unit: `palette.${r}`, title: t(`ui.sheet.role.${r}`), fields: [
      { path: `palette.${r}.$value`, kind: 'hex', label: t('ui.sheet.edit.hex'), value: roles[r].hex },
      { path: `palette.${r}.promptName`, kind: 'text', label: t('ui.sheet.edit.promptName'), value: roles[r].name, optional: true }] })),
    { unit: 'paletteSentence', title: t('ui.sheet.paletteSentence'), fields: [{ path: 'paletteSentence', kind: 'area', value: view.paletteSentence }] },
  ];
}

function registersUnits(view) {
  return [
    ...Object.entries(view.registers || {}).map(([id, r]) => ({ unit: `registers.${id}`, title: loc(r.label) || id,
      fields: [{ path: `registers.${id}.block`, kind: 'area', label: t('ui.sheet.edit.block'), value: r.block }] })),
    { unit: 'closing', title: t('ui.sheet.closing'), fields: [{ path: 'closing', kind: 'area', value: view.closing }] },
  ];
}

function vetoesUnits(view) {
  const v = view.vetoes || {};
  // la API da la procedencia por hoja (`….N.term`, `….N.pieces`): se busca por prefijo
  const inherited = (i) => (originOf(view.origin, `vetoes.exceptions.${i}`) || {}).origin === 'inherited';
  const all = v.exceptions || [];
  return [
    ...(v.groups || []).map((g) => ({ unit: `vetoes.groups.${g.id}`, title: loc(g.label) || g.id,
      fields: [{ path: `vetoes.groups.${g.id}.terms`, kind: 'list', label: t('ui.sheet.edit.terms'), value: g.terms }] })),
    { unit: 'vetoes.exceptions', title: t('ui.sheet.exceptions'), note: all.some((x, i) => inherited(i)) ? t('ui.sheet.edit.parentExceptions') : null,
      fields: [{ path: 'vetoes.exceptions', kind: 'exceptions', value: all.filter((x, i) => !inherited(i)) }] },
    { unit: 'vetoes.colorWords', title: t('ui.sheet.colorWords'), fields: [{ path: 'vetoes.colorWords', kind: 'list', value: v.colorWords }] },
    { unit: 'vetoes.neverWrite', title: t('ui.sheet.neverWrite'), fields: [{ path: 'vetoes.neverWrite', kind: 'list', value: v.neverWrite }] },
    { unit: 'vetoes.fillPhrase', title: t('ui.sheet.fillPhrase'), fields: [{ path: 'vetoes.fillPhrase', kind: 'text', value: v.fillPhrase, optional: true }] },
  ];
}

function tag(origin, prefix, many) {
  if (!many) return null;
  const o = originOf(origin, prefix);
  if (!o) return null;
  return o.origin === 'own'
    ? h('span.chip.chip-accent', { data: { origin: 'own' } }, t('ui.sheet.own'))
    : h('span.chip', { data: { origin: 'inherited' } }, t('ui.sheet.inherited', { project: o.project }));
}

function sheetFile(sheet) {
  return sheet.path ? h('p', {}, t('ui.sheet.file'), ' ', h('code.mono', {}, sheet.path), ' ', copyButton(sheet.path, { label: t('ui.sheet.copyPath') })) : null;
}

function card(id, title, ...children) {
  return h('section.card', { data: { card: id }, aria: { labelledby: `sheet-${id}` } }, h('h2', { id: `sheet-${id}` }, title), h('div.sheet-card-body', {}, ...children));
}

function identityCard(view, sheet, many, ctx) {
  return card('identity', t('ui.sheet.identity'),
    h('dl.facts', {},
      h('dt', {}, t('ui.sheet.name')), h('dd', {}, view.name),
      h('dt', {}, t('ui.sheet.version')), h('dd', {}, h('code.mono', {}, view.version)),
      h('dt', {}, t('ui.sheet.file')), h('dd', {}, sheet.path ? h('span.row', {}, h('code.mono', {}, sheet.path), copyButton(sheet.path, { label: t('ui.sheet.copyPath') })) : h('span.hint', {}, t('ui.brand.notSet'))),
      h('dt', {}, t('ui.sheet.chain')), h('dd', {}, h('code.mono', { data: { sheet: 'chain' } }, (view.chain || []).join(' ← ')),
        many ? null : h('span.hint', {}, ' ', t('ui.sheet.noParent'))),
      h('dt', {}, t('ui.sheet.words')), h('dd', { data: { sheet: 'words' } }, t('ui.sheet.wordsValue', { min: (view.promptWords || {}).min, max: (view.promptWords || {}).max }), ' ', tag(view.origin, 'promptWords', many))),
    undoControl(ctx));
}

function paletteCard(view, many, facts) {
  const roles = view.roles || {};
  const rows = ROLES.filter((r) => roles[r]).map((r) => h('li.role-row', { data: { role: r } },
    swatch(roles[r].hex), h('b', {}, t(`ui.sheet.role.${r}`)), h('code.mono', {}, roles[r].hex),
    h('span', {}, roles[r].name || '—'), tag(view.origin, `palette.${r}`, many)));
  return card('palette', t('ui.project.palette'),
    h('ul.role-list', {}, rows),
    h('h3', {}, t('ui.sheet.paletteSentence'), ' ', tag(view.origin, 'paletteSentence', many)),
    h('pre.sheet-code', {}, h('code', {}, view.paletteSentenceText || '')),
    copyButton(view.paletteSentenceText || ''),
    h('h3', {}, t('ui.sheet.projectBrand')),
    facts.node);
}

function registersCard(view, many) {
  const regs = Object.entries(view.registers || {});
  return card('registers', t('ui.sheet.registers'),
    regs.map(([id, r]) => h('div.stack', { data: { register: id } },
      h('h3', {}, loc(r.label) || id, ' ', h('code.mono.hint', {}, id), ' ', tag(view.origin, `registers.${id}`, many)),
      h('pre.sheet-code', {}, h('code', {}, r.block || '')), copyButton(r.block || ''))),
    h('h3', {}, t('ui.sheet.closing'), ' ', tag(view.origin, 'closing', many)),
    h('pre.sheet-code', {}, h('code', {}, view.closing || '')), copyButton(view.closing || ''));
}

function vetoesCard(view, many) {
  const v = view.vetoes || {};
  const list = (words) => (words && words.length ? h('span.row', {}, words.map((w) => h('span.chip', {}, w))) : h('span.hint', {}, t('ui.brand.none')));
  return card('vetoes', t('ui.sheet.vetoes'),
    (v.groups || []).map((g) => h('div.stack', { data: { group: g.id } },
      h('h3', {}, loc(g.label) || g.id, ' ', tag(view.origin, `vetoes.groups.${g.id}`, many)),
      g.reason ? h('p.hint', {}, loc(g.reason)) : null, list(g.terms))),
    h('h3', {}, t('ui.sheet.exceptions')),
    (v.exceptions || []).length
      ? h('ul', {}, v.exceptions.map((x, i) => h('li', {}, h('b', {}, x.term), ' ', t('ui.sheet.onlyIn'), ' ', (x.pieces || []).map((p) => h('code.mono', {}, p, ' ')), tag(view.origin, `vetoes.exceptions.${i}`, many))))
      : h('p.hint', {}, t('ui.brand.none')),
    h('h3', {}, t('ui.sheet.colorWords'), ' ', tag(view.origin, 'vetoes.colorWords', many)), list(v.colorWords),
    h('h3', {}, t('ui.sheet.neverWrite'), ' ', tag(view.origin, 'vetoes.neverWrite', many)), list(v.neverWrite),
    v.fillPhrase ? h('p', {}, h('b', {}, t('ui.sheet.fillPhrase')), ' ', h('code.mono', {}, v.fillPhrase)) : null);
}

function pieceTypesCard(project, cfg, types, origin, many) {
  const profiles = cfg.profiles || {};
  return card('pieces', t('ui.sheet.pieceTypes'),
    types.length ? h('div.table-wrap', {}, h('table.tbl', {},
      h('thead', {}, h('tr', {}, ['type', 'profile', 'register', 'chroma', 'seed', 'count', 'workshop'].map((c) => h('th', { scope: 'col' }, t(`ui.sheet.col.${c}`))), h('th', { scope: 'col' }, h('span.sr-only', {}, t('ui.pieces.order'))))),
      h('tbody', {}, types.map((p) => h('tr', { data: { piece: p.id } },
        h('th', { scope: 'row' }, loc(p.label) || p.id, ' ', h('code.mono.hint', {}, p.id), ' ', tag(origin, `pieceTypes.${p.id}`, many)),
        h('td', {}, p.profile ? h('code.mono', {}, p.profile) : '—'),
        h('td', {}, p.register ? h('code.mono', {}, p.register) : '—'),
        h('td', {}, p.chroma ? h('span.swatch-item', {}, swatch(p.chroma), h('code.mono', {}, p.chroma)) : t('ui.sheet.noChroma')),
        h('td', {}, p.seed ?? '—'),
        h('td', {}, p.count ?? '—'),
        h('td', {}, (p.workshop || []).length ? p.workshop.join(', ') : '—'),
        h('td', {}, orderCell(project, profiles, p))))))) : h('p.hint', {}, t('ui.sheet.noPieceTypes')));
}

/** «Pedir» de un tipo: con el perfil del propio proyecto, como siempre; si es de otro (heredado), se dice y el pedido se abre en ese proyecto. */
function orderCell(project, profiles, p) {
  if (!p.profile) return h('span.hint', {}, '—');
  const owner = p.profileProject || project;
  if (owner !== project) {
    return h('span.stack', { data: { profileProject: owner } },
      h('span.hint', {}, t('ui.pieces.profileParent', { profile: p.profile, project: owner })),
      newOrderButton(owner, { profile: p.profile, label: t('ui.pieces.order'), aria: t('ui.pieces.orderAriaParent', { profile: p.profile, project: owner }), primary: false }));
  }
  return profiles[p.profile]
    ? newOrderButton(project, { profile: p.profile, label: t('ui.pieces.order'), aria: t('ui.pieces.orderAria', { profile: p.profile }), primary: false })
    : h('span.hint', {}, '—');
}

function acceptanceCard(view, many) {
  const a = view.acceptance || {};
  const traits = Object.entries(a.traits || {});
  const refs = a.references || [];
  const un = a.unmeasured || [];
  if (!traits.length && !refs.length && !un.length && a.autoDiscard === undefined) {
    return card('acceptance', t('ui.sheet.acceptance'), h('p.hint', {}, t('ui.sheet.noAcceptance')));
  }
  return card('acceptance', t('ui.sheet.acceptance'), tag(view.origin, 'acceptance', many),
    h('dl.facts', {},
      h('dt', {}, t('ui.sheet.traits')), h('dd', {}, traits.length ? h('span.row', {}, traits.map(([id, w]) => h('span.chip', {}, `${id} · ${w}`))) : h('span.hint', {}, t('ui.brand.none'))),
      h('dt', {}, t('ui.sheet.references')), h('dd', {}, refs.length ? h('span.row', {}, refs.map((r) => h('code.mono', {}, r))) : h('span.hint', {}, t('ui.brand.none'))),
      h('dt', {}, t('ui.sheet.autoDiscard')), h('dd', {}, a.autoDiscard ? t('ui.sheet.yes') : t('ui.sheet.no')),
      h('dt', {}, t('ui.sheet.unmeasured')), h('dd', {}, un.length ? h('span.row', {}, un.map((u) => h('span.chip', { title: u.id }, loc(u.label) || u.id))) : h('span.hint', {}, t('ui.brand.none')))));
}
