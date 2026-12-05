<!-- galivelop-workflow v0.10.1 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/fix-0.8.1` (desde `hojas-repos` `568fe71`): versión 0.8.1 |
| **Fase / tarea** | 0.8.1: leves de 0.8.0 y llevar a `main` el código de `hojas-repos` |
| **Último punto estable** | `main` en `bc27219` (PR #29, 0.8.0, 2026-11-26); releases v0.7.0 (`61ce509`) y v0.8.0 (`bc27219`) publicadas el 2026-11-27, workflows en verde |
| **Siguiente paso** | el de la fila `fix-0.8.1` |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Tarea en curso · `nota-090`** | 0.9.0 en 5 pasos: (1) barrido de 5 leves de `troubleshoot.js`/`brand-prompt.js` **hecho** (foco al cancelar, aviso sin «Algo falló:», singular `ui.ts.countOne`, `aria-live` a una región `status`, `rowLabel` con `clave @ perfil`); (2) investigación de la nota; (3) nota y desglose en el trabajador con parada a 9; (4) descartar mueve a `discarded/` y descarte propuesto; (5) `autoDiscard`, interfaz y cierre. **Pendiente de la máquina de la persona:** las aprobadas q311/q628/q635 y los descartes del Portal no están en el repo ni en ninguna rama; el paso 2 se ejecuta allí con un script que prepara la sesión (opción a), mientras tanto se construye la nota con el descarte propuesto apagado hasta calibrar. Siguiente: script de investigación y paso 3. |
| **Tarea en curso · `fix-0.8.1`** | 2026-12-05: leves de 0.8.0 hechos (backend 8, interfaz 7) y barrido de troubleshooting traído de `nota-090` (su paso 1 ya está en 0.8.1). Fase 1: revisión del bloque hecha, 3 arreglados (`fe76809`), resto en `pending.md`. Fase 2: medida y retro escritas (`docs/records/retro-2026-12-05-fix-0.8.1.md`), pendientes de la persona (incluye el repintado). Falta: aplicar lo aprobado, `releases.py bump 0.8.1`, fase 3 y PR. Instalador: 0.12.0 en `fm.md`, con Freya. Cola de imágenes en pausa. Presupuesto de compactaciones: 2. Siguiente: decisión de la persona sobre la retro. |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). Siguiente: `gimg queue resume` con el servicio vivo, medir el banco contra `base-2026-11-11` y revisar los intentos. |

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
