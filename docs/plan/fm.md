# FM en detalle (proceso de marca, D41)

Sacado de `docs/plan.md` el 2026-11-18 (retro de tokens de 0.7.0, P2): el detalle de cada fase o versión vive
en su archivo y `docs/plan.md` guarda el puntero.

Pedido de la persona del 2026-11-16: que todo lo que se genera en un proyecto vaya bajo su marca u hoja de estilo,
con el mismo proceso que se sigue hoy a mano con el agente (hoja, prompt en su orden, cola, intentos, troubleshooting),
lo más determinista posible y dejando al agente solo lo que pide criterio. Contrastado el 2026-11-16 con la auditoría
del código, una búsqueda en la web (DTCG 2025.10, CIEDE2000, despill de croma, patrón de interrupción humano/agente),
los repos del Portal y del flujo, y un diseño de interfaz (`docs/interfaz/marca.md`). **Borrador:** las decisiones
marcadas «(abierta)» son de la persona.

### Qué cambia

1. **La hoja como datos.** Cada proyecto puede declarar `brand.sheet` en `galivelop-images.json`: ruta a un
   `marca.json` dentro de su raíz (D25), con esquema propio `gimg/schemas/brand-sheet.schema.json` y `schemaVersion`,
   que reutiliza los `$defs` compartidos (`tests/test_examples.py`). Lleva:
   - **paleta por papeles** (papel, tinta, acento, halo, retícula), en forma DTCG (`$value`, `$type`); los tonos
     hondo y oscuro del acento no se guardan, se calculan como `tonos.ts` del Portal (OKLCH, 4,5:1), con un test
     cruzado contra sus valores; `brand.palette` pasa a derivarse de la hoja cuando la hay;
   - **registros** (grabado, línea simple): bloque de prompt, frase de cierre y frase de paleta con hex;
   - **vetos**: palabras, motivos y colores fuera de tinta, con **excepciones atadas al tipo de pieza** (el faro solo
     en las 06, el barco solo en la 19; la grúa entra en la excepción de las 06, persona, 2026-11-17);
   - **tipos de pieza** (logo, icono, portada, fondo, marco…): perfil, registro, croma sí/no y color, seed y count por
     defecto, paso de taller siguiente y destino de entrega; el tipo puede llevar su propio cierre, su frase de paleta,
     su rango de palabras y la posición de la zona limpia (`cleanZone`: `beforeRegister`, por defecto, o `afterClosing`, al final del cierre)
     (persona, 2026-11-17), porque los pedidos aprobados (las 06, la 19) tienen cierre y frase propios;
   - **aceptación**: rasgos medibles con peso y referencias aprobadas, `autoDiscard` (apagado por defecto) y
     `unmeasured`, la lista de rasgos que solo juzga alguien (horizonte, motivo repetido, glifos) con rótulo es/en;
   - **herencia** `extends: "<proyecto registrado>"`: por nombre, no por ruta; gimg lee la hoja del padre dentro de la
     raíz del padre con la misma guarda (D25). Los productos declaran solo acento y motivo.
   El Markdown (`docs/marcas/<p>/hoja.md`) queda como lectura humana y un test comprueba que coincide con los datos.
2. **Dos modos sobre el mismo motor, no dos sistemas.** El modo es del pedido y cada intento guarda el suyo.
   - **Pieza de marca** (por defecto si hay hoja): la persona escribe solo el sujeto y la zona limpia y elige el tipo
     de pieza; gimg monta el prompt en el orden de la hoja (sujeto → zona limpia → registro → cierre → paleta), lo
     comprueba y **bloquea** con el motivo, pone croma, seed y count, mide y cuenta fallos. El `style` del perfil no se
     añade: el registro lo sustituye. No hay «encolar de todos modos»: la salida es «Pasar a imagen libre», que copia
     el prompt montado y queda apuntada.
   - **Imagen libre**: como hoy (`prompt` + `style` del perfil); la comprobación de la hoja **avisa sin bloquear**.
3. **El pedido** gana `mode`, `piece` y `subject` opcionales; `prompt` sigue valiendo (los pedidos de hoy son
   libres). El prompt montado se guarda en el intento con `sheetVersion` (hash de la hoja resuelta), para repetirlo.
4. **Tanda = una entrada de la cola con su count.** No hace falta otro concepto: los intentos llevan el id de la
   entrada que los generó y la cola y la galería los agrupan; mover y vaciar ya trabajan por entrada.
5. **Fallo y contador** (persona, 2026-11-16: valen **los dos criterios**). Hay fallo cuando la persona dice «Ninguno
   vale» o descarta todos los intentos de una tanda, con motivo, **o** cuando una tanda no tiene ningún intento que
   llegue a **5** de nota, sin que importe el orden (desde que exista la nota, y solo con la nota calibrada; persona,
   2026-12-05, Q-18/19). Al **tercer fallo seguido** el pedido se bloquea hasta apuntar una fila de troubleshooting (motivo, cambio de sujeto), que pone
   el contador a cero; un intento de 5 o más también lo pone a cero. El contador vive en `order.json`. Al escribir el
   sujeto, la comprobación avisa si coincide con uno que ya falló. El «No» a mano lleva motivo (los `unmeasured` más
   «colores», «marco», «otro»). Umbrales, número de fallos y el resto de valores de una pieza son **configurables con
   valores por defecto** (persona): la hoja los fija por tipo de pieza y el pedido puede cambiarlos, y la interfaz
   marca lo que difiere de la hoja.
6. **Nota 0-10 (punto 10).** Sobre `measure()`: ajuste a paleta con CIEDE2000 (stdlib), luminancia y saturación frente
   a las referencias, marco en el borde y densidad de grabado; desglose por rasgo y los `unmeasured` como «No
   medido». Se calcula en el trabajador al terminar el intento. Primero se investiga si separa: pasa si las aprobadas
   del Portal (q311, q628, q635) sacan 7 o más y los descartes del troubleshooting menos. Hasta entonces, **descarte
   propuesto** («Descartar los N»), no automático (persona, 2026-11-16). Una tanda **se para sola en cuanto un intento
   saca 9 o más** (persona): los intentos que quedan de esa entrada de la cola se cancelan.
7. **Descartar mueve el archivo** a `discarded/` del pedido, con nota y motivo, recuperable; vale para el descarte a
   mano. El manifiesto y `chosenHistory` no se tocan: un intento elegido no se puede descartar sin deshacer antes.
8. **Recursos del proyecto** (persona, 2026-11-16): lo ya generado y aprobado (de gimg o archivos de la persona) se
   puede usar en el diseño de cada proyecto: como referencia de la nota, como capa de una composición y, desde la
   interfaz, añadido a la hoja con «Usar como referencia». La hoja se edita también desde la interfaz.
9. **Recortar (punto 9) y taller enlazado:** el tipo de pieza dice qué paso sigue (recortar, quitar fondo, pasar a
   SVG) y el taller (`brand-workshop.js`) se abre con `?piece=`.
10. **Entrega por tipo de pieza** (también para los pedidos libres de un proyecto con hoja, persona): destino `<raíz>/<carpeta>/<slug>/` con `aprobadas/`, `pendiente/`, `descartes/` y
   `svg/` y su LEEME, como `piloto/portal-marca/`; ancho, formato y postproceso del tipo. Sustituir una aprobada
   guarda la anterior en `aprobadas/` (como `reemplaza.sh`). Nunca en `public/` del Portal: lo copia su sesión.
11. **Bandeja del agente:** lo que pide criterio sale como tarea (`id`, `kind`, entrada, esquema de respuesta,
    estado, `resolvedBy`), validada al contestar: escribir el sujeto desde un encargo, juzgar los `unmeasured`,
    rediseñar tras tres fallos, elegir entre candidatos ≥ 7, escribir la hoja inicial desde la biblia. `gimg agent
    todo` da JSON y `gimg agent answer` contesta; la persona siempre puede «Responder yo». Hoy la atiende Claude;
    con F6, Ollama sobre el mismo contrato. Nada se aplica solo: la persona confirma.

