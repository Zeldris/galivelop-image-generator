# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- **Leves de la interfaz del taller enlazado (0.10.0 paso 5, 2026-12-11):** (a) el mock nunca marca «Recortar» ni «Entregar» (usa `chosen.crop` y `deliveredTo`, `api-mock.js`); (b) con el foco en la tira, Alt+← no vuelve atrás (`next-step.js`); (c) la tira no bloquea un paso por herramienta que falta (`marca.md` §2.7; ningún paso de hoy usa una externa); (d) la ayuda del nombre del taller no cuadra con el nombre propuesto desde la clave; (e) en el taller filtrado, «Volver al pedido» va al de la URL aunque se elija otro origen; (f) un recorte a un perfil con composición va a otro pedido y no pregunta si elegirlo.
- **Leves de la revisión del backend del taller enlazado (0.10.0 paso 5, 2026-12-10):** (a) un perfil con `compose` no puede recortar y deja croma/SVG bloqueados tras «recortar» (`next_steps.py`); (b) si `matte` falla a medias queda el `link.json` del intento anterior sobre el emblema nuevo; (c) un guardado parcial forzado deja en el destino lockups y contactos viejos del mismo slug; (d) faltan casos de ruta hostil de `link.profile`/`link.key` (D25); (e) un `background` mal formado da un error que habla de «palette» (`brand.py`).
- **Peticiones gvsd aceptadas (2026-12-08, Q-31..Q-35); se entregan con `gvsd deliver <id>` y se apuntan en la bitácora:**
  (1) **entregada** (`1c00e7b`) `P-efthe2` hoja del GVE en `hojas-repos`: dudas 2-6 decididas el 2026-12-01, monograma «GVE», icono el dial
  (23b-icono-gve-a); entrega = commit en `origin/hojas-repos`. Va primero. (2) **entregada y cerrada** (`09f8801`, `entregas/galivelop-terminal/`) `P-pjh5mp` 6 piezas del Instalador de
  GVTerm desde el monograma GVT (pieza 59): una tinta, `brand square`, PNG 16-512, ICO, BMP NSIS 150×57 y 164×314
  (papel `#fbfcfd`), social 1280×640. (3) **entregada** (`e2680dd`; P-veb0hz al Portal) `P-q8wx2v` Tarkor E1 avatar 400², E2 cabecera 1500×500, E4 cápsula
  1024×576, E18 contactos 1024², y petición al Portal con E2 como `portada.webp`. (4) **entregada y cerrada** (`79f673f`, `entregas/gvsdealer/`) `P-f74xyc` GVSDealer R2 icono
  (PNG 32-512, ICO 16-256, pequeños redibujados), R4/R5 BMP NSIS, R3 Steam 600×900/460×215/1920×620. (5) `P-9b9n0p` gimg con grun (vendorizar, candado `gpu` antes de
  sd.cpp, registro, `grun.doctor` en `gimg doctor`; tests con `GRUN_OLLAMA_URL`): en 0.13.0 (`docs/plan/fm.md`, «0.13.0 en pasos»), hecha en `claude/grun-gpu`; falta la entrega con el commit de `main`.
- **Mensajes gvsd (enviados 2026-12-08, revisión de `docs/proposals/` y `pending.md`):** respuestas en `gvsd inbox`;
  comprobar cada Entrega y `gvsd close <id>`. Al flujo (`gw`): `P-7t0fym` `tests-for.py --run` sin `tests/__init__.py`
  (parche en `tests/test_cli.py`), `P-p25ncy` `check.py` de Reddit `u/`, `P-mv3kem` operación de imagen en
  `log-format.md` (D26), `P-hwwzdk` pre-push de rama nueva en un commit de `main`, `P-gr64sv` `apply.py --update` y
  `gw-update` (retro 2026-12-08). Portal: `P-w9kr3m` OG de Developer q1756, `P-t07fgf` ADE icono 62c y tarjeta q1994,
  `A-c2z61p` `gv-logo.svg` prototipo. Hojas de marca: `P-x0cnq8` developer, `P-b55kqz` voice-generator, `P-00hahv`
  workflow, `P-3vsnvr` evaluator (recopiar con `#6b7509`). World-Maker-Fantasy: `P-qj8m1p` UX-41 restantes, favicon y
  og:image, `P-7k6wsx` mapa de Helek (MAP-19), `P-ww0pzr` front del generador, `A-r34134` sombras de `mundo.json` y
  paleta. Instalador: `P-10aj8n` INS-56 e INS-58 (E14, I2 e I4 sin entregar). Familia nueva (acento y motivo):
  `A-mf1a55` artifacts, `A-yda2v3` forge, `A-789j3r` models, `A-z20xb7` runtime, `A-k75wh4` watch, `A-cxabfh` worlds,
  `A-xb3w7c` client-catcher. toVeriAI: `P-82621v` (VeriNews_AI dado de alta como `verinews`, confirmado por la persona).
  Sin enviar: las piezas de `piloto/tarkor-final/pendiente/` cuando la persona las apruebe (otro mensaje a WMF).
  Ya hechos en su destino, quitados de aquí: gw-worker en barridos (E68), retro 11-16 P1/P4, stash de
  `red-without-fix.sh` (D98), retros del 2026-10-25 (hechas o rechazadas por el flujo el 2026-11-03), autor del agente
  (E41/E55); retro 11-16 P2 (ledger fuera del árbol) recogida en el flujo como E79/E127.
- **Leves de la fase 1 de `nota-090` que siguen (2026-12-05):** el trabajador no tiene prueba de humo con `grade` y
  ffmpeg reales; `has_frame` no ve un marco más ancho que `FRAME_REACH` (limitación documentada).
