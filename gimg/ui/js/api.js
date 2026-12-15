/* Cliente de la API local de gimg (docs/plan.md «F3 en detalle»).
   - Toda petición lleva `?lang=` (el idioma del selector) y, si escribe, `Content-Type: application/json`.
   - Un error de la API llega como ApiError {status, code, params, message, errors}; la red caída, como OfflineError.
   - El transporte se puede sustituir (`setTransport`) para el prototipo sin servidor (`?mock=1`) y para los tests. */

export class ApiError extends Error {
  constructor(status, body) {
    const err = (body && body.error) || {};
    super(err.message || `HTTP ${status}`);
    this.name = 'ApiError';
    this.status = status;
    this.code = err.code || 'api.unexpected';
    this.params = err.params || {};
    this.errors = err.errors || null;
  }
}

export class OfflineError extends Error {
  constructor(cause) { super('offline'); this.name = 'OfflineError'; this.cause = cause; }
}

const state = { lang: 'es', transport: null, offline: false };
const offlineListeners = new Set();

export function setLang(lang) { state.lang = lang; }
export function getLang() { return state.lang; }

/** transport(method, path, body) -> {status, json|blob}. Si es null se usa fetch. */
export function setTransport(fn) { state.transport = fn; }

/** Avisa de cambios de conectividad: fn(isOffline). */
export function onOffline(fn) { offlineListeners.add(fn); return () => offlineListeners.delete(fn); }
function setOffline(v) {
  if (state.offline === v) return;
  state.offline = v;
  for (const fn of offlineListeners) fn(v);
}
export function isOffline() { return state.offline; }

function withLang(path) {
  const sep = path.includes('?') ? '&' : '?';
  return `${path}${sep}lang=${encodeURIComponent(state.lang)}`;
}

/** Con `withHeaders` devuelve {json, header(nombre)} en vez del cuerpo; `header` ignora mayúsculas y da null si falta. */
async function request(method, path, body, withHeaders = false) {
  const url = withLang(path);
  if (state.transport) {
    const res = await state.transport(method, url, body);
    if (res.status >= 400) throw new ApiError(res.status, res.json);
    setOffline(false);
    if (!withHeaders) return res.json;
    const low = Object.fromEntries(Object.entries(res.headers || {}).map(([k, v]) => [k.toLowerCase(), String(v)]));
    return { json: res.json, header: (name) => low[name.toLowerCase()] ?? null };
  }
  let res;
  try {
    res = await fetch(url, {
      method,
      headers: body !== undefined ? { 'Content-Type': 'application/json' } : {},
      body: body !== undefined ? JSON.stringify(body) : undefined,
      cache: 'no-store',
    });
  } catch (e) {
    setOffline(true);
    throw new OfflineError(e);
  }
  setOffline(false);
  if (res.status === 204) return null;
  let json = null;
  try { json = await res.json(); } catch { json = null; }
  if (!res.ok) throw new ApiError(res.status, json);
  return withHeaders ? { json, header: (name) => res.headers.get(name) } : json;
}

export const get = (path) => request('GET', path);
const getWithHeaders = (path) => request('GET', path, undefined, true);
export const post = (path, body = {}) => request('POST', path, body);
export const put = (path, body = {}) => request('PUT', path, body);