### Reparto: qué es determinista y qué no

| gimg (script, con test) | Agente o persona (criterio) |
|---|---|
| Resolver la hoja y su herencia; derivar paleta y tonos | Escribir la hoja inicial desde la biblia del proyecto |
| Montar el prompt; comprobarlo (vetos, colores, orden, longitud 120-200 palabras, negaciones solo en el cierre) | Escribir el sujeto y la zona limpia |
| Croma, seed y count por tipo; agrupar la tanda | Juzgar horizonte, motivo repetido, glifos |
| Medir, nota, descarte propuesto, mover a `discarded/` | Elegir entre candidatos que pasan |
| Contar fallos, bloquear al tercero, avisar de sujetos fallidos | Rediseñar tras tres fallos (fila de troubleshooting) |
| Recortar, quitar fondo, SVG, entrega con LEEME | Decidir qué se sustituye en la entrega |

### Versiones

Cada versión trae CLI + API + su parte de interfaz (`docs/interfaz/marca.md` §5, que sigue el orden anterior),
CHANGELOG es/en, README «Versión», `docs/api.md` y su release (`releases.py bump`). Orden (2026-11-16, tras las
respuestas de la persona): recortar primero, porque no depende de la hoja y hoy se hace a mano; la pieza de marca
antes que la nota, porque el contador ya funciona con el fallo a mano y la nota solo le añade el criterio de «menor
que 5». La nota se calibra con lo que ya hay (aprobadas y descartes del Portal) y con lo que junten 0.8.0 y antes.

| Versión | Qué trae | Pasa si |
|---|---|---|
| **0.6.0 Recortar** | Punto 9: `gimg crop`, intento derivado, «Llevar a otro pedido», `crop-editor.js` | Las portadas 06 y los iconos 07 de una hoja 2×2 salen recortados sin tocar archivos a mano |
| **0.7.0 Hoja como datos** | Esquema `brand-sheet` con `extends`; `gimg/brandsheet.py`; `gimg brand init`, `gimg brand prompt` y `gimg brand lint`; migrar el Portal y sus productos (y corregir la retícula de `hoja.md`, que no coincide con el CSS del Portal); hoja.md ↔ datos; pestaña Marca con Hoja y Comprobación, «Probar un sujeto», Piezas por tipo | `brand prompt` reproduce los prompts aprobados del Portal desde su sujeto; `brand lint` rechaza los descartes de vetos del troubleshooting por su motivo |
| **0.8.0 Pieza de marca** | Modo en el pedido y en el retoque; montaje y comprobación en el servidor; tandas agrupadas y parada con 9; contador de fallos a mano, bloqueo y troubleshooting; esquema de la tarea de bandeja fijado | Un pedido de marca del Portal hecho de principio a fin desde la interfaz, sin escribir el prompt entero |
| **0.9.0 Nota y descarte** | Investigación y nota del punto 10 en el trabajador; desglose; descarte propuesto y mover a `discarded/` recuperable; `autoDiscard` por proyecto tras calibrar; el contador suma el criterio de nota (tanda sin ningún intento de 5 o más, con la nota calibrada) | El «pasa si» del punto 10 |
| **0.10.0 Taller, recursos y entrega** | Tira de pasos al taller por tipo de pieza; recursos del proyecto y «Usar como referencia»; editar la hoja desde la interfaz; entrega por carpetas con LEEME y sustituir sin perder; «Recalcular notas» con su backend (aplazado de la 0.9.0, Q-17); nota informativa de lo libre de un proyecto con hoja (aplazada de la 0.9.0; persona, 2026-12-05, Q-20) | Una pieza del Portal entregada en su carpeta sin tocar archivos a mano |
| **0.11.0 Bandeja** | `gimg agent todo/answer`, API y pestaña Bandeja; F6 la atiende con Ollama después; barrido FM.S de los 7 leves de entrega (`delivery.py`, `delivery_folders.py`, `worker.py`; `pending.md`, 0.10.0 paso 2; la persona escoge cuáles) | Una tanda con un juicio pedido y contestado desde la bandeja |
| **FM.T Barrido de la Bandeja** (aprobado 2026-12-13, retro de 0.11.0; antes de 0.12.0) | `gimg/tray.py`: `add` sin reescribir, entrada sin `id`/`state` → `GimgError`, `order_stamp` con la nota del intento, coste de `refresh` en el sondeo, `_GOOD` desde `grade.PASS_SCORE`; `gimg/cli.py` `agent todo`: marca de lectura solo con `--state pending`, `--by` sin valor por omisión, bandeja corrupta no aborta las demás; pruebas que faltan del paso 5 (`_sync_delivery`, `qualifies`, `delivered_file`). Leves en `pending.md`. | Cada leve con su test que falla sin el arreglo |
| **0.12.0 Instalador** | Pedido de la persona del 2026-12-05: instalar la app sin clonar el repo ni usar la terminal, en Linux y la Steam Deck, sobre `instalar.sh` (hoy: lanzador, motor y modelos): descarga desde la release, acceso directo en el menú, actualizar y desinstalar sin perder datos ni modelos. Windows y macOS siguen en F7 (`docs/plan.md`). **Con Freya, como galivelop-ade** (decidido por la persona el 2026-12-05; a esa fecha su instalador, T32, está pendiente y sin código, y la referencia de funciones es la de su hoja de ruta: instalar, actualizar y quitar desde las releases, versión instalada y publicada, marca): instalador gráfico en Rust, compilado y publicado como asset de la release; la app sigue siendo Python solo stdlib (D6) Referencia, según la persona (2026-12-10): `galivelop-terminal` ya tiene un instalador acabado y funcional; mirarlo al empezar esta versión. | En una Deck sin el repo: instalar desde la release, abrir desde el menú, `gimg doctor` en verde, actualizar y desinstalar conservando los datos (manual, persona) |

### 0.8.0 en pasos (2026-11-26)

La interfaz de 0.8.0 es la fila «0.7.0 Pieza de marca» de `docs/interfaz/marca.md` §5 (su numeración va una por
detrás). Cada paso, con sus tests, su commit y la API en `docs/api.md`; revisión de bloque tras los pasos 2 y 4.

1. **Pedido de marca (backend):** `mode` (`brand`|`free`, sin él `free`), `piece`, `subject`, `cleanZone` en el
   pedido; en marca el servidor monta y comprueba (`brand.blocked` con los errores), el perfil, la semilla, el count
   y el modelo salen del tipo de pieza, no se añade el `style`; el intento guarda `mode` y `sheetVersion`; «Pasar a
   imagen libre» cambia el modo del pedido y lo apunta; en libre con hoja, la respuesta trae los avisos. CLI y API.
2. **Tandas:** la entrada de la cola lleva `batch:{id, index, size}` y el intento su `batch`; mover y cancelar por
   tanda (API y CLI); parada de la tanda con una nota de 9 o más (el mecanismo; la nota llega en 0.9.0).
3. **Fallos y troubleshooting:** «No» con motivo y «Ninguno vale» de una tanda; `failures` en `order.json`; al tercero
   seguido, bloqueo (`order.troubleshooting`, tandas retenidas en la cola); filas de troubleshooting como datos, que
   ponen el contador a cero; `extend`; `known` de `brand prompt` con los términos de las filas.
4. **Esquema de la tarea de bandeja** (`agent-task.schema.json`): los cuerpos de respuesta (sujeto, fila de
   troubleshooting, juicio por rasgo) son los de los formularios de los pasos 3 y 5.
