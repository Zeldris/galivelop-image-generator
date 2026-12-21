/* Pantalla «Aplicación» (0.12.0, paso 4; #/app): versión instalada y publicada de la propia aplicación y el botón
   «Actualizar». GET /api/app (pregunta a GitHub: sin red `published` es null y se enseña la instalada) y
   POST /api/app/update (descarga, comprueba la suma e instala; tarda). Solo se actualiza una aplicación instalada y que
   corre desde su carpeta (`installedFrom === 'app'`); desde el repositorio no hay botón. Tras actualizar el servicio sigue
   con el código viejo: aviso con las dos órdenes para reiniciarlo (también si la página se recarga: `version` instalada
   distinta de `runningVersion`). Nunca ofrece desinstalar: eso es de la terminal. Un error de la API (ya traducido) sale
   en la pantalla sin romperla, con «Comprobar de nuevo». Tras «Actualizar» o «Comprobar de nuevo» el foco vuelve al botón
   que quede (al repintar se pierde); mientras se actualiza, «Comprobar de nuevo» no se puede pulsar. */

import { h, replace, when } from '../dom.js';
import { t } from '../i18n.js';
import { api, describeError } from '../api.js';
import { toastError, toastOk } from './toast.js';
import { copyButton } from './copy-button.js';

/** Qué enseñar de lo que dice `GET /api/app`: puro, sin DOM. */
export function summarize(info) {
  const fromApp = info.installedFrom === 'app';
  const hasManifest = Boolean(info.installed && info.version);
  const published = typeof info.published === 'string' ? info.published : null;
  return {
    fromApp,
    hasManifest,
    published,
    // «al día / hay una nueva» solo con las dos versiones; sin la publicada, «no se pudo consultar»
    state: published === null ? 'offline' : info.upToDate === true ? 'upToDate' : info.upToDate === false ? 'newer' : null,
    canUpdate: fromApp && hasManifest && info.upToDate === false && published !== null,
    // el servicio carga el código al arrancar: con otra versión instalada hay que reiniciarlo
    restart: fromApp && hasManifest && Boolean(info.runningVersion) && info.runningVersion !== info.version,
    inUse: Array.isArray(info.serviceVersionsInUse) ? info.serviceVersionsInUse : [],
  };
}

export async function appView(host) {
  const body = h('div.stack', { data: { slot: 'app-body' }, aria: { live: 'polite' } });
  host.append(h('div.page-head', {}, h('h1', {}, t('ui.app.title'))), h('p.hint', {}, t('ui.app.hint')), body);
  let seq = 0;

  const recheck = () => h('button.btn.btn-ghost', { type: 'button', data: { act: 'recheck' }, onclick: () => load(null, true) }, t('ui.app.recheck'));

  // repintar quita el botón que tenía el foco: vuelve al de actualizar o, si no lo hay, al de comprobar
  function refocus() {
    const target = body.querySelector('[data-act=update]') || body.querySelector('[data-act=recheck]');
    if (target) target.focus();
  }

  async function load(updated = null, focus = false) {
    const mine = ++seq; // dos lecturas seguidas: solo vale la última
    replace(body, h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
    let info;
    try {
      info = await api.app();
    } catch (e) {
      if (mine !== seq) return;
      replace(body, h('p.notice.notice-bad', { role: 'alert', data: { slot: 'app-error' } }, t('ui.app.loadFailed') + ': ' + describeError(e, t)), h('div.row', {}, recheck()));
      if (focus) refocus();
      return;
    }
    if (mine !== seq) return;
    paint(info, updated);
    if (focus) refocus();
  }

  function paint(info, updated) {
    const s = summarize(info);
    const installed = s.hasManifest
      ? h('span', { data: { slot: 'installed' } }, info.version, info.installedAt ? h('span.hint', {}, ' · ', when(info.installedAt)) : null)
      : h('span', { data: { slot: 'installed' } }, t('ui.app.fromRepo'));
    const rows = [
      line(t('ui.app.installed'), installed),
      line(t('ui.app.published'), h('span', { data: { slot: 'published' } }, s.published || '–')),
    ];
    if (!s.fromApp && info.runningVersion) rows.push(line(t('ui.app.running'), h('span', { data: { slot: 'running' } }, info.runningVersion)));
    const chip = s.state === 'upToDate' ? h('span.chip.chip-ok', { data: { slot: 'state' } }, t('ui.app.state.upToDate'))
      : s.state === 'newer' ? h('span.chip.chip-accent', { data: { slot: 'state' } }, t('ui.app.state.newer', { version: s.published }))
      : null;
    const buttons = [];
    if (s.canUpdate) buttons.push(h('button.btn.btn-primary', { type: 'button', data: { act: 'update' }, onclick: (ev) => update(ev.currentTarget, s.published) }, t('ui.app.update', { version: s.published })));
    buttons.push(recheck());
    replace(body,
      h('div.card.stack', { data: { slot: 'app-card' } }, rows, chip,
        s.state === 'offline' ? h('p.notice.notice-warn', { role: 'status', data: { slot: 'offline' } }, t('ui.app.state.offline')) : null,
        s.fromApp ? null : h('p.notice', { data: { slot: 'repo' } }, t('ui.app.repoHint', { version: info.runningVersion || info.version || '?' })),
        h('div.row', {}, buttons)),
      s.restart || (updated && updated.restartService) ? restartNotice(info, updated, s) : null);
  }

  async function update(button, version) {
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    replace(button, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.app.updating'));
    for (const other of body.querySelectorAll('[data-act=recheck]')) other.disabled = true; // una lectura a medias repintaría encima
    body.append(h('p.hint', { data: { slot: 'updating' } }, t('ui.app.updatingHint', { version })));
    let result;
    try {
      result = await api.appUpdate();
    } catch (e) {
      toastError(describeError(e, t));
      await load(null, true); // la pantalla sigue en pie: se vuelve a leer y el botón se reactiva
      return;
    }
    toastOk(result.updated ? t('ui.app.updated', { version: result.version }) : t('ui.app.alreadyCurrent', { version: result.version }));
    await load(result, true);
  }

  await load();
}

function line(label, value) {
  return h('p.row', {}, h('b', {}, label), value);
}

/** El servicio sigue con el código de antes: pararlo (con la cola vacía) y volver a abrir la interfaz. */
function restartNotice(info, updated, s) {
  const stop = 'gvig serve --stop';
  const open = 'gvig ui';
  return h('div.notice.notice-warn', { role: 'alert', data: { slot: 'restart' } },
    h('div.stack', {},
      h('b', {}, t('ui.app.restartTitle')),
      h('p', {}, t('ui.app.restartBody', { version: (updated && updated.version) || info.version, running: info.runningVersion || '?' })),
      h('ol', {},
        h('li.row', {}, h('span', {}, t('ui.app.restartStop') + ':'), h('code.mono', {}, stop), copyButton(stop, { aria: t('ui.app.restartStop') })),
        h('li.row', {}, h('span', {}, t('ui.app.restartOpen') + ':'), h('code.mono', {}, open), copyButton(open, { aria: t('ui.app.restartOpen') }))),
      s.inUse.length ? h('p.hint', {}, t('ui.app.inUse', { versions: s.inUse.join(', ') })) : null));
}