/* ---- rutas: el segmento de la clave va codificado en un solo segmento (`fauna%2Faullador-rojo`) ---- */
const enc = encodeURIComponent;
export const paths = {
  health: () => '/api/health',
  locales: (lang) => `/api/locales/${enc(lang)}`,
  projects: () => '/api/projects',
  project: (p) => `/api/projects/${enc(p)}`,
  orders: (p, q = {}) => {
    const qs = Object.entries(q).filter(([, v]) => v !== undefined && v !== null && v !== '')
      .map(([k, v]) => `${enc(k)}=${enc(v)}`).join('&');
    return `/api/projects/${enc(p)}/orders${qs ? '?' + qs : ''}`;
  },
  newOrder: (p) => `/api/projects/${enc(p)}/orders`,
  order: (p, profile, key) => `/api/projects/${enc(p)}/orders/${enc(profile)}/${enc(key)}`,
  text: (p, profile, key) => `${paths.order(p, profile, key)}/text`,
  attempts: (p, profile, key) => `${paths.order(p, profile, key)}/attempts`,
  attempt: (p, profile, key, id) => `${paths.order(p, profile, key)}/attempts/${enc(id)}`,
  mark: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/mark`,
  note: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/note`,
  crop: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/crop`,
  compose: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/compose`,
  image: (p, profile, key, id, { raw = false, v = '' } = {}) =>
    `${paths.attempt(p, profile, key, id)}/image${raw ? '?raw=1' : ''}${v ? (raw ? '&' : '?') + 'v=' + enc(v) : ''}`,
  log: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/log`,
  measure: (p, profile, key, id, { zone, text, raw, base } = {}) => {
    const q = [];
    if (zone) q.push('zone=' + enc(zone));
    if (text) q.push('text=' + enc(text));
    if (raw) q.push('raw=1');
    if (base) q.push('base=1');
    return `${paths.attempt(p, profile, key, id)}/measure${q.length ? '?' + q.join('&') : ''}`;
  },
  choose: (p, profile, key) => `${paths.order(p, profile, key)}/choose`,
  undo: (p, profile, key) => `${paths.order(p, profile, key)}/undo`,
  approve: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/approve`,
  deliveryReadme: (p, profile, key) => `${paths.order(p, profile, key)}/delivery/readme`,
  /** El descarte propuesto; con `batch` (el id de su primera entrada), solo el de esa tanda. */
  discardProposal: (p, profile, key, batch) =>
    `${paths.order(p, profile, key)}/discard-proposal${batch !== undefined && batch !== null ? '?batch=' + enc(batch) : ''}`,
  score: (p, profile, key, id) => `${paths.attempt(p, profile, key, id)}/score`,
  scores: (p, profile, key) => `${paths.order(p, profile, key)}/scores`,
  projectScores: (p) => `/api/projects/${enc(p)}/scores`,
  autoDiscard: (p) => `/api/projects/${enc(p)}/auto-discard`,
  asset: (p, profile, kind, id) => `/api/projects/${enc(p)}/profiles/${enc(profile)}/assets/${enc(kind)}${id ? '?id=' + enc(id) : ''}`,
  templates: (p, profile) => `/api/projects/${enc(p)}/profiles/${enc(profile)}/templates`,
  tray: (p, state) => `/api/projects/${enc(p)}/tray${state ? '?state=' + enc(state) : ''}`,
  trayCount: () => '/api/tray/count',
  trayAnswer: (p, id) => `/api/projects/${enc(p)}/tray/${enc(id)}/answer`,
  trayReject: (p, id) => `/api/projects/${enc(p)}/tray/${enc(id)}/reject`,
  trayApply: (p, id) => `/api/projects/${enc(p)}/tray/${enc(id)}/apply`,
  app: () => '/api/app',
  appUpdate: () => '/api/app/update',
  queue: (state) => `/api/queue${state ? '?state=' + enc(state) : ''}`,
  cancel: (id) => `/api/queue/${enc(id)}/cancel`,
  move: (id) => `/api/queue/${enc(id)}/move`,
  batchMove: (id) => `/api/queue/batches/${enc(id)}/move`,
  batchCancel: (id) => `/api/queue/batches/${enc(id)}/cancel`,
  failBatch: (p, profile, key, id) => `${paths.order(p, profile, key)}/batches/${enc(id)}/fail`,
  troubleshooting: (p) => `/api/projects/${enc(p)}/troubleshooting`,
  extend: (p, profile, key) => `${paths.order(p, profile, key)}/troubleshooting/extend`,
  clear: () => '/api/queue/clear',
  pause: () => '/api/queue/pause',
  resume: () => '/api/queue/resume',
  models: () => '/api/models',
  check: (p) => `/api/projects/${enc(p)}/check`,
  brand: (p) => `/api/projects/${enc(p)}/brand`,
  brandSheet: (p) => `/api/projects/${enc(p)}/brand/sheet`,
  brandSheetUndo: (p) => `/api/projects/${enc(p)}/brand/sheet/undo`,
  brandPrompt: (p) => `/api/projects/${enc(p)}/brand/prompt`,
  brandLint: (p) => `/api/projects/${enc(p)}/brand/lint`,
  brandMatte: (p) => `/api/projects/${enc(p)}/brand/matte`,
  brandTrace: (p) => `/api/projects/${enc(p)}/brand/trace`,
  brandWordmark: (p) => `/api/projects/${enc(p)}/brand/wordmark`,
  brandLockup: (p) => `/api/projects/${enc(p)}/brand/lockup`,
  brandSave: (p) => `/api/projects/${enc(p)}/brand/save`,
  brandResources: (p) => `/api/projects/${enc(p)}/brand/resources`,
  /** La imagen de un recurso por su ruta; `from`, el proyecto dueño de una referencia heredada. */
  brandResourceImage: (p, path, from = '') => `/api/projects/${enc(p)}/brand/resources/image?path=${enc(path)}${from ? '&from=' + enc(from) : ''}`,
  brandReferences: (p) => `/api/projects/${enc(p)}/brand/resources/references`,
  brandFile: (p, slug, file, v = '') => `/api/projects/${enc(p)}/brand/files/${enc(slug)}/${enc(file)}${v ? '?v=' + enc(v) : ''}`,
  preview: (id) => `/api/queue/${enc(id)}/preview?t=${Date.now()}`,
};