5. **Interfaz:** conmutador de modo en `new-order.js` y `retouch-panel.js` con `brand-prompt.js`; `check-list.js`
   extraído; tandas en la cola y en la galería; distintivo Marca/Libre; «No» con motivo, «Ninguno vale», marcador de
   fallos, `troubleshoot.js` y subpestaña Troubleshooting; aviso «ya falló antes».
   **Hecho (2026-11-26, 5a-5c).** Fuera por diseño: nota/desglose y descartes (0.9.0) y «Pedir rediseño a la bandeja»
   **Barrido previsto para 0.9.0 (aprobado el 2026-11-26, retro P1):** `troubleshoot.js` y `brand-prompt.js`: foco que cae en
   `body` al cancelar `confirmAction` (l. 55); aviso de Problema vacío envuelto en «Algo falló:» (l. 47); `ui.ts.count` sin
   singular (l. 84); `aria-live` sobre todo el contenedor (l. 72); `rowLabel` devuelve `row.key` (`brand-prompt.js:26`).
   (0.9.0/F6, con la bandeja). «Una tanda más»: una sola vez por ciclo de fallos (`order.extend_used`).
   **Para 0.9.0 (aprobado el 2026-12-05):** pruebas de navegador en la Deck: traer el soporte de Firefox por BiDi
   (`0fc31f4`; le falta `BidiPage.close`), porque `tests/browser.py` solo busca Chrome y aquí se saltan.
   **Hecho (2026-12-05, `90118ba`).**
   **Barrido para 0.10.0 (aprobado el 2026-12-05):** `orders.py`: `plan_attempt` al pasar a libre deja `piece`,
   `subject`, `cleanZone` y `sheetVersion`; `apply_changes` sobre un pedido ya libre encola con el prompt de la
   petición y conserva el primero (confirmar si se quiere).
   Sumado al barrido (retro de v/0.9.1, R3, 2026-12-10): (a) `orders._fail_whole_batch`, `failures.fail_batch` y
   «Ninguno vale» saltan los borradores (Q-29 a medias); (b) la «Public API» de `orders.py` cuenta `scoreFailed` y
   `modify_moving`.
   **Tarea de 0.10.0 (retro de v/0.9.1, R2, aprobada el 2026-12-10):** `gimg queue list --id N` (repetible): solo las
   entradas pedidas, también con `--json`.
6. **Cierre (hecho, versión 0.8.0):** CHANGELOG es/en, README «Versión», `python3 releases.py bump X.Y.Z` (sube `__version__`, los dos CHANGELOG y la «Versión» de los README: no se editan a mano); recorrido con mando en la Deck (pendiente de la
   persona, riesgo de abajo) antes de `main`.

### 0.12.0 en pasos (2026-12-14)

Decidido por la persona (2026-12-14, tras leer el instalador de `galivelop-terminal`: es una app Rust que gestiona un
plugin, **no** descarga ni verifica ni crea `.desktop`; solo su empaquetado en CI es reutilizable): primero la lógica
en Python solo stdlib (D6), probable aquí; el instalador gráfico en Rust (Freya, `cargo-packager`, AppImage/.deb como
asset de la release, modelo `paquetes.yml` de la terminal) después, como envoltorio, compilado solo en el CI (esta
Deck no tiene `cargo`) y probado a mano por la persona. La release ya sube `galivelop-image-generator-vX.Y.Z.tar.gz`,
`galivelop-product.json` y `SHA256SUMS`.

1. **Núcleo** (`gimg/appinstall.py`): versiones en `<datos>/app/<versión>/` con enlace `current`, lanzador
   `~/.local/bin/gimg` hacia `current`, `.desktop` e icono (`docs/icono.svg`) en `~/.local/share/applications` y de
   iconos, manifiesto `<datos>/install.json`; descargar el tar.gz de la release de GitHub, verificarlo con `SHA256SUMS`,
   extraerlo sin escapar de la carpeta; `install`, `update`, `uninstall` (conserva datos y modelos; `--purge` los
   borra con confirmación) y `status` (instalada frente a publicada). Red inyectable para los tests.
2. **CLI:** `gimg app install|update|uninstall|status` (+ i18n es/en/gl) y `gimg doctor` dice cómo está instalada.
3. **Arranque sin clonar:** `install.sh` como asset de la release (curl, sha256, extrae, llama al paso 1 y luego motor
   y modelos); `release.yml` lo sube y lo mete en `SHA256SUMS`; `galivelop-product.json` pasa a instrucciones sin clonar.
4. **Interfaz:** pantalla «Aplicación» (versión instalada y publicada, Actualizar) en la interfaz web.
5. **Docs y release:** README es/en, CHANGELOG, `docs/api.md`, plan; revisión, retro y release.
6. **Después (0.12.x):** instalador gráfico Rust como asset (AppImage/.deb), solo CI + prueba manual.

### 0.13.0 en pasos (2026-12-17)

Elegida por la persona el 2026-12-17: puntos 1, 2 y 3 de P-9b9n0p (`galivelop-runtime`), más FM.K y FM.L (apartado
siguiente). El punto 4 (base del servidor y lanzador de grun) queda fuera. Cada paso, con sus tests y su commit; PR a
`v/0.13.0`.

1. **GR.1, copia de `grun`:** `gimg/_vendor/grun` entera (fuente `bb11404d365b`, `main` de runtime), fijada por
   `tests/test_grun_vendor.py`. Los tests usan su propio `GALIVELOP_STATE_HOME` y un Ollama cerrado
   (`tests/__init__.py`). **Hecho (2026-12-17).**
2. **GR.2, el recurso `gpu`:** **Hecho (2026-12-17).**
   - El motor declara qué recursos usa: `SdCppEngine.resources = ("gpu",)`; el falso, `()` (nunca espera a la GPU).
   - `SdCppEngine.generate` lo toma **antes** de mirar la memoria y Ollama y lo suelta al acabar `sd-cli`; el hijo lo
     hereda (`pass_fds=slots.thread_fds()`), así que un worker matado no deja la GPU «libre» con `sd-cli` vivo. La copia
     de la imagen, la composición y la nota van sin la GPU tomada.
   - El worker lo toma por fuera en cada intento de `_generate_waiting_memory` (el del motor es reentrante): así la
     espera atiende a cancelar y a la pausa (la entrada vuelve a la cola en su sitio), y entre reintentos por falta de
     memoria la GPU queda suelta. Esperar a la GPU **no caduca ni pausa la cola** y no cuenta para `timeoutS`.
   - Mientras espera, la entrada lleva `gpuWait` `{app, pid, entry, sinceS}` (como `memoryWait`; se quita al tomarla).
   - Si el candado no se puede tomar por un error (`resources.json` roto, carpeta de estado sin permiso), no se genera
     sin él: `engine.gpu_lock` con el motivo, la entrada vuelve a la cola y la cola se pausa, como con la memoria.
   - **Ollama ocupado** (decisión de la persona, 2026-12-17): si otra aplicación suelta la GPU con modelos cargados en
     Ollama, el worker espera y reintenta como con la memoria (mismos plazos, un solo reloj, GPU suelta entre intentos,
     `ollamaWait` `{models, sinceS, limitS}`), y nunca los descarga con `engine.ollama: abort`. Ollama se mira antes
     que la memoria: si sus modelos la ocupan, la causa que se dice es Ollama. Al agotarse, la entrada
     vuelve a la cola con `engine.ollama_loaded` y la cola se pausa. Se descartó descargar el modelo (regla 4 de
     `docs/protocol/ollama.md` de runtime) para no quitar el narrador del juego.
3. **GR.3, registro y doctor (hecho, 2026-12-17):** `service.run` se registra (`registry.registered("gimg", "server", port=<el real>)`)
   mientras sirve, y lo quita también con la segunda señal (`os._exit`). `gimg doctor` añade la comprobación `grun`
   (`grun.doctor.diagnose(<datos>, app="gimg")`): libre u ocupada y por quién; problemas y avisos, en `warn`, salvo
   `bad_resources`, que no deja generar (`fail` con el motor real). Un fallo del propio diagnóstico nunca rompe `doctor`.
   Decisiones: `diagnose` no recibe la cola de gimg sino una carpeta que no existe (`<datos>/.grun-no-queue`), y se
   descartan `queue_unreadable`, `orphans` y `lock_unknown` (los candados de la cola no son de grun; gimg recupera sus
   huérfanas solo); `ollama_without_gpu` también, porque lo cubre la comprobación de Ollama (y con `engine.ollama:
   ignore` no se mira). `machine_holder_unknown` sale como WARN, sin línea OK. Todo valor que viene de grun se limpia
   (`_plain`) antes de llegar al `Check`.
