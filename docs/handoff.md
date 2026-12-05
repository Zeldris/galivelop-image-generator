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
| **Tarea en curso · `gw-0.10.1`** | Flujo a 0.10.1 (2026-12-03). **PR #32 fusionado en `main`** (`4ecb2fd`, CI en verde, fusión confirmada por la persona). Retro `docs/records/retro-2026-12-03-gw-0.10.1.md` aprobada: P1 aplicada (`gw.local.json`; en la nube, `GW_LOCAL_JSON` en el entorno), P2 (conectores/MCP, `/context`) en manos de la persona, P3 al flujo. Siguiente: nada aquí. |
| **Tarea en curso · `gw-0.9.0`** | Flujo a 0.9.0 (2026-11-24): `apply.py --update`, `gw.json` a `schemaVersion` 2, `agentsSkillsDir: ".agents/skills"`, gancho PreToolUse nuevo; `AGENTS.md`, `CLAUDE.md` y `REVIEW.md` fusionados a mano. Retro `docs/records/retro-2026-11-24-gw-0.9.0.md` aprobada. **PR #28 fusionado en `main`** (`7c2f412`, CI en verde). Detalle en «Hecho». Siguiente: nada aquí. |
| **Tarea en curso · `gw-0.8.2`** | Flujo a 0.8.2 (2026-11-22): `apply.py --update` (111 archivos del flujo), `AGENTS.md` y `REVIEW.md` fusionados a mano; `apply.py --check` en 0 y `doctor.py` sin FAIL (aviso: `workflowClone`, P1). Fase 1 hecha (0 hallazgos). Fase 2: `gw-opt-tokens` sin propuestas nuevas; retro `docs/records/retro-2026-11-22-gw-0.8.2.md` aprobada (P1-P4; P1-P2 al flujo, P4 aplicada). **Próxima actualización del flujo (P3):** la rama sale de `main` y se le fusiona la de la anterior si tiene commits de bitácora fuera de `main` (`recover.py --state`). Fase 3 hecha (marca `78f9eb0`). **PR #27 fusionado en `main`** (`8c0a4b9`, 2026-11-22, CI en verde, fusión confirmada por la persona). Siguiente: nada aquí. |
| **Tarea en curso · `gw-0.8.1`** | Flujo a 0.8.1 (2026-11-19): `apply.py --update` aplicado, `AGENTS.md`/`CLAUDE.md` fusionados, `REVIEW.md` con ancla, «Invariantes» y «Navegadores», «Pendiente» movido a `docs/records/pending.md` (`pendingFile`), `legacyNames: false` (las citas viejas son de piezas fechadas o de otros repos), `whole-read.py` ya una sola vez. Fase 1 hecha (0 hallazgos; solo `gw.json`, `settings.json`, `check.yml` eran código); CI en verde en `662d7c0`; `gw-opt-tokens` presentada y aprobada (P1-P3, al flujo); retro `docs/records/retro-2026-11-19-gw-0.8.1.md` aprobada (P1-P5). **PR #26 fusionado en `main`** (`f025f40`, 2026-11-19, CI en verde). Queda: worktree `agent-ae25df5d0ca1f6b46` (solo 4 líneas borradas del registro; borrar con `--force` si la persona lo pide). Siguiente: nada aquí. |
| **Tarea en curso · `hoja-datos`** | **PR #25 fusionado en `main`** (`61ce509`, 2026-11-18, CI en verde): versión 0.7.0 «Hoja como datos». Leves abiertos en `docs/records/revision-hoja-datos-paso{1..5}.md` (barrido B de `brandsheet.py` para 0.8, en `docs/plan/fm.md`). Releases v0.7.0 y v0.8.0 publicadas el 2026-11-27. |
| **Tarea en curso · `fix-0.4.1`** | Terminada (PR #5, v0.4.1). |
| **Tarea en curso · `ccr-85e9d14e-zt7p8b`** | `main` fusionada el 2026-11-24. **0.8.0 «Pieza de marca» fusionada en `main`** por el PR #29 (`bc27219`, 2026-11-26, CI en verde, recorrido con mando en la Deck hecho por la persona, retro P1-P4 aprobada; informes `docs/records/revision-fm-080-*.md`, leves en `pending.md`). Decidido: «una tanda más» una vez por ciclo; formulario encima del retoque; «Pedir rediseño a la bandeja» a 0.9.0/F6; barrido de `troubleshoot.js` (5 leves) en `fm.md` para 0.9.0. Pedidos 34-36 del Portal sin generar (no hay cola de gimg en la nube). Siguiente: 0.9.0 según `docs/plan/fm.md`; publicar la release v0.8.0 si la persona lo pide. |
| **Tarea en curso · `claude/docs-0.8`** | README (es/en), `docs/api.md` (es/en) y `docs/plan.md` al día con 0.7.0 y 0.8.0. Fase 1 en la sesión (solo contenido, 0 hallazgos). En local fallan 5 tests (`test_measure`, `test_server_brand`) también sobre `main` limpio (fuente Cinzel local ilegible); lo comprueba el CI del PR. Sin cambiar: `docs/plan/fm.md` aún dice «Borrador», `AGENTS.md` dice D1-D26. Retro `docs/records/retro-2026-11-27-docs-080.md` decidida (P1 aplicada; P2 y P3 a `pending.md`; sin `gw-opt-tokens`). La persona confirmó el 2026-11-27 abrir el PR y fusionarlo con el CI en verde; para que el gancho leyera el flujo 0.9.0, la carpeta principal pasó temporalmente a `origin/main`. Siguiente: nada aquí tras la fusión. |
| **Tarea en curso · `claude/marca-r9`** | Terminada (PR #6). Queda, en otra tarea: medir una ronda plana y `og`/`social` con el lockup nuevo (y quitar la copia congelada y `REDRAWN_COPY_SHA256`). |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Siguiente: Q-5 a Q-8, escribir pedidos; luego `gimg queue resume` con el servicio vivo y medir el banco contra `base-2026-11-11`. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-11-30 — Portal cerrado (todas sus peticiones, también 34 og y 36 icono de Evaluator; 35 = q1756). gw-opt-ai del 30-11: P1-P4 aprobadas (Q-1 a Q-4); P4 (tope FLUX por Mpx·paso) en las notas; P2 (telemetría de GPU) fusionada; test_progress ya no duplica WorkerTests (desbloquea el pre-push).
2. 2026-11-29 — hojas-repos 2026-11-28: main 0.8.0 fusionada; acentos de los 7 repos nuevos aprobados por la persona; hojas como datos de tarkor, toveriai y evaluator; suite arreglada (test_examples, test_ui_browser).
3. 2026-11-26 — gw-0.9.0 (2026-11-24, PR #28, main 7c2f412): flujo a 0.9.0 con apply.py --update, gw.json schemaVersion 2 (languages), agentsSkillsDir .agents/skills, gancho PreToolUse nuevo en settings.json; AGENTS/CLAUDE/REVIEW fusionados a mano; apply.py --check en 0, doctor sin FAIL, 1951 tests; fase 1 con 0 hallazgos (gw.json, settings.json, check.yml); gw-opt-tokens sin propuestas; retro retro-2026-11-24-gw-0.9.0.md aprobada (P1-P4, al flujo); marca 67d542c
4. 2026-11-26 — ccr-85e9d14e-zt7p8b: PRs #23 y #24 fusionados; luego leves de brand.py (72bdd72) y de la fase 1 del 2026-11-17 (04f029e).
5. 2026-11-18 — hojas-repos (17-18-11): Historia en «Hecho». 31f: composición FLUX q1425-1428 encolada; img2img (Z-Image, fuerza 0,5/0,6) en `docs/records/troubleshooting-hojas-repos.md`. Pendiente: ux41-14 q1370 en `piloto/tarkor-final/pendiente/`. **Cola reanudada (17-11, 23:53 UTC)** con servicio en el equipo (`flatpak-spawn --host … serve --idle-min 0 --detach`, permiso de la persona para que corra entera); q1425-1432 a `top`. 24c → 24d: composición FLUX `marca/24d-og-tarkor-flux` (q1429-1432, prompts de `fable`; etapa 2 Z-Image img2img 0,5/0,6 con el prompt del pedido en troubleshooting). 31f: elegida q1425 (cinco discos, cuerda dentro; el visto sale barra) → img2img `marca/31g-portada-workflow-img2img-50/-60` (q1433-1436). 24d: elegida q1430 (medias lunas en punta, una cuenta; FLUX los hace gruesos) → img2img `marca/24e-og-tarkor-img2img-50/-60` (q1437-1440). 31g → q1433 y 24e → q1438 en `pendiente/` de `galivelop-workflow/` y `tarkor/` (mar sin grabado; ver troubleshooting). **Cola acabada (18-11, 05:30 UTC)**: 117 hechas sin fallos (87 ux41 y 4 instalador de Tarkor, 26 de marca del Portal: 23b, 24-og-developer, 25b, 25e…); las 48 `failed` del 17-11 ya tenían repetición. Servicio del equipo sigue vivo (`--idle-min 0`). **Aprobadas por la persona (18-11):** 31 portada workflow q1433 → `galivelop-workflow/31-portada-workflow.png`; 24 og Tarkor q1438 → `tarkor/24-og-tarkor.png` (anillo q932 a `aprobadas/`, q1414 a `descartes/`). **Rondas juzgadas (18-11, con hojas):** Portal: GVE 23 q1346, 25b q1348, 25e q1350 y 24 og Developer q1343 aprobados (decisión delegada) en `portal-web-final/`. Instalador: i3 q1338 aprobado; i4 rechazado tras dos rondas. ux41: 23 aprobados con SVG en `piloto/tarkor-final/`, 7 en `pendiente/` más 21 favicon y 22 gema (esperan que la persona decida el símbolo), 7 a `descartes/`. Lecciones y rediseños en `docs/records/troubleshooting-hojas-repos.md` («Cola de la noche»). Siguiente: la persona decide favicon y gema; pedidos de los rediseños (i4 chapa + rejilla CSS, categorías sin «percent», dado SVG, esquina por código).

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
