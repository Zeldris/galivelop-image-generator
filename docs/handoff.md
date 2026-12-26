<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/gorhorn-p-dm34gg` (desde `v/0.16.0`); su PR va a `v/0.16.0`. Presupuesto de compactaciones: 1. |
| **Fase / tarea** | Flujo actualizado a la 0.11.0 en `main` (PR #88). Después: 0.15.1 (copia nueva de gvrun), 0.16.0 instalador gráfico en Freya, la última estable, y luego la interfaz nativa en Freya (P-q86f7j, Q-94 a). Todo en `docs/plan/fm.md`. |
| **Último punto estable** | `main` en `4317840c` (PR #88, CI verde, fusión confirmada por la persona el 2026-12-24). Última versión publicada: `v0.15.0` (`44795685`), con el fallo de `resources.json` en sus notas. |
| **Siguiente paso** | Paso 2 de la 0.16.0 fusionado en `v/0.16.0` (PR de `claude/0.16.0-nucleo`). Falta: 1) **Gorhorn** (P-dm34gg, antes del 29-12), fila de abajo; 2) **paso 3 (instalar y actualizar)**, rama nueva, `/clear` y `/model sonnet`; antes, leves 2, 4 y 7 del paso 2 en `pending.md`. `cargo test` a mano en cada paso (ni check ni CI hasta el 5); falta abrir la ventana del paso 1 (`GVIG_VENTANA=1`). 3) 0.15.1 cuando salga `v0.11.0` de galivelop-runtime (P-91a8zn). Espera a otro repo: P-qfgvzh; al actualizar el flujo, reponer `0416d23f`. Con `/tmp` sin cuota, `TMPDIR` en `/home` para el check. |
| **Check** | `bash -n` de los ganchos + `python3 -m unittest discover -s tests -t .` |
| **Buzón gvsd** | P-9b9n0p (grun, puntos 1-3) entregada el 2026-12-18 con la versión 0.13.0 (`delivered`); el punto 4, opcional, fuera. P-fary9y (GV-15) entregada el 2026-12-17. Aceptadas por la persona el 2026-12-21 (Q-71, Q-72): P-vmtr1n (estado JSON) entregada con 0.14.0 el 2026-12-21 (`delivered`) y P-g9ab36 (filas 77-78 del Portal, a la cola); P-q86f7j (ventana Freya) aceptada el 2026-12-21 (Q-89), para después de la 0.16.0 (Q-94). FC: `docs/plan/fc.md`. **Fable** autorizado cuando el trabajo lo requiera (la persona, 26-12); avisados por `gvsd` A-bdh570 (animación), A-d4458a (vídeo), A-y4hb96 (voz), A-qhzpb7 (música) y A-vjkz8w (social). |
| **Tarea en curso · peticiones 2026-12-24** | Aceptadas por la persona. **P-dm34gg** (Tarkor, vídeo): primero solo la ilustración 3, Gorhorn hoy, antes del **29-12**; las otras cinco (07-01) tras confirmar el aspecto en el hilo. Modelo, a criterio del agente; tres tandas sin 9, parar y contarlo. **P-9nygag** (taller y cola por capas, 20-01; banco de trabajo, 22-01): sin prisa, tras la 0.16.0. Detalle: `gvsd show <id>`. Gorhorn, en la fila de abajo. |
| **Gorhorn (P-dm34gg)** | **Ilustración 3 aprobada por la persona (26-12, 7-8/10, «la entregamos así»)** y dejada en `~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.{png,webp,md}`; se avisa en el hilo con `gvsd reply` (la Petición sigue abierta: no hay entregas parciales). Las otras cinco (07-01) esperan a que `galivelop-social-manage` confirme el aspecto en el hilo. **Método, lo más importante para la persona:** `docs/metodo-personajes.md` (textos y scripts en `docs/records/gorhorn/`; bases en `examples/tarkor/entrega/referencias/gorhorn/`). **El ensayo sentado (#2244, `p1-sentado-q2244.png`) le gusta más a la persona que el entregado (9/10, más joven): es la cara de referencia.** Colmillos ya cortos en `gorhorn-p1-colmillos.png` (bases; `une45.py`): «muy bien los colmillos». **Prueba que pidió (26-12):** el mismo Gorhorn en otra zona, encendiendo una hoguera; escena elegida #2247 (`p3-hoguera-q2247.png`, bases): cuerpo y ropa se mantienen, la cara sale mayor. En la cola, tres pasadas de cara (`gorhorn-p4-cara-a/a2/b`, `cara46.py`: a, cabeza de referencia girada; b, solo colmillos); fundir la mejor en la escena y enseñarla. Después, preguntar si se cambia el aspecto en el hilo. |
| **Petición P-z3bfyc (grabado 3D, 25-12)** | Aceptada por la persona con condiciones (en el hilo): solo imagen fija en grabado, animaciones en `galivelop-anime-generator`; tras la 0.16.0, sin fecha. Prueba A: grabado en 2D sobre una imagen propia más profundidad (Depth Anything V2 Small), frente al faro (`galivelop-anime-generator`, `spike/gvag-4-aspecto`, `5a8ab98`); si no llega, prueba B: `trellis.cpp` y Blender. Blender como segundo motor externo y opcional (`Engine.generate`, `gvig/engine.py`); el esquema del pedido y `maxPixels` hay que abrirlos. Falta decidir si el 3D de marca se amplía a imágenes fijas, al ver la muestra. |
| **GVIG-Fantasy (25-12, pedido por la persona, por diseñar)** | El generador de imágenes de Tarkor (`World-Maker-Fantasy/image-generator`, mucho en la rama `claude/imagenes-por-fases`) pasa aquí como variante de fantasía con las mejoras de GVIG; todo lo de imágenes se gestiona desde este repo y Tarkor pide por `gvsd` (retirar el suyo, con una Petición, cuando esto funcione). Diseño antes de programar (`/model opus`), sin mezclar con la 0.16.0; plan en `~/.claude/plans/ff82a74d-7d86-4295-b381-f41a4f993911-drafts/plan-for-review.md`, sin empezar hasta que lo diga la persona. Qwen-Image 2.1 **no está en disco** (URL en `~/.cache/bajar-qwen21.sh`, unos 9 GB); licencia Qwen Research, no comercial según varias fuentes (falta el texto oficial); en la Deck, turbo 1024×576 en 332 s y mínimo de 1,2-1,4 GB libres. **Requisitos de la persona:** cada proyecto (juego) conectado en solo lectura con su repo (lore, fichas, referencias), con su LoRA y su RAG si hacen falta; si el resultado no llega, se decide qué mejorar con `galivelop-evaluator` u otros repos de la familia (por `gvsd`). **Decidido el 25-12:** objetivo, igualar o mejorar las imágenes de ChatGPT de Tarkor, calidad antes que rapidez, sin animación ni ilustradores; nada de Kaggle: medir (P-4x94mk) y entrenar LoRA (P-tkp2qw), pedido a `galivelop-evaluator`, `open`. FLUX.3 frente a Z-Image, nunca comparados: por confirmar. Condiciones de OpenAI leídas (Europa, 16-01-2026): prohíben usar las imágenes para modelos que compitan con OpenAI; un LoRA privado de estilo, ambiguo. Dicho en el hilo de P-tkp2qw; decide la persona (pregunta abierta en `questions.py`). |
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