4. **Cierre:** CHANGELOG es/en, README, `docs/api.md`, revisión, retro y release; `gvsd deliver P-9b9n0p` con el commit
   de `main`. **La prueba en la Deck (gimg, gdev, WMF y GVE a la vez) la hace la persona.**

### 0.14.0 · estado del servicio en JSON (P-vmtr1n, 2026-12-21)

Petición de `galivelop-terminal` (T64, Vista Ecosistema), aceptada por la persona (Q-71). `gimg --json serve --status`
añade `schema: "gvig.status/1"`, `engine`, `worker`, `paused`, `model` (y su memoria si se sabe) y `job`, sin quitar
nada; responde en menos de 5 s y sin servicio sigue siendo válido. Rama `claude/status-json` → PR → `v/0.14.0` → PR →
`main`; al cerrar, `gvsd deliver P-vmtr1n --version 0.14.0`. En la misma sesión (Q-72, Q-73), las filas 77-78 del
Portal (P-g9ab36) van a la cola: `docs/records/cola-portal-2026-12-21.md`, rama `claude/cola-2026-12-21`.

### 0.15.0 · renombrar `gimg` a `gvig` (2026-12-21, Q-79 a Q-83)

Decidido por la persona (2026-12-21): antes del instalador gráfico, para que nazca con `gvig`. **Alcance completo**:
la orden `gvig`, el paquete `gvig/`, `python3 -m gvig`, las variables `GVIG_*`, `~/.config/gvig` y
`~/.local/share/gvig`, el lanzador y el `.desktop` de `gimg app` y los textos; el repo sigue siendo
`galivelop-image-generator` (D38). **Alias `gimg` hasta la 1.0.0**: el lanzador `gimg` llama a `gvig` con un aviso
y las `GIMG_*` se leen si no hay `GVIG_*`. **Datos**: al primer arranque, si la carpeta nueva no existe, se mueve la
vieja y se deja un enlace; con trabajo en curso en la cola no migra y lo dice. El contrato de estado ya nace como
`gvig.status/1` en 0.14.0 (Q-83). Se hace en una rama aparte, sin cola generando, con el check completo, y se avisa
por gvsd a los repos que llaman a la orden (Portal, grun, GVTerm) con la fecha de retirada del alias. Pasos
más abajo.

**Dentro, el barrido GR.5** (aprobado el 2026-12-21, retro 0.14.0, P6/Q-88), ya que el renombrado toca todo `gimg/`:
los dos leves de `gimg/worker.py` de `docs/records/pending.md` (`_sync_delivery` corre sin `orders.graded`;
`_show_gpu_wait` toma por sobrante un `gimg` vivo en otro espacio de pids) y el 125 de `grun hold` en
`examples/pilot/ronda.sh`, cada uno con su test que falla sin el arreglo.

**Medido al empezar (2026-12-21):** 5.226 apariciones de `gimg` en 1.005 archivos; 72 en `gimg/`, 101 en `tests/`, el
resto en registros, pedidos de `examples/` y entregas. **Lo histórico no se reescribe**: `docs/records/`, los pedidos
y bitácoras de `examples/*/`, `entregas/`, los CHANGELOG anteriores a 0.15.0 y `docs/questions.md` cuentan lo que
pasó con el nombre de entonces (el alias los cubre hasta la 1.0.0). Sí se cambia lo que se ejecuta o se lee para usar
la app: código, tests, instaladores, locales, interfaz, README, `docs/api.md`, `GLOSSARY.md`, `AGENTS.md` y las guías.

Pasos (cada uno una rama de trabajo → PR → `v/0.15.0`, con commit, bitácora y `/clear`; **sin cola generando**
desde el paso 2):

1. **GR.5** (rama `claude/gr5`), antes del renombrado para que el diff sea pequeño: `_sync_delivery` solo con
   `orders.graded` (y el test de FM.T que hoy pasa sin la llamada, de `pending.md`); `_show_gpu_wait` no llama
   «sobrante» a un pid que no puede asegurar (otro espacio de pids o pid reutilizado: lo dice como posible);
   `ronda.sh` para con mensaje claro ante el 125 de `grun hold`, como ante el 3. Cada uno con
   `red-without-fix.sh`.
2. **Renombrado mecánico** (rama `claude/gvig-rename`): `git mv gimg gvig`, imports, `python3 -m gvig`, la orden
   `gvig` en `cli.py`, nombres de archivos temporales y atributos `data-gimg-*` → `data-gvig-*`, tests y
   `tests/golden`. Las variables pasan a `GVIG_*` con **un solo punto de lectura** (`paths.env("X")`: `GVIG_X` y, si
   no está, `GIMG_X`), con test de las dos y de la prioridad. Carpetas por defecto `~/.config/gvig` y
   `~/.local/share/gvig`. Check completo; un test de búsqueda impide que vuelva un `gimg` fuera de la lista de alias.
3. **Alias y migración** (rama `claude/gvig-alias`; modelo `opus`: mueve datos de la persona): el lanzador `gimg`
   (instalador y `appinstall.py`) llama a `gvig` con un aviso por stderr con la fecha de retirada (1.0.0); el
   `.desktop`, el icono, el autoarranque y el servicio pasan a `gvig` y la actualización quita los viejos. Al primer
   arranque, si `~/.config/gvig` o `~/.local/share/gvig` no existen y la vieja sí: con la cola sin trabajo en
   curso, se mueve y se deja un enlace en la vieja; con trabajo en curso, no migra y lo dice (en `doctor` también).
   Tests con carpetas temporales: migra, no migra con trabajo, no pisa una nueva que ya existe, el enlace funciona
   para un `gimg` viejo, y repetirlo no hace nada. Detectar procesos vivos acepta `gimg` y `gvig`.
   Lo que el paso 2 dejó a este paso (revisión del bloque, 2026-12-21): las carpetas por defecto siguen en
   `~/.config/gimg` y `~/.local/share/gimg` (`paths.py`, `arrancar.sh`, `doctor.py`) y pasan a `gvig` junto con la
   migración, nunca antes; una 0.14.0 que corre `gimg app update` exige `gimg/__main__.py` en el tarball (o un
   `gimg/` de paso que reexporte `gvig`, o una 0.14.x puente que acepte los dos); `app install --version 0.14.0` y
   `install.sh --version 0.14.0` exigen `gvig/__main__.py`: aceptar los dos y escribir el lanzador y el `.desktop`
   con el módulo que trae el árbol; el `PYTHONPATH` de `<data>/app/current` y los trabajadores viejos lanzados con
   `-m gimg`. Lo de `tests/test_gvig_rename.py` marcado `step 3` se cierra aquí.
   **Decidido (2026-12-21, Q-91, Q-92):** el puente es un paquete `gimg/` de paso en el árbol (su `__main__` avisa
   por stderr de la retirada en 1.0.0 y corre `gvig`; se borra en la 1.0.0): la 0.14.0 acepta el tarball y su
   lanzador `-m gimg` sigue hasta que la 0.15.0 lo reescribe. La migración la hace el arranque de la app y del
   servicio (no las órdenes de solo lectura), con un lock; `gvig doctor` dice si falta y por qué. P-d4wrx4 se
   decide tras 0.15.0 (Q-93).
   **Hecho (2026-12-21):** 3a en `065acf8c` (puente `gimg/`, lanzador `gvig` + alias, `refresh_user_files`) y 3b en
   `1d63e456` (`gvig/migrate.py`: estados move/relink/already/conflict, marca `.migrated-from-gimg` para rehacer el
   enlace tras un corte, lock `<base>/.gvig-migrate.lock`, ocupado = servicio, trabajador, entrada `running` o
   estado ilegible; `paths` usa la carpeta vieja hasta migrar; grun registra `gvig` y acepta `gimg`). Un enlace
   `gimg` a otro sitio (tarjeta SD) se mueve tal cual; `serve --status/--stop` no migran; el servicio solo borra
   su registro `gvig`.
