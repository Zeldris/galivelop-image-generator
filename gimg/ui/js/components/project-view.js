/* Pantalla de un proyecto: pestañas Pedidos (lista con filtros por perfil y estado y el botón «Nuevo pedido»), Piezas
   (los perfiles: pieces-tab.js), Marca (solo lectura y comprobación: brand-tab.js) y Bandeja (lo que espera criterio: tray-tab.js). Usa GET /api/projects/{p} (config:
   perfiles, marca) y GET /api/projects/{p}/orders?profile=&chosen=. Con hoja de marca, cada fila dice su entrega (`delivery`) y hay dos
   filtros más, que se aplican aquí: pendientes de juicio y en troubleshooting. */

import { h, replace, when } from '../dom.js';
import { t } from '../i18n.js';
import { api, paths, describeError } from '../api.js';
import { to } from '../router.js';
import * as store from '../store.js';
import { newOrderButton } from './slots.js';
import { piecesTab } from './pieces-tab.js';
import { regradeNotice } from './score-chip.js';
import { brandTab } from './brand-tab.js';
import { trayTab } from './tray-tab.js';
import { modeBadge, failureMarker, failuresOf, isBrand } from './brand-order.js';

const TABS = ['pedidos', 'piezas', 'marca', 'bandeja'];

export async function projectView(host, route) {
  const { project, tab } = route;
  host.append(h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
  let info;
  try { info = await api.project(project); } catch (e) {
    host.replaceChildren(h('h1', {}, project), h('p.notice.notice-bad', { role: 'alert' }, describeError(e, t)));
    return;
  }
  const cfg = info.config || {};
  const profiles = Object.keys(cfg.profiles || {});
  host.replaceChildren(
    h('div.page-head', {}, h('h1', {}, info.name || project), h('span.path.hint', { title: info.root }, info.root)),
    h('nav.tabs', { aria: { label: t('ui.project.tabs') } }, TABS.map((tb) =>
      h('a', { href: to.project(project, tb), aria: { current: tb === tab ? 'page' : null } }, t(`ui.project.tab.${tb}`)))),
    h('section', { id: 'tab-panel', aria: { label: t(`ui.project.tab.${tab}`) } }));
  const panel = host.querySelector('#tab-panel');
  if (tab === 'pedidos') await ordersTab(panel, project, profiles, cfg);
  else if (tab === 'piezas') await piecesTab(panel, project, cfg, info);
  else if (tab === 'bandeja') await trayTab(panel, project, route.query || {});
  else await brandTab(panel, project, cfg, info, route.query || {});
}

const LOCAL_FILTERS = {
  judge: (o) => Boolean(o.delivery && o.delivery.pending),
  blocked: (o) => { const f = failuresOf(o); return isBrand(o) && f.count >= f.limit; },
};

async function ordersTab(panel, project, profiles, cfg) {
  const saved = store.get('filters')[project] || { profile: '', state: '' };
  const profileSel = h('select', { id: 'f-profile', value: saved.profile },
    h('option', { value: '' }, t('ui.project.filter.allProfiles')), profiles.map((p) => h('option', { value: p, selected: p === saved.profile }, p)));
  const stateSel = h('select', { id: 'f-state', value: saved.state },
    ['', 'pending', 'chosen', ...(cfg.brand && cfg.brand.sheet ? Object.keys(LOCAL_FILTERS) : [])].map((s) => h('option', { value: s, selected: s === saved.state }, t(`ui.project.filter.${s || 'allStates'}`))));
  const list = h('div.order-list', { aria: { live: 'polite', busy: 'true' } });
  const count = h('span.hint');
  let loadSeq = 0;
  const load = async () => {
    const seq = ++loadSeq; // dos cambios seguidos de filtro: solo vale la respuesta del último
    const f = { profile: profileSel.value, state: stateSel.value };
    store.set('filters', { ...store.get('filters'), [project]: f });
    list.setAttribute('aria-busy', 'true');
    list.replaceChildren(h('p.empty', {}, h('span.spin', { aria: { hidden: true } }), ' ', t('ui.loading')));
    try {
      const res = await api.orders(project, { profile: f.profile, chosen: f.state === 'chosen' ? 'true' : f.state === 'pending' ? 'false' : undefined });
      if (seq !== loadSeq) return;
      let orders = Array.isArray(res) ? res : (res && res.orders) || [];
      const keep = LOCAL_FILTERS[stateSel.value]; // lo que el select ofrece: un filtro guardado de antes sin hoja no cuenta
      if (keep) orders = orders.filter(keep);
      orders.sort((a, b) => String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')));
      count.textContent = t('ui.project.orderCount', { n: orders.length });
      replace(list, orders.length ? orders.map((o) => row(project, o, cfg)) : h('div.empty', {}, h('p', {}, t('ui.project.noOrders')), h('code.mono', {}, `gimg order submit ${project} <clave> --profile <perfil>`)));
    } catch (e) {
      if (seq !== loadSeq) return;
      list.replaceChildren(h('p.notice.notice-bad', { role: 'alert' }, describeError(e, t)));
    }
    list.setAttribute('aria-busy', 'false');
  };
  profileSel.addEventListener('change', load);
  stateSel.addEventListener('change', load);
  const regrade = cfg.brand && cfg.brand.sheet ? regradeNotice({
    load: () => api.projectStaleScores(project), run: () => api.regradeProjectScores(project), after: () => load(),
  }) : null;
  if (regrade) panel.append(regrade.node);
  panel.append(
    h('div.filters', {},
      h('div.field', {}, h('label', { for: 'f-profile' }, t('ui.project.filter.profile')), profileSel),
      h('div.field', {}, h('label', { for: 'f-state' }, t('ui.project.filter.state')), stateSel),
      count, h('span.grow'), newOrderButton(project)),
    list);
  await load();
  if (regrade) await regrade.refresh();
}

function deliveryText(d) {
  const parts = [d.delivered ? t('ui.project.delivery.delivered') : t('ui.project.delivery.none')];
  if (d.approved) parts.push(t(d.approved === 1 ? 'ui.project.delivery.approvedOne' : 'ui.project.delivery.approved', { n: d.approved }));
  if (d.pending) parts.push(t('ui.project.delivery.pending', { n: d.pending }));
  return parts.join(' · ');
}

function row(project, o, cfg) {
  const n = (o.attempts && (Array.isArray(o.attempts) ? o.attempts.length : o.attempts)) || o.attemptCount || 0;
  const chosen = o.chosen !== null && o.chosen !== undefined;
  const pending = store.queueOf(project, o.profile, o.key).filter((e) => e.state === 'queued' || e.state === 'running').length;
  const thumbId = chosen ? o.chosen : (o.lastAttempt ?? (Array.isArray(o.attempts) && o.attempts.length ? o.attempts[o.attempts.length - 1].id : null));
  const thumb = thumbId !== null && thumbId !== undefined
    ? h('img.thumb', { src: paths.image(project, o.profile, o.key, thumbId), alt: '', loading: 'lazy' })
    : h('div.thumb-empty', {}, '—');
  const prof = (cfg.profiles || {})[o.profile] || {};
  return h('a.card.order-row', { href: to.order(project, o.profile, o.key), aria: { label: `${o.key} @ ${o.profile}` } },
    thumb,
    h('div', {}, h('div.key', {}, o.key), h('div.meta', {},
      h('span', {}, o.profile, prof.width ? ` · ${prof.width}×${prof.height}` : ''),
      h('span', { data: { col: 'mode' }, title: t('ui.project.col.mode') }, modeBadge(o.mode)),
      o.delivery ? h('span', { data: { col: 'delivery' }, title: t('ui.project.col.delivery') }, deliveryText(o.delivery)) : null,
      o.mode === 'brand' ? h('span', { data: { col: 'failures' }, title: t('ui.project.col.failures') }, failureMarker(o) || t('ui.project.noFailures')) : null,
      h('span', {}, t('ui.project.attempts', { n })),
      pending ? h('span.chip.chip-accent', {}, t('ui.project.pending', { n: pending })) : null,
      o.updatedAt ? h('span', {}, when(o.updatedAt)) : null)),
    chosen ? h('span.chip.chip-ok', {}, `★ ${t('ui.state.chosen')} q${o.chosen}`) : h('span.chip', {}, t('ui.project.filter.pending')));
}