- **Leves de la fase 1 de `mock-nota` (2026-12-08):** (a) en una tanda `scoreFailed` la interfaz quita «Ninguno vale»
  pero `fail_batch` la sigue aceptando y `reset_on_score` puede borrar luego el fallo: decidir si el servidor la
  rechaza o vuelve el botón;
  (c) `worker._grade_attempt` resuelve la hoja dos veces (rasgos de v1 con `sheetVersion` v2 si se guarda en medio);
  (d) la calibración de `gimg grade` con `--json` da `separates: false` en vez de `null` cuando no hay datos; (e) el mock acepta
  `?batch=-1` y el servidor no (`/^\d{1,9}$/`).
- **Ideas del reglado de voice para la nota (0.10.0, sin decidir, 2026-12-05):** corpus acumulado de juicios de la
  persona con motivo, repasado entero al cambiar la nota; separación (AUC) por rasgo y tipo de pieza; un rasgo que no
  separa solo avisa; versión de la medida guardada con cada nota.
- **Interfaz de la nota, sin backend (`nota-090`, 2026-12-05):** juicio
  «Bien/Mal» y «Pedir juicio a la bandeja», error de medida guardado en el intento, referencia y colores fuera de paleta
  en `score.traits`, la nota que contó el fallo en el registro de la tanda (la cabecera usa la mínima); el umbral solo
  llega por `discard-proposal` y queda en caché por pedido.
- **Descartes en la interfaz (`nota-090`, 2026-12-05):** sin `red-without-fix` de `BrandDiscards`;
  sin prueba de navegador de las flechas entre tarjetas, el error al recuperar ni el 409 `brand.not_calibrated`;
  `discards.js` duplica `scoreOf` y `traitName` (`score-chip.js` registra un listener en
  `document` al cargarse y rompe la sonda de node). El intento no guarda el estado previo al descarte.
- **Leves de la interfaz de la nota (2026-12-05):** si el proceso muere
  entre contar el tercer fallo y marcar `done`, la entrada queda retenida hasta desbloquear el pedido.
- **Leves de la revisión de las pruebas de navegador (2026-12-05):** `tests/browser.py:656`, en flatpak `pkill -f` lleva
  el patrón en su propia orden.
- **Leves de la revisión del bloque de `nota-090` (2026-12-05):** los textos de `gimg grade` dicen «nota sin nota»;
  un proyecto con hoja sin `brand.palette` no se puntúa con la paleta
  de la hoja (y sin referencias queda sin nota); parte de `HostilePaths` (`tests/test_discard.py`) no llega a la guardia
  D25 ni comprueba el motivo; las docstrings de `failures.py` y la «Public API» de `orders.py` no cuentan `scoreFailed`
  ni `modify_moving`.
- **Leves de la revisión de P2 de gw-opt-ai (2026-11-30, telemetría de GPU):** `find_gpu_hwmon` busca el hwmon en cada tick (se podría guardar en el `_Run`); con dos GPU AMD toma la primera por orden, no la de `vulkan0`.
- **Retro del 2026-11-27 «docs-080», P3 (aplazada):** `releases.py check` falla si la versión actual sigue en «Próximos pasos» de los README.
  en un archivo ignorado volcado en el `pre-commit`; dos líneas en el encargo de `gw-orchestrate-dealer`. Detalle en
  `docs/records/retro-2026-11-16-barrido-b.md`, «For Galivelop-workflow».
- **Leves de la fase 1 de la sexta tanda (2026-11-15):** `tile`: la copia que no se pudo borrar, en ejecuciones siguientes, `recover_backups` la da por «puede ser el original», contradiciendo el aviso anterior (el estado no queda en el nombre); `brand`: un `fill` explícito en un `<line>` sigue contando como color (aplanado de más); `trace`: `min_island` sigue en píxeles reducidos, así que con reducción una forma pequeña de un color se pierde aunque el trazo no salga vacío (dividir siempre por factor² deja de quitar motas: descartado).
- **Leves de las tandas 1-5 de `ccr-85e9d14e-zt7p8b` (2026-11-13/14):** los abiertos, en `docs/records/leves-ccr-85e9d14e-zt7p8b.md` («Tandas 1-5»); la próxima tanda los elige de ahí.
- **Huecos de `gimg` vistos en `hojas-repos` (2026-11-12):** todos hechos en `ccr-85e9d14e-zt7p8b` (`system --mono` y `--margin`, espaciado 0,01; perfiles nuevos; `gimg export` a WebP, ICO y BMP con `--crop`/`--anchor`; `measure --family`; `brand square`) salvo Big Shoulders Display sin `.ttf` en el equipo (depende del equipo de la persona). Aviso: `red-without-fix.sh` usa el stash compartido y, con varios worktrees a la vez, uno puede recoger el stash de otro (pasó el 2026-11-13, otra vez con dos subagentes: cada uno recogió el stash del otro; recuperado, nada perdido). Proponer al flujo que use `git worktree`/copia temporal en vez de `git stash`, o `--fix-at HEAD` por omisión.
- **`examples/` de developer y workflow** siguen con la identidad anterior (paleta, perfiles FLUX; `tests/test_examples.py` l.312 fija el lockup `b` de workflow).

