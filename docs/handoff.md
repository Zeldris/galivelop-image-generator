<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/post-0.15.0`, desde `main` en `44795685`: solo documentos tras publicar. Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.15.0 fusionada en `main`. Después: `/gw-update` a la 0.11.0, 0.15.1 (copia nueva de gvrun), 0.16.0 instalador gráfico en Freya, la última estable, y luego la interfaz nativa en Freya (P-q86f7j, Q-94 a). Todo en `docs/plan/fm.md`. |
| **Último punto estable** | `main` en `44795685` (PR #87, CI verde, fusión confirmada por la persona 2026-12-23, Q-102 y Q-106), etiqueta y release `v0.15.0` publicadas (`releases.py check` en verde), con el fallo de `resources.json` en sus notas. |
| **Siguiente paso** | 1) `/gw-update` a la 0.11.0 en `claude/gw-update-0.11.0` (Q-110 a): fase 1 hecha; retro escrita y presentada (`docs/records/retro-2026-12-24-gw-0.11.0.md`), espera la decisión de la persona (Q-111 a Q-116). Después: aplicar lo aprobado, revisar ese código, check completo, `reviewed.sh` y el PR a `main`. Mientras corre un push, ningún commit en la rama. `commit-message.py` lleva un cambio propio (`0416d23f`): reponerlo en cada actualización. 2) 0.15.1, sin prisa: espera la etiqueta `v0.11.0` de galivelop-runtime (P-91a8zn, aceptada; A-rkc2g8). 3) 0.16.0 instalador gráfico. `resources.json` ya vale en la Deck. **P-wf1y7h** (GVV-9): devuelta el 2026-12-24 solo por las dos capturas (las 8 láminas, aceptadas: no tocarlas); rehechas con el faro de la toma-2 a 512 y comprobadas con `piloto/gvv9-laminas/programa/comprueba.py`; se entrega otra vez con este commit y espera el cierre del Origen. Nada al repo público. Esta rama (solo documentos) entra en `main` con el siguiente PR. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-9b9n0p (grun, puntos 1-3) entregada el 2026-12-18 con la versión 0.13.0 (`delivered`); el punto 4, opcional, fuera. P-fary9y (GV-15) entregada el 2026-12-17. Aceptadas por la persona el 2026-12-21 (Q-71, Q-72): P-vmtr1n (estado JSON) entregada con 0.14.0 el 2026-12-21 (`delivered`) y P-g9ab36 (filas 77-78 del Portal, a la cola); P-q86f7j (ventana Freya) aceptada el 2026-12-21 (Q-89), para después de la 0.16.0 (Q-94). FC: `docs/plan/fc.md`. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `claude/cola-2026-12-23`** | Cola del 2026-12-23 **terminada y entregada** (`docs/records/cola-2026-12-23.md`): P-e29cfc, P-g9ab36, P-7ye3qe y P-t4cpdy. Cola de imágenes vacía. P-sr1f68 (skill de vídeo y `docs/marca.md`) entregada y fusionada (PR #84); falta traer del Portal el SVG del monograma. P-d4wrx4 (gmod) aceptada para después de la 0.16.0 y contestada. Rama fusionada en `v/0.15.0` por PR (2026-12-23); el paso 5 de la 0.15.0 está hecho. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-23 — 0.15.0 publicada (PR #87, release v0.15.0); avisos del cambio de nombre a Portal (A-e9sngs), runtime (A-y4yj4w) y terminal (A-eth2jy); P-kv6m4d entregada
2. 2026-12-21 — Peticiones P-vmtr1n y P-g9ab36 aceptadas (Q-71..73); plan de 0.14.0 (estado JSON), 0.15.0 (renombrar a gvig, Q-79..83) y 0.16.0 (instalador gráfico como GVTerm, Q-74..78) en docs/plan/fm.md; gvig.status/1 con los 7 hallazgos de la fase 1 arreglados, fusionado en claude/status-json.
3. 2026-12-18 — 0.13.0, rama claude/grun-gpu (2026-12-17/18): GR.1-GR.3, espera por Ollama, FM.K, FM.L, FM.M, README y CHANGELOG; fase 1 contra v/0.13.0 con 1 grave arreglado (sonda de versions_in_use ante un FIFO, 456b9af4) y 3 leves a pending.md; PR #74 con CI verde, fusionado en v/0.13.0 (7f363cd8) con confirmación de la persona.
4. 2026-12-17 — 0.12.2 (PR #72 → `v/0.12.2` → PR #73, `main` `72f91959`): leves del instalador (FM.I, FM.J) y Discord en los README; etiqueta y release `v0.12.2`. Retro: `docs/records/retro-2026-12-17-v-0.12.2.md`.
5. 2026-12-14 — cola nocturna de imágenes (#2054, #2062-#2069): generada, aprobada por la persona y entregada por gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87 en delivered, sobre 7f380ef5); candidatas en entregas/, notas en docs/records/nota-marca-autoaprobacion.md; OG Tarkor oro = recolor (q2054 sacó 7)

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