4. **Textos y documentación** (rama `claude/gvig-docs`; `sonnet`): locales es/en, interfaz, README es/en,
   `docs/api.md`, `GLOSSARY.md`, `AGENTS.md`, `.claude/gw/gw-opt-ai.md` y las memorias del agente que nombran
   `GIMG_*`; CHANGELOG 0.15.0 con la tabla de lo viejo y lo nuevo.
5. **Prueba en la Deck** (la persona, con la cola parada): instalar 0.15.0 sobre la 0.14.0, comprobar que migra
   `~/.config/gimg` y `~/.local/share/gimg` con sus enlaces, que `gimg` avisa y funciona, que el `.desktop` abre la
   app y que la cola pendiente (#2114-#2118) sigue ahí.
   Comprobar también que una orden `gimg` 0.14 lanzada justo al migrar no arranca un trabajador entre la
   comprobación de cola y el `rename` (la 0.14 no conoce el lock de la migración; ventana pequeña, aceptada).
   **Ensayado por el agente (2026-12-23)** en carpetas aisladas, con copia de la configuración y la cola reales; los
   datos de la Deck no se han tocado. (a) Instalación desde el repositorio, que es la de esta Deck: migra, deja los
   enlaces, `gimg` avisa por stderr, la cola conserva sus 200 entradas y repetirlo no hace nada. (b) Aplicación 0.14.0
   publicada, actualizada con un paquete local 0.15.0: con el servicio vivo no migra y lo dice; parado, migra y el
   `.desktop` pasa a `gvig ui`. La carrera con una orden 0.14 no se ha ensayado. Esta Deck no tiene la aplicación
   instalada (no hay `.desktop`) y #2114-#2118 ya se dibujaron.
   **Hecho en la Deck (2026-12-23), por el agente a petición de la persona**, con las carpetas reales, fuera
   del sandbox: `instalar.sh --only-cli` y `gvig ui` movieron las dos carpetas y dejaron los enlaces; mismos
   archivos y tamaños (4.395 en datos), cola idéntica (200), 40 imágenes de intentos servidas bien, `gimg` avisa
   solo por stderr, `gvig doctor` «Todo en orden», y repetirlo no mueve nada. Generar también va: #2128-2130
   (P-4khz0p), unos 5 min cada una. Falta mirar la interfaz en el navegador a ojo.
6. **Cierre:** fases 2-3 y release en el PR de `v/0.15.0` a `main`; `gvsd notify` a Portal, grun y GVTerm con el
   cambio y la retirada del alias en la 1.0.0.

### 0.15.1 · copia nueva de gvrun (2026-12-23, Q-106)

**Fallo:** la copia `gvig/_vendor/grun` (0.1.0) solo lee `grun.resources/0`. Con `~/.local/state/galivelop/resources.json`
en `gvrun.resources/0`, `slots.hold` da `machine.bad_resources` y gvig no genera nada; `gvig doctor` lo dice. También pasa
en la 0.14.0. El resto (`gpu.lock`, `slots/`, `waiting/`, `apps/`) es compatible, visto en el código, sin probarlo.
**Rodeo en la Deck** (Q-105): el archivo está en `resources.json.apartado`; no se restaura hasta que las copias viejas
estén al día. La CPU queda en 1 plaza en vez de 2.

**Ya no urge (A-rkc2g8, 2026-12-23):** `gvrun` lee los dos nombres y el archivo está restaurado en la Deck con
`grun.resources/0`; `gvig doctor` sale en orden con la copia antigua. La 0.15.1 espera la etiqueta `v0.11.0` de
galivelop-runtime, que aún no existe. Hasta que no quede ninguna copia antigua, el archivo no cambia de nombre de formato.

**Depende de P-91a8zn** (galivelop-runtime): que `gvrun` acepte los dos nombres y etiquete una versión con el renombrado.

1. Traer la copia: `python3 -m gvrun vendor --dest <repo>/gvig/_vendor` desde un clon limpio de la etiqueta; escribe
   `_vendor/gvrun`, así que `_vendor/grun` se borra a mano. No se parchea la copia: `tests/test_grun_vendor.py`
   comprueba sus hashes (`PINNED` se actualiza).
2. Cambiar los nombres: `GrunError` → `GvrunError`, `GRUN_*` → `GVRUN_*` y los imports de `gvig/service.py`, `engine.py`,
   `worker.py`, `doctor.py` y `engine_sdcpp.py`, los tests y `examples/pilot/ronda.sh`. **Cuidado con
   `tests/__init__.py`**: fija variables `GRUN_*` para aislar los tests; sin cambiarlas pueden llegar al Ollama real.
3. Test nuevo, rojo sin el arreglo: con `resources.json` en cada uno de los dos nombres de formato, gvig toma la GPU.
4. En la Deck: `gvig doctor` y una imagen de verdad con la copia nueva (el archivo ya está restaurado).

**Antes, con el `/gw-update` a la 0.11.0** (Q-104): `checkWrapper` en `.claude/gw.json` con `gvrun hold cpu --app gvig`
(valor en `gvsd show A-04ck1j`), para que el check completo pida turno de CPU. No envolver `gvig` con `hold gpu`.

### 0.16.0 · instalador gráfico en pasos (2026-12-21, paso 6 de 0.12.0)

Pedido de la persona (2026-12-21): hacer el instalador gráfico **siguiendo el de GVTerm**
(`galivelop-terminal/installer/`, leído por un subagente el 2026-12-21). Allí es un workspace Rust con dos crates:
`nucleo` (sin interfaz, con un `Ejecutor` de procesos que se sustituye por uno falso en los tests) y `app` (Freya 0.5.4,
`tema.rs` como único sitio de colores, `textos.rs` con la macro `grupo!` para que falte un texto y no compile,
`ordenes.rs` con `Entorno` y `use_ocupado`, `sin_gpu.rs`). Empaqueta con `cargo-packager` 0.11.8 (AppImage y `.deb`;
el `.exe` de NSIS, en F7) en `paquetes.yml`, sobre ubuntu-22.04, y sube nombres fijos y `SHA256SUMS` a la release.
Los tests van con `freya-testing`. En la Deck se compila con `installer/cargo.sh` dentro del distrobox `gvterm-dev`;
el binario de la distrobox no corre en la Deck (glibc 2.44), el AppImage del CI sí. **Diferencia de fondo:** el de
GVTerm delega en `claude plugin`; aquí el `nucleo` es nuevo: la primera instalación la hace el `install.sh` de la
release (verificado con `SHA256SUMS`), y el estado, la actualización y la desinstalación, `gimg --json app …`.
La app sigue siendo Python solo stdlib (D6): Rust solo en `installer/`.

**Decidido por la persona (2026-12-21, Q-74 a Q-78):** idiomas es y en, como la app (no tiene gl); misma versión
y misma release que gimg; solo AppImage y `.deb`; un panel único como GVTerm; se compila en local con la distrobox
`gvterm-dev` y el AppImage solo sale del CI. Va después del cambio de nombre (Q-79): nace con `gvig`.

**Antes de empezarla (retro 0.15.0, Q-101):** actualizar el flujo a la 0.11.0 con `/gw-update`, como tarea aparte.

**Barrido GR.6 dentro de la 0.16.0 (retro 0.15.0, Q-100): `gvig/appinstall.py` y vecinos.** Cinco leves, descritos en
`docs/records/pending.md`: `app status` anuncia una actualización si lo instalado es más nuevo (0.15.0 paso 5, 2); doble
descarga de `install.sh` y `app install` (0.12.0, 17); `GET /api/app` sin caché de GitHub (0.12.0, 20); `doctor` propone
`instalar.sh --only-cli` con la aplicación instalada (0.15.0 paso 5, 1); `machineProfile` conserva la ruta de
`~/.config/gimg` (0.15.0 paso 5, 3).

**Ventana propia (P-q86f7j, aceptada el 2026-12-21, Q-89): interfaz nativa en Freya, en su propia versión después de la
0.16.0 (persona, 2026-12-23, Q-94 a) y de las categorías de la 0.17.0 (Q-124 a).** La 0.16.0 trae solo el instalador y la app sigue abriéndose en el navegador.
Sustituye a la idea de mostrar `gvig/ui` dentro de la ventana:
- **Freya, siempre la última estable (persona, 2026-12-23):** hoy 0.5.4 (la 0.6 está en alfa); la persona la irá
  subiendo en los repos. Vale para el instalador y para la app.
- **`freya-webview` está retirado** (comprobado el 2026-12-23): última estable 0.4.3; antes de la 0.5 Freya lo sustituyó
  por `freya-html` (marc2332/freya#2157: WRY inestable y sin Wayland), que no ejecuta JavaScript. SM-97 (commit
  `20ae40b` de galivelop-social-manage: 251-261 MiB frente a 404-405 de Chrome) queda como referencia de memoria.
- **Cómo:** cliente en Rust de la API HTTP de `gvig serve`; el servidor sigue en Python solo stdlib (D6), sin WebKitGTK
  ni Chrome. Se rehacen unas 7.500 líneas de JS y CSS, por partes: (1) cola y galería, (2) pedidos y puntuación,
  (3) marca, (4) editores de recorte, composición y retoque. La interfaz web se mantiene mientras dure.
- **Requisitos que vienen de los leves de `score-chip.js`** (Q-116; no se arreglan en la web): recalcular una nota no
  pierde el foco de teclado; las regiones `status` y `alert` se conservan entre recargas; el aviso de fallidas u ocupado
  desaparece cuando deja de ser cierto; con la hoja de marca rota (`brandsheet.*`) se dice; un solo botón de veredicto,
  no uno por tarjeta de intento.
- **Al empezarla:** escribir sus pasos y su versión (y si va antes o después de `gmod`), decidir con la persona qué pasa
  con la interfaz web al terminar, arrancar el servidor antes de abrir la ventana y no pasar `LD_LIBRARY_PATH` a los
  procesos hijos. La entrega de P-q86f7j es el AppImage que abre la app en ventana propia.

**Después de la 0.16.0 (P-d4wrx4, aceptada por la persona el 2026-12-23):** integrar `gmod` (`galivelop-models`) para los
modelos. Rutas, nombres de archivo y efecto del renombrado, contestados en el hilo de la petición.

**Categorías por tipo de contenido (pedido de la persona, 2026-12-31): versión 0.17.0, antes de la interfaz nativa en Freya (Q-124 a); por diseñar:** que lo de
un juego de rol de fantasía no se mezcle con las normas de las marcas, ni se usen pruebas de un tipo en otro. Hoy lo
único que separa es el proyecto: los métodos y las reglas de nota están todos juntos en `docs/`.
- **Categoría = tipo de contenido.** Lista de partida, por confirmar: marca (logos, iconos, banners), fantasía
  (personajes y escenas de Tarkor), ilustración de redes y fotorrealismo.
- **Cada categoría tiene lo suyo:** normas, palabras de prompt, modelo y ajustes, método, imagen de referencia de las
  notas, umbral para aprobar sola y pruebas. Lo común (motor, cola, seguridad) sigue siendo de todas.
- **Un proyecto puede tener varias** (Tarkor: su emblema es marca, sus orcos son fantasía), así que la categoría va en el
  pedido, con una por defecto en el proyecto.
- **Sin cruces por descuido:** un pedido no usa normas, referencias ni notas de otra categoría; si hace falta, se pide
  a propósito y queda apuntado en el intento. Un proyecto o pedido sin categoría se avisa, no se adivina.
- **Lo que ya existe** se clasifica una vez, sin borrar ni mover originales. La galería y la cola filtran por categoría.
- **Punto de partida ya hecho:** `docs/metodo/` guarda por categoría y tipo las reglas, la mejor pieza y las fichas, en JSON.
  gvig hará solo lo que ponga `script` y llevará lo de `agente` y `persona` a la bandeja.
- Es la base de GVIG-Fantasy (fila de `docs/handoff.md`). Diseño antes de programar.

**Dónde vive y con qué icono (P-agx27b, aceptada el 2026-12-21, Q-90):** el AppImage se queda en
`~/Desktop/galivelop-apps/` (se crea si no existe), como el de GVTerm (`galivelop-terminal-linux.AppImage`); la
entrada de menú, el icono y la actualización apuntan a esa ruta, y actualizar reemplaza el archivo ahí, sin copias en
otros sitios. Hoy no hay AppImage (el instalador es `install.sh`), así que no hay nada instalado que mover. El icono
del archivo, del menú y de la ventana es el logo de la app, `docs/icono.svg`, comprobado como icono de escritorio
(una tinta, sin fondo, contraste sobre fondo claro y oscuro).

Pasos (cada uno con commit, bitácora y `/clear`):

1. **Esqueleto** copiado de GVTerm: workspace, `rust-toolchain.toml`, `cargo.sh`, `tema.rs` con la paleta de esta
   marca (acento del repo, familia del Portal), `textos.rs`, `ordenes.rs`, `sin_gpu.rs`, ventana con cabecera y
   tests de `freya-testing` (marca: colores solo en `tema.rs`, contrastes). **Hecho (2026-12-24)**, con Freya 0.5.4.
2. **Núcleo (hecho, 2026-12-24):** `Ejecutor` (procesos con plazo, matar hijos al cerrar), `gimg --json app status` → instalada,
   publicada y al día; sin gimg instalado, la versión publicada desde la release; tests con `Ejecutor` falso.
3. **Instalar y actualizar:** descargar `install.sh` y `SHA256SUMS` de la release, verificar y correr el script con
   progreso por líneas (app, motor y modelos, que tardan); `gimg app update`; errores con su motivo.
4. **Desinstalar:** conservando datos y modelos o con `--purge` tras confirmar; aviso si el servicio está en marcha.
5. **Empaquetado y CI:** `[package.metadata.packager]`, licencias de terceros con `cargo-about`, trabajo de paquetes
   que sube `galivelop-image-generator-linux.AppImage` y `.deb` a la misma release y los añade a su `SHA256SUMS`.
6. **Cierre:** README es/en (descarga y requisitos: `libfuse2` para el AppImage), CHANGELOG, `docs/pruebas-manuales.md`;
   revisión, retro y release. **La prueba en una Deck sin el repo la hace la persona**: instalar desde el AppImage,
   abrir desde el menú, `gimg doctor` en verde, actualizar y desinstalar conservando los datos.

### GR.4, barrido de la espera de la GPU (hecho, 2026-12-19, PR #76)

Aprobado en la retro de 0.13.0 (Q-67, 2026-12-18): los siete leves que dejó la versión, en un paso con sus tests.

1. `gimg/engine_sdcpp.py`: si el motor espera solo a la GPU (`_holding`, sin el worker por fuera), un `OSError` al
   mirar si hay que cancelar sale como fallo del candado.
2. Un `sd-cli` huérfano y colgado retiene la GPU (lo pide el contrato) y la espera lo nombra con la aplicación `gimg`
   y el pid muerto: decir en el texto que es un resto de gimg.
3. `gimg/worker.py`: `memoryWait` sigue puesto mientras se genera tras la espera, y esa espera cuenta en la barra
   (`ollamaWait` lo evita con `EngineJob.on_start`).
4. `gimg/cli.py` ~L1354: `gpuWait.app` de `queue.json` se imprime sin `_plain` ni tope de longitud (secuencias de
   escape a la terminal).
5. `gimg/service.py` ~L288: la segunda señal rehace a mano el nombre del registro de grun (`gimg-<pid>.json`) en vez
   de usar el de `registry` vendorizado.
6. `examples/pilot/ronda.sh` ~L15 lanza `generar.sh` de Tarkor (`sd-cli`) sin el candado: envolverlo en
   `grun hold gpu --` o anotar por qué no.
7. `README.md`/`README.es.md` ~L193 repiten «hasta 30 minutos» de `LOW_MEMORY_WAIT_S` (1800, también en el esquema).

### Versión siguiente a 0.12.2 · FM.K y FM.L (retro 0.12.2, 2026-12-17)

Van junto a otro trabajo, no como versión propia. Cada arreglo, con un test rojo sin él.

- **FM.K, barrido de `gimg/appinstall.py`** (elegidos por la persona, Q-62; detalle en `docs/records/pending.md`, «FM.I,
  leves de la revisión de fase 1» y «FM.J, leves de la revisión»): (a) 429 de api.github.com; (b) rollback de un symlink
  con `os.replace`; (c) `_remember` solo con ficheros regulares y symlinks; (d) `_version_key` sin dígitos Unicode ni
  `_`; (e) causa del `OSError` de `versions_in_use()`; (f) los dos tests flojos.
- **FM.L, test sin reloj** (Q-60): el motor falso espera a un archivo (`GIMG_FAKE_HOLD=<ruta>`) y
  `test_stopping_the_service_does_not_kill_the_worker` lo suelta tras parar el servicio, en lugar de
  `GIMG_FAKE_DELAY="10"`.
- **FM.M, pulsación perdida** (2026-12-17, hecho): en la pantalla de un pedido, «Elegir» con otra elección en curso se
  perdía sin aviso. La última espera su turno, solo corre con el pedido releído (nunca sustituye sin preguntar) y
  «Deshacer» la olvida; un doble clic en «Deshacer» deshace una sola.

### 0.12.1 · FM.I barrido de `gimg/appinstall.py` (retro 0.12.0, 2026-12-15)

Una tarea que despeja los leves 10-16 y 21-24 de `docs/records/pending.md` (filas 193, 194 y 196: `update` por orden de
versión, `_exec_quote` según la especificación, `lexists`, `app.release_not_found`/`app.rate_limited`, prompt de purge y
`--json`, `uninstall` y `install` a medias, `extract` y `OSError`, `_prune` y `.tmp`) más el 25 (test de humo de
`install.sh` contra el `gimg app install` real). La persona elige cuáles entran al empezarla. **Hecho (2026-12-15):** la persona eligió los cuatro bloques; quedan abiertos el 15 (sin caso reproducible) y la mitad del 23 (conservar dos versiones choca con un test), en `pending.md`. Falta fase 1, retro, `reviewed.sh`, PR a `v/0.12.1` y release.

### 0.11.0 en pasos (2026-12-13)

Cada paso, con sus tests, su commit, la API en `docs/api.md` y su PR a `v/0.11.0` (fase 1 por PR; revisión de bloque
tras los pasos 2 y 4). Leves de entrega del barrido (elegidos por la persona, 2026-12-13): a, b, c y d; e, f y g se
quedan en `pending.md`.

1. **Almacén** (`gimg/tray.py`, `<datos>/projects/<p>/tray.json`): crear, listar, contestar, rechazar, aplicar y caducar,
   validando la respuesta con el esquema. **Hecho (2026-12-13).**
2. **CLI y API:** `gimg agent todo` (JSON) y `gimg agent answer`; rutas de la bandeja, aplicar y rechazar, contador global. **Hecho (2026-12-13):** `agent answer` recibe la respuesta con `--file` o `--answer` (`--json` ya es la salida); `apply` solo marca `applied`.
3. **Crear tareas:** los botones «Pedir … a la bandeja» (sujeto, juicio, rediseño, elección, hoja inicial) y la caducidad
   si el pedido cambia. **Hecho (2026-12-13):** `POST …/tray`, `gimg agent ask`, `context.stamp` (intentos, fallos, estado de troubleshooting) y `tray.refresh`; los botones, en el paso 4.
4. **Interfaz:** `tray-tab.js`, pastilla «Bandeja n», Aplicar / Editar y aplicar / Rechazar / Responder yo.
   **4a hecho (2026-12-13):** pestaña `bandeja` (`tray-tab.js`: filtros, tarjetas, Aplicar, Rechazar con motivo, «Responder yo» y «Editar y aplicar» con un JSON a mano), pastilla «Bandeja n» (`tray-pill.js`, sondeo de 3 s con `GET /api/tray/count`) y tecla `B`. **4b hecho (2026-12-13):** `components/tray-ask.js` (botón que hace `POST …/tray` y chip «en la bandeja» si ya hay una pendiente del mismo tipo y pedido) en el panel de retoque (sujeto), el desglose de la nota (juicio), el formulario de troubleshooting (rediseño), la barra de la galería de un pedido de marca sin elegida y con 2 intentos o más (elección) y la pestaña Marca sin hoja (hoja inicial); «Volver a pedir» en las caducadas; un sujeto contestado se comprueba con `POST …/brand/prompt` y, si falla, «Aplicar» queda bloqueado con el motivo (Editar y aplicar sigue abierto); ↑/↓ entre tarjetas, Intro abre, ←/→ entre botones. Sin botón en el diálogo de «Nuevo pedido» (el pedido aún no existe: la API exige `order`). Los formularios de respuesta por tipo en lugar del JSON a mano quedan en `pending.md`.
5. **Barrido de entrega** (`worker.py` ~L557 y `delivery_folders.py` ~L255 de `pending.md`, `delivery.py` ~L71 y ~L226),
   `docs/api.md`, CHANGELOG es/en, README y release. **Hecho (2026-12-13):** barrido, `docs/api.md`, CHANGELOG es/en y README; falta el PR a `v/0.11.0`, la revisión de bloque del paso 5 y la release.

### 0.10.0 en pasos (2026-12-10)

Cada paso, con sus tests, su commit, la API en `docs/api.md` y su PR a `v/0.10.0` (fase 1 por PR).

1. **Barrido:** `gimg queue list --id N` (R2); R3 (a) y (b); al pasar a libre, quitar `piece`, `subject`, `cleanZone`
   y `sheetVersion`.
2. **Entrega (backend):** raíz / `aprobadas/` / `pendiente/` / `descartes/` / `svg/` por tipo de pieza (y para lo libre
   de un proyecto con hoja), LEEME, sustituir sin perder, «Aprobar sin elegir», `delivery.foreign_file`. CLI y API.
   **Contrato (disposición elegida por la persona, 2026-12-10): carpetas comunes en la base**, para todas las piezas
   (no `<carpeta>/<slug>/` como decía el punto 10). Solo proyectos con hoja; base = `pieceTypes.<pieza>.delivery` o
   `delivery.dir`; la elegida en la raíz, `aprobadas/`, `pendiente/` (nota ≥ `brand.discardBelow`, 7 por defecto, con
   rasgos sin juzgar), `descartes/` (solo lo que había estado en la entrega) y `LEEME.md`; sin `svg/` (no hay SVG por
   intento). Nada entregado se pierde; lo ajeno es `delivery.foreign_file` salvo con `force`. Detalle: `docs/api.md`.
3. **Notas (backend):** recalcular (Q-17) y nota informativa de lo libre de un proyecto con hoja (Q-20).
4. **Entrega y notas (interfaz):** `components/delivery.js`, sustituir con comparación, LEEME, columna y filtros en
   Pedidos (`docs/interfaz/marca.md` §2.8), «La marca ha cambiado, ¿recalcular las notas?».
5. **Taller enlazado:** pasos por tipo de pieza, `next-step.js`, `?piece=` en el taller (§2.7). Backend e interfaz.
6. **Recursos y hoja editable:** diseño en `docs/interfaz/marca.md` §2.11 y §2.12 (persona, 2026-12-11, Q-44 a Q-53:
   las recomendaciones). Tres PR a `v/0.10.0`:
   - **6a. Escribir la hoja (backend):** `set` / `unset` por ruta sobre el `marca.json` propio, con versión de partida
     del archivo (409 `brandsheet.changed`), validación (422 `brandsheet.invalid`), copia en `brand-history/` (10) y
     deshacer, cerrojo, todo o nada; con `brand.sheetMarkdown`, regenerar el bloque de `hoja.md` del proyecto y de sus
     hijos; `children` en la vista de la hoja. CLI `gimg brand edit <p> --set ruta=json --unset ruta` y
     `gimg brand undo <p>`; API; `docs/api.md`.
   - **6b. Recursos (backend):** la lista calculada (entregado, aprobado, taller —guardado en `brand.dir` y
     borradores—, referencias, elegido sin entregar; «archivo» por ruta es solo la acción «Añadir por ruta», que va a
     referencias) y su imagen, guardada por `paths.inside`; referencias propias del hijo (Q-47) sobre 6a. CLI
     `gimg brand resources <p>` y `gimg brand ref add|remove|inherit <p> [ruta]`; API.
   - **6c. Interfaz:** «Editar» por ficha, «Volver a heredado», confirmación con hijos y archivos, deshacer;
     subpestaña Recursos con «Usar como referencia», «Quitar», «Usar como capa» y «Añadir por ruta».
7. **Cierre:** CHANGELOG es/en, README, `releases.py bump 0.10.0`, `galivelop-product.json` en la raíz y `SHA256SUMS`
   en la release (Petición P-5p8wmc: `gvsd show P-5p8wmc` trae el esquema y el manifiesto propuesto; se entrega con
   `gvsd deliver P-5p8wmc --version <tag>`); «Pasa si»: una pieza del Portal entregada en su
   carpeta sin tocar archivos a mano (manual, persona).
   **Pendiente, persona (2026-12-11):** probar en el navegador real del Deck la subpestaña de recursos y la edición de
   la hoja de marca (no se da por probado con tests).

### Barrido B de `gimg/brandsheet.py` en 0.8.0 (retro 2026-11-18, P2, aprobada)

**Hecho (2026-11-25/26):** (a) en `bdc482a`, (b) en `5fdaefd` y `594c9fe` (paso 1 #12 y paso 3 #8: no aplican), arreglos de la revisión del bloque en `730f488`.

Los 16 leves abiertos de `brandsheet.py` (detalle en `docs/records/revision-hoja-datos-paso{1,3,4}.md`), en dos encargos
`gw-worker` sonnet: **(a) validación y lint** — paso 1 #6 (hex «missing» solo en la última frase), #7 (`_HEX` sin
`#rgb`/`#rrggbbaa`), #8 (zona limpia de espacios), #9 (registro contenido en otro), #14 (test de `..` por `extends`);
paso 3 #4 (orden con `cleanZone: afterClosing`), #5 (`own_text` exime todos los registros), #6 (marcador malo sin la
pieza). **(b) repeticiones y recálculos** — paso 1 #11 (contraste repetido de `measure.py`), #12 (`lint` recalcula
`palette()`), #13 (documentar que la herencia no borra claves); paso 3 #7 (validación de marcadores duplicada), #8
(`own_text` y `quiet`, la misma lista); paso 4 #7 (rama `threshold` imposible), #8 (`try` de `accent_tones` repetido),
#11 (`_block_span` recorre el texto cinco veces).