- **Hueco de `gimg brand trace` (2026-11-11, `portal-marca`):** hecho en `42e7c02` (tinta = todo menos el papel; líneas de 1 px con `_thin`); quedan los leves de la tercera tanda.
- **`portal-marca` (2026-11-10):** el generador de Tarkor y gimg comparten Ollama y GPU y cada uno aborta si el otro corre; antes de generar, `curl localhost:11434/api/ps`, `free -m`, `pgrep -x sd-cli`; nunca `LIBERAR_OLLAMA=1` (descarga el narrador del juego).
- **Archivado (2026-11-16):** los detalles de `portal-marca` del 2026-11-10 (ronda FLUX, mapa de Helek, emblema plano, `brand lockup/system`, leves de la hoja de Tarkor y de `gimg/brand.py`) en [handoff-archive.md](records/handoff-archive.md), «portal-marca (2026-11-10)».
- **Archivado (2026-11-16):** 3 elemento(s) de versiones ya publicadas (≤ 0.5.0) en [handoff-archive.md](records/handoff-archive.md)
- **Releases en GitHub** (pedido de la persona del 2026-11-05, `docs/plan.md` tras la tabla de fases): v0.1.0, v0.3.0 y v0.4.0 hechas (v0.4.0 a mano: ver `release-install`); las siguientes, con `releases.py bump` y la etiqueta (`release.yml`) (`python3 releases.py check` en cada cierre de fase).
- **Tras r7 (pedido de la persona del 2026-11-04):** (a) y (b) hechas el 2026-11-05 (hojas r8, D39); (c) hecha el 2026-11-11 en `claude/marca-r9` (D38 en la hoja de estilo, los README, `cli.description` y la interfaz; los textos de `examples/galivelop-image-generator` no nombran el producto).
- **Tras aplicar las hojas (2026-11-04), lo que queda:** (a) prompts por rehacer en la próxima ronda: Tarkor `estilo.txt`, `r2-hex/palabras/material` y `r5-*` sin `sun` ni «muted» (`r2-luz.txt` candidato a `estilo.txt`), `r5-cuadrado`/`r5-vertical` con la mitad inferior; developer `og.txt`/`r5-cabecera.txt` con la mitad inferior y «departs from»; (b) piloto: alinear `caja_zona` de `componer.py` y `piezas.json` con la zona de cada hoja (Portal 55 % frente a 1/2; toVeriAI `og` arriba 1/3), subtítulo de voice-generator (67 car.) y volver a medir su og; (c) `icon`, y `compose` con logos para voice-generator y developer (los otros 5, hechos el 2026-11-04); con gimg, `GIMG_CONFIG_HOME=~/.config/gimg GIMG_DATA_HOME=~/.local/share/gimg` desde el sandbox de VS Code; (d) el validador (`gimg doctor --project`) con las comprobaciones 5, 8, 9 y 11 nuevas de la plantilla; (e) propuestas a otros repos: enviadas por gvsd el 2026-12-08 (ver «Mensajes gvsd»), salvo toVeriAI; (f) y (g) hechas u obsoletas (2026-12-08); (h) hecho el 2026-11-10 (`docs/marcas/README.md` y `docs/plan.md` remiten a `tarkor/hoja.md`); (i) hecho el 2026-11-10: el flaky de `test_second_worker_refused_other_process` venía de que `_single_worker` se rendía ante un sondeo `LOCK_SH` de `_no_worker`; ahora espera mientras solo haya sondeos (`_only_probes`, test en `tests/test_service.py` `Races`). `service._single_instance` tiene el mismo patrón sin tocar: va con el `fsutil` común.
- **LoRA de Tarkor (lectura del 2026-11-04, `docs/records/lectura-2026-11-04-tarkor.md`):** propuestas 1-7 **aprobadas por la persona el 2026-11-04** y repartidas en `docs/plan.md` (F2.10: hojas de contactos y aviso de `maxVram` en `doctor`; F2.11: huella de la LUT, sin LoRA; F2.12: `master-1039`; F5: LoRA en el perfil; proceso: revisión por paso y a `main` por bloques). Hojas y aviso se hacen antes de revisar r2.
- **Hoja de estilo mínima por proyecto (pedido de la persona del 2026-11-04, fila F2.12 de `docs/plan.md`):** borrador hecho (`docs/marcas/plantilla-hoja-de-estilo.md`, Fable, revisado): 18 filas obligatorias, lista de 14 comprobaciones (7 sin validar aún) y 11 huecos del perfil (sección 15). Presentado a la persona el 2026-11-04, pendiente de su visto bueno. Caso real hecho: `docs/marcas/galivelop-image-generator/hoja.md` (15 obligatorios del repo, 3 **[P]**), con 17 cambios propuestos a la plantilla al final, pendientes de la persona; falta decidir dónde vive el validador (`gimg doctor --project` o script del piloto) antes de r5. Hechos `gimg sheet` (hoja de contactos con rótulos vía rsvg-convert; el ffmpeg de la Deck no trae `drawtext`) y el aviso `doctor.vram` (umbral 2 GB, el de `steam-deck.json`), 950 tests; las rondas se revisan con `gimg sheet`.
- **Carpeta de datos en flatpak (resuelto en F2.5, `49e6176`):** VS Code en flatpak fija `XDG_DATA_HOME=~/.var/app/…`, y `gimg` desde su terminal usaría otra carpeta de datos que desde una terminal normal (`docs/records/contenido/r0-humo.md`). Decidido: no se ignora el XDG; `gimg doctor` lo avisa y dice que se fije `GIMG_DATA_HOME`/`GIMG_CONFIG_HOME` (mandan sobre XDG). Visto en la Deck el 2026-10-27: el aviso sale y, con las dos variables, instalación y datos van a `~/.local/share/gimg` y `~/.config/gimg`.
- **Referencias de estilo (antes de F5):** ronda del piloto con `sd-cli` y 1-2 imágenes de referencia sobre Tarkor,
  medida con D31; si mejora el % de paleta sin estropear el contraste, entra en F5 (fila «Referencias» de la pestaña
  Marca). Confirmado por la persona el 2026-10-27 (`docs/interfaz/propuesta.md`, decisión nueva 1).
  Expectativa rebajada el 2026-11-02 (Tarkor, IMG-30/31): la referencia conserva un sujeto (útil para mascota o
  producto), no el acabado ni la paleta; lo desaturado de Tarkor se espera arreglar con la LUT de F2.11.
- **Marca de Tarkor:** (en r2, probar antes las pautas de luz del 2026-11-02 de `docs/plan.md`, «Estilos por proyecto») el estilo sale desaturado en todos los formatos (SATAVG 5-7 frente al 15-30 del juego;
  `r5-og-bajo` arregla la luz, YAVG 66, pero no el color): otra vuelta del prompt con la persona
  (`docs/records/contenido/r5-piezas.md`).
