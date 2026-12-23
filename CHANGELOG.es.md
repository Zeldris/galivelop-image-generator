# Registro de cambios

[English](CHANGELOG.md)

Aquí se apuntan todos los cambios notables del proyecto.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el proyecto usa
[versionado semántico](https://semver.org/lang/es/).

## [Sin publicar]

## [0.15.0] - 2026-12-23

### Cambiado

- La orden y el paquete de Python pasan a ser `gvig` (0.15.0; el producto era `gimg` hasta la 0.14). Todos los textos, mensajes, arreglos sugeridos y documentos vigentes dicen `gvig`. Los nombres antiguos siguen funcionando hasta la 1.0.0 y entonces se quitan:

  | Antes (0.14) | Ahora |
  | --- | --- |
  | `gimg` | `gvig` |
  | `python3 -m gimg` | `python3 -m gvig` |
  | `GIMG_*` (entorno) | `GVIG_*` (los nombres `GIMG_*` se siguen leyendo como alternativa) |
  | `~/.config/gimg` | `~/.config/gvig` |
  | `~/.local/share/gimg` | `~/.local/share/gvig` |
  | lanzador `~/.local/bin/gimg` | `~/.local/bin/gvig`; `gimg` queda como alias que avisa por stderr y ejecuta `gvig` |
  | marcas `# gimg-app-install`, `Escrito por instalar.sh (gimg)`, `X-Gimg-App-Install` | `# gvig-app-install`, `Escrito por instalar.sh (gvig)`, `X-Gvig-App-Install` (las viejas se siguen reconociendo como nuestras) |
  | `id="gimg-…"`, `data-gimg-*` en las plantillas de composición | `id="gvig-…"`, `data-gvig-*` (las plantillas guardadas antes de la 0.15 se siguen leyendo) |
  | nombres temporales `gimg-captura*` del gancho de sesión | `gvig-captura*` |

  La entrada `.desktop` y el icono conservan su nombre (`galivelop-image-generator`). La clave `gimg` del trozo de texto del PNG y el marcador `<!-- gimg brand md` de los `hoja.md` no cambian: son formatos en disco.
- Migración: en el primer arranque de `gvig serve` o `gvig ui` sin ningún trabajo en marcha (ni servicio, ni trabajador vivo, ni entrada en ejecución), las carpetas `~/.config/gimg` y `~/.local/share/gimg` pasan a `~/.config/gvig` y `~/.local/share/gvig` y queda un enlace con el nombre viejo. Hasta entonces se usan las viejas. Si existen las dos, no se junta ni se borra nada y se usa la nueva. `gvig doctor` dice si el movimiento está pendiente, por qué no ocurriría ahora, o el conflicto.
- El alias `gimg` y el paquete puente `gimg/` avisan por stderr y ejecutan `gvig`; se quitan en la 1.0.0.

### Corregido

- Mientras espera la GPU, un titular `gvig` (o `gimg`, de un trabajador 0.14 aún vivo) cuyo pid no se encuentra sale como «gvig (leftover?)»: puede ser un sobrante, pero también un titular vivo en otro espacio de pids o un pid reutilizado.

## [0.14.0] - 2026-12-21

### Añadido

- `gimg --json serve --status` imprime el contrato `gvig.status/1` (aditivo): `schema`, `running`, las claves de `serve.json`, `engine`, `worker`, `paused`, `job` y `model`, con todas las claves presentes (`null`/`false`) con el servicio parado. Sin `--json` dice además el modelo en memoria y la entrada que dibuja o lo que espera.
- `GET /api/health` añade `job` (la entrada en curso: id, proyecto, pedido, posición y tamaño de la tanda en `batch`, inicio, `waiting` y progreso) y `model` (`name`, `memoryBytes`; `null` mientras la entrada espera). La sonda lee la cola sin su candado y sin escribir, así que una cola ocupada nunca hace que un servicio vivo parezca parado.

## [0.13.1] - 2026-12-19

### Corregido

- Espera de la GPU: un error al mirar si hay que cancelar ya no se da como fallo del candado de la GPU; un proceso `gimg` huérfano que retiene la GPU se nombra como resto de gimg (`gpuWait`); la espera de memoria se quita cuando el motor empieza a dibujar, así que el tiempo de dibujo ya no cuenta como espera; `gimg queue list` imprime el nombre de la aplicación que tiene la GPU sin caracteres de control y con tope de longitud. `ronda.sh` del piloto toma el candado de la GPU alrededor de `generar.sh`.

## [0.13.0] - 2026-12-18

### Añadido

- Copia de `grun` 0.1.0 (`galivelop-runtime`, MIT) en `gimg/_vendor/grun`, fijada por un test: la base para compartir la GPU de la máquina con las demás aplicaciones de Galivelop.
- El servicio se apunta en el registro de aplicaciones de la máquina mientras corre, y `gimg doctor` tiene una comprobación `grun`: si la GPU está libre o qué aplicación la tiene, y los problemas del candado compartido.
- El motor toma el candado de la GPU de la máquina antes de mirar la memoria y lo suelta al terminar el dibujo: gimg y las demás aplicaciones de Galivelop se turnan. Una entrada que espera dice qué aplicación tiene la GPU y desde hace cuánto (`gimg queue list`, la interfaz y `gpuWait` en la API); la espera no caduca, no cuenta para el tiempo límite y se puede pausar o cancelar. Si el candado no se puede tomar por un error, no se genera sin él: la entrada vuelve a la cola con el motivo (`engine.gpu_lock`) y la cola se pausa.
- Si Ollama sigue con modelos en memoria, la entrada espera y reintenta en vez de fallar (y tras ella todas las de la cola): dice qué modelos son (`gimg queue list`, la interfaz y `ollamaWait` en la API) y, pasado `lowMemoryWaitS`, vuelve a la cola con el motivo y la cola se pausa. `gimg doctor` detecta también un candado de la GPU que no se puede abrir por falta de permiso.

### Corregido

- Instalador (`gimg app`): un 429 de GitHub también se da como límite de peticiones; deshacer una instalación fallida repone un enlace simbólico sin dejar hueco; un FIFO, un socket o una carpeta donde van el lanzador, el `.desktop` o el icono se deja como está y ya no cuelga la instalación; las versiones con dígitos que no son ASCII se rechazan; `uninstall` dice por qué no pudo comprobar el servicio (`serviceProbeError` con `--json`).
- Pantalla del pedido: una pulsación en «Elegir» mientras se guarda otra elección ya no se pierde, y un doble clic en «Deshacer» deshace una sola elección.

## [0.12.2] - 2026-12-17

### Añadido

- Enlace al Discord de Galivelop en los dos README.

### Corregido

- Instalador (`gimg app`): `update` ordena los números de una prerelease como enteros (`rc2` < `rc10`) y trata como más vieja una versión instalada ilegible; el aviso de servicio vivo de `uninstall` ignora un servicio que corre desde un repositorio; un 404/403 al descargar un asset ya no se da por release inexistente ni por límite de peticiones; una primera instalación fallida borra el launcher, el icono y el `.desktop` que escribió y devuelve el launcher que había escrito `instalar.sh`. `uninstall --purge` avisa (`serviceRunning`) cuando un servicio corre desde un repositorio, y un error al sondear el servicio ya no sale como `app.remove_failed`; una actualización fallida devuelve el icono, un launcher que era symlink y las carpetas que creó, y se para antes de sobrescribir un fichero que no puede leer; un dígito no ASCII en una prerelease ya no rompe `update`.

## [0.12.1] - 2026-12-16

### Corregido

- Instalador (`gimg app`): `update` compara versiones por orden (una prerelease no «actualiza» hacia atrás) y `--version X` exige que la release sea X; nuevos errores `app.release_not_found` (404) y `app.rate_limited` (403); un fallo al escribir los archivos de usuario deshace `current`; un fallo de disco al extraer ya no parece un archivo corrupto (`app.write_failed`); `uninstall` avisa si el servicio sigue vivo; `--json` con `--purge` exige `--yes`; el prompt de `purge` va a stderr; `_exec_quote` sigue la especificación Desktop Entry; se podan los `.current.<pid>.tmp`.

### Añadido

- Test de humo de `install.sh` contra el `gimg app install` real, con un servidor local.
- Proyecto de ejemplo `galivelop` (web corporativa) con su hoja de marca y cuatro pedidos Open Graph; hojas y biblias de marca de los demás repos de Galivelop en `docs/marcas/`.

## [0.12.0] - 2026-12-15

### Añadido

- Núcleo de instalación de la app (`gimg/appinstall.py`, paso 1 de 0.12.0): versiones en `<datos>/app/<versión>/` con enlace `current` atómico, lanzador, `.desktop`, icono e `install.json`; descarga de la release comprobada con `SHA256SUMS` antes de extraer, extracción segura, `install`, `update`, `uninstall` (conserva datos y modelos salvo purga confirmada) y `status`. `gimg app install|update|uninstall|status` (paso 2: `--version`; `uninstall --purge` pide `--yes` o escribir `purge` en una terminal; `--json` en todos) y una línea en `gimg doctor` que dice si la app está instalada.

- `install.sh` (paso 3 de 0.12.0), un asset de la release (también en `SHA256SUMS`) para instalar sin clonar: `curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh`, o `sh install.sh [--version X.Y.Z] [--no-engine] [--with <id>]…`. Comprueba Python 3.10, descarga el archivo de la release, verifica su sha256 con `SHA256SUMS` y rechaza miembros con rutas absolutas, `..` o enlaces antes de extraer; luego ejecuta `gimg app install` desde él e `instalar.sh --skip-launcher` para el motor y los modelos (`--no-engine` los omite). Una descarga cortada no ejecuta nada. `instalar.sh` gana `--skip-launcher` y `galivelop-product.json` ya indica ese comando en vez de clonar.

- Pantalla «Aplicación» en la interfaz web (paso 4 de 0.12.0, `#/app`, un enlace en la cabecera): versión instalada y publicada (o «instalada desde el repositorio» sin `install.json`), «al día / hay una nueva», un botón «Actualizar» solo para una app instalada que corre desde su carpeta, un aviso con las dos órdenes (`gimg serve --stop`, `gimg ui`) para reiniciar el servicio tras actualizar (también al recargar la página) y «no se pudo consultar» con la versión instalada si no hay red. Los errores de la API salen traducidos sin romper la pantalla. Nunca ofrece desinstalar. API: `GET /api/app` (el estado más `installedFrom` `app`|`repo`, `runningVersion` y `serviceVersionsInUse`) y `POST /api/app/update`, que da 409 `app.not_installed` si el servidor corre desde un repositorio y 409 `app.busy` si ya hay una actualización en curso.

- Tras `gimg app update` (revisión de bloque de 0.12.0) un `gimg` en marcha sigue importando de la carpeta de versión con la que arrancó: el lanzador y el `.desktop` resuelven el enlace `current` en `sys.path` y en el `PYTHONPATH` que heredan sus workers, y una actualización desde la interfaz web nunca poda la carpeta desde la que corre su propio servidor, aunque falte o esté viejo el estado del servicio. La pantalla «Aplicación» devuelve el foco a su botón tras actualizar o comprobar, y «Comprobar de nuevo» espera mientras corre una actualización. `install.sh --help` funciona con `| sh`, y el script avisa «MODO DE PRUEBA» si `GIMG_RELEASE_BASE` está puesta.

## [0.11.1] - 2026-12-14

### Corregido

- Barrido de la Bandeja (FM.T): `tray.json` no se reescribe cuando `add` devuelve el duplicado pendiente, una entrada sin `id` o `state` es un error `tray.bad_file`, el sello del pedido lleva las notas de los intentos (solo en las tareas `judgment` y `choice`), una entrada con `type` desconocido o `order` mal formado es un error `tray.bad_file` (HTTP 500, no 400), el recuento de la bandeja y `agent answer` saltan la bandeja dañada, y `agent todo` marca la lectura solo con `--state pending` y `--by` (sin valor por omisión) y salta la bandeja dañada de un proyecto en vez de abortar.

## [0.11.0] - 2026-12-13

### Añadido

- Bandeja del agente (0.11.0): `gimg agent todo|answer|ask`, la API de la bandeja y la pestaña Bandeja con su pastilla en la cabecera y la tecla `B`, los botones «Pedir … a la bandeja» (sujeto, juicio, rediseño, elección, hoja inicial) con su chip «en la bandeja», «Volver a pedir» en las tareas pendientes caducadas (una contestada avisa «el pedido cambió» y sigue pudiéndose aplicar), un sujeto contestado comprobado con la hoja antes de Aplicar y las flechas entre tarjetas.

### Corregido

- Barrido de entrega (0.11.0): las carpetas de aprobadas siguen a una nota o un descarte automáticos, `pendiente/` se limpia cuando una pieza deja de cumplir, un `files` mal formado en el manifiesto da `delivery.manifest_corrupt` en vez de romper, y `deliveredTo` sigue al manifiesto.

## [0.10.3] - 2026-12-13

### Añadido

- `gimg/check/`: primitivas de comprobación de imagen (zona libre, caja del objeto, horizonte, recorte seguro, proporción de color) para el banco de reglas de marca (FC.1).
- `gimg check IMAGEN --rules ARCHIVO|--project P [--piece T] [--evidence PNG]`: informe por regla de aceptación (valor, cumple o no, dura o blanda) e imagen de evidencia con las regiones medidas; el esquema de la hoja acepta `acceptance.rules`; sale con 1 si una regla falla (FC.2).

## [0.10.0] - 2026-12-11

### Añadido

- `galivelop-product.json` (manifiesto del marketplace, con `docs/icono.svg`) en la raíz, y el flujo de release
  adjunta ahora a cada release el archivo de fuentes, el manifiesto y `SHA256SUMS`.

- Recursos del proyecto: `gimg brand resources <proyecto> [--json]`, `gimg brand ref add|remove|inherit <proyecto>
  [ruta] [--base] [--dry-run]`, `GET …/brand/resources`, `GET …/brand/resources/image?path=&from=` y
  `POST …/brand/resources/references`. La lista muestra lo entregado, lo aprobado, lo guardado en el taller, las
  referencias propias o heredadas y los intentos elegidos sin entregar; en un hijo, añadir o quitar una referencia deja
  la lista propia solo con las suyas.

- Recursos del proyecto en la interfaz web: la pestaña de marca tiene la subpestaña «Recursos», una rejilla con lo
  entregado, lo aprobado, lo guardado en el taller y lo que es referencia, con filtro por origen. Un archivo pasa a
  ser referencia de la nota o deja de serlo desde su tarjeta o escribiendo su ruta, con una confirmación que lista lo
  que se escribe y, en un proyecto hijo, avisa de que deja de usar las referencias heredadas; «Volver a heredadas»
  borra la lista propia. Un intento elegido sin entregar se entrega desde ahí, y un intento se guarda como plantilla
  («Usar como capa»).

- Edición de la hoja de marca: `gimg brand edit <proyecto> --set RUTA=JSON --unset RUTA [--base] [--dry-run]`,
  `gimg brand undo`, y `POST …/brand/sheet` y `…/brand/sheet/undo`. Ediciones por ruta con puntos de la `marca.json`
  propia con comprobación de la versión del archivo, unidades heredadas rellenadas en un hijo, historial de 10 copias,
  escritura todo o nada y el bloque regenerado de la `hoja.md` del proyecto y de sus hijos (`brand.sheetMarkdown`, en el
  idioma que ya tenía). `GET …/brand/sheet` añade `fileVersion`, `children` y `undo`.

- Edición de la hoja de marca desde la interfaz web: las fichas de la hoja (identidad, paleta, registros, vetos, tipos
  de pieza y aceptación) se editan y se guardan con una confirmación de los cambios, y el último guardado se puede
  deshacer. `GET …/brand/sheet?edit=1` añade `valid` y `errors`, así una hoja con errores se edita y se arregla.

- Interfaz web, taller enlazado: el pedido de una pieza de marca muestra una tira con sus pasos (Generar, Elegir, los
  pasos de taller de la pieza, Entregar) y un botón «Siguiente: …»; el taller se abre enlazado a esa pieza, muestra
  solo sus pasos y guarda solo sus archivos.
- Taller enlazado en la API: el `GET` del pedido devuelve `steps`, `POST …/brand/matte` admite `link` y `background`
  (por omisión, el croma de la pieza) y `…/brand/save` guarda solo los archivos del tipo de pieza enlazado.
- Interfaz web, notas de marca de un proyecto con hoja: las de los intentos libres salen como «informativa», cada
  intento tiene «Calcular»/«Recalcular», y el pedido y la lista de Pedidos preguntan «La marca ha cambiado,
  ¿recalcular las notas?» si hay caducadas, diciendo las que fallan.
- Interfaz web, Pedidos de un proyecto con hoja de marca: cada fila dice su entrega (entregada, aprobadas, pendiente) y
  hay dos filtros nuevos, «Pendientes de juicio» y «En troubleshooting».
- Interfaz web, vista del pedido de un proyecto con hoja de marca: tarjeta «Entrega» con las cuatro carpetas (raíz,
  `aprobadas/`, `pendiente/`, `descartes/`), confirmación antes de sustituir la entregada («¿Sustituir la
  entregada?»), visor «Ver LEEME» y «Aprobar sin elegir».
- Los proyectos con hoja de marca entregan por carpetas: la elegida en la raíz, `aprobadas/`, `pendiente/`,
  `descartes/` y un `LEEME.md` generado; la elegida sustituida se guarda, nunca se pisa. `gimg approve`,
  `gimg delivery sync|readme`, `--force` en `choose` y `undo`, sus rutas de API y el error `delivery.foreign_file` (409).
- Recalcular las notas de marca cuando cambia la hoja: un intento, o las notas caducadas de un pedido o de todo el
  proyecto (`gimg attempt score`, `gimg order regrade [--order KEY PROFILE] [--check]` y sus rutas de la API).
- `gimg queue list --id N` (repetible) lista solo esas entradas de la cola, también con `--json`.
- Los intentos libres de un proyecto con hoja de marca llevan una nota informativa: nunca para la tanda, suma fallos,
  descarta ni mueve archivos de la entrega.

### Corregido

- Descartar una tanda de borradores, o «Ninguno vale» sobre ella, ya no cuenta como fallo de marca.
- Al pasar un pedido a imagen libre se quitan del pedido `piece`, `subject`, `cleanZone` y `sheetVersion`.

## [0.9.1] - 2026-12-10

### Cambiado

- El README principal pasa a inglés (`README.md`); el español es `README.es.md` y `README.en.md` deja de existir.
  Las notas de release de GitHub ponen primero las secciones en inglés.

### Corregido

- La interfaz de prueba sin servidor (`gimg/ui/mock/api-mock.js`) imita la nota y los descartes: notas coherentes con sus rasgos y con `sheetVersion`, un pedido de marca con tandas y `scoreFailed`, `POST discard-proposal`, `discardedAt` al descartar y `auto-discard`.
- El trabajador ya no pone nota a los borradores: ni nota, ni parada de la tanda, ni fallo, ni descarte automático.
- La nota de un intento guarda en `sheetVersion` la versión de la hoja de marca con la que se puntuó de verdad.
- `gimg grade --approved … --discarded …` calibra con el `brand.discardBelow` del proyecto y, sin notas que comparar,
  dice «sin datos» en vez de dar un resultado.
- `brand.discardBelow` admite de 1 a 9 (la nota que para la tanda): un valor mayor deja la configuración del proyecto
  inválida (`project.config_invalid`, `gimg doctor` lo dice) en vez de aceptarse; antes se aceptaba hasta 10.
- `gimg grade --ref` con una referencia que no existe da «no se puede leer» (`measure.unreadable`).
- Un motivo de descarte por nota (`{trait: score}`) exige una nota numérica y finita.
- Recuperar un descartado borra la composición temporal que quedó en `discarded/`.
- El descarte propuesto se puede pedir y aplicar por tanda (`GET …/discard-proposal?batch=` y `POST` con `{batch}`).
- La medida reintenta también la lectura del tamaño de la imagen (`base=1` con zona) si el archivo se está reescribiendo.
- Recuperar un descartado cuya imagen ya no está en ninguna carpeta da un error claro (`order.file_missing`, 409) y no
  cambia el intento.
- Interfaz: cada tanda con propuestos tiene su «Descartar los N», que descarta solo los de esa tanda; «Ninguno vale» ya no
  se ofrece en una tanda fallada por nota; la sección de descartes y sus tarjetas tienen su propio estilo.

## [0.9.0] - 2026-12-06

### Añadido

- `gimg grade IMAGEN... [--project P | --palette HEX,...] [--ref IMG]` puntúa de 0 a 10 (paleta con CIEDE2000, luminancia,
  saturación, marco y grabado) con desglose y «No medido»; `--approved DIR --discarded DIR` calibra y dice si la nota separa.
  Solo hay nota si se midió la paleta o un rasgo de referencia (con peso mayor que 0): el marco solo no puntúa.
  Umbrales provisionales, a calibrar.
- El trabajador pone nota a cada intento de un pedido de marca al terminar (imagen cruda, paleta y aceptación del
  proyecto) y guarda `score` (`value`, desglose, `unmeasured`, `sheetVersion`) en el intento; una nota de 9 o más para
  el resto de su tanda. En mejor esfuerzo: un fallo al calcularla se imprime y nunca falla la entrada.
- Descartar un intento mueve su imagen y su cruda a `discarded/` (recuperable: marcarlo otra vez las devuelve; la nota y
  el comentario se conservan, el motivo del descarte se quita). Con la nota calibrada (`brand.gradeCalibrated`; sin calibrar es informativa),
  una tanda sin ningún intento de 5 o más suma un fallo al pedido (una vez por tanda, motivo `score`). El descarte propuesto (`GET`/`POST .../discard-proposal`, intentos con nota bajo `brand.discardBelow`, 7 por
  defecto) funciona sin calibrar: decide la persona.
- Descarte automático por proyecto, apagado por defecto (`GET`/`POST /api/projects/{p}/auto-discard`): solo funciona con
  `brand.gradeCalibrated` y el interruptor encendido (por defecto, `acceptance.autoDiscard` de la hoja). El trabajador descarta
  entonces los intentos de marca con nota bajo `brand.discardBelow`, nunca el elegido, sin contar el fallo de «tanda descartada
  entera».
- Interfaz de la nota: chip de nota con su desglose en cada intento, orden por nota, descartes que salen de la galería a una
  sección plegada «Descartes» y se recuperan («Recuperar», tecla U, «Deshacer» en el aviso), descarte propuesto en la
  cabecera de la tanda y en las tarjetas, e interruptor del descarte automático en Marca › Hoja.

### Corregido

- En Firefox, Intro sobre una tarjeta de intento abría el visor y lo cerraba en el acto.

## [0.8.1] - 2026-12-05

### Añadido

- `gimg brand fit`: reencuadra una imagen para que el motivo caiga en una zona y el resto sea papel con los bordes fundidos (`--anchor`, `--min-x`/`--max-x`, `--margin`, `--paper`, `--tol`, `--feather`, `--max-scale`, `--json`).
- `gimg brand overlay`: centra un SVG sobre otro (`--fit`, `--box`, `--recolor`, `--skip-rect`).
- `gimg brand rose`: rosa de los vientos dibujada por código, de un solo grosor (`--points 4|8|16`, `--ink`, `--accent`, `--paper`, `--ticks`).
- `gimg brand trace --ink-only [--paper #HEX]`: deja solo la tinta y quita el papel del SVG trazado.

### Corregido

- Interfaz: tras «Pasar a imagen libre», la pantalla del pedido se actualiza al momento y no al acabar una imagen de la cola.
- La lista de pedidos muestra el límite de fallos configurado, y una ampliación sin usar no sobrevive a una subida del límite.
- «Pasar a imagen libre» sigue disponible, con el prompt guardado, si la comprobación del prompt falla.
- «Variar» en un pedido de marca espera la comprobación del prompt y solo encola si sale en verde.
- «Pasar a imagen libre» conserva negativo, parámetros, borrador, plantilla y modelo, y queda apagado mientras se comprueba el prompt.
- En un pedido nuevo de marca, el perfil sigue a la pieza solo tras la comprobación y ya no borra los valores copiados.
- Una tanda fallada con «otro» muestra la nota escrita en su cabecera.
- Los chips de modo de las tarjetas se actualizan al cambiar el modo del pedido, y ↑/↓ en la galería siguen las filas aunque haya cabeceras de tanda.
- Mantener pulsada la N ya no descarta sin motivo desde el diálogo de motivo.
- Si el pedido no se recarga tras apuntar una fila de troubleshooting, el formulario se retira y no se puede duplicar la fila.
- `gimg order submit` (y la API) rechazan un `initImage` que no existe (`order.init_image_missing`) en vez de fallar al generar.
- Lint de prompt: una abreviatura (`e.g.`) en la frase de paleta ya no hace que un hex que falta se busque en frases anteriores.
- Pedidos de marca: dos intentos a la vez ya no pierden un cambio de modo; el límite de fallos que se ve y se aplica sigue a `brand.failureLimit`; `gimg order fail` dice cuándo queda permitida una tanda más; `by`/`redesign` en blanco de una fila de troubleshooting cuentan como ausentes.
- Una tanda que no se puede apuntar en su pedido ya no se encola (el reintento la duplicaba); mover o cancelar una tanda terminada responde `queue.batch_not_movable` / `queue.batch_not_cancellable` en vez de nombrar una entrada.
- Pestaña Troubleshooting y «Probar un sujeto»: el foco vuelve al botón que abrió el diálogo al cancelar, el aviso de
  Problema vacío sale sin «Algo falló:», el recuento tiene singular, `aria-live` pasa a una región de estado pequeña y la
  fila conocida se muestra como «clave @ perfil».

## [0.8.0] - 2026-11-26

### Añadido

- Pieza de marca (0.8.0): pedidos con `mode: brand|free`, `piece`, `subject` y `cleanZone`. En marca el servidor monta y
  comprueba el prompt desde la hoja (422 `brand.blocked` con los errores); perfil, semilla, count y modelo salen del
  tipo de pieza. «Pasar a imagen libre» cambia el modo y lo apunta.
- Tandas: las entradas de la cola llevan `batch:{id,index,size}`; mover y cancelar por tanda (API y CLI); la galería
  agrupa los intentos por tanda y la cola muestra los grupos.
- Fallos y troubleshooting: «No» con motivo y «Ninguno vale» por tanda, contador `failures` en `order.json`, bloqueo al
  tercer fallo seguido (409 `order.troubleshooting`, tandas retenidas en la cola), filas de troubleshooting como datos
  (registro de `gimg brand`, API) que ponen el contador a cero, y «una tanda más» una sola vez por ciclo de fallos (409
  `order.extend_used`).
- Interfaz: conmutador Marca/Libre en el pedido nuevo y en el retoque, la lista de comprobaciones, el distintivo
  Marca/Libre, el marcador «Fallos n de m», el formulario de troubleshooting y su subpestaña en Marca, y el aviso «ya
  falló antes».
- Esquema de la tarea de bandeja (`agent-task.schema.json`) fijado para los cuerpos de respuesta de los formularios.

### Corregido

- Taller de marca: el color de un SVG sale como lo pinta `rsvg-convert` también con valores mal formados (se saltan,
  sin añadir un negro de más) y con tonos `hsl()` enormes (gris sin croma); la tolerancia del recorte no admite
  valores negativos, como `matte.py`.

## [0.7.0] - 2026-11-18

### Añadido

- Hoja de marca como datos (paso 1 de 0.7.0): `gimg/schemas/brand-sheet.schema.json`, `brand.sheet` en la
  configuración del proyecto (dentro de su raíz) y `gimg/brandsheet.py`, que resuelve `extends` por proyecto
  registrado, deriva la paleta y los tonos del acento (OKLCH, 4,5:1), monta el prompt en el orden de la hoja y lo
  comprueba.

- `gimg brand init --project P [--extends Q] [--force]` crea la hoja; `gimg brand prompt --project P --piece ID
  --subject TEXTO [--clean-zone TEXTO]` monta el prompt de un tipo de pieza desde su sujeto; `gimg brand lint --project
  P (--prompt TEXTO | --file RUTA) [--piece ID] [--mode brand|free]` comprueba un prompt contra los vetos, el rango de
  palabras y el cierre. Cada tipo de pieza puede llevar su propio `closing`, `paletteSentence`, `cleanZone`
  (`beforeRegister` o `afterClosing`) y `promptWords`; un tipo heredado del padre toma perfil y modelo del proyecto que
  lo declaró.

- API de la hoja de marca: `GET /api/projects/{p}/brand/sheet` (hoja resuelta, con el origen de cada valor),
  `POST …/brand/prompt` y `POST …/brand/lint`; `GET /api/projects/{p}` añade `sheet` y `pieceTypes`. El doctor añade
  las filas `sheet.present`, `sheet.valid`, `sheet.extends` y `sheet.contrast`.

- El Portal y sus cuatro productos migrados a datos de hoja (`examples/portal/`, `marca.json`): `brand prompt`
  reproduce los prompts aprobados del Portal desde su sujeto y `brand lint` rechaza los descartes vetados por su motivo.

- `gimg brand md PROYECTO [--write ARCHIVO | --check ARCHIVO]` genera desde los datos el bloque de `hoja.md` (entre
  marcadores, la prosa no se toca), en `es` o `en`; campo opcional `brand.sheetMarkdown` en la configuración del
  proyecto y fila `sheet.markdown` del doctor (OK si el bloque coincide con los datos, FAIL si difiere, no tiene
  marcadores o no se lee).

- La pestaña Marca enseña la hoja en subpestañas `?s=hoja|probar|check|taller`: Hoja (fichas con origen propio o
  heredado), Probar un sujeto (monta y comprueba sin encolar), Comprobación y Piezas por tipo.

### Corregido

- La interfaz, editores de recorte y de capas: un error al guardar sale solo dentro del diálogo (antes reaparecía
  como aviso al cerrarlo); «Repetir la misma caja en…» se desactiva, con su aviso, si el perfil del pedido compone; al
  arrastrar la caja, la vista previa se pinta como mucho una vez por fotograma.
- `releases.py check` funciona sin GraphQL (consulta la release por la API REST), también desde la nube.

## [0.6.0] - 2026-11-16

### Añadido

- `gimg brand trace --ink-only [--paper #hex]`: SVG de una sola tinta; el papel queda transparente y el resto es un
  trazado con `fill="currentColor"`.
- `gimg brand overlay BASE MOTIVO`: coloca un SVG de motivo sobre un SVG base sin tocarla (`--fit`, `--box x,y,w,h`,
  `--recolor #hex|currentColor`, `--skip-rect`); los `id` del motivo llevan prefijo para no chocar.
- `gimg brand rose`: rosa de los vientos dibujada por código en SVG exacto (`--points 4|8|16`, un solo grosor,
  `--ink`/`--accent` en hex o `currentColor` para una sola tinta, `--png` con rsvg-convert); con `--paper none`, el centro queda hueco (máscara).
- `gimg brand fit`: reencuadra una imagen para que el motivo caiga en una zona (`--anchor`, `--min-x`, `--max-x`); el
  resto es papel y los bordes de la imagen movida se funden con él (`--feather`, `--feather-y`).
- Prompt negativo opcional: campo `negative` del pedido (vacío o solo espacios equivale a no ponerlo), `gimg attempt new
  --negative`, campo `negative` de la API para intentos nuevos y campos «Prompt negativo» en la interfaz (pedido nuevo
  y retoque). Se pasa a `sd-cli` como `--negative-prompt` y queda en el intento y en el manifiesto de entrega.

- `gimg crop PROYECTO CLAVE PERFIL INTENTO --box x0,y0,x1,y1 [--free] [--to CLAVE] [--to-profile PERFIL]` y
  `POST …/attempts/{id}/crop`: recortan la imagen cruda de un intento y guardan el trozo como **intento derivado**
  (`derivedFrom` apunta al origen y a la caja, para repetirlo; el original no se toca). Con la proporción del perfil
  bloqueada (por defecto) sale exactamente de su tamaño (`crop.ratio_mismatch` si la caja difiere más de un 1 %); con
  `--free`, del tamaño de la caja. `--to` lleva el trozo a otro pedido, que se crea si no existe. Reducción por áreas
  y ampliación bilineal (`export.resize`).

- «Recortar» en la interfaz (Más acciones de un intento): un diálogo sobre la imagen cruda con una caja (proporción del
  perfil o libre, rejilla 2×2 / 3×3 cuyas celdas colocan la caja, paso 1/10/50 px, modo mover/tamaño, caja en números
  editables, tamaño de salida y vista previa en canvas) que guarda un intento derivado o lo lleva a otro pedido; en un
  recorte, «Repetir la misma caja en…» otro intento de la tanda. Los derivados llevan el distintivo «Recorte de q…».

### Cambiado

- `gimg brand lockup` ya no pisa un archivo que exista: da `brand.exists` salvo con `--force` (como `system` y `square`).

### Corregido

- `gimg brand square --force --png`: si un PNG falla a medias, los archivos anteriores quedan intactos (SVG y PNG se
  escriben con nombres temporales y se renombran al final).
- La interfaz: una respuesta de `/api/health` lanzada antes de pausar o reanudar la cola ya no devuelve el estado viejo.

## [0.5.0] - 2026-11-13

### Añadido

- `gimg measure --family NOMBRE=#hex,#hex,...` (repetible) reparte los píxeles por familia de color (color más cercano,
  ΔE76 < 15, el resto como `otros`), para comprobar reglas como el 60/30/10. Clave `families` nueva en el JSON y error
  `measure.bad_family`.
- `gimg export --crop X,Y,W,H` (caja en píxeles del original, antes de `--size`, también para ICO) y `--anchor`
  (`center` por defecto, `top`, `bottom`, `left`, `right` o una esquina como `top-left`: dónde cae el recorte de
  proporción de `--size`). El resultado lleva `crop` y la CLI lo dice, así una cadena de recortes queda como orden
  repetible. Errores `export.bad_crop`, `export.crop_outside` y `export.bad_anchor`.
- `gimg queue pause` y `gimg queue resume`: la pausa deja la marca `queue.paused` en el directorio de datos; el
  trabajador termina la imagen en curso y no coge otra, `gimg serve` no lanza trabajador mientras dure y `queue list`
  lo avisa. Al reanudar, el servicio relanza el trabajador en su siguiente latido (unos segundos). En pausa, lo que
  espera en cola no mantiene vivo el servicio, y `gimg queue resume` lo vuelve a arrancar si queda algo en cola. El
  cajón de la cola de la interfaz tiene el botón «Pausar cola» / «Reanudar cola» y la pastilla dice «en pausa».
- `gimg brand system --margin` (espacio libre alrededor de los dos lockups) y `--mono` (lockups con el emblema en una
  tinta: todo el lockup en `currentColor`, como piden las hojas de la familia).
- Perfiles de ejemplo para los canales que piden las hojas de marca: `lateral` 704×1344 (instalador de Windows),
  `linkedin` 1584×396, `discord` 960×540 y `panorama` 1600×900 en `examples/tarkor/`, e `icon` 512×512 en
  `examples/toveriai/`.
- `gimg export IMAGEN SALIDA`: copia un PNG entregado a WebP sin pérdida, ICO (un PNG por lado, 16 a 256) o BMP de
  24 bits sin alfa (sobre `--background`), o a un PNG de otro tamaño; `--size` recorta al centro y reduce, nunca
  amplía. Codificadores en Python puro; la entrega sigue siendo el PNG con su procedencia.
- Traducción al inglés de la API local: `docs/en/api.md`; el test de la documentación de la API comprueba los dos idiomas.
- `gimg brand square DIBUJO.svg --fill #RRGGBB --ink #RRGGBB`: el símbolo de familia, un cuadrado plano con chaflán a
  45° (28/128 por defecto) en la esquina superior derecha y el dibujo de `trace`/`wordmark` encajado dentro en una tinta;
  con `--png 512,128,32` escribe además un PNG por lado y dice el contraste de la tinta sobre el fondo (aviso por
  debajo de 4,5:1).
- Sistema de logo (`gimg brand`, D37): `matte` recorta el fondo plano de un emblema generado (`--holes` vacía también
  lo encerrado), `trace` lo vectoriza a SVG con la paleta de la marca o en una tinta, `wordmark` convierte el nombre
  en trazados con una fuente instalada, `lockup` compone emblema y nombre en horizontal o vertical y `system` hace
  todo de una vez con su hoja de contactos. El nombre necesita `rsvg-convert`; el resto, solo Python.
- Taller «Sistema de logo» en la pestaña Marca: los mismos pasos desde un intento del proyecto, con vista previa sobre
  claro y oscuro, y «Guardar» en los datos del proyecto o en su carpeta `brand.dir`. Rutas nuevas de la API:
  `GET /api/projects/{p}/brand`, `POST .../brand/matte`, `trace`, `wordmark`, `lockup` y `save`, y
  `GET .../brand/files/{name}/{file}`.
- `tileable` (`xy`, `x` o `y`) en el perfil y en el pedido: texturas sin costura.
- Modelo `zimage-turbo-q6` (Z-Image-Turbo, Apache-2.0) en el catálogo.

### Cambiado

- La interfaz es clara por defecto (antes oscura); el tema oscuro sigue disponible. Paleta por roles de la hoja de
  marca r9.
- Fuentes nuevas de la interfaz: Big Shoulders Display, Literata y JetBrains Mono sustituyen a Inter y Sora.
- Logo y favicon redibujados (hoja de marca r9): baldosa plana, lockups claro y oscuro y versiones en línea.
- El nombre visible del producto es «Galivelop IG» (GVIG) en el README y en `cli.description` (D38); el repositorio,
  el paquete y la orden siguen siendo `galivelop-image-generator` y `gimg`.
- `gimg brand wordmark` y `system`, y el taller «Sistema de logo», espacian las letras 0,01 em por defecto (antes
  0,12), el de la familia.

### Corregido

- `gimg work` ya no se rinde cuando solo encuentra sondeos compartidos de `worker.lock` (`_single_worker` sigue
  esperando); si un sondeo no se suelta nunca, falla a los pocos segundos con `worker.already_running` en vez de girar
  para siempre.
- La barra de progreso indeterminada usa `--accent`, con contraste suficiente sobre su pista en el tema oscuro.
- Cuando otro CLI acaba de reemplazar el servicio por uno de otro código, el CLI que esperaba lo conserva y ahora lo
  avisa (antes no decía nada).

## [0.4.1] - 2026-11-06

### Corregido

- Al arrancar dos CLI a la vez sobre un servicio de una versión vieja, a veces quedaba el viejo: los sondeos de
  `worker.lock` y `serve.lock` toman el cerrojo compartido y el servicio en marcha se reconoce por el pid de `serve.json`.
- `arrancar.sh` (y `gimg ui`) reemplaza el servicio en marcha si su código es más viejo, aunque la versión sea la
  misma: `/api/health` y `serve.json` llevan `build`, una huella del código. Con un trabajo en marcha, solo avisa.

## [0.4.0] - 2026-11-05

### Añadido

- `releases.py`: notas de release desde los dos CHANGELOG y comprobación de que la versión de `origin/main` tiene
  etiqueta `vX.Y.Z` y release de GitHub.
- Licencia MIT (`LICENSE`); los modelos del catálogo conservan su propia licencia.
- `arrancar.sh`: abre la interfaz con doble clic o desde el sandbox de VS Code (fija las carpetas de configuración y datos).
- Pruebas de la interfaz en un Chrome headless (`tests/test_ui_browser.py`), sin generar imágenes; se saltan sin Chrome.
- Plantillas elegibles por perfil (F4b): `compose.templates`, `zone` y `textColor`; `gimg templates`, `--template` en
  `compose` y `attempt new`, rutas de la API y un selector de plantilla por intento en la interfaz (también en el
  panel de retoque). El chip de contraste mide con la zona y el color de texto de la plantilla.
- Editor de elementos en la interfaz (F4c): mover y redimensionar titular, logo y adornos de un intento compuesto con
  puntero o teclado, chip de contraste en vivo por texto, aplicar, volver a la plantilla y guardar como plantilla nueva
  (local o del proyecto), exportar las plantillas locales. `GET …/templates` trae los `elements` de cada plantilla.
  Sustituye a la previsualización HTML de los textos.
- Panel de nuevo pedido y vistas de F4d en la interfaz: perfil, prompt, número, borrador, plantilla y modelo (los
  bloqueados, desactivados con su motivo), «Copiar de…» y aviso de palabras prohibidas; pestaña Piezas (los perfiles
  del proyecto), pestaña Marca de solo lectura con el resultado de `/check`, selector de modelo en el retoque y, en
  el cajón de la cola, subir, bajar y arriba del todo más «Vaciar cola» con confirmación. `POST …/orders` y
  `gimg order submit` aceptan `model`.

## [0.3.0] - 2026-11-05

### Añadido

- Núcleo (F1): proyectos registrados (`gimg project add|remove|list`), pedidos por perfil con intentos, notas,
  estados, elegir y deshacer (`gimg order submit|list|show`, `gimg attempt new|mark|note`, `gimg choose`,
  `gimg undo`), con la configuración del proyecto y los pedidos validados contra su JSON Schema.
- Cola persistente y trabajador (`gimg queue list|cancel|move|clear`, `gimg work`), con límites sobre lo fijado,
  registro por intento con estimado, errores de esquema en la cola y recuperación de lo interrumpido.
- Entrega al elegir un intento: copia al destino del perfil en el proyecto, manifiesto, cerrojo propio y restauración
  al deshacer (`gimg/delivery.py`). CLI `python3 -m gimg` en español e inglés, con salida `--json`.
- Motor real (F2): `SdCppEngine`, que lanza `sd-cli` (stable-diffusion.cpp) como proceso, con progreso en la cola,
  vista previa, registro por intento y chunk `gimg` en el PNG; el trabajador mata el grupo de `sd-cli` ante
  SIGTERM/SIGHUP.
- Protecciones del motor: memoria libre previa (`min_free_mb`), comportamiento ante Ollama (`engine.ollama`:
  `abort` o `unload`) y vigilante del controlador sin memoria.
- Catálogo de modelos (`gimg/models.json`) y perfiles de máquina (`gimg/machine_profiles/steam-deck.json`, con
  `engine.*`), que resuelven modelo y máquina; `instalar.sh` instala el motor y los modelos `installDefault`, y
  `gimg doctor` (con `--verify`) diagnostica el entorno con la orden que lo arregla.
- Borradores (`draft` en el perfil y el pedido, `--draft`; no elegibles) e img2img (`initImage`, `strength`).
- Composición (`gimg compose`, `recompose`): `text` en el pedido, imagen cruda y compuesta (titular, logo y adornos) con
  fuentes comprobadas en `gimg doctor`.
- Medida de marca (`gimg measure`, `--project`) con paleta, signalstats, distancia a la referencia y contraste WCAG;
  `brand.palette` en el proyecto; `gimg sheet` genera hojas de contactos.
- `examples/` con configuración y pedidos de siete proyectos, y hoja de estilo mínima por proyecto con su plantilla.
- API HTTP local y servicio (`gimg serve`, `--detach`, `--status`, `--stop`, `--idle-min`): proyectos, pedidos,
  intentos, elegir y deshacer, componer, medir y cola, con acceso solo local, comprobaciones de Host, Origin y
  Content-Type y errores en JSON en español e inglés. Documentada en `docs/api.md`.
- Arranque bajo demanda del servicio (`GIMG_AUTOSTART=0` lo apaga) y `gimg ui`, que abre la interfaz.
- `GET /api/projects` añade `profiles`, `orders` y `delivered` por proyecto; el pedido y las respuestas de
  `choose`/`undo` añaden `deliveredTo` (ruta relativa a la raíz del proyecto).
- Un test que comprueba que cada ruta registrada aparece en `docs/api.md`.

## [0.1.0] - 2026-10-25

### Añadido

- JSON Schema de la configuración del proyecto, el pedido y el perfil de máquina.
- Preajuste de perfil de máquina `steam-deck`.
- Validador mínimo de JSON Schema con la biblioteca estándar.
- Textos visibles en español e inglés.
- Tests unitarios.
