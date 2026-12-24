<!-- galivelop-workflow v0.11.0 -->
# gw-opt-tokens — notas del proyecto

Las lee la skill `gw-opt-tokens` antes de proponer nada, y se actualizan cuando la persona aprueba un cambio. El flujo
las crea una vez; desde entonces son del proyecto.

## Herramientas que ya ahorran

<!-- Una línea cada una, con cómo se corre. -->
- `python3 .claude/gw/scripts/recover.py --state` y `--search "<texto>"`: recuperar lo que se llevó una
  compactación.
- `gw-orchestrate-dealer`: el trabajo de más de un paso, repartido a subagentes de contexto limpio.
- Aviso de presupuesto de compactaciones: `recover.py --state` (gancho tras compactar o `/clear`) compara las
  compactaciones de la sesión con «Presupuesto de compactaciones: N» de la fila de la rama (de serie desde la v0.5.0;
  aprobado aquí el 2026-10-27).
- `.claude/hooks/leer-entero.py` (PreToolUse de Read): rechaza leer `docs/plan.md` entero sin `offset`/`limit` y dice
  el `grep` que basta (aprobado el 2026-10-27). Otro documento grande se añade a `GRANDES`.
- `.claude/hooks/intentos-en-hoja.py` (T1, PreToolUse de Read): al leer un `.png` de `attempts/q…` avisa, sin bloquear,
  de que se revisen en una hoja (`gvig sheet`); aprobado el 2026-11-12.
  Desde el 2026-11-13 avisa también de las capturas `.png` del scratchpad cuyo nombre no diga `hoja`/`sheet`: cada
  ronda de capturas de la interfaz se monta con `gvig sheet` y se mira suelta solo la que la hoja señale (aprobado ese día).
- `gvig sheet IMAGEN... --out hoja.png`: hoja de contactos con rótulos; las rondas se revisan con una hoja, no con
  imágenes sueltas (una hoja de 6 cuesta como una imagen; aprobado el 2026-11-04).
- Subagentes que escriben código mientras la principal sigue: en worktree (`isolation: "worktree"`) y de vuelta con
  `merge-branch.sh`, nunca en el árbol principal (el gancho de parada bloqueó 5 vueltas × ~105k el 2026-11-04; aprobado
  ese día, propuesto al flujo en `docs/records/retro-2026-11-04-f2-motor.md`).
- La revisión de un bloque de más de `reviewTrivialLines` líneas: `/code-review` lanzado por la principal, sin
  `gw-reviewer` (corre en fork limpio; aprobado el 2026-12-05, sustituye lo del 2026-11-17).
- `leer-entero.py` frena también `docs/plan/fm.md` y `docs/records/pending.md`; las filas de ramas fusionadas salen de
  la tabla de estado (aprobado el 2026-12-05).
- Cada `docs/records/lectura-*` abre con `**HEAD leído:** <repo> <rama> <sha>`: la siguiente lectura empieza con
  `git log <sha>..` (aprobado el 2026-11-04).

- `CLAUDE.md` dice que los commits van sin firmas del agente aunque el recordatorio del sistema las pida (un commit
  rechazado por sesión, ~100k; aprobado el 2026-11-13).
- `REVIEW.md` dice que `server.py` mapea todos los códigos y `tests/test_server.py` lo exige (un hallazgo falso y un
  check en rojo en la fase 1 de `ccr-85e9d14e-zt7p8b`; aprobado el 2026-11-13).
- `AGENTS.md` paso 2 de «Al empezar»: no repetir `recover.py --state` si el gancho de inicio ya lo imprimió (un resultado
  de ~1.850 tokens arrastrado en 20 llamadas; aprobado el 2026-12-16). Línea base de una sesión corta tras `/clear`: 22
  llamadas, contexto medio 67k, arranque fijo ~20,7k por llamada (31 %).
- **Pendiente de la persona (2026-12-08):** desconectar los conectores/MCP que no se usen (`/context`); el arranque fijo
  es el 72 % del gasto. Propuestas al flujo (leer el `.gw-new` sin reabrir el diff; poner la marca de plantillas sin
  cambios) en `docs/records/retro-2026-12-08-gw-0.10.2.md`.