- **Generador de Tarkor libre (la persona levantó el aviso el 2026-10-27):** ya se pueden generar imágenes desde este repo.
  Antes de cada tanda, `gimg doctor`: el 2026-10-27 Ollama volvía a cargar `tarkor-narrador-llama31` cada ~20 s (algún
  proceso de Tarkor lo seguía llamando) y la memoria libre bajaba a ~2,5 GB; con eso `gimg` aborta (`engine.ollama: abort`).
  Resuelto ese día cuando la persona confirmó que nadie usaba nada: descarga por la API de Ollama (`POST /api/generate` y
  `/api/embed` con `keep_alive: 0`; el binario `ollama` no se ve desde el flatpak) y la r1 de `gimg` corrió entera sin recargas.
- **URLs del catálogo a verificar [P]** (`gimg/models.json`): deducidas, no copiadas (WMF-imagenes no las apunta); las seis dan 200
  y su `x-linked-etag` coincide con el sha256 de la Deck. Confirmar el repositorio del VAE de FLUX.3
  (`Comfy-Org/flux2-dev`, `split_files/vae/flux2-vae.safetensors`) y el nombre `Qwen3VL-4B-Instruct-Q4_K_M.gguf` (el del
  repo de Qwen; `Qwen3-VL-…` da 404).
- **F2.5 manual, en la Deck (persona), solo cuando el generador de Tarkor esté libre:** `./instalar.sh` de verdad (descarga
  del zip `master-1000-95ff762` de stable-diffusion.cpp y de los modelos de `installDefault` desde Hugging Face: ninguna
  descarga se ha probado, solo con fakes) y `gimg doctor --verify` en verde. Si `instalar.sh` ya encuentra el motor y los
  modelos de WMF-imagenes, `--models-from` evita bajarlos otra vez.
- **Cuando la persona avise:** revisar las actualizaciones de Tarkor (otro repo) sobre su generador de imágenes: lo lee
  un subagente `Explore` que devuelve un resumen con rutas (`gw-orchestrate-dealer`); desde aquí no se modifica.
- 0.8.1 (revisión del bloque), observaciones no bloqueantes: `failures.held_entry` lee registro y configuración por cada entrada de marca en cola en cada sondeo; `orders.apply_changes` sobre un pedido ya pasado a libre encola con el prompt de la petición y el pedido conserva el primero (fijado por un test: confirmar que se quiere); `queue._record` deja la nota de ampliación apuntando a un id reutilizable si `note_extension` falla; `retouch-panel.js:189-192` «Variar» sin encolar no avisa y deja la semilla avanzada.
- 0.8.1 (revisión del bloque), leve probable: `troubleshoot.js:91` cada repintado recrea el `span[role=status]` del contador y el lector de pantalla puede no anunciar el cambio de filtro; un único elemento de estado fuera de `body`. Observaciones: `queue.py:316`, si falla la escritura de la cola no se deshace lo que `apply_changes` guardó en el pedido (anterior); `docs/records/bases-cola-portal-2026-12-04.py:4` deja la carpeta `mkdtemp` y escribe el pedido aunque no valide.
- De filas archivadas (2026-12-05): `claude/marca-r9`, medir una ronda plana y `og`/`social` con el lockup nuevo (y quitar la copia congelada y `REDRAWN_COPY_SHA256`); `gw-0.10.1` P2 (conectores/MCP, `/context`), en manos de la persona.
- **Ramas viejas sin fusionar `main` (2026-11-15):** `f4e-piezas` (contiene `claude/ui5-retoque` y `claude/f4e2c-texto`) y `fix-editor-escala-y` (contiene `claude/ui9-talla-mando`) llevan 40-75 commits propios sin equivalente en `main` y chocan en 16-19 archivos de la interfaz y el editor por los dos lados: no se fusionaron, decide la persona. `piloto-imagenes` y `release-install` (1 commit cada una, ya superadas) chocan en un archivo; `claude/gimg-overlay` ya está en `hojas-repos`.
- **gw-opt-ai del 14-11 (aprobadas, sin aplicar):** P1 perfil `icono` del Portal a 768² con prueba previa, y P2 tope de portadas 1344×768 (p95 ≤ 630 s); detalle en `.claude/gw/gw-opt-ai.md` («Ya en marcha»). Aplicar cuando la persona lo diga, no a mitad de la cola actual.
- **Test intermitente (retro de `nota-090`, R3):** el 2026-12-06 falló `test_ui_browser.OrderScreen.test_vote_note_and_undo_vote`
  (esperaba fijo 0,6 s a que se guardara la nota; ahora sondea hasta 10 s). Si vuelve a fallar otro test en un push y
  pasa al repetir, apuntar aquí su nombre y su salida antes de repetirlo.
- **Test intermitente, otra vez (2026-12-07):** en el check de la fusión del encargo C (`d8a06cc`) falló `setUpClass (tests.test_ui_browser.BrandGallery)` con `CdpError: the browser exited (1)` en `browser.py:607 _find_ws_url` (el navegador se cerró al arrancar); repetida sola pasó (4 tests). Junto con el de 2026-12-06, el arranque del navegador de pruebas falla a veces con la suite entera.
- **Pre-push al crear una rama en un commit de `main` (2026-12-06):** `git push origin origin/main:refs/heads/version/0.9.0` Enviado al flujo: `P-hwwzdk` (2026-12-08).
  corrió el check completo en un worktree temporal mientras otro check tenía el bloqueo y falló con 640 tests
  (`FileNotFoundError` de `gimg/schemas/project-config.schema.json`, que sí está en `main`). Las ramas de versión se
  crean con `gh api repos/{owner}/{repo}/git/refs -f ref=refs/heads/v/X.Y.Z -f sha=<main>`. Falta ver la causa.
