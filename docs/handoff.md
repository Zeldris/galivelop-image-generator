<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/grun-gpu` (sale de `claude/fm-i`, `dda42efa`). Su PR va a `v/0.13.0` (creada desde `main` `72f91959`). Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.13.0 completa, elegida por la persona el 2026-12-17: grun puntos 1-3 (P-9b9n0p; el 4, opcional, fuera), FM.K y FM.L. Plan: `docs/plan/fm.md`. |
| **Último punto estable** | `main` en `72f91959` (PR #73, CI verde, fusión confirmada por la persona 2026-12-17), release `v0.12.2` con sus cuatro archivos comprobados. |
| **Siguiente paso** | Contrato en `docs/plan/fm.md`, «0.13.0 en pasos». En la rama: GR.1, GR.2, GR.3, FM.K, FM.L, FM.M, README y CHANGELOG; revisión contra la petición hecha (puntos 1-3 cubiertos). Fusionada también la espera por Ollama (decisión de la persona del 2026-12-17) y `doctor` con el candado: `4dff7f80`, revisada, corregida y con el check completo en verde. **Fase 1 hecha** (2026-12-17, contra `origin/v/0.13.0`): 1 grave (sonda de `versions_in_use` en `gimg/appinstall.py` se cuelga con un FIFO y no ve un lock no escribible), arreglado y fusionado (`456b9af4`, check completo en verde); 3 leves a `pending.md`. `merge-branch.sh` falló 3 veces por `ledger.jsonl` sucio aunque se apartó justo antes: fusión a mano; para la retro. PR #74 a `v/0.13.0` con CI verde, fusionado con confirmación de la persona (2026-12-18, `7f363cd8`). Siguiente, tras un `/clear`: **fases 2 y 3** en el PR de `v/0.13.0` a `main` (`gw-opt-tokens`, `retro` presentada a la persona, `reviewed.sh`), con el `merge-branch.sh` fallido por el ledger como punto de la retro; luego release, README/docs revisados y `gvsd deliver P-9b9n0p`. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-fary9y (GV-15) entregada el 2026-12-17 (`delivered`). Abierta: P-9b9n0p (grun, en 0.13.0). FC: `docs/plan/fc.md`. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-17 — 0.12.2 (PR #72 → `v/0.12.2` → PR #73, `main` `72f91959`): leves del instalador (FM.I, FM.J) y Discord en los README; etiqueta y release `v0.12.2`. Retro: `docs/records/retro-2026-12-17-v-0.12.2.md`.
2. 2026-12-14 — cola nocturna de imágenes (#2054, #2062-#2069): generada, aprobada por la persona y entregada por gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87 en delivered, sobre 7f380ef5); candidatas en entregas/, notas en docs/records/nota-marca-autoaprobacion.md; OG Tarkor oro = recolor (q2054 sacó 7)
3. 2026-12-13 — 0.11.0 Bandeja (pasos 1-5) fusionada en v/0.11.0 con PR #60; retro de 0.11.0 aprobada el 2026-12-13 (FM.T)
4. 2026-12-08 — gw-0.10.2 (PR #37 → `v/0.10.2` → PR #38, `main` `518b554`): flujo Galivelop-workflow a 0.10.2; retro `docs/records/retro-2026-12-08-gw-0.10.2.md`; ramas de versión en `docs/ramas-version.md`. Fusionado en `claude/mock-nota` y `v/0.9.1` el 2026-12-08. GVSDealer activado en `claude/mock-nota` (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`; Buzón leído en local, vacío): llega a `main` con `v/0.9.1`. Mismo día: revisados `docs/proposals/` y `pending.md` contra cada repo destino y enviados por gvsd 23 mensajes (5 al flujo, 3 al Portal, 4 hojas de marca, 4 a World-Maker-Fantasy, 1 al Instalador, 7 avisos a la familia nueva); ids y lo no enviado (toVeriAI) en `pending.md`, «Mensajes gvsd».
5. 2026-12-06 — nota-090 (PR #34 → `v/0.9.0` → PR #35, `main` `98b9059`): 0.9.0 «Nota y descarte» (`gimg grade`, nota de cada intento de marca, descartes recuperables, propuesta y descarte automático, interfaz de la nota); etiqueta `v0.9.0`. Retro: `docs/records/retro-2026-12-06-nota-090.md`; gw-opt-tokens Q-21..Q-24; ramas de versión `v/X.Y.Z` (Q-25..Q-28). Arreglado el test intermitente `test_vote_note_and_undo_vote`.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