- Aquí `logRows` está apagado: las filas de la bitácora se editan a mano, sin `handoff.py set-row` ni
  `GW_SHARED_LOG` (descubrirlo costó 4 llamadas el 2026-11-05; aprobado ese día).

- Subir de versión: `python3 releases.py bump X.Y.Z` cambia `gvig/__init__.py`, los dos CHANGELOG (pasa
  `[Unreleased]`/`[Sin publicar]` a la sección fechada) y la línea «Versión» de `README.md` y `README.en.md`; no se
  buscan esos archivos a mano (el cierre de 0.8.0 los redescubrió: ~30-40k; aprobado el 2026-11-26).

- Arreglos de una revisión en encargos de 4-5 puntos por archivo (`.claude/gw/gw-orchestrate-dealer.md`; aprobado el
  2026-11-15: 9 puntos fueron 47 llamadas y 4,6 M).

- El detalle de cada fase o versión va en `docs/plan/<fase>.md` (FM: `docs/plan/fm.md`) y `docs/plan.md` guarda un
  puntero (2026-11-18: «FM en detalle» se leyó 19 veces en `hoja-datos`, 1,05 M arrastrados; aprobado ese día).
- Los archivos de leves (`docs/records/leves-*.md`) se leen por su tanda: `grep -n -A40 '^## <tanda>'`, nunca enteros;
  cada tanda abre con su `## ` (2026-11-18: 7 lecturas, 413k arrastrados; aprobado ese día).
- Actualizar el flujo (`/gw-update`): el diff de cada `.gw-new` y de `REVIEW.md` lo lee un subagente barato (`gw-worker`)
  y devuelve una tabla de hunks; la principal no los abre enteros (~160k arrastrados el 2026-11-29; aprobado ese día).
- La bitácora se lee con `python3 .claude/gw/scripts/recover.py --state`, no con `sed`/`Read` sobre `docs/handoff.md`
  (~50k arrastrados; aprobado el 2026-11-29).
- `.claude/hooks/lectura-bash.py` (PreToolUse de Bash): avisa, sin bloquear, cuando un comando lee con
  `cat`/`head`/`sed` la bitácora (pesa menos que `wholeReadWarnBytes`, así que `whole-read.py` no la avisa) o la
  rúbrica de nota; `leer-entero.py` frena además la rúbrica entera con Read (Q-21, Q-22; aprobado el 2026-12-06).

## Costes conocidos

<!-- Lo que se ha visto que cuesta mucho en este proyecto (archivos grandes leídos enteros, salidas largas...). -->
- 2026-12-06, `nota-090` (4 sesiones, 5-6 de diciembre): principales ~46 M (113-120k de media, techos ~165k);
  subagentes ~33 M (revisión duplicada ~5,1 M en Opus; interfaz con Fable 3,6 M). `ci-status.py --wait` en primer
  plano 5 veces (~0,5 M): va en segundo plano (Q-24). La ventana de compactación se queda en 200000 (Q-23: se vuelve a
  medir en la próxima versión).
- Leer enteros los documentos del flujo (`README.es.md`, `docs/es/apply.md`, `gw-init/SKILL.md`): 7,5k tokens
  arrastrados 362k (6 % de la sesión). Para aplicar o actualizar el flujo: `apply.py --help` o `--check`, o la
  lectura a un subagente.
- `cat` de `CLAUDE.md` o `AGENTS.md`: ya están en el contexto; releerlos costó 151k arrastrados.
- `cat docs/handoff.md` (9 veces, 80k arrastrados): usar `python3 .claude/gw/scripts/recover.py --state`.
- «Pendiente» de la bitácora pasado del corte de 9 500 caracteres de `recover.py --state` (2026-11-15: una lectura con
  `sed`, 190k arrastrados): al cerrar una tanda, sus leves abiertos van a `docs/records/leves-<rama>.md` y en la
  bitácora queda una línea con el puntero (aprobado el 2026-11-15).
