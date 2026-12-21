<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/grun-gpu` (sale de `claude/fm-i`, `dda42efa`). Su PR va a `v/0.13.0` (creada desde `main` `72f91959`). Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.13.1 = barrido GR.4 (`docs/plan/fm.md`), elegida por la persona (Q-69, 2026-12-18). `v/0.13.1` creada desde `main` `e85bc246`. 0.13.0 cerrada y anunciada (`gvsd announce`, N-2bzv3g, Q-70). |
| **Último punto estable** | `main` en `82e9360e` (PR #77, CI verde, fusión confirmada por la persona 2026-12-19), release `v0.13.1` (`releases.py check` al cerrar). |
| **Siguiente paso** | 2026-12-21: P-vmtr1n fusionado en `claude/status-json` (`d96d0ba1`); fase 1 contra `v/0.14.0` con 4 importantes, 1 medio y 2 leves, en arreglo por un subagente Opus en worktree (lectura de la cola sin candado ni recuperación en `/api/health`, `job.batch`, `model` nulo en espera, CHANGELOG, `docs/api.md`, prueba con la cola real). `v/0.14.0` subiéndose (check completo del pre-push). Pedidos 77-78 escritos en `worktree-agent-ad2c37783ac245fdf` (`d5340fe0`) pero sin encolar: falta fusionarlos en `claude/cola-2026-12-21` desde la carpeta principal y encolar (`docs/records/cola-portal-2026-12-21.md`). Instalador: Q-74..78 contestadas (a). Renombrar gimg → gvig: Q-79..83 contestadas (a): 0.15.0 = renombrar, 0.16.0 = instalador; el contrato nace como `gvig.status/1`. Arreglos de la fase 1 en `worktree-agent-a53834633bfb846e9` (`5b7e1864`), por fusionar tras cambiar el schema a `gvig.status/1`. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-9b9n0p (grun, puntos 1-3) entregada el 2026-12-18 con la versión 0.13.0 (`delivered`); el punto 4, opcional, fuera. P-fary9y (GV-15) entregada el 2026-12-17. Aceptadas por la persona el 2026-12-21 (Q-71, Q-72): P-vmtr1n (estado JSON, va en 0.14.0) y P-g9ab36 (filas 77-78 del Portal, a la cola). FC: `docs/plan/fc.md`. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-18 — 0.13.0, rama claude/grun-gpu (2026-12-17/18): GR.1-GR.3, espera por Ollama, FM.K, FM.L, FM.M, README y CHANGELOG; fase 1 contra v/0.13.0 con 1 grave arreglado (sonda de versions_in_use ante un FIFO, 456b9af4) y 3 leves a pending.md; PR #74 con CI verde, fusionado en v/0.13.0 (7f363cd8) con confirmación de la persona.
2. 2026-12-17 — 0.12.2 (PR #72 → `v/0.12.2` → PR #73, `main` `72f91959`): leves del instalador (FM.I, FM.J) y Discord en los README; etiqueta y release `v0.12.2`. Retro: `docs/records/retro-2026-12-17-v-0.12.2.md`.
3. 2026-12-14 — cola nocturna de imágenes (#2054, #2062-#2069): generada, aprobada por la persona y entregada por gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87 en delivered, sobre 7f380ef5); candidatas en entregas/, notas en docs/records/nota-marca-autoaprobacion.md; OG Tarkor oro = recolor (q2054 sacó 7)
4. 2026-12-13 — 0.11.0 Bandeja (pasos 1-5) fusionada en v/0.11.0 con PR #60; retro de 0.11.0 aprobada el 2026-12-13 (FM.T)
5. 2026-12-08 — gw-0.10.2 (PR #37 → `v/0.10.2` → PR #38, `main` `518b554`): flujo Galivelop-workflow a 0.10.2; retro `docs/records/retro-2026-12-08-gw-0.10.2.md`; ramas de versión en `docs/ramas-version.md`. Fusionado en `claude/mock-nota` y `v/0.9.1` el 2026-12-08. GVSDealer activado en `claude/mock-nota` (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`; Buzón leído en local, vacío): llega a `main` con `v/0.9.1`. Mismo día: revisados `docs/proposals/` y `pending.md` contra cada repo destino y enviados por gvsd 23 mensajes (5 al flujo, 3 al Portal, 4 hojas de marca, 4 a World-Maker-Fantasy, 1 al Instalador, 7 avisos a la familia nueva); ids y lo no enviado (toVeriAI) en `pending.md`, «Mensajes gvsd».

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
