<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `v/0.15.0` (pasos 1-4 fusionados). Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.15.0 = renombrar `gimg` a `gvig` con el barrido GR.5 dentro; 0.16.0 instalador gráfico en Freya, la última estable; después, en su propia versión, la interfaz nativa en Freya (P-q86f7j, Q-94 a). Ambas en `docs/plan/fm.md`. |
| **Último punto estable** | `main` en `26a77166` (PR #79, CI verde, fusión confirmada por la persona 2026-12-21), etiqueta y release `v0.14.0` (`releases.py check` en verde), versión anunciada por gvsd (N-erp1ht). |
| **Siguiente paso** | 0.15.0, pasos 1-6 en `docs/plan/fm.md`: 1-4 fusionados en `v/0.15.0` (PR #80-#83) y, además, P-sr1f68 (PR #84, 2026-12-23, CI verde). Paso 5 hecho en la Deck el 2026-12-23 (el agente, a petición de la persona); PR #86 fusionado (CI verde). Rama nueva: `claude/cierre-0.15.0`. P-4khz0p (tres bocetos para otro repo, aceptada por la persona el 2026-12-23) hecha y entregada por el hilo de gvsd: #2128-2130, sin publicar, en `piloto/gvv9-miniaturas/` (ignorado por git). Con ella queda probado generar con la 0.15.0. **Paso 6 en curso** en esta rama: fase 1 cubierta por los PR de trabajo, versión subida a 0.15.0, retro aprobada y aplicada (Q-95 a Q-101). **PR a `main`, fusión con el CI en verde y release v0.15.0 confirmados por la persona el 2026-12-23 (Q-102).** Falta: PR a `main`, etiqueta y release, y avisos de gvsd a Portal, grun y GVTerm. Leves de los pasos 4 y 5, en pendientes. Después: `/gw-update` a la 0.11.0 y 0.16.0 instalador. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-9b9n0p (grun, puntos 1-3) entregada el 2026-12-18 con la versión 0.13.0 (`delivered`); el punto 4, opcional, fuera. P-fary9y (GV-15) entregada el 2026-12-17. Aceptadas por la persona el 2026-12-21 (Q-71, Q-72): P-vmtr1n (estado JSON) entregada con 0.14.0 el 2026-12-21 (`delivered`) y P-g9ab36 (filas 77-78 del Portal, a la cola); P-q86f7j (ventana Freya) aceptada el 2026-12-21 (Q-89), para después de la 0.16.0 (Q-94). FC: `docs/plan/fc.md`. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `claude/cola-2026-12-23`** | Cola del 2026-12-23 **terminada y entregada** (`docs/records/cola-2026-12-23.md`): P-e29cfc, P-g9ab36, P-7ye3qe y P-t4cpdy. Cola de imágenes vacía. P-sr1f68 (skill de vídeo y `docs/marca.md`) entregada y fusionada (PR #84); falta traer del Portal el SVG del monograma. P-d4wrx4 (gmod) aceptada para después de la 0.16.0 y contestada. Rama fusionada en `v/0.15.0` por PR (2026-12-23); el paso 5 de la 0.15.0 está hecho. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-21 — Peticiones P-vmtr1n y P-g9ab36 aceptadas (Q-71..73); plan de 0.14.0 (estado JSON), 0.15.0 (renombrar a gvig, Q-79..83) y 0.16.0 (instalador gráfico como GVTerm, Q-74..78) en docs/plan/fm.md; gvig.status/1 con los 7 hallazgos de la fase 1 arreglados, fusionado en claude/status-json.
2. 2026-12-18 — 0.13.0, rama claude/grun-gpu (2026-12-17/18): GR.1-GR.3, espera por Ollama, FM.K, FM.L, FM.M, README y CHANGELOG; fase 1 contra v/0.13.0 con 1 grave arreglado (sonda de versions_in_use ante un FIFO, 456b9af4) y 3 leves a pending.md; PR #74 con CI verde, fusionado en v/0.13.0 (7f363cd8) con confirmación de la persona.
3. 2026-12-17 — 0.12.2 (PR #72 → `v/0.12.2` → PR #73, `main` `72f91959`): leves del instalador (FM.I, FM.J) y Discord en los README; etiqueta y release `v0.12.2`. Retro: `docs/records/retro-2026-12-17-v-0.12.2.md`.
4. 2026-12-14 — cola nocturna de imágenes (#2054, #2062-#2069): generada, aprobada por la persona y entregada por gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87 en delivered, sobre 7f380ef5); candidatas en entregas/, notas en docs/records/nota-marca-autoaprobacion.md; OG Tarkor oro = recolor (q2054 sacó 7)
5. 2026-12-13 — 0.11.0 Bandeja (pasos 1-5) fusionada en v/0.11.0 con PR #60; retro de 0.11.0 aprobada el 2026-12-13 (FM.T)

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