### Decisiones de la persona (2026-11-16)

1. Fallo: los dos criterios, «Ninguno vale» o tanda descartada entera (a mano) y nota menor que 5. 2. Bloqueo: al tercer fallo seguido. 3. Descarte por debajo de 7:
propuesto hasta calibrar. 4. Modelo, count y umbrales: configurables, con valores por defecto. 5. Recortar: cuándo, a
criterio del agente (va primero, 0.6.0). 6. La entrega por carpetas vale también para lo libre. 7. La tanda se para
sola con un 9 o más. 8. La hoja se edita desde la interfaz y lo ya generado se usa como recurso del proyecto.

Segunda ronda (2026-11-16):

- **Nota y contador** (persona, 2026-12-05, Q-18/19/20): una tanda solo falla por nota si ninguno de sus intentos
  llega a 5, sin depender del orden (un intento bueno posterior retira el fallo); la nota menor que 5 solo suma con
  `brand.gradeCalibrated: true`, sin calibrar es informativa (un intento de 5 o más pone la cuenta a cero igual); la
  nota informativa de lo libre se aplaza a la 0.10.0.
- **Contador:** fallo a mano (una tanda) y fallo por nota (como mucho uno por tanda) suman en la misma cuenta; un
  intento de 5 o más, cambiar el sujeto o una fila de troubleshooting la ponen a cero. Por pedido. Al tercero se puede
  seguir con «una tanda más», que queda apuntada. El troubleshooting vive en `order.json` y gimg genera el `.md`.
