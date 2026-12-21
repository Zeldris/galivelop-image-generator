/* Confirmación modal de una acción que no se deshace (p. ej. «Vaciar cola»): un `dialog` con título, mensaje y dos
   botones (`body`, un nodo entre el mensaje y los botones; `wide`, para dos imágenes). Resuelve true si se confirma y false si se cancela o se cierra con Esc. El foco empieza en «Cancelar»
   (lo seguro) y vuelve a `opener` (un nodo o una función que lo devuelve, por si el original se repintó). */

import { h } from '../dom.js';
import { t } from '../i18n.js';

export function confirmAction({ title, message, confirmLabel, opener = null, body = null, danger = true, wide = false }) {
  return new Promise((resolve) => {
    let answer = false;
    const cancel = h('button.btn', { type: 'button', onclick: () => dlg.close() }, t('ui.newOrder.cancel'));
    const ok = h(danger ? 'button.btn.btn-danger' : 'button.btn.btn-primary', { type: 'button', onclick: () => { answer = true; dlg.close(); } }, confirmLabel);
    const dlg = h('dialog.confirm', { class: wide ? 'confirm-wide' : '', aria: { labelledby: 'confirm-title', describedby: 'confirm-message' } },
      h('h2', { id: 'confirm-title' }, title), h('p', { id: 'confirm-message' }, message), body, h('div.row', {}, ok, cancel));
    dlg.addEventListener('keydown', (ev) => ev.stopPropagation());
    dlg.addEventListener('close', () => {
      dlg.remove();
      const back = typeof opener === 'function' ? opener() : opener;
      if (back && back.isConnected) back.focus();
      resolve(answer);
    });
    document.body.append(dlg);
    dlg.showModal();
    cancel.focus();
  });
}