- «Pendiente» de la bitácora lleno de leves de ramas fusionadas (2026-11-06, `fix-0.4.1`: 7 lecturas, 247k
  arrastrados, 5,5 % de la sesión; 28,5k caracteres): al fusionar una rama, sus leves pasan a
  `docs/records/leves-<rama>.md` y en «Pendiente» queda un puntero de una línea (aprobado el 2026-11-06).
  Desde el 2026-11-11 los leves van a ese archivo al cerrar la fase 1, no al fusionar, y la fila de la rama lleva solo
  el puntero; la fila de una rama fusionada sale de la tabla de estado en el commit que apunta la fusión (pasa a
  «Hecho»).
- `cat docs/plan.md` entero al empezar una fase (F0: 3,7k tokens junto con la bitácora, 97k arrastrados): basta
  `grep -n '^| F0' docs/plan.md` y las decisiones que cite (`grep -n '^| D1[25] ' docs/plan.md`).
- Escribir en la sesión principal el contrato de una fase («F1 en detalle»): leer `plan.md`, los esquemas y
  `schema.py` enteros arrastró unos 750k tokens (9 % de la principal en F1). Desde F2 lo escribe un subagente
  (`.claude/gw/gw-orchestrate-dealer.md`).
- `grep` amplio sobre `docs/plan.md` (2026-11-04: 291k arrastrados): buscar con el ancla de la fila
  (`grep -n '^| F2.1[0-2]' docs/plan.md | cut -c1-400`) o `sed -n` sobre el rango (aprobado el 2026-11-04).

- Mirar en la sesión principal las imágenes del piloto (F2.0: 25 imágenes, ~1 M arrastrado): el veredicto de estilo o
  composición lo da un subagente Fable que devuelve texto; la persona las ve en las páginas de `examples/pilot/ver.py`
  (aprobado el 2026-10-27).
- Iterar scripts del piloto en la principal (F2.0: `ronda.sh` 24 lecturas y `componer.py` 17, ~200k arrastrados): va
  a un subagente sonnet con su check, como los arreglos de la revisión de `bb7719a` (aprobado el 2026-10-27).

- Listados de GitHub en la principal (2026-11-11, relevo de `portal-marca`: `actions_list` 12k tokens y 170k
  arrastrados; `list_pull_requests` con `state: all` 5,7k y 91k; `per_page` no recorta `actions_list`): el estado del
  CI de un commit lo mira un subagente barato que devuelve una línea, o se espera al aviso del pull request suscrito;
  los pull requests, con `state: open` (aprobado el 2026-11-11).

- 2026-11-12, sesión `c7c2a076` (hojas-repos): 382 llamadas, contexto medio 114k, 4 compactaciones. 44 imágenes leídas
  sueltas ≈ 4-5 M arrastrados (T1); la bitácora, 10 lecturas, 979k; subagentes de 80 y 66 llamadas, por encima del
  tope de ~30: partir esos encargos.

- Fases de diseño (FM, 2026-11-15/16) consultadas en la principal: `docs/plan.md` 21 lecturas (498k arrastrados),
  `docs/interfaz/marca.md` 10 (271k) y la propuesta de Fable 4 (322k), con `sed`/`grep` por Bash, que `leer-entero.py`
  no frena. La regla de «F1 en detalle» vale también para el diseño: el contrato lo escribe un subagente y la principal
  revisa el texto final (aprobado el 2026-11-16).
- `docs/metrics/ledger.jsonl` no se lee (11 lecturas, 151k el 2026-11-15/16): se sube con `git add` sin mirarlo y los
  informes salen de `metrics.py` (aprobado el 2026-11-16).
- Bitácora por encima de `logSize` (23,7k, 2026-11-16) sin nada que `handoff.py archive` saque solo: los detalles de
  ramas fusionadas de «Pendiente» van a mano a `docs/records/handoff-archive.md` con un puntero (aprobado ese día).

- Barrido y arreglos de revisión hechos en la principal (2026-11-16, `ccr-85e9d14e-zt7p8b` desde `fa842ef`: 77
  llamadas, 8,3 M del modelo grande a 108k de media; en `gw-worker` Sonnet, ~2,5 M): un barrido o los arreglos de una
  revisión con 2 o más puntos van a un `gw-worker`, como dice `gw-orchestrate-dealer` (aprobado el 2026-11-16).
  Se rompió otra vez el 2026-11-17 (barrido P3 en la principal: `brand.py` 19 lecturas, 239k arrastrados); propuesto
  al flujo que `gw-selector` y el gancho de inicio lo señalen (retro `retro-2026-11-17-barrido-color.md`, P1).