/* ---- llamadas con nombre (lo que consumen los componentes) ---- */
export const api = {
  health: () => get(paths.health()),
  locales: (lang) => get(paths.locales(lang)),
  projects: () => get(paths.projects()),
  project: (p) => get(paths.project(p)),
  orders: (p, q) => get(paths.orders(p, q)),
  order: (p, profile, key) => get(paths.order(p, profile, key)),
  setText: (p, profile, key, text) => put(paths.text(p, profile, key), { text }),
  newAttempts: (p, profile, key, spec) => post(paths.attempts(p, profile, key), spec),
  /** `reason` ({trait, text?}) es el «No» con motivo de un pedido de marca (solo con `discarded`). */
  mark: (p, profile, key, id, st, reason) => post(paths.mark(p, profile, key, id), reason ? { state: st, reason } : { state: st }),
  failBatch: (p, profile, key, batch, reason) => post(paths.failBatch(p, profile, key, batch), { reason }),
  /** El descarte propuesto: {enabled, below, attempts}; `below` es el umbral de la nota. */
  discardProposal: (p, profile, key, batch) => get(paths.discardProposal(p, profile, key, batch)),
  /** Descarta lo propuesto; con `batch`, solo lo de esa tanda (cuerpo `{batch}`; sin ella, `{}`: todo el pedido). */
  applyDiscardProposal: (p, profile, key, batch) =>
    post(paths.discardProposal(p, profile, key), batch !== undefined && batch !== null ? { batch } : {}),
  /** Notas de marca: recalcular la de un intento, y las caducadas ({stale}) de un pedido o de un proyecto ({recalculated, failed}). */
  scoreAttempt: (p, profile, key, id) => post(paths.score(p, profile, key, id), {}),
  staleScores: (p, profile, key) => get(paths.scores(p, profile, key)),
  regradeScores: (p, profile, key) => post(paths.scores(p, profile, key), {}),
  projectStaleScores: (p) => get(paths.projectScores(p)),
  regradeProjectScores: (p) => post(paths.projectScores(p), {}),
  autoDiscard: (p) => get(paths.autoDiscard(p)),
  setAutoDiscard: (p, enabled) => post(paths.autoDiscard(p), { enabled }),
  troubleshootingRows: (p) => get(paths.troubleshooting(p)),
  addTroubleshooting: (p, body) => post(paths.troubleshooting(p), body),
  extend: (p, profile, key) => post(paths.extend(p, profile, key), {}),
  note: (p, profile, key, id, text) => post(paths.note(p, profile, key, id), { text }),
  templates: (p, profile) => get(paths.templates(p, profile)),
  saveTemplate: (p, profile, body) => post(paths.templates(p, profile), body),
  compose: (p, profile, key, id, body = {}) => post(paths.compose(p, profile, key, id), body),
  crop: (p, profile, key, id, body) => post(paths.crop(p, profile, key, id), body),
  measure: (p, profile, key, id, opts) => get(paths.measure(p, profile, key, id, opts)),
  /** `force` sobrescribe un archivo ajeno de la entrega (`delivery.foreign_file`), guardando antes una copia. */
  choose: (p, profile, key, attempt, force) => post(paths.choose(p, profile, key), force ? { attempt, force } : { attempt }),
  undo: (p, profile, key, force) => post(paths.undo(p, profile, key), force ? { force } : {}),
  approve: (p, profile, key, id, force) => post(paths.approve(p, profile, key, id), force ? { force } : {}),
  deliveryReadme: (p, profile, key) => get(paths.deliveryReadme(p, profile, key)),
  /** La cola y la pausa, de la cabecera `X-Queue-Paused` de la misma respuesta: {entries, paused} (`paused` es null si falta). */
  queueState: async (state) => {
    const { json, header } = await getWithHeaders(paths.queue(state));
    const flag = header('X-Queue-Paused');
    return { entries: json, paused: flag === '1' ? true : flag === '0' ? false : null };
  },
  /** La bandeja del agente: {tasks, lastRead}; `state`: pending|answered|applied|expired. */
  tray: (p, state) => get(paths.tray(p, state)),
  /** Pendientes de todos los proyectos: {total, projects: {nombre: n}}. */
  trayCount: () => get(paths.trayCount()),
  /** Contesta una tarea pending como persona; `answer` según el tipo (docs/api.md). */
  trayAnswer: (p, id, answer) => post(paths.trayAnswer(p, id), { answer, by: 'person' }),
  trayReject: (p, id, reason) => post(paths.trayReject(p, id), { reason }),
  trayApply: (p, id) => post(paths.trayApply(p, id), {}),
  /** Pide una tarea a la bandeja: {type, order?: {key, profile}}; con una `pending` igual, devuelve esa. */
  trayAsk: (p, body) => post(paths.tray(p), body),
  /** La aplicación: {installed, version, installedAt, published, upToDate, installedFrom: app|repo, runningVersion, serviceVersionsInUse?}; `published` es null sin red. */
  app: () => get(paths.app()),
  /** Instala la versión publicada si es más nueva: {updated, version, previous, restartService?, installedFrom, runningVersion}. Tarda (descarga). */
  appUpdate: () => post(paths.appUpdate(), {}),
  cancel: (id) => post(paths.cancel(id), {}),
  move: (id, to) => post(paths.move(id), { to }),
  moveBatch: (id, to) => post(paths.batchMove(id), { to }),
  cancelBatch: (id) => post(paths.batchCancel(id), {}),
  clearQueue: (project) => post(paths.clear(), project ? { project } : {}),
  pauseQueue: (on) => post(on ? paths.pause() : paths.resume(), {}),
  models: () => get(paths.models()),
  check: (p) => get(paths.check(p)),
  newOrder: (p, body) => post(paths.newOrder(p), body),
  brandList: (p) => get(paths.brand(p)),
  /** La hoja resuelta. `edit`: la vista de la que parte la edición (`valid`, `errors`); una hoja con errores de
      contenido llega entonces como la hoja propia sin resolver (`valid: false`) en vez de un 422. */
  brandSheet: (p, { edit = false } = {}) => get(`${paths.brandSheet(p)}${edit ? '?edit=1' : ''}`),
  /** Edita la hoja propia: {base (el `fileVersion` leído), set: {ruta: valor}, unset: [ruta], dryRun?}; 409 `brandsheet.changed` si cambió en disco. */
  editBrandSheet: (p, body) => post(paths.brandSheet(p), body),
  /** Deshace el último guardado de la hoja; `base` es el `fileVersion` leído. */
  undoBrandSheet: (p, base) => post(paths.brandSheetUndo(p), base ? { base } : {}),
  /** Los recursos del proyecto, calculados: {sheet, fileVersion, references: {own, project}, resources: [...]}. */
  brandResources: (p) => get(paths.brandResources(p)),
  /** Cambia las referencias de la hoja: {action: add|remove|inherit, path?, base?, dryRun?}; responde como `editBrandSheet`. */
  changeReference: (p, body) => post(paths.brandReferences(p), body),
  brandPrompt: (p, body) => post(paths.brandPrompt(p), body),
  brandLint: (p, body) => post(paths.brandLint(p), body),
  brandMatte: (p, body) => post(paths.brandMatte(p), body),
  brandTrace: (p, body) => post(paths.brandTrace(p), body),
  brandWordmark: (p, body) => post(paths.brandWordmark(p), body),
  brandLockup: (p, body) => post(paths.brandLockup(p), body),
  brandSave: (p, body) => post(paths.brandSave(p), body),
};

/** Texto legible de cualquier fallo, para los avisos (el mensaje de la API ya viene en el idioma pedido). */
export function describeError(e, t) {
  if (e instanceof OfflineError) return t('ui.offline.title');
  if (e instanceof ApiError) return e.message || t('ui.error.code', { code: e.code });
  return t('ui.error.generic', { message: e && e.message ? e.message : String(e) });
}
