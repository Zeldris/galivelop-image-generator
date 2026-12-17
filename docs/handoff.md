<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `v/0.12.2` (cierre; `claude/fm-i` ya está dentro); su PR va a `main`. Presupuesto de compactaciones: 1. |
| **Fase / tarea** | Cierre de 0.12.2 (leves del instalador FM.I y FM.J, Discord en los README). Plan: `docs/plan/fm.md`. |
| **Último punto estable** | `main` en `7090b414`, release `v0.12.1` (2026-12-16); `v/0.12.2` en `5926e11f` (PR #72, CI verde). |
| **Siguiente paso** | **0.12.2 en curso:** fase 2 aprobada y aplicada (retro `docs/records/retro-2026-12-17-v-0.12.2.md`), versión subida a 0.12.2 en `v/0.12.2`. Falta, en orden: check completo, `reviewed.sh`, PR `v/0.12.2` → `main`, fusión **con la confirmación de la persona**, etiqueta y release `v0.12.2` y `gvsd deliver P-s27yf8 --version v0.12.2`. Después, FM.K y FM.L (`docs/plan/fm.md`) y, propuesto y sin confirmar, 0.13.0 con grun (P-9b9n0p). |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | Abiertas: P-s27yf8 (Discord en el README: se entrega con la release de 0.12.2), P-fary9y (5 OG entregadas, espera `gvsd accept` de la persona), P-9b9n0p (grun, propuesta para 0.13.0). FC: `docs/plan/fc.md`. Cola del motor en pausa, sin encolar. |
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
