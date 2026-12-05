<!-- galivelop-workflow v0.10.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/nota-090`: 0.9.0 «Nota y descarte», con `main` (0.8.1) y el cierre de la 0.8.1 fusionados |
| **Fase / tarea** | 0.9.0 «Nota y descarte» (`docs/plan/fm.md`), paso 4 de 5 hecho |
| **Último punto estable** | `main` en `128a6a8` (PR #33, 0.8.1, 2026-12-05), etiqueta `v0.8.1` |
| **Siguiente paso** | paso 5 de la fila `nota-090` (`autoDiscard`, interfaz, cierre) y Firefox BiDi (`docs/plan/fm.md`) |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Tarea en curso · `nota-090`** | 0.9.0 «Nota y descarte»: pasos 1 (leves), 2 (`gimg/grade.py`, `gimg grade`), 3 (nota en el trabajador, parada a 9) y 4 (descartar mueve a `discarded/`, `discard-proposal` apagado hasta `brand.gradeCalibrated`, «nota < 5» suma fallo) **hechos**. Pendiente: calibrar en la máquina de la persona (`gimg grade --approved ... --discarded ...`). Siguiente: paso 5: `autoDiscard` por proyecto, interfaz («Descartar los N», «nota < 5» en el contador, desglose) y cierre (versión, retro, revisión). El paso 2 (calibrar) se ejecuta en la máquina de la persona: las aprobadas q311/q628/q635 y los descartes del Portal no están en el repo. 2026-12-05: fusionados `main` (0.8.1) y `claude/cierre-0.8.1`. 2026-12-05, paso 5a hecho: backend de `autoDiscard` (`orders.auto_discard_state`/`set_auto_discard`/`auto_discard`, `GET/POST /api/projects/{p}/auto-discard`, trabajador); sigue la interfaz (5b) y el cierre. Compaction budget: 2. Detalle en «Hecho». |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). Siguiente: `gimg queue resume` con el servicio vivo, medir el banco contra `base-2026-11-11` y revisar los intentos. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-05 — fix-0.8.1 (PR #33, `main` `128a6a8`): 0.8.1 con los leves de 0.8.0 y el código de `hojas-repos`; etiqueta `v0.8.1`; README.en completado (`brand fit`, `overlay`, `rose`, `--ink-only`). CI en verde. Retro: `docs/records/retro-2026-12-05-fix-0.8.1.md`. Pendiente: instalador (0.12.0, con Freya) y cola de imágenes en pausa.
2. 2026-12-01 — nota-090 paso 4: `orders.set_state`/`_relocate` mueven `image`/`raw` entre `attempts/` y `discarded/` (`discardedAt`); `discard_proposal`/`discard_proposed` + rutas `GET/POST .../discard-proposal` (apagado hasta `brand.gradeCalibrated`, umbral `brand.discardBelow` 7); `failures.fail_on_score` (nota < 5, una vez por tanda, `scoreFailed`); lectura de imagen/medida tolera el movimiento (`orders._where`, reintento en `attempt_measure`); `tests/test_discard.py`; la UI de pruebas parchea `_grade_attempt`.
3. 2026-11-30 — nota-090 pasos 1-3: (1) barrido de 5 leves de `troubleshoot.js`/`brand-prompt.js` (foco al cancelar, aviso sin «Algo falló:», `ui.ts.countOne`, `aria-live` en región `status`, `rowLabel`); (2) `gimg/grade.py` + `gimg grade` con `--approved/--discarded` y «separa: sí/no», umbrales «a calibrar» (las aprobadas q311/q628/q635 y los descartes del Portal no están en el repo: se ejecuta en la máquina de la persona); (3) `worker._grade_attempt` mide la imagen cruda de los intentos de marca y guarda `score` con `orders.set_score`; `grade.project_inputs` compartido con `cli`; parada a 9 y contador ya leían `score`.
4. 2026-11-30 — Portal cerrado (todas sus peticiones, también 34 og y 36 icono de Evaluator; 35 = q1756). gw-opt-ai del 30-11: P1-P4 aprobadas (Q-1 a Q-4); P4 (tope FLUX por Mpx·paso) en las notas; P2 (telemetría de GPU) fusionada; test_progress ya no duplica WorkerTests (desbloquea el pre-push).
5. 2026-11-29 — hojas-repos 2026-11-28: main 0.8.0 fusionada; acentos de los 7 repos nuevos aprobados por la persona; hojas como datos de tarkor, toveriai y evaluator; suite arreglada (test_examples, test_ui_browser).

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
