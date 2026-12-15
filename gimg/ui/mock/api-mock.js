/* Servidor fingido para el prototipo (solo con `?mock=1`): mismo contrato que la API local de F3 (docs/plan.md «F3 en
   detalle»), en memoria. Las imágenes se pintan con <canvas> (data: URL, permitido por la CSP) sustituyendo
   `paths.image/preview/asset`; la cola avanza sola (una entrada tarda ~12 s). Los textos salen de /api/locales/<lang> (hay que servirlo con gimg serve).
   No se carga en producción: app.js solo lo importa si la URL lleva `?mock=1`. */

import { paths } from '../js/api.js';

const now = () => new Date().toISOString();
const ago = (s) => new Date(Date.now() - s * 1000).toISOString();
const PROJECT = 'galivelop-image-generator';
const PALETTE = ['#06121c', '#A78BFA', '#8B5CF6', '#ffffff', '#eaf4fa'];

const projects = {
  [PROJECT]: {
    name: PROJECT, root: '/home/deck/Desarrollos/galivelop-image-generator',
    config: {
      name: PROJECT, brand: { palette: PALETTE, paletteMin: 72, bannedWords: ['sun', 'muted'], sheet: 'marca.json' }, delivery: { root: 'docs/marcas/galivelop-image-generator' },
      profiles: {
        og: { width: 1280, height: 640, steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8', targetWidth: 1200, targetHeight: 630, draft: { scale: 0.5, steps: 4 },
          style: 'dark abyssal blue background, violet luminous filaments, calm, no text', compose: { template: 'plantillas/og.svg', fields: ['title1', 'title2', 'subtitle', 'subtitle2'], logo: 'logos/b-lockup.svg', fonts: ['Sora', 'Inter'], fit: 'cover' } },
        cuadrado: { width: 1024, height: 1024, steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8', compose: { template: 'plantillas/cuadrado.svg', fields: ['title1', 'subtitle'], fonts: ['Sora'], fit: 'cover' } },
        icono: { width: 512, height: 512, steps: 8, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8' },
      },
    },
  },
  tarkor: { name: 'tarkor', root: '/home/deck/Desarrollos/tarkor', config: { name: 'tarkor', brand: { palette: ['#1b1b1f', '#e2b714', '#2F7A55'] }, profiles: { og: { width: 1280, height: 640, steps: 6, cfg: 1, sampler: 'euler', model: 'flux2-klein-4b-q8', compose: { fields: ['title1', 'subtitle'] } } } } },
  roto: { name: 'roto', root: '/home/deck/Desarrollos/roto', error: { code: 'project.config_invalid', message: 'models.json: «flux-x» no está en el catálogo' } },
};

/* Hoja de marca del prototipo: la de PROJECT hereda de «portal» (los valores sin `origin` propio salen «heredados»). */
const ENGRAVED = 'Richly detailed engraved antique nautical chart style, like a fine sea chart printed in two inks: many layers of fine lines and hatching, crisp and sharp, intricate but calm, premium print quality, high detail, elegant.';
const CLOSING = 'No photographic rendering, no glow, no text, no letters, no numbers, no watermark, full-bleed edge to edge, no border, no frame.';
const PALETTE_SENTENCE = 'Palette strictly limited to #0072a8 and its tints and shades, plain flat off-white #fbfcfd, ink grey #13212b and a touch of seaweed green #5d7a6a.';
const owned = (...fields) => Object.fromEntries(fields.map((f) => [f, { origin: 'own', project: PROJECT, file: 'marca.json' }]));
const inherited = (...fields) => Object.fromEntries(fields.map((f) => [f, { origin: 'inherited', project: 'portal', file: 'marca.json' }]));
const SHEET = {
  name: PROJECT, version: '3f9c2a71b0de', chain: [PROJECT, 'portal'],
  roles: { paper: { hex: '#fbfcfd', name: 'plain flat off-white' }, ink: { hex: '#13212b', name: 'ink grey' }, accent: { hex: '#5d7a6a', name: 'a touch of seaweed green' }, halo: { hex: '#0072a8', name: 'medium cerulean ocean blue' } },
  registers: { engraved: { label: { es: 'Grabado', en: 'Engraved' }, block: ENGRAVED } },
  closing: CLOSING, paletteSentence: PALETTE_SENTENCE, paletteSentenceText: PALETTE_SENTENCE,
  vetoes: {
    groups: [{ id: 'ethics', label: { es: 'Ética', en: 'Ethics' }, reason: { es: 'la biblia de la marca', en: 'the brand bible' }, terms: ['robot', 'hands'] }, { id: 'nautical', label: { es: 'Náutico', en: 'Nautical' }, reason: { es: 'el mar pone el dónde', en: 'the sea is the where' }, terms: ['lighthouse', 'boat'] }],
    exceptions: [{ term: 'lighthouse', pieces: ['og'] }], neverWrite: ['transparent', 'exactly'], colorWords: ['white', 'golden'], fillPhrase: 'filling the whole sheet',
  },
  pieceTypes: [
    { id: 'og', label: { es: 'Portada social', en: 'Social cover' }, profile: 'og', profileProject: PROJECT, register: 'engraved', chroma: null, seed: 42, count: 2, workshop: ['crop'] },
    { id: 'icon', label: { es: 'Icono', en: 'Icon' }, profile: 'icono', profileProject: PROJECT, register: 'engraved', chroma: '#00ff00', seed: 7, count: 4, workshop: ['matte', 'trace'] },
    { id: 'banner', label: { es: 'Banner heredado', en: 'Inherited banner' }, profile: 'og', profileProject: 'portal', register: 'engraved', chroma: null, seed: 9, count: 1, workshop: [] },
  ],
  acceptance: { traits: { palette: 3, frame: 1 }, references: ['refs/q311.png'], autoDiscard: false, unmeasured: [{ id: 'horizon', label: { es: 'Horizonte', en: 'Horizon' } }] },
  promptWords: { min: 120, max: 200 },
  origin: {
    ...inherited('palette.paper.$value', 'palette.ink.$value', 'palette.halo.$value', 'registers.engraved.block', 'closing', 'paletteSentence', 'vetoes.groups.ethics.terms', 'vetoes.exceptions.0.term', 'vetoes.exceptions.0.pieces', 'vetoes.neverWrite', 'acceptance.traits.frame'),
    ...owned('palette.accent.$value', 'vetoes.groups.nautical.terms', 'vetoes.colorWords', 'pieceTypes.og.profile', 'pieceTypes.icon.profile', 'acceptance.references'),
  },
};
const sheetInfo = (name) => (name === PROJECT
  ? { sheet: { present: true, valid: true, version: SHEET.version, path: 'marca.json', extends: ['portal'], errors: [] }, pieceTypes: SHEET.pieceTypes }
  : { sheet: { present: false, valid: false, version: null, path: null, extends: [], errors: [] }, pieceTypes: [] });
/* Edición de la hoja (0.10.0 §2.12), como `POST …/brand/sheet` y `…/sheet/undo`: `base` contra el `fileVersion`
   (409 `brandsheet.changed`), `dryRun`, `changes` antes → después, copia para deshacer y errores de esquema con su ruta
   (422 `brandsheet.invalid`). El «padre» del prototipo es la hoja tal como arranca: `unset` vuelve a ese valor. */
const clone = (x) => JSON.parse(JSON.stringify(x));
const SHEET_EDIT = { n: 1, history: [], parent: clone(SHEET) };
const sheetFileVersion = () => `mock-file-${SHEET_EDIT.n}`;
const sheetView = () => ({
  ...SHEET, palette: Object.fromEntries(Object.entries(SHEET.roles).map(([r, x]) => [r, { $value: x.hex, promptName: x.name }])),
  fileVersion: sheetFileVersion(), children: [], inheritable: Object.keys(SHEET_EDIT.parent.origin).sort(),
  undo: { available: SHEET_EDIT.history.length, last: SHEET_EDIT.history.length ? SHEET_EDIT.history[SHEET_EDIT.history.length - 1].at : null },
});
const under = (field, path) => field === path || field.startsWith(`${path}.`);
/** [objeto, clave] de una ruta con puntos en la vista de la hoja; null si la ruta no se edita. */
function sheetSlot(sheet, path) {
  const p = path.split('.');
  if (p[0] === 'palette' && p.length === 2) return [sheet.roles, p[1]];
  if (p[0] === 'palette' && p.length === 3 && sheet.roles[p[1]]) return p[2] === '$value' ? [sheet.roles[p[1]], 'hex'] : p[2] === 'promptName' ? [sheet.roles[p[1]], 'name'] : null;
  if (p[0] === 'registers' && p.length === 2) return [sheet.registers, p[1]];
  if (p[0] === 'registers' && p.length === 3 && sheet.registers[p[1]]) return [sheet.registers[p[1]], p[2]];
  if (p[0] === 'vetoes' && p[1] === 'groups' && p.length >= 3) {
    const i = sheet.vetoes.groups.findIndex((g) => g.id === p[2]);
    return i < 0 ? null : p.length === 3 ? [sheet.vetoes.groups, i] : [sheet.vetoes.groups[i], p[3]];
  }
  if (p[0] === 'vetoes' && p.length === 2) return [sheet.vetoes, p[1]];
  if (p[0] === 'pieceTypes' && p.length >= 2) { // en la vista son una lista: se buscan por id
    const i = sheet.pieceTypes.findIndex((x) => x.id === p[1]);
    if (i < 0) return null;
    if (p.length === 2) return [sheet.pieceTypes, i];
    if (p.length === 3) return [sheet.pieceTypes[i], p[2]];
    return p.length === 4 && p[2] === 'label' ? [sheet.pieceTypes[i].label, p[3]] : null;
  }
  if (p[0] === 'acceptance' && p.length === 2) return [sheet.acceptance, p[1]];
  if (p[0] === 'acceptance' && p[1] === 'traits' && p.length === 3) return [sheet.acceptance.traits, p[2]];
  if (p.length === 1 && ['closing', 'paletteSentence', 'promptWords'].includes(p[0])) return [sheet, p[0]];
  return null;
}
function sheetChanged() {
  return err(409, 'brandsheet.changed', `la hoja de ${PROJECT} ha cambiado en disco (versión actual ${sheetFileVersion()}); recárgala`, { project: PROJECT, current: sheetFileVersion() });
}
function editSheet(body) {
  if (typeof body.base !== 'string') return err(400, 'api.bad_param', 'Parámetro no válido: base', { param: 'base' });
  if (body.base !== sheetFileVersion()) return sheetChanged();
  const set = body.set || {};
  const unset = body.unset || [];
  if (!Object.keys(set).length && !unset.length) return err(400, 'brandsheet.nothing_to_edit', 'No hay nada que editar', { project: PROJECT });
  const next = clone(SHEET);
  const changes = [];
  const errors = [];
  const ownAt = (path) => Object.entries(SHEET.origin).some(([f, o]) => under(f, path) && o.origin === 'own');
  const peek = (sheet, path) => { const s = sheetSlot(sheet, path); return s && s[0][s[1]] !== undefined ? s[0][s[1]] : null; };
  const mark = (path, origin, project) => { next.origin[path] = { origin, project, file: 'marca.json' }; };
  const isInherited = (i) => (SHEET.origin[`vetoes.exceptions.${i}.term`] || {}).origin === 'inherited';
  const ownExceptions = () => SHEET.vetoes.exceptions.filter((x, i) => !isInherited(i));
  const putExceptions = (own) => {
    const kept = SHEET.vetoes.exceptions.filter((x, i) => isInherited(i));
    for (const f of Object.keys(next.origin)) if (f.startsWith('vetoes.exceptions.')) delete next.origin[f];
    next.vetoes.exceptions = [...kept, ...own];
    next.vetoes.exceptions.forEach((x, i) => ['term', 'pieces'].forEach((k) => mark(`vetoes.exceptions.${i}.${k}`, i < kept.length ? 'inherited' : 'own', i < kept.length ? 'portal' : PROJECT)));
  };
  for (const path of unset) {
    const to = sheetSlot(next, path);
    if (!to || !ownAt(path)) return err(400, 'brandsheet.not_own', `La hoja propia no tiene «${path}»`, { path });
    if (path === 'vetoes.exceptions') { changes.push({ path, before: ownExceptions(), after: null }); putExceptions([]); continue; }
    changes.push({ path, before: peek(SHEET, path), after: null });
    const from = sheetSlot(SHEET_EDIT.parent, path);
    if (from && from[0][from[1]] !== undefined) to[0][to[1]] = clone(from[0][from[1]]);
    for (const f of Object.keys(next.origin)) if (under(f, path)) mark(f, 'inherited', 'portal');
  }
  for (const [path, value] of Object.entries(set)) {
    const to = sheetSlot(next, path);
    if (!to) return err(400, 'brandsheet.bad_path', `Ruta no válida: ${path}`, { path });
    const pointer = `/${path.split('.').join('/')}`;
    if (path.endsWith('.$value') && !/^#[0-9A-Fa-f]{6}$/.test(value)) errors.push(`${pointer}: no cumple el formato esperado (^#[0-9A-Fa-f]{6}$)`);
    else if (value === '') errors.push(`${pointer}: debe tener al menos 1 caracteres`);
    if (path === 'vetoes.exceptions') { changes.push({ path, before: ownExceptions(), after: value }); putExceptions(value); continue; }
    changes.push({ path, before: ownAt(path) ? peek(SHEET, path) : null, after: value });
    to[0][to[1]] = value;
    mark(path, 'own', PROJECT);
  }
  if (errors.length) {
    return { status: 422, json: { error: { code: 'brandsheet.invalid', message: ['la hoja de marca marca.json no es válida:', ...errors].join('\n'), params: { path: 'marca.json' }, errors } } };
  }
  next.paletteSentenceText = next.paletteSentence;
  next.version = `${(`0000000${((SHEET_EDIT.n + 1) * 2654435761 % 4294967296).toString(16)}`).slice(-8)}beef`; // la versión resuelta cambia: las notas quedan desactualizadas
  const out = { project: PROJECT, fileVersion: sheetFileVersion(), version: next.version, changes, files: [{ project: PROJECT, path: 'marca.json', kind: 'sheet' }], children: [], noMarkdown: [PROJECT], dryRun: Boolean(body.dryRun) };
  if (body.dryRun) return ok(out);
  SHEET_EDIT.history.push({ at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), sheet: clone(SHEET) });
  if (SHEET_EDIT.history.length > 10) SHEET_EDIT.history.shift();
  Object.assign(SHEET, next);
  SHEET_EDIT.n += 1;
  return ok({ ...out, fileVersion: sheetFileVersion() });
}
/* Recursos del proyecto (0.10.0 §2.11), con las formas de `GET …/brand/resources` y `POST …/brand/resources/references`:
   PROJECT hereda dos referencias de «portal»; añadir o quitar una deja la lista propia solo con las suyas (Q-47) e
   `inherit` la borra. Una ruta con «no-existe» no está (404) y solo valen PNG, JPEG y WebP. */
const REFS = { own: null, parent: ['referencias/carta-01.png', 'referencias/carta-02.png'] };
function resourcesOf(p) {
  if (p !== PROJECT) return { sheet: false, fileVersion: null, references: { own: false, project: null }, resources: [] };
  const own = REFS.own !== null;
  const refs = own ? REFS.own : REFS.parent;
  const found = orders.filter((o) => o.chosen !== null).map((o) => {
    const path = deliveryOf(p, o).root;
    const score = ((o.attempts.find((a) => a.id === o.chosen) || {}).score || {}).value;
    return { path, source: path ? 'delivered' : 'chosen', inside: Boolean(path), exists: true, referable: Boolean(path), reference: null,
      order: { profile: o.profile, key: o.key, attempt: o.chosen }, ...(typeof score === 'number' ? { score } : {}) };
  });
  found.push({ path: 'logos/b-lockup.svg', source: 'workshop', inside: true, exists: true, referable: false, reference: null });
  for (const path of refs) {
    const first = own ? found.find((r) => r.path === path) : null;   // una entrada por archivo: gana el primer origen
    if (first) Object.assign(first, { reference: 'own', referenceProject: p });
    else found.push({ path, source: 'reference', inside: true, exists: !path.includes('no-existe'), referable: !path.includes('no-existe'), reference: own ? 'own' : 'inherited', referenceProject: own ? p : 'portal' });
  }
  return { sheet: true, fileVersion: sheetFileVersion(), references: { own, project: refs.length || own ? (own ? p : 'portal') : null }, resources: found };
}
function changeReference(body) {
  const { action, path } = body;
  if (!['add', 'remove', 'inherit'].includes(action)) return err(400, 'api.bad_param', 'Parámetro no válido: action', { name: 'action' });
  if (body.base !== undefined && body.base !== null && body.base !== sheetFileVersion()) return sheetChanged();
  const current = REFS.own !== null ? REFS.own : REFS.parent;
  let value = null;
  if (action !== 'inherit') {
    if (typeof path !== 'string' || !path || path.startsWith('/') || path.split('/').includes('..')) return err(400, 'path.outside', `La ruta sale de la raíz del proyecto: ${path}`, { path });
    if (action === 'add') {
      if (path.includes('no-existe')) return err(404, 'resources.not_found', `No existe «${path}» en el proyecto`, { path });
      if (!/\.(png|jpe?g|webp)$/i.test(path)) return err(400, 'resources.not_image', `«${path}» no es PNG, JPEG ni WebP`, { path });
      if (REFS.own !== null && REFS.own.includes(path)) return err(409, 'resources.already_reference', `«${path}» ya es referencia`, { path });
      value = REFS.own !== null ? [...REFS.own, path] : [path];
    } else {
      if (!current.includes(path)) return err(409, 'resources.not_reference', `«${path}» no es referencia`, { path });
      value = REFS.own !== null ? REFS.own.filter((r) => r !== path) : [];
    }
  }
  const out = { project: PROJECT, fileVersion: sheetFileVersion(), version: SHEET.version, changes: [{ path: 'acceptance.references', before: REFS.own, after: value }], files: [{ project: PROJECT, path: 'marca.json', kind: 'sheet' }], children: [], noMarkdown: [PROJECT], dryRun: Boolean(body.dryRun) };
  if (body.dryRun) return ok(out);
  REFS.own = value;
  SHEET_EDIT.n += 1;
  return ok({ ...out, fileVersion: sheetFileVersion() });
}
function undoSheet(body) {
  if (body.base !== undefined && body.base !== sheetFileVersion()) return sheetChanged();
  const last = SHEET_EDIT.history.pop();
  if (!last) return err(409, 'brandsheet.history_empty', `No hay guardados que deshacer en «${PROJECT}»`, { project: PROJECT });
  Object.assign(SHEET, last.sheet);
  SHEET_EDIT.n += 1;
  return ok({ project: PROJECT, fileVersion: sheetFileVersion(), version: SHEET.version, restored: last.at, remaining: SHEET_EDIT.history.length, files: [{ project: PROJECT, path: 'marca.json', kind: 'sheet' }] });
}
const lintChecks = (prompt) => {
  const words = prompt.trim() ? prompt.trim().split(/\s+/).length : 0;
  const checks = [{ id: 'words', status: words >= 120 && words <= 200 ? 'ok' : 'warn', message: { key: words >= 120 && words <= 200 ? 'lint.ok.words' : 'lint.words', params: { count: words, min: 120, max: 200 } } }];
  checks.push(/palette strictly limited/i.test(prompt) ? { id: 'palette', status: 'ok', message: { key: 'lint.ok.palette', params: {} } } : { id: 'palette', status: 'warn', message: { key: 'lint.palette', params: { missing: '#0072a8, #fbfcfd, #13212b, #5d7a6a' } } });
  return checks;
};

let nextAttempt = 7;
let nextEntry = 12;
const att = (id, seed, state, extra = {}) => ({ id, state, seed, prompt: null, params: { steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8', width: 1280, height: 640 }, image: `attempts/q${id}.png`, raw: `attempts/q${id}.raw.png`, note: '', createdAt: ago(3600 - id * 300), log: `attempts/q${id}.log`, durationMs: 11000 + id * 700, compose: { templateId: 'default' }, ...extra });
/* intento de marca con su nota calculada como grade.grade: 10 * Σ(peso·valor) / Σ(peso), a una cifra */
function brandAtt(id, seed, batch, palette, frame, createdAt) {
  const traits = [{ id: 'palette', value: palette, weight: 3, score: Math.round(100 * palette) / 10 }, { id: 'frame', value: frame, weight: 1, score: Math.round(100 * frame) / 10 }];
  const value = Math.round(100 * (3 * palette + frame) / 4) / 10;
  return { ...att(id, seed, 'new'), compose: undefined, mode: 'brand', batch, sheetVersion: SHEET.version, createdAt, score: { value, traits, unmeasured: ['horizon'], sheetVersion: SHEET.version } };
}
/* ajustes del descarte (orders._discard_config, auto_discard_state): calibrada solo la nota de PROJECT; el interruptor, el de la hoja */
const discardCfg = { [PROJECT]: { calibrated: true, below: 7 } };
const autoSwitch = {};
const discardConfig = (p) => discardCfg[p] || { calibrated: false, below: 7 };
const autoState = (p) => { const c = discardConfig(p); const on = p in autoSwitch ? autoSwitch[p] : (p === PROJECT && SHEET.acceptance.autoDiscard === true); return { enabled: c.calibrated && on, calibrated: c.calibrated, below: c.below }; };
const gradeUnder = (order, a, below) => { const v = (a.score || {}).value; return a.mode === 'brand' && a.state !== 'discarded' && a.id !== order.chosen && typeof v === 'number' && v < below ? v : null; };
const inBatch = (a, batch) => batch === null || batch === undefined || a.batch === batch;   // orders._in_batch
const proposal = (p, order, batch = null) => { const { below } = discardConfig(p); const enabled = order.mode === 'brand'; return { enabled, below, attempts: enabled ? order.attempts.filter((a) => inBatch(a, batch) && gradeUnder(order, a, below) !== null).map((a) => ({ id: a.id, score: a.score.value })) : [] }; };
/* orders.stale_grades / regrade: solo PROJECT tiene hoja; recalcular solo cambia la nota (el mock le pone la versión actual) */
const staleGrades = (p, list) => (p === PROJECT ? list.flatMap((o) => o.attempts.filter((a) => a.score && a.score.sheetVersion && a.score.sheetVersion !== SHEET.version).map((a) => ({ key: o.key, profile: o.profile, id: a.id }))) : []);
function regrade(a) { a.score = { value: 7.5, traits: [], unmeasured: [], ...a.score, sheetVersion: SHEET.version }; return a; }
function regradeStale(p, list) {
  const done = staleGrades(p, list);
  for (const i of done) regrade(list.find((o) => o.key === i.key && o.profile === i.profile).attempts.find((a) => a.id === i.id));
  return { recalculated: done, failed: [] };
}
function setState(a, state) {   // orders.set_state: discardedAt al entrar en discarded, fuera al salir
  const was = a.state === 'discarded'; a.state = state;
  if (state === 'discarded' && !was) a.discardedAt = now(); else if (state !== 'discarded' && was) delete a.discardedAt;
}
function failWholeBatch(order, a, reason) {   // orders._fail_whole_batch (sin el contador: solo marca la tanda)
  if (order.mode !== 'brand' || !Number.isInteger(a.batch)) return;
  const rec = (order.batches || []).find((b) => b.id === a.batch && !b.failed);
  if (!rec) return;
  const mine = order.attempts.filter((x) => x.batch === rec.id);
  if (mine.length >= rec.size && mine.every((x) => x.state === 'discarded')) { rec.failed = true; if (reason) rec.reason = { ...reason }; }
}
const orders = [
  { key: 'portada/og', profile: 'og', prompt: 'a vast dark abyssal ocean, violet bioluminescent filaments rising, calm, cinematic, no text', params: { steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8' }, seed: 12, draft: false,
    text: { title1: 'Galivelop', title2: 'Image Generator', subtitle: 'Imágenes de marca en local', subtitle2: 'Steam Deck · sin instalaciones' },
    attempts: [att(1, 12, 'discarded', { note: 'demasiado claro' }), att(2, 13, 'candidate', { score: { value: 9.3, sheetVersion: SHEET.version, traits: [{ id: 'palette', value: 0.91, weight: 3, score: 9.1 }, { id: 'frame', value: 1, weight: 1, score: 10 }], unmeasured: ['luminance', 'saturation', 'engraving'] } }),
      att(3, 14, 'new', { durationMs: 12400, score: { value: 5.5, sheetVersion: SHEET.version, traits: [{ id: 'palette', value: 0.4, weight: 3, score: 4 }, { id: 'frame', value: 1, weight: 1, score: 10 }], unmeasured: ['luminance', 'saturation', 'engraving'] } }), att(4, 15, 'candidate', { note: 'la mejor luz' }), att(5, 20, 'new', { draft: true, compose: undefined, params: { steps: 4, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8', width: 640, height: 320 } }), att(6, 16, 'new', { compose: undefined, composeError: { code: 'compose.font_missing', message: 'Falta la fuente Sora' } })],
    chosen: 4, chosenHistory: [null], createdAt: ago(7200), updatedAt: ago(600) },
  { key: 'portada/cuadrado', profile: 'cuadrado', prompt: 'dark abyssal blue, violet filaments, centered, calm, no text', params: { steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8' }, seed: 40, draft: false, text: { title1: 'GVIG', subtitle: 'local' },
    attempts: [], chosen: null, chosenHistory: [], createdAt: ago(900), updatedAt: ago(900) },
  { key: 'icono', profile: 'icono', prompt: 'glowing violet b letter, dark background', params: { steps: 8, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8' }, seed: 7, draft: false, text: {},
    attempts: [{ ...att(8, 7, 'new'), params: { steps: 8, cfg: 1, sampler: 'euler', model: 'flux2-klein-4b-q8', width: 512, height: 512 }, compose: undefined }], chosen: null, chosenHistory: [], createdAt: ago(5000), updatedAt: ago(4000) },
  /* pedido de marca con dos tandas: la 1 fallada por nota (`scoreFailed`, failures.fail_on_score), la 2 con una buena */
  { key: 'marca/og', profile: 'og', mode: 'brand', subject: 'a lighthouse on a calm sea', sheetVersion: SHEET.version, prompt: null, params: { steps: 6, cfg: 1.0, sampler: 'euler', model: 'flux2-klein-4b-q8' }, seed: 42, draft: false, text: {},
    batches: [{ id: 1, size: 2, mode: 'brand', warnings: [], createdAt: ago(3000), scoreFailed: true }, { id: 2, size: 2, mode: 'brand', warnings: [], createdAt: ago(1500) }],
    failures: { count: 1, limit: 3, reasons: [{ batch: 1, attempt: 9, trait: 'score', text: '6.6', at: ago(2900) }] },
    attempts: [brandAtt(9, 42, 1, 0.55, 1, ago(2900)), brandAtt(10, 43, 1, 0.5, 0.9, ago(2800)), brandAtt(11, 44, 2, 0.95, 1, ago(1400)), brandAtt(12, 45, 2, 0.6, 0.8, ago(1300))],
    chosen: null, chosenHistory: [], foreign: true, createdAt: ago(3000), updatedAt: ago(1300) },
];
nextAttempt = 13;
const ordersOf = { [PROJECT]: orders, tarkor: [{ key: 'og', profile: 'og', prompt: 'desert fortress at dusk', params: { steps: 6, cfg: 1, sampler: 'euler' }, seed: 1, draft: false, text: {}, attempts: [], chosen: null, chosenHistory: [], createdAt: ago(100), updatedAt: ago(100) }] };

const trayTasks = [   // bandeja del agente de ejemplo (GET /api/projects/{p}/tray)
  { schemaVersion: 1, id: 1, type: 'subject', state: 'pending', question: '¿Cuál es el sujeto de esta pieza y dónde va la zona de texto?', createdAt: '2026-12-13T10:00:00Z' },
  { schemaVersion: 1, id: 2, type: 'sheet', state: 'answered', question: 'Este proyecto aún no tiene hoja de marca: ¿qué debe decir?', answer: { sheet: {} }, answeredBy: 'claude', answeredAt: '2026-12-13T10:05:00Z', createdAt: '2026-12-13T10:00:00Z' },
];
const queue = [
  { id: 10, project: PROJECT, key: 'portada/cuadrado', profile: 'cuadrado', seed: 41, params: { steps: 6, width: 1024, height: 1024 }, draft: false, state: 'running', startedAt: ago(4), finishedAt: null, error: null, attemptId: null, progress: { step: 2, steps: 6, etaS: 8 }, estimateMs: 12000 },
  { id: 11, project: PROJECT, key: 'portada/cuadrado', profile: 'cuadrado', seed: 42, params: { steps: 6, width: 1024, height: 1024 }, draft: false, state: 'queued', startedAt: null, finishedAt: null, error: null, attemptId: null, estimateMs: 12000 },
  { id: 9, project: PROJECT, key: 'portada/og', profile: 'og', seed: 17, params: { steps: 6, width: 1280, height: 640 }, draft: false, state: 'failed', startedAt: ago(400), finishedAt: ago(380), error: { code: 'engine.oom' }, errorText: 'CUDA out of memory (needs 2.3 GB, 1.9 GB free)', attemptId: null },
  { id: 8, project: PROJECT, key: 'icono', profile: 'icono', seed: 7, params: { steps: 8, width: 512, height: 512 }, draft: false, state: 'done', startedAt: ago(4100), finishedAt: ago(4000), error: null, attemptId: 8 },
];

/* la cola avanza sola (en pausa, lo que corre termina y no empieza nada más) */
let paused = false;
setInterval(() => {
  const running = queue.find((e) => e.state === 'running');
  if (running) {
    const elapsed = (Date.now() - Date.parse(running.startedAt)) / 1000;
    const steps = running.params.steps || 6;
    running.progress = { step: Math.min(steps, Math.floor(elapsed / 2)), steps, etaS: Math.max(0, Math.round(steps * 2 - elapsed)) };
    if (elapsed >= steps * 2) {
      running.state = 'done'; running.finishedAt = now(); running.progress = undefined;
      const order = findOrder(running.project, running.profile, running.key);
      const id = nextAttempt++;
      const prof = projects[running.project].config.profiles[running.profile];
      order.attempts.push({ ...att(id, running.seed, 'new'), ...(order.mode === 'brand' ? { mode: 'brand' } : {}), params: { ...prof, ...running.params, width: running.params.width || prof.width, height: running.params.height || prof.height }, prompt: running.prompt || null, draft: running.draft, compose: prof.compose && !running.draft ? { templateId: 'default' } : undefined, createdAt: now(), durationMs: Math.round(elapsed * 1000) });
      order.updatedAt = now();
      running.attemptId = id;
    }
  } else if (!paused) {
    const q = queue.find((e) => e.state === 'queued');
    if (q) { q.state = 'running'; q.startedAt = now(); q.progress = { step: 0, steps: q.params.steps || 6, etaS: (q.params.steps || 6) * 2 }; }
  }
}, 1000);

/* Entrega por carpetas (delivery.view), solo PROJECT (tiene hoja): lo aprobado o sustituido, en aprobadas/; lo que pasa el
   umbral sin juzgar, en pendiente/; descartes/ cuenta lo descartado que había estado entregado. `order.foreign` simula
   en la raíz un archivo que gimg no puso; `order.unrecorded`,
   una elegida cuyo archivo la tarjeta no conoce (`root` nulo hasta elegir otra). */
const deliveryBase = (p) => `docs/marcas/${p}`;
const deliveredName = (o) => `${o.key.replace('/', '-')}-${o.profile}`;
function deliveryOf(p, o) {
  const base = deliveryBase(p);
  const file = (folder, a) => `${base}/${folder}/${deliveredName(o)}-q${a.id}.png`;
  const rest = o.attempts.filter((a) => a.id !== o.chosen && a.state !== 'discarded');
  return {
    root: o.chosen === null || o.unrecorded ? null : `${base}/${deliveredName(o)}.png`,
    approved: rest.filter((a) => a.approved).map((a) => file('aprobadas', a)),
    pending: rest.filter((a) => !a.approved && !a.draft && a.score && a.score.value >= 7).map((a) => file('pendiente', a)),
    discards: o.attempts.filter((a) => a.state === 'discarded' && a.approved).length, svg: [],
    paths: { root: base, approved: `${base}/aprobadas`, pending: `${base}/pendiente`, discards: `${base}/descartes`, svg: `${base}/svg` },
  };
}
function deliveryCounts(p, o) {   // delivery_folders.add_counts
  const d = deliveryOf(p, o);
  return { delivered: o.chosen !== null, approved: d.approved.length, pending: d.pending.length };
}
function foreignFile(p, order, body) {
  if (p !== PROJECT || !order.foreign) return null;
  const path = `${deliveryBase(p)}/${deliveredName(order)}.png`;
  if (!(body && body.force)) return err(409, 'delivery.foreign_file', `«${path}» no lo puso gimg o se cambió a mano`, { path });
  order.foreign = false;
  return null;
}

function findOrder(p, profile, key) { return (ordersOf[p] || []).find((o) => o.profile === profile && o.key === key); }
const err = (status, code, message, params = {}) => ({ status, json: { error: { code, params, message } } });
const ok = (json, status = 200, headers = {}) => ({ status, json, headers });

const appState = { installedFrom: 'app', version: '0.12.0', published: '0.12.1', runningVersion: '0.12.0' };
let locales = {};
async function loadLocale(lang) {
  if (!locales[lang]) { try { locales[lang] = await (await fetch(`/api/locales/${lang}`)).json(); } catch { locales[lang] = {}; } }
  return locales[lang];
}

export async function transport(method, url, body) {
  await new Promise((r) => setTimeout(r, 120 + Math.random() * 180));
  const u = new URL(url, location.origin);
  const seg = u.pathname.split('/').filter(Boolean).map(decodeURIComponent); // ['api', ...]
  const lang = u.searchParams.get('lang') || 'es';
  const [, r0, r1, r2, r3, r4, r5, r6, r7] = seg;
  if (r0 === 'health') return ok({ ok: true, version: '0.0.0-mock', worker: true, paused, queue: { running: queue.filter((e) => e.state === 'running').length, queued: queue.filter((e) => e.state === 'queued').length } });
  if (r0 === 'tray' && r1 === 'count') return ok({ total: trayTasks.filter((x) => x.state === 'pending').length, projects: trayTasks.some((x) => x.state === 'pending') ? { [PROJECT]: trayTasks.filter((x) => x.state === 'pending').length } : {} });
  if (r0 === 'locales') return ok(await loadLocale(r1));
  if (r0 === 'app') {   // la propia aplicación (0.12.0, paso 4): instalada 0.12.0, publicada 0.12.1; al actualizar pide reiniciar
    if (r1 === 'update' && method === 'POST') {
      if (appState.installedFrom !== 'app') return err(409, 'app.not_installed', 'este servidor corre desde el repositorio y no se actualiza a sí mismo', {});
      const previous = appState.version;
      if (previous === appState.published) return ok({ updated: false, version: previous, previous: null, installedFrom: 'app', runningVersion: appState.runningVersion });
      appState.version = appState.published;
      return ok({ updated: true, version: appState.version, previous, restartService: true, installedFrom: 'app', runningVersion: appState.runningVersion });
    }
    return ok({ installed: true, version: appState.version, installedAt: ago(86400 * 3), published: appState.published, upToDate: appState.version === appState.published, installedFrom: appState.installedFrom, runningVersion: appState.runningVersion, serviceVersionsInUse: [appState.runningVersion] });
  }
  if (r0 === 'queue') {
    if (r1 && r2 === 'cancel') {
      const e = queue.find((x) => x.id === Number(r1));
      if (!e) return err(404, 'queue.not_found', `No hay entrada ${r1}`, { id: r1 });
      if (!['queued', 'running'].includes(e.state)) return err(409, 'queue.not_pending', `La entrada ${r1} ya terminó`, { id: r1 });
      e.state = 'cancelled'; e.finishedAt = now(); e.progress = undefined;
      return ok(e);
    }
    if ((r1 === 'pause' || r1 === 'resume') && method === 'POST') {
      const changed = paused !== (r1 === 'pause');
      paused = r1 === 'pause';
      return ok({ paused, changed });
    }
    if (r1 === 'clear' && method === 'POST') {
      const gone = queue.filter((e) => e.state === 'queued' && (!(body && body.project) || e.project === body.project));
      for (const e of gone) { e.state = 'cancelled'; e.finishedAt = now(); }
      return ok(gone.map((e) => ({ ...e })));
    }
    if (r1 && r2 === 'move') {
      const e = queue.find((x) => x.id === Number(r1));
      if (!e) return err(404, 'queue.not_found', `No hay entrada ${r1}`, { id: r1 });
      if (e.state !== 'queued') return err(409, 'queue.not_movable', `La entrada ${r1} no espera`, { id: r1 });
      if (!['up', 'down', 'top'].includes(body && body.to)) return err(400, 'queue.bad_move', 'Movimiento no válido', { to: body && body.to });
      const pos = (x) => (Number.isFinite(x.position) ? x.position : x.id);
      const line = queue.filter((x) => x.state === 'queued').sort((a, b) => pos(a) - pos(b) || a.id - b.id);
      const slots = line.map(pos);
      const from = line.indexOf(e);
      const dest = body.to === 'top' ? 0 : body.to === 'up' ? Math.max(0, from - 1) : Math.min(line.length - 1, from + 1);
      line.splice(from, 1); line.splice(dest, 0, e);
      line.forEach((x, i) => { x.position = slots[i]; });
      return ok({ ...e });
    }
    const st = u.searchParams.get('state');
    return ok(queue.filter((e) => !st || e.state === st).map((e) => ({ ...e })), 200, { 'X-Queue-Paused': paused ? '1' : '0' });
  }
  if (r0 === 'models' && method === 'GET') {
    return ok([
      { id: 'flux2-klein-4b-q8', license: 'Apache-2.0', defaults: { steps: 6, cfg: 1, sampler: 'euler' }, installDefault: true, allowed: true },
      { id: 'flux3-klein-q8', license: 'FLUX-dev-NC', defaults: { steps: 28, cfg: 3.5, sampler: 'euler' }, installDefault: false, allowed: false, reason: { code: 'limit.steps', message: 'Los pasos por defecto (28) superan el máximo de la máquina (20)' } },
    ]);
  }
  if (r0 === 'projects') {
    if (!r1) return ok(Object.values(projects).map((p) => ({ name: p.name, root: p.root, error: p.error || undefined, orders: (ordersOf[p.name] || []).length, chosen: (ordersOf[p.name] || []).filter((o) => o.chosen !== null).length, profiles: p.config ? Object.keys(p.config.profiles) : undefined })));
    const p = projects[r1];
    if (!p) return err(404, 'project.not_found', `No existe el proyecto «${r1}»`, { name: r1 });
    if (p.error) return err(409, p.error.code, p.error.message);
    if (!r2) return ok({ name: p.name, root: p.root, config: p.config, ...sheetInfo(p.name) });
    if (r2 === 'brand' && r3 === 'resources') {
      if (r4 === 'references' && method === 'POST') return p.name === PROJECT ? changeReference(body || {}) : err(404, 'brandsheet.none', `El proyecto «${p.name}» no tiene hoja de marca`, { project: p.name });
      if (!r4 && method === 'GET') return ok(resourcesOf(p.name));
    }
    if (r2 === 'brand' && r3 === 'sheet') {
      if (p.name !== PROJECT) return err(404, 'brandsheet.none', `El proyecto «${p.name}» no tiene hoja de marca`, { project: p.name });
      if (method === 'POST') return u.pathname.endsWith('/undo') ? undoSheet(body || {}) : editSheet(body || {});
      return ok(u.searchParams.get('edit') === '1' ? { ...sheetView(), valid: true, errors: [] } : sheetView()); // `?edit=1`: la vista de edición
    }
    if (r2 === 'brand' && r3 === 'prompt' && method === 'POST') {
      if (p.name !== PROJECT) return err(404, 'brandsheet.none', `El proyecto «${p.name}» no tiene hoja de marca`, { project: p.name });
      const piece = SHEET.pieceTypes.find((x) => x.id === (body && body.piece));
      if (!piece) return err(400, 'brandsheet.unknown_piece', `Tipo de pieza desconocido: ${body && body.piece}`, { piece: body && body.piece });
      const parts = [{ role: 'subject', text: `${String(body.subject || '').trim().replace(/\.*$/, '')}.`, source: 'input' }];
      if (body.cleanZone) parts.push({ role: 'cleanZone', text: `${String(body.cleanZone).trim().replace(/\.*$/, '')}.`, source: 'input' });
      parts.push({ role: 'register', text: ENGRAVED, source: `registers.${piece.register}` }, { role: 'closing', text: CLOSING, source: 'closing' }, { role: 'palette', text: PALETTE_SENTENCE, source: 'paletteSentence' });
      const prompt = parts.map((x) => x.text).join(' ');
      const checks = lintChecks(prompt);
      if (/robot|hands/i.test(prompt)) checks.push({ id: 'veto', status: 'error', message: { key: 'lint.veto', params: { term: 'robot', group: 'ethics', reason: 'la biblia' } } });
      return ok({ prompt, words: prompt.split(/\s+/).length, segments: parts, checks, blocked: checks.some((c) => c.status === 'error'), defaults: { profile: piece.profile, seed: piece.seed, count: piece.count, model: 'flux2-klein-4b-q8', chroma: piece.chroma }, known: [] });
    }
    if (r2 === 'brand' && r3 === 'lint' && method === 'POST') {
      if (p.name !== PROJECT) return err(404, 'brandsheet.none', `El proyecto «${p.name}» no tiene hoja de marca`, { project: p.name });
      if (!body || typeof body.prompt !== 'string') return err(400, 'api.bad_param', 'Falta «prompt»', { field: 'prompt' });
      return ok({ checks: lintChecks(body.prompt) });
    }
    if (r2 === 'tray') {   // la bandeja del agente: un par de tareas para ver las tarjetas (sin esquemas: el servidor real valida)
      if (!r3 && method === 'GET') {
        const st = u.searchParams.get('state');
        return ok({ tasks: p.name === PROJECT ? trayTasks.filter((x) => !st || x.state === st).map((x) => ({ ...x })) : [], lastRead: null });
      }
      if (!r3 && method === 'POST') {   // «Pedir … a la bandeja»: una pendiente igual se devuelve tal cual
        const types = ['subject', 'judgment', 'redesign', 'choice', 'sheet'];
        if (!body || !types.includes(body.type)) return err(400, 'tray.bad_type', `tipo de tarea desconocido: ${body && body.type}`, { type: body && body.type });
        if (body.type !== 'sheet' && !(body.order && body.order.key && body.order.profile)) return err(400, 'tray.order_required', `la tarea necesita un pedido: el tipo ${body.type} se pregunta sobre un pedido`, { type: body.type });
        const same = trayTasks.find((x) => x.state === 'pending' && x.type === body.type && JSON.stringify(x.order || null) === JSON.stringify(body.type === 'sheet' ? null : body.order));
        if (same) return ok({ ...same });
        const made = { schemaVersion: 1, id: trayTasks.reduce((n, x) => Math.max(n, x.id), 0) + 1, type: body.type, state: 'pending', question: body.question || `(${body.type})`, createdAt: new Date().toISOString(), ...(body.type === 'sheet' ? {} : { order: body.order }) };
        trayTasks.push(made);
        return ok({ ...made }, 201);
      }
      const task = trayTasks.find((x) => x.id === Number(r3));
      if (!task || p.name !== PROJECT) return err(404, 'tray.unknown_task', `La tarea ${r3} no existe en la bandeja`, { id: r3 });
      if (r4 === 'answer') {
        if (task.state !== 'pending') return err(409, 'tray.not_pending', `La tarea ${r3} no está pendiente`, { id: r3, state: task.state });
        Object.assign(task, { state: 'answered', answer: body.answer, answeredBy: body.by, answeredAt: new Date().toISOString() });
      } else if (r4 === 'reject') {
        if (task.state !== 'answered') return err(409, 'tray.not_answered', `La tarea ${r3} no está contestada`, { id: r3, state: task.state });
        delete task.answer; delete task.answeredBy; delete task.answeredAt;
        Object.assign(task, { state: 'pending', rejection: body.reason });
      } else if (r4 === 'apply') {
        if (task.state !== 'answered') return err(409, 'tray.not_answered', `La tarea ${r3} no está contestada`, { id: r3, state: task.state });
        task.state = 'applied';
      } else return err(404, 'api.not_found', 'Ruta desconocida', {});
      return ok({ ...task });
    }
    if (r2 === 'scores' && method === 'GET') return ok({ stale: staleGrades(p.name, ordersOf[p.name] || []) });
    if (r2 === 'scores' && method === 'POST') return ok(regradeStale(p.name, ordersOf[p.name] || []));
    if (r2 === 'auto-discard' && method === 'GET') return ok(autoState(p.name));
    if (r2 === 'auto-discard' && method === 'POST') {   // server.auto_discard_set + orders.set_auto_discard
      if (!body || typeof body.enabled !== 'boolean') return err(400, 'api.bad_param', 'Parámetro «enabled» no válido', { name: 'enabled' });
      if (body.enabled && !discardConfig(p.name).calibrated) return err(409, 'brand.not_calibrated', `la nota del proyecto ${p.name} no está calibrada: el descarte automático no se puede encender`, { project: p.name });
      autoSwitch[p.name] = body.enabled;
      return ok(autoState(p.name));
    }
    if (r2 === 'check') {
      return ok([
        ...(p.name === PROJECT ? [
          { id: 'sheet.present', status: 'ok', message: 'hoja de marca: marca.json' },
          { id: 'sheet.valid', status: 'ok', message: `hoja de marca válida (versión ${SHEET.version})` },
          { id: 'sheet.extends', status: 'ok', message: 'herencia de la hoja resuelta: galivelop-image-generator <- portal' },
        ] : [{ id: 'sheet.present', status: 'warn', message: `el proyecto «${p.name}» no tiene hoja de marca`, fix: `gimg brand init --project ${p.name}` }]),
        { id: 'fonts.Sora', status: 'ok', message: 'Fuente Sora instalada' },
        { id: 'fonts.Inter', status: 'warn', message: 'Fuente Inter no instalada: se usará una de reserva', fix: 'gimg fonts install Inter' },
        { id: 'template.cuadrado.viewbox', status: 'fail', message: 'El viewBox de plantillas/cuadrado.svg no es 1024×1024', fix: 'Ajusta el viewBox del SVG al tamaño del destino' },
      ]);
    }
    if (r2 === 'profiles' && r4 === 'templates') {
      const prof = p.config.profiles[r3];
      if (!prof) return err(404, 'order.profile_unknown', `Perfil desconocido: ${r3}`, { profile: r3 });
      if (!prof.compose) return ok([]);
      const base = { template: prof.compose.template, logo: prof.compose.logo || null, fields: prof.compose.fields || [], source: 'config', elements: [] };
      return ok(r3 === 'og' ? [{ id: 'default', default: true, ...base }, { id: 'claro', default: false, ...base, source: 'local' }] : [{ id: 'default', default: true, ...base }]);
    }
    if (r2 === 'profiles') return err(404, 'api.not_found', 'El prototipo no sirve recursos por la API');
    if (r2 === 'orders') {
      if (!r3 && method === 'POST') {
        const spec = { ...(body || {}) };
        const prof = p.config.profiles[spec.profile];
        if (!prof) return err(400, 'order.profile_unknown', `Perfil desconocido: ${spec.profile}`, { profile: spec.profile });
        if (findOrder(r1, spec.profile, spec.key)) return err(409, 'order.exists', `Ya existe el pedido «${spec.key}»`, { key: spec.key });
        const n = Math.max(1, Math.min(50, spec.count || 1));
        const order = { key: spec.key, profile: spec.profile, prompt: spec.prompt, seed: spec.seed, params: spec.params || {}, draft: Boolean(spec.draft), text: spec.text || {}, attempts: [], chosen: null, chosenHistory: [], createdAt: now(), updatedAt: now() };
        (ordersOf[r1] = ordersOf[r1] || []).push(order);
        const entries = [];
        for (let i = 0; i < n; i += 1) {
          const e = { id: nextEntry++, project: r1, key: order.key, profile: order.profile, seed: (spec.seed ?? Math.floor(Math.random() * 1e6)) + i, params: { steps: prof.steps, cfg: prof.cfg, sampler: prof.sampler, model: spec.model || prof.model, width: spec.draft ? prof.width / 2 : prof.width, height: spec.draft ? prof.height / 2 : prof.height }, draft: Boolean(spec.draft), text: order.text, template: spec.template, state: 'queued', startedAt: null, finishedAt: null, error: null, attemptId: null, estimateMs: (spec.draft ? 8 : prof.steps) * 2000 };
          queue.push(e); entries.push(e);
        }
        return ok({ order, entries, estimateMs: entries[0].estimateMs }, 201);
      }
      if (!r3) {
        const prof = u.searchParams.get('profile'); const chosen = u.searchParams.get('chosen');
        if (chosen !== null && chosen !== '' && chosen !== 'true' && chosen !== 'false') return err(400, 'api.bad_param', `Parámetro «chosen» no válido: ${chosen}`, { name: 'chosen' });
        return ok((ordersOf[r1] || []).filter((o) => (!prof || o.profile === prof) && (chosen === null || chosen === '' || (chosen === 'true') === (o.chosen !== null))).map((o) => (o.mode === 'brand' ? { ...o, piece: o.piece || o.profile } : o)).map((o) => (r1 === PROJECT ? { ...o, delivery: deliveryCounts(r1, o) } : o)));   // como el servicio: los pedidos enteros, con sus intentos
      }
      const order = findOrder(r1, r3, r4);
      if (!order) return err(404, 'order.not_found', `No hay pedido «${r4}» con el perfil «${r3}»`, { key: r4, profile: r3 });
      if (!r5) {
        if (r1 !== PROJECT) return ok(order);
        // la tira de pasos (§2.7), solo en los pedidos de marca; el mock no tiene borradores del taller
        const piece = order.mode === 'brand' ? SHEET.pieceTypes.find((x) => x.id === (order.piece || order.profile)) : null;
        if (!piece) return ok({ ...order, delivery: deliveryOf(r1, order) });
        const chosen = order.attempts.find((a) => a.id === order.chosen);
        const done = { generate: order.attempts.some((a) => a.image), choose: Boolean(chosen), crop: Boolean(chosen && chosen.crop), deliver: Boolean(chosen && order.deliveredTo) };
        let pending = null;
        const steps = ['generate', 'choose', ...piece.workshop, 'deliver'].map((id) => {
          const after = id === 'deliver' ? (done.choose ? null : 'choose') : pending;
          const state = done[id] ? 'done' : after ? 'blocked' : 'current';
          if (!done[id] && id !== 'deliver') pending = pending || id;
          return { id, state, ...(state === 'blocked' ? { reason: { key: `steps.after_${after}`, params: {} } } : {}),
            ...(chosen && id !== 'generate' ? { attempt: chosen.id } : {}), ...(piece.workshop.includes(id) ? { name: order.key.split('/').pop() } : {}) };
        });
        return ok({ ...order, piece: piece.id, steps, delivery: deliveryOf(r1, order) });
      }
      if (r5 === 'delivery' && r6 === 'readme') {
        if (r1 !== PROJECT) return err(422, 'brand.no_sheet', `El proyecto «${r1}» no tiene hoja de marca`, { project: r1 });
        const lines = order.attempts.filter((a) => a.id === order.chosen || a.approved).map((a) => `| ${a.id === order.chosen ? 'raíz' : 'aprobadas/'} | q${a.id} | ${a.seed} |`);
        return ok({ path: `${deliveryBase(r1)}/LEEME.md`, text: lines.length ? `# Imágenes entregadas\n\n| Carpeta | Intento | Semilla |\n|---|---|---|\n${lines.join('\n')}\n` : '' });
      }
      if (r5 === 'text' && method === 'PUT') {
        const fields = (projects[r1].config.profiles[r3].compose || {}).fields || [];
        const bad = Object.keys(body.text || {}).filter((k) => !fields.includes(k));
        if (bad.length) return err(422, 'order.text_unknown_field', `Campo desconocido: ${bad.join(', ')}`, { fields: bad.join(', ') });
        order.text = { ...body.text }; order.updatedAt = now();
        return ok(order);
      }
      if (r5 === 'choose') {
        const a = order.attempts.find((x) => x.id === body.attempt);
        if (!a) return err(404, 'attempt.not_found', `No hay intento q${body.attempt}`, { id: body.attempt });
        if (a.state === 'discarded') return err(409, 'order.choose_discarded', `q${a.id} está descartado`, { id: a.id });
        if (a.draft) return err(409, 'order.choose_draft', `q${a.id} es un borrador: no se puede elegir`, { id: a.id });
        if (a.composeError) return err(409, a.composeError.code, a.composeError.message);
        const blockedBy = foreignFile(r1, order, body);
        if (blockedBy) return blockedBy;
        const old = order.attempts.find((x) => x.id === order.chosen);
        let replaced = null;
        if (r1 === PROJECT && old && old.id !== a.id) { old.approved = now(); replaced = { attempt: old.id, movedTo: `${deliveryBase(r1)}/aprobadas/${deliveredName(order)}-q${old.id}.png` }; }
        order.chosenHistory.push(order.chosen); order.chosen = a.id; delete order.unrecorded; a.state = 'candidate'; order.updatedAt = now();
        return ok({ old: order.chosenHistory[order.chosenHistory.length - 1], new: a.id, deliveredTo: `docs/marcas/${r1}/${r4.replace('/', '-')}-${r3}.png`, ...(r1 === PROJECT ? { replaced } : {}) });
      }
      if (r5 === 'scores' && method === 'GET') return ok({ stale: staleGrades(r1, [order]) });
      if (r5 === 'scores' && method === 'POST') return ok(regradeStale(r1, [order]));
      if (r5 === 'discard-proposal' && method === 'GET') {   // server.discard_proposal: ?batch= opcional, solo esa tanda
        const q = u.searchParams.get('batch');
        if (q !== null && !/^-?\d+$/.test(q)) return err(400, 'api.bad_param', 'Parámetro «batch» no válido', { name: 'batch' });
        return ok(proposal(r1, order, q === null ? null : Number(q)));
      }
      if (r5 === 'discard-proposal' && method === 'POST') {   // orders.discard_proposed: {batch} opcional, como el ?batch= del GET
        const batch = body && body.batch !== undefined && body.batch !== null ? body.batch : null;
        if (batch !== null && !Number.isInteger(batch)) return err(400, 'api.bad_param', 'Parámetro «batch» no válido', { name: 'batch' });
        const prop = proposal(r1, order, batch);
        if (!prop.attempts.length) return ok(prop);
        const done = [];
        for (const a of order.attempts) {
          const v = inBatch(a, batch) ? gradeUnder(order, a, prop.below) : null;
          if (v === null) continue;
          setState(a, 'discarded'); a.reason = { trait: 'score', text: v.toFixed(1) }; failWholeBatch(order, a, a.reason);
          done.push({ id: a.id, score: v });
        }
        order.updatedAt = now();
        return ok({ enabled: true, below: prop.below, attempts: done });
      }
      if (r5 === 'undo') {
        if (!order.chosenHistory.length) return err(409, 'order.nothing_to_undo', 'No hay nada que deshacer');
        const blockedBy = foreignFile(r1, order, body);
        if (blockedBy) return blockedBy;
        const old = order.chosen; order.chosen = order.chosenHistory.pop(); order.updatedAt = now();
        const left = order.attempts.find((x) => x.id === old);
        if (r1 === PROJECT && left) left.approved = now();
        return ok({ old, new: order.chosen });
      }
      if (r5 === 'attempts' && !r6) {
        const spec = body || {};
        const prof = projects[r1].config.profiles[r3];
        const n = Math.max(1, Math.min(20, spec.count || 1));
        const entries = [];
        for (let i = 0; i < n; i += 1) {
          const e = { id: nextEntry++, project: r1, key: r4, profile: r3, seed: (spec.seed ?? Math.floor(Math.random() * 1e6)) + i, params: { steps: spec.steps ?? prof.steps, cfg: spec.cfg ?? prof.cfg, sampler: spec.sampler ?? prof.sampler, model: prof.model, width: spec.draft ? prof.width / 2 : prof.width, height: spec.draft ? prof.height / 2 : prof.height }, prompt: spec.prompt, draft: Boolean(spec.draft), text: order.text, state: 'queued', startedAt: null, finishedAt: null, error: null, attemptId: null, estimateMs: (spec.draft ? 8 : (spec.steps ?? prof.steps)) * 2000 };
          queue.push(e); entries.push(e);
        }
        if (spec.prompt !== undefined) order.prompt = spec.prompt;
        return ok({ entries, estimateMs: entries[0].estimateMs }, 202);
      }
      if (r5 === 'attempts' && r6) {
        const a = order.attempts.find((x) => x.id === Number(r6));
        if (!a) return err(404, 'attempt.not_found', `No hay intento q${r6}`, { id: r6 });
        if (r7 === 'mark') { if (body.state === 'discarded' && order.chosen === a.id) return err(409, 'order.discard_chosen', 'No se descarta la elegida: deshaz primero'); setState(a, body.state); delete a.reason; if (body.state === 'discarded') { if (body.reason) a.reason = { ...body.reason }; failWholeBatch(order, a, body.reason); } return ok(a); }
        if (r7 === 'score') {
          if (a.draft || (a.mode !== 'brand' && r1 !== PROJECT)) return err(409, 'grade.not_gradable', `q${a.id} no lleva nota`, { attempt: a.id });
          return ok(regrade(a));
        }
        if (r7 === 'approve') {
          if (r1 !== PROJECT) return err(422, 'brand.no_sheet', `El proyecto «${r1}» no tiene hoja de marca`, { project: r1 });
          if (a.state === 'discarded') return err(409, 'order.choose_discarded', `q${a.id} está descartado`, { id: a.id });
          if (a.draft) return err(409, 'order.choose_draft', `q${a.id} es un borrador: no se puede elegir`, { id: a.id });
          if (a.composeError) return err(409, 'order.choose_uncomposed', `q${a.id} está sin componer`, { id: a.id });
          const blockedBy = foreignFile(r1, order, body);
          if (blockedBy) return blockedBy;
          a.approved = a.approved || now(); return ok(a);
        }
        if (r7 === 'note') { a.note = body.text; return ok(a); }
        if (r7 === 'compose') {
          if (a.composeError && a.id === 6) return err(422, 'compose.font_missing', 'Falta la fuente Sora (gimg doctor)', { font: 'Sora' });
          a.compose = { templateId: (body && body.template) || (a.compose && a.compose.templateId) || 'default' }; a.composeError = undefined; return ok(a);
        }
        if (r7 === 'crop') {
          const box = (body || {}).box;
          if (!Array.isArray(box) || box.length !== 4 || !box.every(Number.isInteger) || box[2] <= box[0] || box[3] <= box[1]) return err(400, 'crop.bad_box', `Caja no válida: ${box}`, { value: String(box) });
          const dest = (body.to && body.to.profile) || r3; const destKey = (body.to && body.to.key) || r4;
          const prof = projects[r1].config.profiles[dest];
          if (!prof) return err(404, 'order.profile_unknown', `Perfil desconocido: ${dest}`, { profile: dest });
          let target = findOrder(r1, dest, destKey); let created = false;
          if (!target) { target = { key: destKey, profile: dest, prompt: order.prompt, params: {}, text: {}, attempts: [], chosen: null, chosenHistory: [], createdAt: now(), updatedAt: now() }; (ordersOf[r1] = ordersOf[r1] || []).push(target); created = true; }
          const w = body.lockRatio === false ? box[2] - box[0] : prof.width; const hgt = body.lockRatio === false ? box[3] - box[1] : prof.height;
          const id = Math.max(0, ...target.attempts.map((x) => x.id)) + 1;
          const derived = { ...a, id, state: 'new', note: '', compose: undefined, composeError: undefined, raw: undefined, image: `attempts/q${id}.png`, params: { ...a.params, width: w, height: hgt }, derivedFrom: { profile: r3, key: r4, attempt: a.id, box, lockRatio: body.lockRatio !== false }, createdAt: now() };
          target.attempts.push(derived); target.updatedAt = now();
          return ok({ attempt: derived, profile: dest, key: destKey, created });
        }
        if (r7 === 'measure') {
          if (a.id === 3 && !measureBusyOnce.done) { measureBusyOnce.done = true; return err(409, 'measure.busy', 'Hay otra medida en marcha (espera 60 s)'); }
          const k = (a.seed * 7919) % 100;
          const worst = a.id === 1 ? 2.4 : a.id === 5 ? 3.6 : 4.6 + (k % 40) / 10;
          return ok({ yavg: 0.18 + (k % 30) / 100, satavg: 0.4, palette: { pct: a.id === 1 ? 51 : 62 + (k % 35) }, contrast: u.searchParams.get('zone') ? { mean: worst + 2.1, p10: worst + 0.3, p90: worst + 4, worst } : undefined });
        }
      }
    }
  }
  return err(404, 'api.not_found', `Ruta desconocida: ${method} ${u.pathname}`, { path: u.pathname });
}
const measureBusyOnce = { done: false };

/* ---- imágenes por canvas ---- */
const imgCache = new Map();
function picture(seed, w, h, label, raw) {
  const key = `${seed}/${w}x${h}/${label}/${raw}`;
  if (imgCache.has(key)) return imgCache.get(key);
  const c = document.createElement('canvas'); c.width = Math.min(w, 640); c.height = Math.round(c.width * h / w);
  const g = c.getContext('2d');
  const rnd = mulberry(seed);
  g.fillStyle = `hsl(${205 + rnd() * 10} 55% ${7 + rnd() * 6}%)`; g.fillRect(0, 0, c.width, c.height);   // color plano: la marca no usa degradados
  for (let i = 0; i < 24; i += 1) {
    g.strokeStyle = `hsl(${255 + rnd() * 20} 80% ${55 + rnd() * 25}% / ${0.25 + rnd() * 0.5})`; g.lineWidth = 1 + rnd() * 3;
    g.beginPath(); const x = rnd() * c.width; g.moveTo(x, c.height); g.bezierCurveTo(x + (rnd() - 0.5) * 200, c.height * 0.6, x + (rnd() - 0.5) * 200, c.height * 0.3, x + (rnd() - 0.5) * 100, -10); g.stroke();
  }
  if (!raw && label) {
    g.fillStyle = 'rgb(6 18 28 / .45)'; g.fillRect(0, 0, w > h ? c.width / 2 : c.width, w > h ? c.height : c.height / 2);
    g.fillStyle = '#eaf4fa'; g.font = `700 ${Math.round(c.width / 16)}px "Big Shoulders Display", sans-serif`; g.fillText(label, c.width * 0.06, c.height * 0.5);
  }
  g.fillStyle = '#9fb4c4'; g.font = '12px monospace'; g.fillText(`seed ${seed}`, 8, c.height - 8);
  const url = c.toDataURL('image/png');
  imgCache.set(key, url);
  return url;
}
function mulberry(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

paths.image = (p, profile, key, id, { raw = false } = {}) => {
  const order = findOrder(p, profile, key); const a = order && order.attempts.find((x) => x.id === Number(id));
  if (!a) return 'data:,';
  return picture(a.seed, a.params.width, a.params.height, (order.text && order.text.title1) || '', raw || !a.compose);
};
paths.preview = (id) => { const e = queue.find((x) => x.id === Number(id)); return e ? picture(e.seed + 1000, e.params.width || 1280, e.params.height || 640, '', true) : 'data:,'; };
paths.asset = () => '/ui/assets/gvig.svg';
paths.log = () => 'data:text/plain,registro%20del%20intento%20(mock)';
