<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/fm-bandeja-1` (de `v/0.11.0`; pasos 1-3 de la Bandeja hechos, PR a `v/0.11.0`). Pasos en `docs/plan/fm.md`, «0.11.0 en pasos». Presupuesto de compactaciones: 2. |
| **Fase / tarea** | 0.10.0 «Taller, recursos y entrega»: pasos 1-5 en `v/0.10.0` (PR #44-#48), paso 6a (escribir la hoja de marca: `gimg/sheetedit.py`, `gimg brand edit|undo`, `POST …/brand/sheet` y `…/sheet/undo`) en `v/0.10.0` con el PR #49 y CI verde (fusión confirmada por la persona, 2026-12-11). Paso 6b (recursos: `gimg/resources.py`, `gimg brand resources`, `gimg brand ref add|remove|inherit`, `GET …/brand/resources`, `…/resources/image`, `POST …/brand/resources/references`, que comprueba la ruta y aplica Q-47) en `v/0.10.0` con el PR #50 y CI verde (fusión confirmada por la persona, 2026-12-11); 3 leves de su revisión en `pending.md`. Queda 6c (interfaz). Plan: `docs/plan/fm.md`, «0.10.0 en pasos». |
| **Último punto estable** | `v/0.10.0` con el PR #51 (`7b880ad7`, paso 6c, CI verde, fusión confirmada por la persona 2026-12-11); `main` en `6d1a2c45` (PR #43), release `v0.9.1`. |
| **Siguiente paso** | 0.10.3 en `main` (PR #59), release `v0.10.3` hecha, CI verde. 0.11.0 Bandeja en curso: pasos 1-4 hechos (`gimg/tray.py`, `gimg agent`, API, `ask`/`stamp`/caducidad, pestaña, pastilla, tecla `B`, botones «Pedir … a la bandeja»); revisión de bloque de 3-4 hecha y arreglada en `dcdc745e` (leves en `pending.md`). Q-54 aplicada: una tarea `answered` no caduca por un cambio del pedido, avisa «el pedido cambió» (`changed`) y se puede aplicar; solo caducan las `pending`. Paso 5: barrido de entrega hecho (sync de carpetas tras nota/descarte automático en `worker.py`, `pendiente/` se limpia si deja de cumplir, `files` mal formado → `delivery.manifest_corrupt`, `deliveredTo` sigue al manifiesto); `docs/api.md`, CHANGELOG es/en y README hechos (2026-12-13), los 4 leves ya quitados de `pending.md`; PR #60 fusionado en `v/0.11.0` (CI verde, revisión de bloque del paso 5 hecha). Cierre de 0.11.0: retro escrita (`docs/records/retro-2026-12-13-v-0.11.0.md`, estado pendiente: espera la decisión de la persona sobre FM.T y las pruebas del paso 5); luego `reviewed.sh`, push, PR `v/0.11.0` → `main` (con confirmación) y release `v0.11.0`. Pendiente de la persona: probar en el navegador del Deck recursos y edición de la hoja; `gvsd announce 0.10.0`. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-veb0hz cerrada (2026-12-10). Aceptadas abiertas: P-gqhy1q (fila 73 hecha; la 74, OG en oro, usa GPU), P-v6t8a8, P-9b9n0p, Q-38 b, P-5p8wmc (aceptada 2026-12-11: `galivelop-product.json` para el marketplace, va en la release de 0.10.0). P-wr20vm entregada (`25f494c`, 2026-12-10). La nota de `gimg grade` no mide bien «cumplir la marca» (`docs/records/piloto-medidas-marca.md`): tarea FC (`docs/plan/fc.md`). Orden aprobado por la persona (2026-12-10): 0.9.1, 0.10.0, FC.1-FC.3 (versión propia), 0.11.0, ronda sobre lo generado y generar solo lo que falte; 0.12.0 y F5-F7 después. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-08 — gw-0.10.2 (PR #37 → `v/0.10.2` → PR #38, `main` `518b554`): flujo Galivelop-workflow a 0.10.2; retro `docs/records/retro-2026-12-08-gw-0.10.2.md`; ramas de versión en `docs/ramas-version.md`. Fusionado en `claude/mock-nota` y `v/0.9.1` el 2026-12-08. GVSDealer activado en `claude/mock-nota` (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`; Buzón leído en local, vacío): llega a `main` con `v/0.9.1`. Mismo día: revisados `docs/proposals/` y `pending.md` contra cada repo destino y enviados por gvsd 23 mensajes (5 al flujo, 3 al Portal, 4 hojas de marca, 4 a World-Maker-Fantasy, 1 al Instalador, 7 avisos a la familia nueva); ids y lo no enviado (toVeriAI) en `pending.md`, «Mensajes gvsd».
2. 2026-12-06 — nota-090 (PR #34 → `v/0.9.0` → PR #35, `main` `98b9059`): 0.9.0 «Nota y descarte» (`gimg grade`, nota de cada intento de marca, descartes recuperables, propuesta y descarte automático, interfaz de la nota); etiqueta `v0.9.0`. Retro: `docs/records/retro-2026-12-06-nota-090.md`; gw-opt-tokens Q-21..Q-24; ramas de versión `v/X.Y.Z` (Q-25..Q-28). Arreglado el test intermitente `test_vote_note_and_undo_vote`.
3. 2026-12-05 — fix-0.8.1 (PR #33, `main` `128a6a8`): 0.8.1 con los leves de 0.8.0 y el código de `hojas-repos`; etiqueta `v0.8.1`; README.en completado (`brand fit`, `overlay`, `rose`, `--ink-only`). CI en verde. Retro: `docs/records/retro-2026-12-05-fix-0.8.1.md`. Pendiente: instalador (0.12.0, con Freya) y cola de imágenes en pausa.
4. 2026-12-01 — nota-090 paso 4: `orders.set_state`/`_relocate` mueven `image`/`raw` entre `attempts/` y `discarded/` (`discardedAt`); `discard_proposal`/`discard_proposed` + rutas `GET/POST .../discard-proposal` (apagado hasta `brand.gradeCalibrated`, umbral `brand.discardBelow` 7); `failures.fail_on_score` (nota < 5, una vez por tanda, `scoreFailed`); lectura de imagen/medida tolera el movimiento (`orders._where`, reintento en `attempt_measure`); `tests/test_discard.py`; la UI de pruebas parchea `_grade_attempt`.
5. 2026-11-30 — nota-090 pasos 1-3: (1) barrido de 5 leves de `troubleshoot.js`/`brand-prompt.js` (foco al cancelar, aviso sin «Algo falló:», `ui.ts.countOne`, `aria-live` en región `status`, `rowLabel`); (2) `gimg/grade.py` + `gimg grade` con `--approved/--discarded` y «separa: sí/no», umbrales «a calibrar» (las aprobadas q311/q628/q635 y los descartes del Portal no están en el repo: se ejecuta en la máquina de la persona); (3) `worker._grade_attempt` mide la imagen cruda de los intentos de marca y guarda `score` con `orders.set_score`; `grade.project_inputs` compartido con `cli`; parada a 9 y contador ya leían `score`.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
