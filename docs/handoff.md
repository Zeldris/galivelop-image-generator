<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/cola-2026-12-14` (de `claude/fm-t`): cola de imágenes del 2026-12-14, entregada (ver «Hecho»). FM.T: PR #63 fusionado en `v/0.11.1`; falta cerrar la versión (retro, `reviewed.sh`, PR a `main`). Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.10.0 «Taller, recursos y entrega»: pasos 1-5 en `v/0.10.0` (PR #44-#48), paso 6a (escribir la hoja de marca: `gimg/sheetedit.py`, `gimg brand edit|undo`, `POST …/brand/sheet` y `…/sheet/undo`) en `v/0.10.0` con el PR #49 y CI verde (fusión confirmada por la persona, 2026-12-11). Paso 6b (recursos: `gimg/resources.py`, `gimg brand resources`, `gimg brand ref add|remove|inherit`, `GET …/brand/resources`, `…/resources/image`, `POST …/brand/resources/references`, que comprueba la ruta y aplica Q-47) en `v/0.10.0` con el PR #50 y CI verde (fusión confirmada por la persona, 2026-12-11); 3 leves de su revisión en `pending.md`. Queda 6c (interfaz). Plan: `docs/plan/fm.md`, «0.10.0 en pasos». |
| **Último punto estable** | `v/0.10.0` con el PR #51 (`7b880ad7`, paso 6c, CI verde, fusión confirmada por la persona 2026-12-11); `main` en `6d1a2c45` (PR #43), release `v0.9.1`. |
| **Siguiente paso** | 0.12.1 publicada (2026-12-16, PR #71, release `v0.12.1`). Barrido de leves de `appinstall.py` hecho; fase 1 de `claude/fm-i` sin hallazgos y check completo en verde (2026-12-16, árbol `1407f5b`; 4 observaciones en `pending.md`, la de `--purge` sin aviso de servicio la más relevante). Fase 2 hecha y decidida (`retro-2026-12-16-fm-i.md`). FM.J hecha (2026-12-16, `2e6b0973`: leves a-g de `appinstall.py` con test rojo sin arreglo; h cerrado como no reproducido, i se queda: `_prune` conserva una versión); sus 7 tests y los de CLI/servidor en verde, check completo sin correr. Falta: revisión de ese diff, fase 3 (`reviewed.sh`) con el PR de la versión siguiente. P-s27yf8 aceptada (Discord en el README, va con esa versión). **GV-15:** 5 OG entregadas por `gvsd deliver P-fary9y`; P-fary9y sin aceptar (`gvsd accept` lo hace la persona); P-s27yf8 (Discord en el README) espera su decisión. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-veb0hz cerrada (2026-12-10). Aceptadas abiertas: P-gqhy1q (fila 73 hecha; la 74, OG en oro, usa GPU), P-v6t8a8, P-9b9n0p, Q-38 b, P-5p8wmc (aceptada 2026-12-11: `galivelop-product.json` para el marketplace, va en la release de 0.10.0). P-wr20vm entregada (`25f494c`, 2026-12-10). La nota de `gimg grade` no mide bien «cumplir la marca» (`docs/records/piloto-medidas-marca.md`): tarea FC (`docs/plan/fc.md`). Orden aprobado por la persona (2026-12-10): 0.9.1, 0.10.0, FC.1-FC.3 (versión propia), 0.11.0, ronda sobre lo generado y generar solo lo que falte; 0.12.0 y F5-F7 después. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-14 — cola nocturna de imágenes (#2054, #2062-#2069): generada, aprobada por la persona y entregada por gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87 en delivered, sobre 7f380ef5); candidatas en entregas/, notas en docs/records/nota-marca-autoaprobacion.md; OG Tarkor oro = recolor (q2054 sacó 7)
2. 2026-12-13 — 0.11.0 Bandeja (pasos 1-5) fusionada en v/0.11.0 con PR #60; retro de 0.11.0 aprobada el 2026-12-13 (FM.T)
3. 2026-12-08 — gw-0.10.2 (PR #37 → `v/0.10.2` → PR #38, `main` `518b554`): flujo Galivelop-workflow a 0.10.2; retro `docs/records/retro-2026-12-08-gw-0.10.2.md`; ramas de versión en `docs/ramas-version.md`. Fusionado en `claude/mock-nota` y `v/0.9.1` el 2026-12-08. GVSDealer activado en `claude/mock-nota` (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`; Buzón leído en local, vacío): llega a `main` con `v/0.9.1`. Mismo día: revisados `docs/proposals/` y `pending.md` contra cada repo destino y enviados por gvsd 23 mensajes (5 al flujo, 3 al Portal, 4 hojas de marca, 4 a World-Maker-Fantasy, 1 al Instalador, 7 avisos a la familia nueva); ids y lo no enviado (toVeriAI) en `pending.md`, «Mensajes gvsd».
4. 2026-12-06 — nota-090 (PR #34 → `v/0.9.0` → PR #35, `main` `98b9059`): 0.9.0 «Nota y descarte» (`gimg grade`, nota de cada intento de marca, descartes recuperables, propuesta y descarte automático, interfaz de la nota); etiqueta `v0.9.0`. Retro: `docs/records/retro-2026-12-06-nota-090.md`; gw-opt-tokens Q-21..Q-24; ramas de versión `v/X.Y.Z` (Q-25..Q-28). Arreglado el test intermitente `test_vote_note_and_undo_vote`.
5. 2026-12-05 — fix-0.8.1 (PR #33, `main` `128a6a8`): 0.8.1 con los leves de 0.8.0 y el código de `hojas-repos`; etiqueta `v0.8.1`; README.en completado (`brand fit`, `overlay`, `rose`, `--ink-only`). CI en verde. Retro: `docs/records/retro-2026-12-05-fix-0.8.1.md`. Pendiente: instalador (0.12.0, con Freya) y cola de imágenes en pausa.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
