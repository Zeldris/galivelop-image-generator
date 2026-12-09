<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/mock-nota` (desde `v/0.9.1` `fc6a0e7`, 2026-12-07). Forma: trabajo → PR → `v/X.Y.Z` → PR → `main` (`AGENTS.md`); versión en curso: `v/0.9.1`. |
| **Fase / tarea** | 0.9.1 en `claude/mock-nota`: `mock-nota` hecho; leves de `nota-090` A-D fusionados (2026-12-07, check completo en verde): A `worker.py` (borradores sin nota, Q-29; `sheetVersion` de la hoja actual; `lang`), B `grade.py` (caché de referencias, `_heavy` por intento en `attempt_measure`, sin `need_palette=True`; `has_frame` queda como limitación documentada), C `cli.py`/`orders.py` (calibración con `discardBelow`, Q-30; `DISCARD_BELOW = grade.PASS_SCORE`; «sin datos»; `discardBelow ≤ STOP_SCORE`; `check_reason` exige número), D `queue.py`/`server.py` (`.compose-q*` en `discarded/`, `GET discard-proposal?batch=`, reintento de `image_size`). |
| **Último punto estable** | `main` en `518b554` (PR #38, flujo Galivelop-workflow 0.10.2, 2026-12-08); última versión del proyecto, `v0.9.0`. |
| **Siguiente paso** | Interfaz de descartes hecha (2026-12-08, `b39d85a`): «Descartar los N» por tanda con `batch`, sin «Ninguno vale» en tanda fallada por nota, CSS de descartes y entradas en `api.js`; CHANGELOG de los arreglos de `nota-090` (y la frase del motivo: al recuperar se quita) y `pending.md` al día. Fase 1 hecha (2026-12-08): 2 medios arreglados y fusionados (`ae3a4c1`: `--ref` inexistente da `measure.unreadable`; `discardBelow` de 1 a 9 en el esquema, un valor mayor invalida la configuración; API de `discard-proposal?batch=`); 5 leves a `pending.md`. PR #39 a `v/0.9.1` (2026-12-08, fusión confirmada por la persona). Siguiente: más trabajo de 0.9.1 o, si está completa, PR de `v/0.9.1` a `main` con fases 2-3 y release. La persona calibra la nota en su máquina. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | Entregadas hasta P-f74xyc (`79f673f`). Aceptadas: P-bktr0n (Q-40, filas 65-72), P-gqhy1q (Q-41 a, filas 73-74, Tarkor en oro: icono recoloreado de q1417, OG img2img desde q1438), Q-38 b (cápsula GVSDealer img2img 0,45 desde la cabecera). **P-bktr0n encolada** #2020-2024 (`docs/records/cola-portal-2026-12-08.md`), cola en pausa y servicio parado; iconos 67, 70, 71 en `piloto/portal-marca/portal-web-final/` (Q-42, Q-43). La persona deja las voces esta noche: **la generación se lanza por la mañana, con ella** (no reanudar antes). Aceptada también P-wr20vm (2026-12-09, la persona dijo encolar lo nuevo): Tarkor E2 con emblema a la derecha, encolada #2025 (`marca/e02-cabecera-derecha-a1`, 1536×512, palisada en el tercio central, tercios laterales de cielo libre); generada q2025 (gimg grade 9,4: autoaprobada); falta componer el emblema en el tercio derecho (dentro del recorte 2,3:1) y entregar `entregas/tarkor/e02-cabecera-derecha.png` con su línea en el LEEME. 2026-12-09 generadas #2020-2025 (gimg grade 6,1-7,1 las del Portal, < 8,5): repeticiones -b encoladas #2026-2029 (65, 68, 69, 72; semilla nueva y prompt corregido); 65 -b q2026 6,5 y 68 -b q2027 6,0: 65 -c encolada #2030 (fuerza 0,45); `gimg grade` no sirve para la serie del Portal (lo ya aprobado puntúa 5,5-7,1; la paleta penaliza el acento), propuesto puntuar con la rúbrica del agente, a decidir con la persona; falta la 66. Siguiente: reanudar la cola en su equipo, notas de las cinco, P-gqhy1q, Q-38 y P-9b9n0p. |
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