- **Leves de la fase 1 del PR de cierre 0.9.1 (2026-12-10):** (1) del repo del flujo, enviado el 2026-12-24 (P-qfgvzh): `merge-branch.sh`,
  `reviewed.sh` y `merge-main.py` eligen el idioma por `docs.primary` y no aceptan o no escriben `Next:`; el cambio de
  `commit-message.py` hecho aquí se perdería al actualizar el flujo. (2) `docs.primary` frente a README: `README.en.md`
  citado en `.claude/gw/gw-opt-tokens.md` y `docs/marcas/galivelop-image-generator/hoja.md`; el docstring de
  `releases.py` aún dice «(es y en)». (3) El corte 9 / 8,5 de `lecciones-nota-portal.md` no dice de qué nota habla y no
  está en `nota-marca-autoaprobacion.md` ni en `gvig-portal`.
- **Leve de la fase 1 del PR de 0.9.1 a `v/0.9.1` (2026-12-10):** en `.github/workflows/check.yml`, con
  `push: branches-ignore: ['**']`, el `paths-ignore` y su comentario sobre el ledger ya no hacen nada. Mirar antes si el
  bloque lo genera el flujo.
- 0.10.0 paso 1, leves de la revisión: (a) `gimg queue list --id N` o `--state` sin coincidencias dice «La cola está vacía»; (b) `failWholeBatch` de `gimg/ui/mock/api-mock.js` no salta los borradores como el servidor; (c) volver de libre a marca con el mismo sujeto en un pedido bloqueado se acepta y deja las entradas retenidas, sin 409; (d) una tanda sin `draft` guardado (anterior a 0.10.0) y sin intentos sigue contando como fallo.
- 0.10.0 paso 2, leve de la revisión: `delivery_folders.py` ~L297: `LEEME.md` solo en español aunque `languages.ui` es `es` y `en`.
- 0.10.0 paso 2, leve de la revisión: `delivery.py` ~L278: la forma de la entrada del manifiesto está escrita dos veces (`_entry` y `_apply`).
- 0.10.0 paso 2, leve de la revisión: `delivery_folders.py` ~L210: el umbral de `pendiente/` vuelve a leer `brand.discardBelow` en vez de usar `orders._discard_config`.
- 0.10.0 paso 2, leve de la revisión: sin cubrir por el backend: no hay tests de las órdenes nuevas de la CLI; el README no está actualizado (paso 7).
- 0.10.0 paso 3, leve de la revisión: `cli.py` ~L1048: `order regrade` sale con 0 aunque haya notas en `failed`.
- 0.10.0 paso 3, leve de la revisión: `server.py` ~L900: recalcular no sincroniza `pendiente/` ni `LEEME.md` (como el trabajador).
- 0.10.0 paso 3, leve de la revisión: `grade.no_score` (es/en y los dos `api.md`) culpa a la paleta o las referencias aunque la causa sean los rasgos de la hoja.
- 0.10.0 paso 3, leve de la revisión: `cli.py` ~L1046: con `--json`, el error de cada fallo va sin `params`.
- 0.10.0 paso 4, leve de la revisión: `order-view.js` ~L96: el aviso de entrega sigue después de «Actualizar».
- 0.10.0 paso 4, leve de la revisión: `order-view.js` ~L106: el aviso de fallo al sincronizar no nombra el archivo que lo bloquea y la orden sugerida va sin `--force`.
- 0.10.0 paso 4, leve de la revisión: `delivery.js` ~L70: el diálogo de archivo ajeno pega la pregunta al mensaje del servidor, escrito para la CLI.
- 0.10.0 paso 4, leve de la revisión: `css/components.css` ~L181: `base.css` limita a 720px los diálogos de sustituir y de LEEME.
- 0.10.0 paso 4, leve de la revisión: `compare-view.js` ~L196: la confirmación de sustituir muestra las imágenes sin componer cuando `showRaw` está activo.
- 0.10.0 paso 4, leve de la revisión: `gimg/server.py` ~L475 (anterior): `order_show` se traga el error de `delivery.status` (manifiesto corrupto, carpeta fuera de la raíz) y la interfaz no muestra ninguno.
- 0.10.0 paso 4, leve de la revisión: `locales/es.json`/`en.json` `ui.project.delivery.pending` sin plural («2 pendiente»).
- 0.10.0 paso 4, leve de la revisión: `project-view.js` ~L64: con el manifiesto roto, el filtro «Pendientes de juicio» sale vacío sin decir por qué.
- 0.10.0 paso 4, leve de la revisión: `order-view.js` ~L122: el ocupado de un solo intento usa el texto del recálculo en bloque.
- 0.10.0 paso 4, leve de la revisión: `api-mock.js`: `regrade` nunca da `failed` ni `api.heavy_busy`, y no hay notas caducadas sembradas.
- 0.10.0 paso 6a, leve de la revisión: `sheetedit._unset` de la última `vetoes.groups` propia deja `{"vetoes": {"groups": []}}` (no poda la lista vacía).
- 0.10.0 paso 6a, leve de la revisión: un `.json` ajeno en `brand-history/` rompe `GET …/brand/sheet` y el deshacer (500 por `strptime` en `_stamp_iso`).
- 0.10.0 paso 6a, leve de la revisión: `sheetedit.edit(lang=…)` no se usa (CLI y servidor lo pasan).
- 0.10.0 paso 6a, leve de la revisión: `tests/test_cli_sheet.py`: `EditCliTests` va después de `if __name__ == "__main__"` (no corre con el archivo suelto).
- 0.10.0 paso 6b, leve de la revisión: `resources.listing` calla una referencia fuera de la raíz (`../x.png`, enlace que sale): debería salir con `inside: false, referable: false` para poder quitarla; el parámetro `project_root` de `_entry` no hace nada.
- 0.10.0 paso 6b, leve de la revisión: faltan tests D25 de `\n`, `\x00` y `~` en el `path` del `POST …/brand/resources/references` y en `path` y `from` de `…/resources/image`.
- 0.10.0 paso 6b, leve de la revisión: `change_reference add` compara la ruta sin normalizar: `refs/./n.png` o `refs//n.png` entran aunque `refs/n.png` ya sea referencia.
- 0.10.0 paso 6c-1, leve de la revisión: tras editar `marca.json` a mano, «Deshacer el último guardado» da siempre 409 `brandsheet.changed` (`sheet-edit.js`): decirlo o no ofrecerlo.
- 0.10.0 paso 6c-1, leve de la revisión: al quitar una excepción con el teclado el foco cae en `body` y Esc deja de cancelar; `inputs: []` deja sus errores sin foco ni `aria-invalid` (`sheet-edit.js`).
- 0.10.0 paso 6c-2, leve de la revisión: `sheetedit.py:135`: un contenedor de tipo equivocado da `bad_path` al rellenar.
- 0.10.0 paso 6c-2, leve de la revisión: `sheet-view.js:190`: un hijo con la hoja rota dice que no hereda de nadie.
- 0.10.0 paso 6c-2, leve de la revisión: `brandsheet.py:707`: `?edit=1` da 200 con un padre inexistente y todo guardado falla.
- 0.10.0 paso 6c-2, leve de la revisión: «Taller» usa los `pieceTypes` viejos tras guardar en Hoja.
- Prueba intermitente con carga alta (2026-12-11): `DeliveryScreen::test_replacing_the_delivered_one_asks_with_both_images` no ve el diálogo en 15 s con carga ~30; sola y con carga baja pasa.
- 0.10.0 paso 6c-3, leve de la revisión: doble Intro en una acción de referencias apila dos confirmaciones.
- 0.10.0 paso 6c-3, leve de la revisión: tras «Entregar» o cancelar «Volver a heredadas» el foco no vuelve a la tarjeta o botón.
- 0.10.0 paso 6c-3, leve de la revisión: un `brandsheet.changed` desde «Añadir por ruta» sale como error del campo sin «Recargar».
- 0.10.0 paso 6c-3, leve de la revisión: la rejilla de recursos no se recorre con flechas (§2.11; mando al final de la hoja de ruta).
- 0.10.0 paso 6c-3, leve de la revisión: `referencias`, sin prueba de navegador el estado sin hoja ni «Usar como capa».
- FC.1, leve de la revisión: `check.load` cae a ffmpeg ante cualquier `GimgError` de PNG, también datos cortados (`png.invalid`); solo debería caer ante formato no admitido.
- FC.1, leve de la revisión: `check.horizon` promedia la luminancia de celdas transparentes sin mirar el alfa (las demás primitivas las tratan como fondo).
- FC.2, leve de la revisión: `load_rules` lanza `AttributeError` si `acceptance` no es un objeto y, sin `rules`, da «not a list» con `id: "?"`; debe ser `check.bad_rules_file`.
- FC.2, leve de la revisión: `gimg check --project` con una hoja sin `acceptance.rules` da `check.no_rules` con `piece="None"`; falta un error propio para la hoja sin reglas.
- FC.2, leve de la revisión: `validate_rule` acepta `min`/`max` con `NaN` o `Infinity` (regla que nunca se cumple); rechazar con `math.isfinite`.
- FC.2, leve de la revisión: `horizon` en imagen plana da `y: 0.0` y `strength: 0.0`, y la evidencia dibuja una línea en la fila 0; no dibujarla si `strength == 0`.
- FC.2, observación: el guardado de la hoja (`brand/sheet`) no llama a `rules.validate`; una hoja puede guardarse con reglas que luego fallan en `check`.
- 0.11.0 paso 3 (FM.T, sin arreglo barato y seguro): `tray.refresh` corre en `count_all` (la pastilla de la cabecera, sondeo de 3 s) y lee un pedido por tarea pendiente (`_stale` -> `orders.get` + `order_stamp`, que lee también los fallos). Solo cuesta con muchas tareas pendientes; cachear por pedido o por mtime del `tray.json` arriesga servir un sello viejo, así que se deja hasta medir con una bandeja grande de verdad.
- 0.11.0 paso 4b: falta una ruta del servidor para sustituir la respuesta de una tarea contestada; hoy «Editar y aplicar» hace rechazar → contestar → aplicar y deja una nota `rejection` («Editada por la persona») en la tarea.
- 0.11.0 paso 4b: el filtro de la bandeja no se escribe en la URL (`?f=` solo se lee); al recargar o volver atrás vuelve a «Pendientes».
- 0.11.0 paso 4b: los formularios de respuesta por tipo (sujeto con `brand-prompt.js`, veredicto por rasgo, fila de troubleshooting, elección) siguen siendo un JSON a mano en «Responder yo» y «Editar y aplicar»; y «Pedir sujeto» no está en el diálogo de «Nuevo pedido» (la API exige un pedido ya creado).
- 0.11.0 revisión pasos 3-4 (a): `order-view.js`, el botón «Pedir elección» debería usar la misma condición de nota >= 7 que el contexto de `choice`.
- 0.11.0 revisión pasos 3-4 (c): `TYPES` y `REASON_MAX` están copiados en `tray-tab.js` y en `api-mock.js`.
- 0.11.0 revisión pasos 3-4 (d): «Volver a pedir» pierde una pregunta o un `context` personalizados de la tarea caducada.
- 0.11.0 revisión pasos 3-4 (e): el sondeo de la cola llama a `refreshTray` sin número de secuencia; una respuesta lenta puede pisar a una nueva.
- 0.11.0 revisión pasos 3-4 (g): `TrayCreate` hereda de `TrayRoutes` y repite sus 8 tests.
- 0.11.0 revisión pasos 3-4 (h): la pastilla lleva a la bandeja vacía del proyecto actual cuando hay pendientes en 2 o más otros proyectos; y `POST …/tray` devuelve 201 también para una tarea ya existente.
- 0.11.0 revisión paso 5 (c): `gimg/delivery.py` `delivered_file`: tras un `redeliver` con la carpeta de la pieza cambiada, `deliveredTo` podría apuntar al archivo viejo (sin confirmar; la rama del manifiesto ya tiene prueba, FM.T).
- FM.T, punto 6: `gimg agent todo --by` ya no tiene valor por omisión (sin él no se marca la lectura), pero el botón «Copiar la orden» de `tray-tab.js` (L72) copia `gimg agent todo` sin `--by`; ponerle `--by claude` (y su texto en el mock) cuando se toque el JS.
- FM.T leve 5: `choice` usa `grade.PASS_SCORE` global, pero `pendiente/` y el descarte usan `brand.discardBelow` del proyecto (`orders._discard_config(project)[1]`); unificar.
- FM.T leve 8: `cli.arg.agent_by` en `en.json`/`es.json` (~L1823) aún dice «quién contesta, o quién lee», y solo lo usa `agent answer` en lo que contesta; ajustar el texto.
- FM.T leve 9: `docs/interfaz/marca.md` L287 y L487 muestran `gimg agent todo` sin `--by` junto a «Última lectura (Claude)»; añadir `--by claude`.
- **Cola nocturna del 2026-12-14 (`docs/records/cola-nocturna-2026-12-14.md`), dudoso:** (a) las ocho piezas van con `flux2-klein-4b-q8` por orden de la sesión principal («Z-Image no utilizable»), pero `gimg doctor` da `zimage-turbo-q6` instalado, el Qwen3 existe desde el 8-dic 22:07 y hay intentos de Z-Image hechos después: confirmar, y si FLUX graba pobre, repetir con los mismos JSON sin `--model`; (b) img2img de FLUX a 0,35 (fila 74) y 0,55 (fila 76) no estaba probado en este proyecto: al mirar lo generado (#2054, #2062, #2063; notas en `nota-marca-autoaprobacion.md`), comprobar que conserva el mar q1670 y la q1438; (c) fila 75: «MK más pequeño» resuelto en altura (caja 48 frente a 60, trazo 12 igual), a confirmar por la persona; (d) el PNG del OG de Inicio cayó a paleta de menos de 128 colores para bajar de 300 KB (por eso hay un `.jpg` al lado en `entregas/galivelop/`): elegir formato o subir el tope; (e) el monograma GV del acabado es copia de `galivelop/public/marca/gv-logo.svg`, que difiere del de `Portal-Galivelop`; (f) sin hacer: entregar en gvsd (P-gqhy1q, P-1ksw3b, P-mvhw87), filas 74-76 en `docs/marca.md` del Portal y elegir candidatos.
- **0.12.0 instalador, lo que queda de los leves de bloque y fase 1 (2026-12-15; el resto, hecho en 0.12.1 FM.I), `gimg/appinstall.py`:** (15) `uninstall` con `OSError`: cerrado en FM.J como no reproducible (el manifiesto se borra el último y los pasos se repiten). (23) `_prune` conserva solo la versión anterior: se queda así en FM.J, porque `test_update_to_new_version_keeps_the_previous_and_prunes_older` cuenta con ello. Observaciones: el sha256 sale de la misma release (detecta corrupción, no autenticidad); instalar desde el flatpak de VS Code guarda la app en su XDG y `gimg app status` en otra terminal dice «no instalada»; `--purge` borra una carpeta de otro nombre que contenga `install.json` (p. ej. `GIMG_DATA_HOME=~/Documents` tras instalar ahí); el servicio y el worker arrancan con `sys.executable -m gimg`, que pone el cwd en `sys.path`.
- **0.12.0 instalador, leves de la revisión de bloque de los pasos 3-4 (2026-12-14):** (17) `install.sh` descarga y verifica el tar.gz, pero `gimg app install` vuelve a descargar la misma release (doble descarga, y la cabecera de `install.sh` dice «del propio tar.gz»): añadir `gimg app install --archive <ruta> --sha256 <hex>` o corregir la cabecera; ningún test corre el relevo real `install.sh` → `gimg app install`. (18) `tests/test_ui.py` `AppScreen`: varios tests buscan texto fuente (`assertIn("canUpdate: …", view)`); probar `summarize()` (pura, exportada) con una tabla y quitar los greps que repiten el test de navegador. (19) `restartBody` nombra `gimg serve --stop` y `gimg ui`, que no existen si `~/.local/bin` no está en el PATH; avisarlo en la pantalla. (20) `GET /api/app` hace una llamada anónima a la API de GitHub por petición (60/h) y «Comprobar de nuevo» la hace alcanzable desde la UI; cachear unos minutos.
- **Test inestable (2026-12-14):** `tests/test_ui_browser.py` `DeliveryScreen.test_replacing_the_delivered_one_asks_with_both_images` falla a veces con `timeout waiting for: document.querySelector('dialog.confirm[open]')` (2 de 4 pasadas, con la máquina cargada por el pre-push en paralelo); solo, pasa. No es de 0.12.0. Probable causa: espera corta del diálogo; subir el plazo o esperar al evento.
- **Test intermitente (2026-12-16, CI del PR #71):** `tests.test_ui_browser.BrandDiscards.test_a_discard_leaves_the_gallery_for_the_folded_section_and_comes_back` falló una vez en el CI (un `GET …/attempts/1/measure` de `tarkor/orders/og/portada/d1` devolvió 500) y pasó al repetir el job sobre el mismo commit; el 500 es de otra petición que el test no espera. Si se repite, mirar la carrera entre cerrar el pedido y `measure`.
- **0.12.1 FM.I, observaciones de la revisión del barrido de leves (2026-12-16):** (El `ResourceWarning` que hacía fallar `test_batch_flag` en el check completo venía de `HTTPError` sin cerrar en `test_appinstall`: arreglado con `addCleanup(err.close)`.) El resto, hecho en FM.J.
- **0.12.1 FM.I, observaciones de la fase 1 sobre el barrido de leves (2026-12-16), `gimg/appinstall.py`:** (2) un servicio del repo con la misma versión instalada da el aviso (se compara por versión, no por ruta): cerrado como aceptable (persona, 2026-12-17). ((1) aviso de `--purge`, (3) `_remember` y (4) carpetas del rollback, hechos en FM.J.)
- **0.13.0, leves de la espera de la GPU (2026-12-17):** los siete pasan a GR.4, barrido de la versión siguiente (`docs/plan/fm.md`, «GR.4»; Q-67).
- **0.15.0 paso 4, leves de la revisión (2026-12-21):** (1) el marcador del bloque de `gvig/brandsheet.py` (`MD_START`) sigue diciendo «do not edit by hand: gimg brand md --write», orden que deja de existir en la 1.0.0: cambiar solo el texto visible manteniendo `MD_PREFIX` (comprobar que el reconocimiento de los hoja.md existentes no depende del texto entero); (2) `tests/test_gvig_rename.py` no vigila locales, README, `docs/api.md` ni `.claude/`: un `gimg` nuevo en textos pasaría; ampliar `SCANNED` con su lista de alias (y quitar del docstring el paso «texts», ya sin entradas). Antes de la 1.0.0.
- **0.15.0 paso 5, leves del ensayo (2026-12-23):** (1) tras un `gimg app update` desde la 0.14 y antes del primer
  `gvig ui`, `gvig doctor` da FALLO por falta del lanzador `gvig` y propone `instalar.sh --only-cli`, que lo fija a la
  carpeta de esa versión (funciona; la siguiente actualización lo reescribe): con la aplicación instalada, proponer
  `gvig ui`; (2) `gvig app status` dice «hay una actualización» si lo instalado es más nuevo que lo publicado
  (`appinstall.status` compara con `==`): usar `_version_key`, como `update`; (3) tras migrar, `machineProfile` de
  `config.json` sigue con la ruta absoluta de `~/.config/gimg/` y solo vale por el enlace: reescribirla al migrar, o
  que `doctor` avise, antes de que alguien borre el enlace (1.0.0).
- **gw 0.11.0, leves de la fase 1 (2026-12-23), `checkWrapper` de `.claude/gw.json`:** (1) la espera de la plaza de CPU no
  tiene tope y cuenta dentro de los 90 min del push; quién la tiene, con `gvrun status`; (2) no envolver `check.sh` ni el push
  con otro `gvrun hold cpu` (con una sola plaza se esperaría a sí mismo). Para el flujo: `doctor.py` solo mira la primera
  palabra del `checkWrapper` (`sh`), y `whole-read.py:880` toma por `git add` un `git --no-pager grep add <archivo>`.
- **Visor a tamaño grande de `gvig ui` (2026-12-24), leve:** el marco de foco del botón Cerrar/Close queda cortado por abajo
  (visto a 1600×900 con escala 2, al hacer las capturas de P-wf1y7h).
- **0.16.0 paso 1, leves de la revisión de bloque (2026-12-24), `installer/`:** (1) `marca.rs:436` no compara `--ok`,
  `--warn` ni `--bad` con `tokens.css`; (2) `tema.rs:164` `GROSOR_FOCO` es 2 y `--focus-w` 3px; (3) `tema.rs:141`
  `PESO_CUERPO` sin usar; (4) `boton.rs` trae `Clase::Normal`, `Principal`, `desactivado`, `id` y `autofoco` sin uso ni
  test (usarlos en los pasos 3-4 o quitarlos); (5) sin test `contorno_chaflan` (`tema.rs:183`) ni `tema_de`
  (`tema_linux.rs:10`); (6) `tema.rs:245`, comentario roto por el recorte; (7) `textos.rs:1` atribuye a `docs/marca.md`
  reglas de voz que no dice; (8) `marca.rs:657`, URL de ejemplo de GVTerm; (9) `cargo.sh:19-22`: el `rustup` de pacman no
  trae `~/.cargo/env` y `sh` aborta (no probado en un contenedor nuevo); (10) `app/Cargo.toml:29`, `blocking` sin versión
  exacta, fecha ni fuente. Para el paso 5: el `.desktop` del instalador y el de `gvig app install` (`APP_ID`) chocan.
- **0.16.0 paso 2, leves de la revisión de bloque (2026-12-24), `installer/nucleo/`:** (1) `curl` y `wget` solo se prueban
  con `Falso` (`estado.rs:185`): falta una prueba real contra un servidor local; (2) con un lanzador `gvig` roto el estado
  es solo un error, sin versión publicada ni intento con `gimg` (`estado.rs:133`): decidirlo antes del paso 3; (3) la
  prueba de humo puede ejecutar otro `gvig` desde la carpeta actual (`estado.rs:536`, falta `env --chdir`); (4) mensajes
  de error solo en español (`estado.rs:43` y `:95`, `ejecutor.rs:39`): en el paso 3, traducir por variante en `textos.rs`;
  (5) `serde_json` y `tempfile` sin versión exacta, fecha ni fuente, y el 403/429 de GitHub tampoco; (6) URL de la release
  y orden de versiones copiados de `appinstall.py` sin test que avise si divergen; (7) nada llama a `cerrar()` todavía:
  conectarlo en el paso 3 o quedan hijos huérfanos (`ejecutor.rs:176`); (8) la rama de `wget` no fuerza HTTPS en las
  redirecciones (`estado.rs:224`).
- **`gvig --json app status` (2026-12-24):** los errores salen como texto por stderr (salida 1), no en JSON, y con
  `published: null` se pierde el motivo.
