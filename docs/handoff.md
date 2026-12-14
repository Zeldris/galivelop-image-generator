<!-- galivelop-workflow v0.10.2 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/cola-2026-12-14` (de `claude/fm-t`; FM.T está subida en `claude/fm-t`, falta su fase 2, 3 y PR). **Noche del 2026-12-14, por orden de la persona («generar todo»):** un subagente Fable monta y encola la cola de imágenes (P-gqhy1q fila 74 OG Tarkor oro; P-1ksw3b filas 75-76 Marketplace; P-mvhw87 OG y portada de Inicio corporativa), registro en `docs/records/cola-nocturna-2026-12-14.md`; después la sesión arranca el servicio con `systemd-inhibit` y la cola, y corre `docs/records/acabado-cola-2026-12-14.py`. Deck con batería (76 %) al irse la persona. P-1ksw3b y P-mvhw87 siguen «vistas» en gvsd: aceptarlas o no es de la persona (Q-55, Q-56; Q-57 cerrar P-b55kqz). **Resultado de la cola (terminada, #2054-#2069, sin pendientes):** nada llegó a 9, así que nada se autoaprobó; candidatas para la persona en `entregas/` (notas en `docs/records/nota-marca-autoaprobacion.md`): OG Inicio q2064 (8,5, `entregas/galivelop/og-inicio-a.png`), portada Inicio q2068 (8,5, `portada-inicio-c.webp`), tarjeta Marketplace q2069 (8,5, `galivelop-marketplace/76-tarjeta-marketplace-c.png`; dos rondas sin 9), OG Tarkor oro: q2054 sacó 7 y la candidata es el recolor determinista `entregas/tarkor/74-og-tarkor-oro-recolor.png` (retoque, se presenta). Icono GVMK 75 en `entregas/galivelop-marketplace/`. Nada entregado por gvsd (P-gqhy1q, P-1ksw3b y P-mvhw87 siguen abiertas: entregar tras elegir y subir). Servicio gimg (pid 1092227) e inhibidor (pid 1092131) de esta noche: parados al cerrar. Presupuesto de compactaciones: 1. |
| **Fase / tarea** | 0.10.0 «Taller, recursos y entrega»: pasos 1-5 en `v/0.10.0` (PR #44-#48), paso 6a (escribir la hoja de marca: `gimg/sheetedit.py`, `gimg brand edit|undo`, `POST …/brand/sheet` y `…/sheet/undo`) en `v/0.10.0` con el PR #49 y CI verde (fusión confirmada por la persona, 2026-12-11). Paso 6b (recursos: `gimg/resources.py`, `gimg brand resources`, `gimg brand ref add|remove|inherit`, `GET …/brand/resources`, `…/resources/image`, `POST …/brand/resources/references`, que comprueba la ruta y aplica Q-47) en `v/0.10.0` con el PR #50 y CI verde (fusión confirmada por la persona, 2026-12-11); 3 leves de su revisión en `pending.md`. Queda 6c (interfaz). Plan: `docs/plan/fm.md`, «0.10.0 en pasos». |
| **Último punto estable** | `v/0.10.0` con el PR #51 (`7b880ad7`, paso 6c, CI verde, fusión confirmada por la persona 2026-12-11); `main` en `6d1a2c45` (PR #43), release `v0.9.1`. |
| **Siguiente paso** | 0.11.0 en `main` (PR #62), release `v0.11.0` hecha, CI verde. Siguiente: FM.T (barrido de `tray.py` y `agent todo`, en `docs/plan/fm.md`), después 0.12.0 Instalador. Pendiente de la persona: probar en el navegador del Deck Bandeja, recursos y hoja; desconectar conectores; `gvsd announce 0.10.0` y `0.11.0`. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-veb0hz cerrada (2026-12-10). Aceptadas abiertas: P-gqhy1q (fila 73 hecha; la 74, OG en oro, usa GPU), P-v6t8a8, P-9b9n0p, Q-38 b, P-5p8wmc (aceptada 2026-12-11: `galivelop-product.json` para el marketplace, va en la release de 0.10.0). P-wr20vm entregada (`25f494c`, 2026-12-10). La nota de `gimg grade` no mide bien «cumplir la marca» (`docs/records/piloto-medidas-marca.md`): tarea FC (`docs/plan/fc.md`). Orden aprobado por la persona (2026-12-10): 0.9.1, 0.10.0, FC.1-FC.3 (versión propia), 0.11.0, ronda sobre lo generado y generar solo lo que falte; 0.12.0 y F5-F7 después. Cola del motor en pausa, sin encolar. |
| **Tarea en curso · `portal-marca`** | Fusionada en `hojas-repos`; sus imágenes del Portal están completas en `piloto/portal-marca/portal-web-final/portal/` (LEEME; raíz = aprobado, `svg/`, `aprobadas/`, `pendiente/`, `descartes/`). Historia de rondas, intentos aprobados y reglas en «Hecho». Falta: la sesión del Portal aplica `docs/proposals/portal/entrega-marca-2026-11-12.md`. Siguiente: nada aquí; seguir por la fila de `hojas-repos`. |
| **Tarea en curso · `hojas-repos`** | Nota ≥ 9 se autoaprueba; un intento por pedido. **Cola del motor en pausa**: banco #1984-1986 (P3 gw-opt-ai) y 20 mapas de Tarkor. En `tarkor-final/pendiente/` para la persona: trampa q1653, gema q1836 y antiguas; UX-41 metal, piedra y piel a rediseñar. 2026-12-05: fusionadas `main` (0.10.1) y la cola del Portal del 12-04 (9 piezas sin encolar, `cola-portal-2026-12-04.md`). Pedidos 60, 38, 39, 57, 58, 63 encolados (#1987-1994) y primeros de la cola, en pausa; GVT y GVA (de Artifacts) aprobados; ADE lleva GVADE en dos líneas (62c, aprobado). 12-06: `/gvig-portal` cerrada: elegidas 64 (q2004), 49 (q2006), 51 (q2003) y 38 (q1995); 39 = recorte de q1995. Todo entregado. Siguiente: el Portal copia lo entregado; luego fase 2 de nota-090. |

Aquí `logRows` está apagado en `.claude/gw.json`: las filas se editan a mano (`handoff.py set-row` no escribe) y no
hace falta `GW_SHARED_LOG`. Aun así, cada rama toca solo su fila salvo al cerrar o fusionar otra.

## Para la próxima publicación

—

## Hecho (5 últimas)

1. 2026-12-13 — 0.11.0 Bandeja (pasos 1-5) fusionada en v/0.11.0 con PR #60; retro de 0.11.0 aprobada el 2026-12-13 (FM.T)
2. 2026-12-08 — gw-0.10.2 (PR #37 → `v/0.10.2` → PR #38, `main` `518b554`): flujo Galivelop-workflow a 0.10.2; retro `docs/records/retro-2026-12-08-gw-0.10.2.md`; ramas de versión en `docs/ramas-version.md`. Fusionado en `claude/mock-nota` y `v/0.9.1` el 2026-12-08. GVSDealer activado en `claude/mock-nota` (`gvsd.enabled`, skills `gvsd-send` y `gvsd-inbox`; Buzón leído en local, vacío): llega a `main` con `v/0.9.1`. Mismo día: revisados `docs/proposals/` y `pending.md` contra cada repo destino y enviados por gvsd 23 mensajes (5 al flujo, 3 al Portal, 4 hojas de marca, 4 a World-Maker-Fantasy, 1 al Instalador, 7 avisos a la familia nueva); ids y lo no enviado (toVeriAI) en `pending.md`, «Mensajes gvsd».
3. 2026-12-06 — nota-090 (PR #34 → `v/0.9.0` → PR #35, `main` `98b9059`): 0.9.0 «Nota y descarte» (`gimg grade`, nota de cada intento de marca, descartes recuperables, propuesta y descarte automático, interfaz de la nota); etiqueta `v0.9.0`. Retro: `docs/records/retro-2026-12-06-nota-090.md`; gw-opt-tokens Q-21..Q-24; ramas de versión `v/X.Y.Z` (Q-25..Q-28). Arreglado el test intermitente `test_vote_note_and_undo_vote`.
4. 2026-12-05 — fix-0.8.1 (PR #33, `main` `128a6a8`): 0.8.1 con los leves de 0.8.0 y el código de `hojas-repos`; etiqueta `v0.8.1`; README.en completado (`brand fit`, `overlay`, `rose`, `--ink-only`). CI en verde. Retro: `docs/records/retro-2026-12-05-fix-0.8.1.md`. Pendiente: instalador (0.12.0, con Freya) y cola de imágenes en pausa.
5. 2026-12-01 — nota-090 paso 4: `orders.set_state`/`_relocate` mueven `image`/`raw` entre `attempts/` y `discarded/` (`discardedAt`); `discard_proposal`/`discard_proposed` + rutas `GET/POST .../discard-proposal` (apagado hasta `brand.gradeCalibrated`, umbral `brand.discardBelow` 7); `failures.fail_on_score` (nota < 5, una vez por tanda, `scoreFailed`); lectura de imagen/medida tolera el movimiento (`orders._where`, reintento en `attempt_measure`); `tests/test_discard.py`; la UI de pruebas parchea `_grade_attempt`.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done` y `python3 -m unittest discover -s tests -t .`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