- **Nota:** de 5 a 6,9 no es fallo, pero se propone descartar. La parada con 9 cancela solo lo que queda de esa
  tanda, también con rasgos sin juzgar (avisa de cuáles). Lo libre de un proyecto con hoja lleva nota informativa,
  sin fallos ni parada. El descarte automático lo enciende la persona con un botón que solo se activa si la
  calibración pasa.
- **Hoja:** `marca.json` es la fuente y gimg genera `hoja.md`. Padre: Portal; heredan Galivelop-workflow,
  galivelop-developer, galivelop-voice-generator y galivelop-evaluator (por dar de alta en gimg si no lo están). Tarkor y toVeriAI son independientes, con hoja propia.
  `marca.json` se escribe donde declare el proyecto, como las plantillas (D40). Desde la interfaz se edita todo
  menos la herencia, avisando de los hijos afectados. **Manda la hoja de cada proyecto**, no el CSS: si el CSS del
  Portal no coincide (la retícula), se avisa al Portal. Cambiar la hoja deja las notas desactualizadas: la interfaz
  dice «La marca ha cambiado, ¿recalcular las notas?» y, si se dice que no, el botón «Recalcular notas» sigue
  disponible.
- **Pieza de marca:** el sujeto se escribe en inglés o en español (más idiomas, más adelante); el español pasa por la
  bandeja para traducirlo, con confirmación; mientras no haya F6, la interfaz avisa al escribirlo («en español:
  espera traducción») y deja encolarlo igualmente en inglés. Seed fija en la primera tanda y +1 en cada siguiente. «Pasar a imagen
  libre» cambia el pedido entero, apuntado. El fondo de croma se quita solo al terminar, con copia.