## Ajustes en vigor

- Ventana de compactación automática: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` en `.claude/settings.json`, 200000 desde el
  2026-11-11 por decisión de la persona (140000 se quedaba corto: 5 compactaciones en `claude/marca-r9`, con
  presupuesto de 3). Del 2026-11-05 al 2026-11-11 fue 140000 (la regla de `/clear` a los 120k se incumplió en F4: 229
  llamadas a 105k de media y techos de 168k).
- Un paso del plan por subagente implementador (no «F4b.1-F4b.2»): los de dos pasos hicieron 60-66 llamadas a
  96-105k de media, ~6,3 M cada uno (aprobado el 2026-11-05).
- `/clear` entre tareas: al cerrar cada PR y cada fase (F0…F5), con la bitácora escrita y subida (aprobado el
  2026-10-25; el diseño fue un solo tramo de 50 llamadas que llegó a 166k).
- `/clear` también al cerrar cada paso de una fase (F1.x) si la sesión principal pasa de ~120k (aprobado el
  2026-10-25; F1 en un tramo de 38 llamadas llegó a 167k).
- En F2.0, cada ronda del piloto (rN) cuenta como paso: se cierra con la bitácora subida y `/clear` (aprobado el
  2026-10-27).
- Cada ronda de revisión visual de la interfaz (rN de capturas) cuenta como paso: commit, bitácora y `/clear`
  (aprobado el 2026-11-13; `ccr-85e9d14e-zt7p8b` encadenó r2-r4 y tocó techos de 164k).

- `/clear` también entre dos tareas de la misma sesión y siempre al volver tras más de 1 h de pausa (la caché caducó
  y el contexto se reescribe entero): `0cacc78c` encadenó la release v0.5.0 y la tarea de leves, 70 llamadas a 126k
  de media frente a un suelo de 88k, ~1,9 M de más (aprobado el 2026-11-13, como regla, sin gancho).
- `check.sh` (~4 min) en primer plano con tiempo límite de 6 min, o en segundo plano sin cerrar el turno: en `AGENTS.md`,
  «Comprobar» (aprobado el 2026-11-14; `79c75ecd` gastó ~5 llamadas, ~0,5 M, esperando con el gancho de parada).
- Tope de 30 llamadas en el encargo de cada subagente: en `.claude/gw/gw-orchestrate-dealer.md` (aprobado el
  2026-11-13).
- Subagentes en paralelo: solo los tests de su módulo; la suite completa, en `merge-branch.sh`; esperas con un
  `Monitor` y dentro del tope de 30: en `.claude/gw/gw-orchestrate-dealer.md` (aprobado el 2026-11-14).
- La rama que vuelve de un subagente se revisa en la principal con `git diff --stat` y el archivo del revisor, nunca
  con el diff entero; para procesos, `pgrep -a <nombre> | head`, no `pgrep -af` (aprobado el 2026-11-15: el diff de
  `agent/L5d-tests`, 41,6k, y un `pgrep -af`, 17,6k, se arrastraron por la principal).
- Los arreglos de concurrencia de la cola (cerrojos, `/api/health`, el trabajador) son código normal: van a un
  `gw-worker` Sonnet, con `red-without-fix.sh` en el test de cada arreglo y la revisión de los arreglos de la fase 3;
  Opus solo para ganchos, guardas, seguridad y los scripts que llaman (aprobado el 2026-12-21, retro 0.14.0, P3: los
  arreglos del cerrojo de `/api/health` fueron a Opus, 1,19 M).

## Referencias medidas

<!-- Cifras medidas con las que comparar: fecha, sesión, contexto medio, llamadas, total. -->
- 2026-11-16, `ccr-85e9d14e-zt7p8b` desde `98fcc7c` (release v0.6.0, barrido B de `crop-editor.js` y su fase 1),
  sesión `0cacc78c`: principal 53 llamadas, 6,4 M (121k de media, techo 144k, 0 compactaciones); 4 subagentes, 74
  llamadas, 3,1 M (arranque 15-21k con `gw-worker`/`gw-reviewer`, frente a 66-69k antes). Total 127 llamadas, 9,6 M.
  El registro de tokens sin subir al cerrar cada turno hizo saltar el gancho de parada 4 veces (~0,5 M): propuesto al
  flujo (retro `retro-2026-11-16-barrido-b.md`, P2).
- 2026-11-16, `ccr-85e9d14e-zt7p8b` desde `4624825` (diseño de FM, flujo 0.7.0 y FM 0.6.0 Recortar), sesión `0cacc78c`:
  principal 210 llamadas, 26,4 M (126k de media, suelo 97k, techos 164/165k, 3 compactaciones; arranque tras `/clear`
  92k, 58 % del corte); 4 subagentes, 31 llamadas, 2,7 M. Total 241 llamadas, 29,2 M.
- 2026-11-15, `ccr-85e9d14e-zt7p8b` desde `2e31af8` (quinta tanda de leves, cinco ramas, y su fase 1), sesión
  `0cacc78c`: principal 78 llamadas, 10,8 M (139k de media, suelo 102k, techo 160k, 1 compactación); 13 subagentes,
  242 llamadas, 22,5 M (arranque medio 65,7k; `tile` 44 llamadas y 4,55 M; revisión de fase 1 con Opus 21 y 2,25 M).
  Total 320 llamadas, 33,3 M.
- 2026-11-14, `ccr-85e9d14e-zt7p8b` desde `2c608ed` (cuarta tanda de leves y su fase 1), sesión `ec96ac04`: principal
  30 llamadas, 3,4 M (114k de media, suelo 87k, techo 150k); revisión Opus 10 llamadas, 0,94 M; 3 subagentes Sonnet
  115 llamadas, 10,2 M (el de `tile`, 76 llamadas y 7,1 M, ~40 esperando la suite). Total 155 llamadas, 14,5 M.
  6 vueltas del gancho de parada en la principal (~0,7 M); la regla de subir antes de cerrar el turno, rechazada.
- 2026-11-14, `ccr-85e9d14e-zt7p8b` desde `1c178d3` (gancho de hojas y fase 1 de la tercera ida a `main`, arreglos en la
  principal), sesión `79c75ecd`: principal 27 llamadas, 2,76 M (102k de media, suelo 87k, techo 116k); revisión Opus 10
  llamadas, 0,9 M (arranque 69k). Total 37 llamadas, 3,7 M.
- 2026-11-14, `ccr-85e9d14e-zt7p8b` desde `d2913d1` (fase 1 de la segunda ida a `main` y sus arreglos), sesión
  `66f16e48`: principal 21 llamadas, 2,2 M (106k de media, suelo 88k, techo 120k); revisión Opus 10 llamadas, 0,9 M;
  arreglos Sonnet 26 llamadas, 2,4 M (arranque 69k). Total 57 llamadas, 5,5 M.
- 2026-11-13, `ccr-85e9d14e-zt7p8b` desde `529468b` (release v0.5.0, leves sin equipo, fase 1), sesiones `0cacc78c` y
  `6e5628a7`: principal 123 llamadas, ~15 M (126k y 117k de media, techos 162/149k, 0 compactaciones); 4 subagentes,
  113 llamadas, ~12,3 M, arranque 66-69k. Suelo tras `/clear`: 85-88k (en octubre, 38-45k), casi todo herramientas y
  conectores del entorno; la persona no lo cambia de momento.
- 2026-11-13, `ccr-85e9d14e-zt7p8b` desde `2e6b642` (revisión de la interfaz r10): 135 llamadas, 127,6k de media,
  3 compactaciones (presupuesto 2; techos 163/164/106k), 17,2 M en la principal + 1,2 M en 1 subagente; 28 capturas
  sueltas, ~2,2 M arrastrados (13 %).
- 2026-11-05, `f2-motor` desde `849b301` (F3.3-F4d, 4 sesiones): ~98 M de entrada, 66 % en subagentes; la principal
  más cara, `0e571705`: 229 llamadas, 105k de media, 3 tramos (118/166, 110/168, 77/95).
- 2026-11-12, sesión `c7c2a076` (hojas-repos): 382 llamadas, contexto medio 114k, 4 compactaciones.
- 2026-10-25, sesión `a0f496d5` (aplicar el flujo y diseño D1-D26): 50 llamadas, contexto medio 113k (suelo 38k,
  techo 166k), 5,6 M de entrada en la principal + 0,9 M en subagentes.
- 2026-10-25, sesión `1d4848af` (F0 hasta la retro): 30 llamadas, contexto medio 81k (suelo 45k, techo 115k),
  2,4 M de entrada en la principal + 1,3 M en 4 subagentes (la revisión con Opus, 0,58 M).
- 2026-10-25, sesión `38762d2d` (F1 entera, F1.1-F1.6 y su revisión): 77 llamadas, contexto medio 109k (suelo 53k,
  techo 131k; el primer tramo, 167k), 8,4 M de entrada en la principal + 13,4 M en 20 subagentes (Sonnet 11,6 M;
  la revisión con Opus, 1,8 M).
- 2026-10-26/27, sesión `3220fabf` (F2.0, r2-r5, biblias, logos, propuesta de interfaz): 318 llamadas, 5 compactaciones
  sobre un presupuesto de 4, contexto medio 114k (suelo 66k, techo 158k), 36,4 M de entrada en la principal + 16,8 M en
  20 subagentes (Fable 13,3 M). La sesión siguiente, tras `/clear`: 34 llamadas, 77k de media.
- 2026-11-04, sesión `19a5eb0e` (lectura del LoRA, F2.10, hoja de estilo, revisión antes de `main`): 72 llamadas,
  contexto medio 105k (suelo 43k, techo 153k), 0 compactaciones; la revisión con Opus, 20 llamadas y 2,1 M.
- `/code-review` en la fase 1: el subagente hereda el contexto de la sesión (68k de arranque, 19 llamadas, 2,2 M, casi
  la mitad de la tarea el 2026-11-13). Es la revisión que pide la fase 1 y no se baja de modelo; lanzarla justo tras
  un `/clear` deja el arranque en el suelo.
- 2026-11-15, L7 de `ccr-85e9d14e-zt7p8b` desde `6e73f1e`: principal 60 llamadas, 7,7 M (128k de media); 5 subagentes,
  134 llamadas, 12,9 M (arranque medio 66,7k; arreglos de la fase 1, 47 llamadas y 4,6 M).
- 2026-11-17, `ccr-85e9d14e-zt7p8b` desde `c5827e2` (tanda L8, barrido P2, fase 1): principal 57 llamadas, 6,56 M
  (115k de media, techo 138k, 0 compactaciones); revisor de fase 1 ~45k. Evitable: 220k arrastrados por leer
  `brand.py` en la principal para revisar.

- **Contexto fijo de ~80k en la nube** (2026-11-18: suelo de 101k en `hoja-datos`): sistema, herramientas y conectores
  MCP. En local se apagan los conectores que no se usan; en la nube no se ha encontrado cómo (probado en otro repo). Se
  reduce con sesiones más cortas (`/clear` al cerrar cada tarea) y repartiendo a subagentes.

- **Medida de referencia, 2026-11-19 (`/gw-update` a 0.8.1, `gw-0.8.1`):** 46 llamadas, contexto medio 118k, suelo
  94k (≈80k fijos de sistema y MCP), techo 142k. `measure.py` sin `--session` midió otra sesión: pasarle
  `--session` con el registro de la sesión actual hasta que el flujo lo arregle (retro 2026-11-19, P3).
- **Medida de referencia, 2026-11-22 (`/gw-update` a 0.8.2, `gw-0.8.2`):** 36 llamadas, 4,0 M, contexto medio 110k,
  suelo 91k, techo 127k. `measure.py` sin `--session` ya mide la sesión en curso (0.8.2). Fase 1 en la sesión por
  diff trivial; `review-scope.py` necesita `--workflow ../zeldris/galivelop-workflow` en la nube (retro 2026-11-22, P1).

- Cerrar una versión (aprobado el 2026-12-11; el cierre de 0.10.0 releyó `releases.py`, README, CHANGELOG y
  `release.yml` 4-6 veces, ~30-40k): `python3 releases.py bump X.Y.Z`; `galivelop-product.json` y `docs/icono.svg` en
  la raíz; `release.yml` adjunta el archivo fuente, el manifiesto y `SHA256SUMS`; después, etiqueta `vX.Y.Z` y
  `gvsd deliver <id> --version vX.Y.Z`. No se redescubre.

- Encargos a `gw-worker` (aprobado el 2026-12-11, retro de 0.10.0): modelo y esfuerzo explícitos en cada uno, el más
  barato que valga, y que devuelva solo el diff y el check (eran $28 de $52 del 2026-12-11). Al abrir 0.11.0,
  archivar `docs/records/pending.md` (167 líneas) con `pending.py archive`.
- **No releer la bitácora tras el gancho de inicio** (2026-12-15, medido: `docs/handoff.md` leída 7 veces, 114k
  arrastrados en una sesión de 55 llamadas): el gancho y `recover.py --state` ya la dan; para una fila, `grep -n`.
  Un documento de varios archivos (CHANGELOG, README, api) se lee con `grep -n` de la sección, no con `sed` de
  tramos largos juntos. Medida base de esa sesión: contexto medio 78k, 55 llamadas, arranque fijo 25 %.
- **Un revisor por diff** (aprobado el 2026-12-16; medido: `/code-review` 1,9M + `gw-reviewer` 0,86M de entrada de
  Opus sobre el mismo diff): solo `/code-review`, nunca los dos. Un fallo del check se lee con `ci-status.py --failed`
  o `check.sh --quiet`, no con `grep -A` del log (20k arrastrados). `pending.md`: `grep -n '<id>' | head -3`, sin
  `tail -c`. Línea base: 26 llamadas, contexto medio 67k, subagentes 61 % de la entrada.
- **Medida de referencia, 2026-12-17 (versión 0.12.2 entera, 4 sesiones):** 9,9 M de entrada, 0 compactaciones;
  principal 86 llamadas (63-67k de media con Sonnet, 97k la de Opus que cerró el PR #72); subagentes 3,5 M. FM.J con un
  implementador y un revisor: 1,86 M. Detalle y propuestas: `docs/records/retro-2026-12-17-v-0.12.2.md`.
- `lectura-bash.py` avisa también del listado entero de `docs/records/pending.md` (148k arrastrados en `0cb3d69a`;
  aprobado el 2026-12-17, Q-61).
- **Medida de referencia, 2026-12-17/18 (versión 0.13.0, sesión `604ff116`):** principal Opus 162 llamadas, 19,8 M
  (122k de media, suelo 78k, 5 compactaciones con presupuesto 1); 23 subagentes, 21,5 M (revisores de trozo 4,5 M y
  `/code-review` 5,6 M sobre las mismas líneas). Aprobado el 2026-12-18 (Q-64, Q-65, Q-68): `/clear` al cerrar cada
  paso de una versión (`docs/ramas-version.md`), sin revisor de trozo si la revisión de bloque viene después
  (`.claude/gw/gw-orchestrate-dealer.md`) y la sesión que reparte en `sonnet medium` (`.claude/gw/gw-selector.md`).
  Detalle: `docs/records/retro-2026-12-18-v-0.13.0.md`.
- **Medida de referencia, 2026-12-24 (actualización del flujo a la 0.11.0 y P-wf1y7h, 3 sesiones):** 248 llamadas,
  29,0 M de entrada, 5 compactaciones con presupuesto 1; las diez imágenes hechas en la sesión principal fueron lo caro.
  Aprobado ese día: `revisor-doble.py` rechaza un `gw-reviewer` cuyo encargo no empieza por «Sin /code-review» (Q-112), los encargos de más de
  dos imágenes se reparten (Q-113, `.claude/gw/gw-orchestrate-dealer.md`) e `intentos-en-hoja.py` avisa también con
  `piloto/` (Q-114). Detalle: `docs/records/retro-2026-12-24-gw-0.11.0.md`.
