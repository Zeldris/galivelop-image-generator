<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/nota-090`: 0.9.0 «Nota y descarte», con `main` (0.8.1) y el cierre de la 0.8.1 fusionados |
| **Fase / tarea** | 0.9.0 «Nota y descarte» (`docs/plan/fm.md`), fase 1 hecha; faltan la fase 2 y el cierre |
| **Último punto estable** | `main` en `128a6a8` (PR #33, 0.8.1, 2026-12-05), etiqueta `v0.8.1` |
| **Siguiente paso** | fase 2 de `nota-090` (`gw-opt-tokens` y `retro`, presentadas a la persona) y cierre de la 0.9.0 |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Tarea en curso · `gw-0.10.2`** | Flujo a 0.10.2 (2026-12-08), rama `ccr-85e9d14e-zt7p8b` (con `origin/main` fusionada): `apply.py --update`, `gw.json` a 0.10.2, marcas de plantilla, frase de `branchCheck` en `AGENTS.md`, fuera la entrada `PreToolUse` antigua de `review-before-main` (la cubre `^mcp__.*github.*__`). 2297 tests, `doctor.py` sin FAIL (aviso: `AGENTS.md` 153 líneas) y `apply.py --check` en 0. Fase 1 hecha (diff trivial, 0 hallazgos). Fase 2 hecha: `gw-opt-tokens` y retro `docs/records/retro-2026-12-08-gw-0.10.2.md` aprobada y aplicada (P5: regla de ramas de versión a `docs/ramas-version.md`, `AGENTS.md` en 150 líneas; P2-P4 al flujo). Falta: `reviewed.sh`, `push.sh` y PR a la rama de versión `v/0.10.2`. Siguiente: crear `v/0.10.2` desde `main` con permiso de la persona y abrir el PR. |
| **Tarea en curso · `idioma-publico`** | Todo lo visible en GitHub pasa a inglés (2026-12-09, rama `ccr-85e9d14e-zt7p8b`): `README.md` = inglés, `README.es.md` = español, notas de release en-primero, `languages.public` = en (+es). Hecho y con tests en verde (81 afectados). Falta: permiso de la persona para que `commit-message.py` acepte el trailer `Next:` (commits en inglés), regla de idioma de commits/PR en `AGENTS.md`, test completo y PR. Siguiente: pedir ese permiso y cerrar. |
| **Tarea en curso · `nota-090`** | 0.9.0 «Nota y descarte»: pasos 1-5 y fases 1-2 hechos (fase 1 2026-12-05, `SHIP WITH FIXES`, arreglos en `03c0b1c`; `gw-opt-tokens` Q-21..Q-24 y retro `retro-2026-12-06-nota-090.md` aprobada, Q-25..Q-28). Forma nueva: trabajo → PR → `v/0.9.0` → PR → `main` (`AGENTS.md`). La persona calibra en su máquina (`gimg grade --approved … --discarded …`). Hechos `releases.py bump 0.9.0` y el arreglo del test intermitente (`test_vote_note_and_undo_vote`). Siguiente: `check.sh`, `reviewed.sh`, crear `v/0.9.0` desde `main`, PR de `nota-090` a ella y PR de `v/0.9.0` a `main` (fusionar a `main` con confirmación de la persona). Compaction budget: 2. |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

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