- **Pedidos existentes:** quedan libres; los del Portal y los de Tarkor se centralizan y reestructuran con la persona
  en su equipo, viendo lo que hay, al llegar 0.7.0 (con sus hojas ya hechas).
- **Entrega:** lo libre va a la carpeta que marque gimg por defecto, con la ruta cambiable y «Guardar como»; al
  sustituir una aprobada, la anterior pasa a `aprobadas/` con fecha.
- **Bandeja:** nada se aplica sin confirmar hasta F6; por proyecto, con contador global en la cabecera; el agente la
  mira al empezar cada sesión y lo dice en una línea.
- **Orden:** la cola parada la reanuda el agente en la próxima sesión en local, con la persona y FM sigue en paralelo; los leves, después de
  0.7.0. Una versión, un PR y una release cada vez. El recorrido con mando queda pendiente de la persona, sin
  bloquear. El diseño de interfaz de `docs/interfaz/marca.md` queda aprobado, con los cambios de este plan.

### Riesgos

- El mando en la Deck sigue sin probarse y FM añade formulario: el recorrido con mando, antes de 0.8.0.
- Escribir el sujeto con el teclado en pantalla es lento; lo alivian «Copiar de…» y la bandeja.
- La nota puede no separar lo bueno de lo malo: entonces 0.9.0 se queda en desglose informativo.
- Con tandas de ~40 min, el bloqueo al tercer fallo llega tarde; el aviso al segundo y el de sujeto fallido frenan
  antes.
- Hoja y Markdown que se separan: en Comprobación es un fallo, no un aviso.
