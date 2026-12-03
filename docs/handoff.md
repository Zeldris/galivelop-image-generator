<!-- galivelop-workflow v0.10.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `gw-0.10.0` (desde `origin/main` `a3c314a`): flujo a 0.10.0 |
| **Fase / tarea** | actualización del flujo a 0.10.0 (`/gw-update`) |
| **Último punto estable** | `main` en `bc27219` (PR #29, 0.8.0, 2026-11-26); releases v0.7.0 (`61ce509`) y v0.8.0 (`bc27219`) publicadas el 2026-11-27, workflows en verde |
| **Siguiente paso** | el de la fila de `gw-0.10.0` |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Tarea en curso · `gw-0.10.0`** | Flujo a 0.10.0 (2026-11-29): `apply.py --update` (114 archivos), `gw.json` a 0.10.0, `AGENTS.md`/`CLAUDE.md` con marcador nuevo y `REVIEW.md` con 2 reglas; sin migración de rutas. 2096 tests y CI en verde (`99591fa`). Fase 1: 0 hallazgos. Fase 2: retro `docs/records/retro-2026-11-29-gw-0.10.0.md` aprobada (P3-P5 al flujo). Siguiente: `reviewed.sh`, `push.sh` y PR con la skill `pr`. |
| **Tarea en curso · `gw-0.10.1`** | Flujo a 0.10.1 (2026-12-03, sobre la 0.10.0 ya en `main`): `apply.py --update` (120 archivos), `AGENTS.md` fusionado a mano (solo `--wait` en la regla del CI; resto de la plantilla es reformulación y se conserva el texto del proyecto), marcas de `CLAUDE.md`, `REVIEW.md`, `GLOSSARY.md`, `handoff.md` y notas a v0.10.1 (las plantillas de `REVIEW.md`/`GLOSSARY.md` no cambiaron). Check en verde (2096 tests), `doctor.py` sin FAIL (aviso `private names`: falta `.claude/gw.local.json`), `apply.py --check` en 0. Fase 1 hecha (diff trivial, 0 hallazgos). Fase 2: retro `docs/records/retro-2026-12-03-gw-0.10.1.md` escrita con `**Estado:** pendiente`; la persona decide P1-P3 (P1: crear `gw.local.json`, necesario para el push a `main`). Falta: fase 3 (`reviewed.sh`, `push.sh`, PR con la skill `pr`) y CI de la subida. Siguiente: escribir la decisión en `**Estado:**` y correr `reviewed.sh`. |
| **Tarea en curso · `gw-0.9.0`** | Flujo a 0.9.0 (2026-11-24): `apply.py --update`, `gw.json` a `schemaVersion` 2, `agentsSkillsDir: ".agents/skills"`, gancho PreToolUse nuevo; `AGENTS.md`, `CLAUDE.md` y `REVIEW.md` fusionados a mano. Retro `docs/records/retro-2026-11-24-gw-0.9.0.md` aprobada. **PR #28 fusionado en `main`** (`7c2f412`, CI en verde). Detalle en «Hecho». Siguiente: nada aquí. |
| **Tarea en curso · `gw-0.8.2`** | Flujo a 0.8.2 (2026-11-22): `apply.py --update` (111 archivos del flujo), `AGENTS.md` y `REVIEW.md` fusionados a mano; `apply.py --check` en 0 y `doctor.py` sin FAIL (aviso: `workflowClone`, P1). Fase 1 hecha (0 hallazgos). Fase 2: `gw-opt-tokens` sin propuestas nuevas; retro `docs/records/retro-2026-11-22-gw-0.8.2.md` aprobada (P1-P4; P1-P2 al flujo, P4 aplicada). **Próxima actualización del flujo (P3):** la rama sale de `main` y se le fusiona la de la anterior si tiene commits de bitácora fuera de `main` (`recover.py --state`). Fase 3 hecha (marca `78f9eb0`). **PR #27 fusionado en `main`** (`8c0a4b9`, 2026-11-22, CI en verde, fusión confirmada por la persona). Siguiente: nada aquí. |
| **Tarea en curso · `gw-0.8.1`** | Flujo a 0.8.1 (2026-11-19): `apply.py --update` aplicado, `AGENTS.md`/`CLAUDE.md` fusionados, `REVIEW.md` con ancla, «Invariantes» y «Navegadores», «Pendiente» movido a `docs/records/pending.md` (`pendingFile`), `legacyNames: false` (las citas viejas son de piezas fechadas o de otros repos), `whole-read.py` ya una sola vez. Fase 1 hecha (0 hallazgos; solo `gw.json`, `settings.json`, `check.yml` eran código); CI en verde en `662d7c0`; `gw-opt-tokens` presentada y aprobada (P1-P3, al flujo); retro `docs/records/retro-2026-11-19-gw-0.8.1.md` aprobada (P1-P5). **PR #26 fusionado en `main`** (`f025f40`, 2026-11-19, CI en verde). Queda: worktree `agent-ae25df5d0ca1f6b46` (solo 4 líneas borradas del registro; borrar con `--force` si la persona lo pide). Siguiente: nada aquí. |
| **Tarea en curso · `hoja-datos`** | **PR #25 fusionado en `main`** (`61ce509`, 2026-11-18, CI en verde): versión 0.7.0 «Hoja como datos». Leves abiertos en `docs/records/revision-hoja-datos-paso{1..5}.md` (barrido B de `brandsheet.py` para 0.8, en `docs/plan/fm.md`). Releases v0.7.0 y v0.8.0 publicadas el 2026-11-27. |
| **Tarea en curso · `fix-0.4.1`** | Terminada (PR #5, v0.4.1). |
| **Tarea en curso · `ccr-85e9d14e-zt7p8b`** | `main` fusionada el 2026-11-24. **0.8.0 «Pieza de marca» fusionada en `main`** por el PR #29 (`bc27219`, 2026-11-26, CI en verde, recorrido con mando en la Deck hecho por la persona, retro P1-P4 aprobada; informes `docs/records/revision-fm-080-*.md`, leves en `pending.md`). Decidido: «una tanda más» una vez por ciclo; formulario encima del retoque; «Pedir rediseño a la bandeja» a 0.9.0/F6; barrido de `troubleshoot.js` (5 leves) en `fm.md` para 0.9.0. Pedidos 34-36 del Portal sin generar (no hay cola de gimg en la nube). Siguiente: 0.9.0 según `docs/plan/fm.md`; publicar la release v0.8.0 si la persona lo pide. |
| **Tarea en curso · `claude/docs-0.8`** | README (es/en), `docs/api.md` (es/en) y `docs/plan.md` al día con 0.7.0 y 0.8.0. Fase 1 en la sesión (solo contenido, 0 hallazgos). En local fallan 5 tests (`test_measure`, `test_server_brand`) también sobre `main` limpio (fuente Cinzel local ilegible); lo comprueba el CI del PR. Sin cambiar: `docs/plan/fm.md` aún dice «Borrador», `AGENTS.md` dice D1-D26. Retro `docs/records/retro-2026-11-27-docs-080.md` decidida (P1 aplicada; P2 y P3 a `pending.md`; sin `gw-opt-tokens`). La persona confirmó el 2026-11-27 abrir el PR y fusionarlo con el CI en verde; para que el gancho leyera el flujo 0.9.0, la carpeta principal pasó temporalmente a `origin/main`. Siguiente: nada aquí tras la fusión. |
| **Tarea en curso · `claude/marca-r9`** | Terminada (PR #6). Queda, en otra tarea: medir una ronda plana y `og`/`social` con el lockup nuevo (y quitar la copia congelada y `REDRAWN_COPY_SHA256`). |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Abierta el 2026-11-12 (hojas de estilo a cada repo por la vía A; detalle en «Hecho»). **Cola del generador parada**: pendientes #832, #834-835, #812, #814, #820, #824, #826 y el mapa de Tarkor; #833 sin revisar; reanudar con `gimg serve` (o `gimg queue resume` si se pausó). **Fusionada en `main` por el PR #8 (`2e6b642`, 2026-11-12, CI en verde)**; R1 `gimg queue pause|resume` incluida, retro aprobada. Después: cola del Portal, oscuras 10/18/19/27/28, prueba A1 a 768², nota de entrega al Portal, 61 pedidos de Tarkor. Leves: botón de pausa en la UI y `_busy` en pausa, hechos en `ccr-85e9d14e-zt7p8b` (2026-11-13); tonos repetidos sin validar el hex en `docs/marcas/*/tonos.py` y `acento*.py`, también hecho allí. Siguiente: reanudar la cola y revisar lo del Portal. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-11-26 — gw-0.9.0 (2026-11-24, PR #28, main 7c2f412): flujo a 0.9.0 con apply.py --update, gw.json schemaVersion 2 (languages), agentsSkillsDir .agents/skills, gancho PreToolUse nuevo en settings.json; AGENTS/CLAUDE/REVIEW fusionados a mano; apply.py --check en 0, doctor sin FAIL, 1951 tests; fase 1 con 0 hallazgos (gw.json, settings.json, check.yml); gw-opt-tokens sin propuestas; retro retro-2026-11-24-gw-0.9.0.md aprobada (P1-P4, al flujo); marca 67d542c
2. 2026-11-26 — ccr-85e9d14e-zt7p8b: PRs #23 y #24 fusionados; luego leves de brand.py (72bdd72) y de la fase 1 del 2026-11-17 (04f029e).
3. 2026-11-17 — 2026-11-16/17 · `ccr-85e9d14e-zt7p8b`: tanda L8 (orders, cli crop, export._resample, aviso del taller), barrido P2 de `brand.py`, `GIMG_AUTOSTART=0` en `tests/test_cli.py`; fase 1 (4 leves) y retro `retro-2026-11-17-tanda-l8.md`.
4. 2026-11-16 — **FM 0.6.0 Recortar (2026-11-16, `ccr-85e9d14e-zt7p8b`):** `gimg/crop.py` + `POST …/attempts/{id}/crop` (intento derivado con `derivedFrom`; errores `crop.bad_box|outside|ratio_mismatch|bad_target|write_failed|compose_unsupported`); revisión del backend (`2b1a08e`, Findings: 4: destino que compone rechazado, alta atómica del destino, `tileable` fuera). Interfaz: `box-drag.js` extraído de `layout-editor.js`, `crop-editor.js`, «Recortar» y distintivo en `attempt-card.js`; revisión (`34a00b1`, Findings: 7). Flujo a Galivelop-workflow v0.7.0 (confirmado por la persona).
5. 2026-11-15 — **Séptima tanda (L7), 2026-11-15, `ccr-85e9d14e-zt7p8b`:** `tile` marca como `.gimg-stale-*` la copia que no pudo borrar y `recover_backups` la borra o la da como `stale`, nunca como original; la CLI usa `tile.describe_recovery` (`42987df`). `brand`: el fill de `<line>` no cuenta al aplanar, `_has_fill` = `_sets`, `lockup --force` con `cli.arg.brand_force`, validaciones compartidas, color de `lockup` con `trace._COLOR`, `brand.write_file` público, `border_color` una vez, tests de `lockup` (`9bb35cd`). Taller: `resolve_font` pide el peso a `fc-match` y acepta `.ttc`/`.otc`, límites de la UI = servidor y `PIECES` = `SYSTEM_FILES` con test (`7b3b1a6`). Sin probar con fuente real (equipo de la persona): el peso en `fc-match` y una `.ttc` renderizada. Fuera: `trace` `min_island`; `brand_force_square` sobra (mismo texto que `brand_force`).

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
