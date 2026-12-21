# API local de galivelop-image-generator

[English](en/api.md)

API HTTP del servicio local (`gvig serve`), versión de la API **1** (`GET /api/health` → `"api": 1`). Es la misma capa
que la CLI: cada ruta llama a la función que ya llama `gvig/cli.py`, así que las respuestas coinciden con las de
`--json`. Texto de referencia; el diseño y las decisiones están en `docs/plan.md` (D17, D25, «F3 en detalle»).

La doc se comprueba con `tests/test_api_doc.py`: cada ruta registrada en `gvig/server.py` tiene aquí su apartado.

## Arranque

| Orden | Qué hace |
|---|---|
| `gvig serve` | Servicio en primer plano en `127.0.0.1:8737` (Ctrl-C para). `--port N`, `--idle-min N` |
| `gvig serve --detach` | Lo arranca en segundo plano, espera a `health` hasta 5 s y escribe la URL (`--json`: el estado) |
| `gvig serve --status` / `--stop` | Dice si corre / lo para (SIGTERM; no corta una generación en curso) |
| `gvig ui [--no-browser]` | Arranca el servicio si hace falta y abre la interfaz en el navegador; escribe la URL siempre |

- **Puerto:** `--port`, si no `GVIG_PORT`, si no `"serve": {"port"}` de `<config>/config.json`, si no **8737**. Si está
  ocupado, error `serve.port_busy` (no se busca otro). Escucha siempre solo en `127.0.0.1`.
- **`gvig --json serve --status`** imprime el contrato `gvig.status/1` (aditivo): `{"schema": "gvig.status/1",
  "running": bool, "engine", "worker": bool, "paused": bool, "job", "model"}` y, si corre, las claves de
  `serve.json` (`pid`, `port`, `url`, `version`, `build`, `startedAt`). `engine`, `job` y `model` son los de
  [`GET /api/health`](#get-apihealth); parado o sin respuesta de `health` en 1 s: `running: false`, `engine`, `job` y
  `model` a `null`, `worker` y `paused` a `false`. Sale con 1 si no corre. Sin `--json`, una línea con la URL, otra con
  el modelo en memoria si lo hay y otra con la entrada que dibuja o lo que espera.
- **Una instancia:** `<data>/serve.lock`; el estado vive en `<data>/serve.json` (`pid`, `port`, `url`, `version`,
  `build`, `startedAt`) y el log en `<data>/serve.log`.
- **Arranque bajo demanda:** `gvig ui`, `gvig order submit` y `gvig attempt new` arrancan el servicio si no corre.
  `GVIG_AUTOSTART=0` (también `false`, `no`, `off`, sin distinguir mayúsculas) lo apaga.
- **Inactividad:** se para solo tras 15 min sin peticiones, sin trabajador y sin entradas `queued`/`running`
  (`--idle-min`, `"serve": {"idleMinutes"}`; `0` = nunca).
- **Trabajador:** el servicio no genera: lanza `gvig work` como proceso aparte cuando hay entradas en cola, salvo con la cola en pausa.

Los ejemplos usan `B=http://127.0.0.1:8737`.

## Convenciones

- **Prefijo** `/api`. `{p}` es el proyecto, `{profile}` el perfil, `{key}` la clave del pedido en **un solo segmento**:
  la `/` de `fauna/lobo` se codifica `%2F` (`fauna%2Flobo`). `{id}` es el número del intento.
- **Cuerpos** JSON, objeto en todos los que escriben (`{}` vale). Un campo no previsto da `api.bad_param`.
- **Respuestas** JSON salvo las imágenes (`image/png`), el log (`text/plain`) y los SVG (`image/svg+xml`). Las de `/api`
  llevan `Cache-Control: no-store`; las imágenes de intentos, `private, no-cache` con `ETag` y `304` a `If-None-Match`.
- **Rutas del proyecto** nunca salen como rutas absolutas: las imágenes se piden por id de intento, y `deliveredTo` es
  relativa a la raíz del proyecto.

## Seguridad

Antes de tocar nada, en cada petición y en este orden:

1. **Host:** `127.0.0.1:<puerto>` o `localhost:<puerto>`; si no, 403 `api.bad_host` (corta el *DNS rebinding*).
2. **Origin:** si viene, `http://127.0.0.1:<puerto>` o `http://localhost:<puerto>`; si no, 403 `api.bad_origin`. Sin
   `Origin` se acepta (CLI, `curl`, otros programas). `Sec-Fetch-Site`, si viene, `same-origin` o `none`.
3. **Métodos:** solo `GET`, `POST` y `PUT`; el resto (también `OPTIONS`) da 405 `api.method_not_allowed`.
4. **Content-Type:** `POST` y `PUT` exigen `Content-Type: application/json` (415 `api.content_type`), `Content-Length`
   (411 `api.length_required`) de hasta 1 MiB (413 `api.body_too_large`) y un objeto JSON (400 `api.bad_json`). Por eso
   un formulario de otra web no puede escribir.
5. **Sin CORS:** no se envía ningún `Access-Control-*`; otro origen no puede leer las respuestas.

Un segmento con `..`, `\`, NUL o vacío da 404 sin llegar a disco. Todas las respuestas llevan `X-Content-Type-Options:
nosniff`, `Referrer-Policy: no-referrer` y `Cross-Origin-Resource-Policy: same-origin`. No hay token de acceso.

## Errores e idioma

Toda respuesta de error es:

```json
{"error": {"code": "order.unknown", "params": {"key": "x", "profile": "banner"}, "message": "…", "errors": ["…"]}}
```

`code` y `params` son los de la `GvigError`; `message` está en el idioma de la petición; `errors` (opcional) son las
líneas del esquema cuando el pedido no valida. Idioma: `?lang=es|en`, si no el primero soportado de `Accept-Language`,
si no el del sistema. Estados: 400 petición mal formada o valor no válido (`api.bad_json`, `api.bad_param`, `*.invalid`,
`limit.*`, `path.*`, `key.*`); 403 Host u Origin; 404 `project.unknown`, `order.unknown`, `order.profile_unknown`,
`order.attempt_unknown`, `order.batch_unknown`, `queue.unknown`, `queue.batch_not_found`, `api.not_found`; 405, 411, 413, 415 de arriba; 409 estado que no lo permite
(`compose.template_exists`, `order.choose_*`, `order.undo_*`, `order.history_empty`, `order.troubleshooting`, `order.batch_failed`, `order.not_blocked`, `order.extend_pending`, `order.extend_used`, `brand.missing_piece`, `brand.exists`, `queue.not_cancellable`, `queue.not_movable`, `queue.batch_not_cancellable`, `queue.batch_not_movable`, `compose.busy`, `measure.busy`,
`api.heavy_busy`, `delivery.target_taken`, `delivery.foreign_file`, `grade.not_gradable`, `grade.no_score`, `app.not_installed`, `app.busy`); 422 la hoja de marca no permite montarlo (`brand.blocked`, `brand.no_sheet` y los `brandsheet.*` sobre el contenido de la hoja); 500 fallos del lado del servidor (`api.unexpected` lleva `"message":
"Tipo: texto"`). Los textos de todos los códigos: `GET /api/locales/{lang}`.

## Rutas

### GET /api/health

Estado del servicio. Respuesta: `{"ok": true, "api": 1, "version", "build", "pid", "port", "engine", "worker": bool, "paused": bool, "job", "model"}`. `paused` es `true` con la cola en pausa (`gvig queue pause`).
`engine` es el proveedor del motor (`"sd-cli"`…) o `null` si no carga.

- `job`: la entrada que dibuja el trabajador vivo, o `null` sin trabajador o sin entrada `running`:
  `{"id": int, "project": str, "order": str (la clave del pedido), "batch": {"index": int (desde 1), "size": int} | null
  (sin tanda), "since": str (ISO, `startedAt`) | null, "waiting": "memoryWait" | "gpuWait" | "ollamaWait" | null (lo
  que espera antes de dibujar), "progress": {"step", "steps", "etaS"} | null}`.
- `model`: `{"name": str (`params.model`), "memoryBytes": null}` (el motor no sabe cuánto ocupa) o `null` sin `job`,
  mientras `job.waiting` no es `null` (aún no hay nada cargado) o si la entrada no nombra modelo.
- La lectura no toma el candado de la cola ni la recupera ni escribe: lee `queue.json` tal cual (sus escrituras son
  atómicas); un `queue.json` ilegible da `job` y `model` a `null`. Las claves nuevas se añaden sin quitar ninguna.
`build` es una huella del código que corre el servicio, sacada de las rutas y el contenido de los `.py` y `.json` de
`gvig`, sin `gvig/ui/` (la interfaz se lee del disco en cada petición). Dos copias del mismo código dan la misma huella. Con la misma versión y otro código (tras un `git pull`), `gvig ui` (`arrancar.sh`) para el servicio
viejo y arranca uno nuevo, salvo con un trabajador vivo.

```sh
curl -s $B/api/health
```

### GET /api/locales/{lang}

Los textos (errores e interfaz) de `es` o `en`, tal como están en `gvig/locales/<lang>.json`. Error: `api.not_found`.

```sh
curl -s $B/api/locales/es
```

### GET /api/projects

Proyectos registrados. Respuesta: `[{"name", "root", "ok", "profiles": [nombre], "orders": n, "delivered": n,
"error"?}]`; `delivered` cuenta los pedidos con elegida. Un proyecto cuya configuración no carga sale con
`"ok": false`, `error` y los contadores a cero: no rompe la lista.

```sh
curl -s $B/api/projects
```

### GET /api/projects/{p}

`{"name", "root", "config", "sheet", "pieceTypes"}` (perfiles, `compose`, `brand`). `sheet`: `{"present", "valid", "version", "path", "extends": [..], "errors": [..]}` (sin hoja: `present: false` y `pieceTypes: []`, sin error); `pieceTypes`: `[{"id", "label", "profile", "register", "chroma", "seed", "count", "workshop", "profileProject", ..}]` (`profileProject`: el proyecto cuyo `profiles` tiene ese perfil; un tipo heredado usa el del proyecto que lo declaró, no uno homónimo del hijo). Errores: `project.*`.

```sh
curl -s $B/api/projects/mi-proyecto
```

### GET /api/projects/{p}/orders

Pedidos del proyecto, como `order list --json`. Query: `profile=<perfil>`, `chosen=true|false`. Errores:
`order.profile_unknown`, `api.bad_param`. Si el proyecto tiene hoja de marca, cada pedido lleva además
`delivery: {"delivered", "approved", "pending"}` (si su archivo está en la raíz y cuántos suyos hay en `aprobadas/` y
`pendiente/`); con un manifiesto ilegible la lista llega sin ese campo.

```sh
curl -s "$B/api/projects/mi-proyecto/orders?profile=banner&chosen=false"
```

### POST /api/projects/{p}/orders

Crea un pedido (el JSON de `order.schema.json`, con su `count`) y encola los intentos; `"draft": true` los pide en
borrador. `"template"` (opcional, no se guarda en el pedido): id de la plantilla de composición de los intentos
(`gvig order submit --template`); se valida antes de guardar y de encolar nada. `"model"` (opcional, tampoco se guarda en el pedido): modelo de los
intentos (`gvig order submit --model`); si no está en el catálogo, `model.unknown` y no se guarda nada; un valor que no
es texto, `api.bad_param`. Cada entrada de la cola lleva `position` (la cola la sirve el worker de menor a mayor;
`POST /api/queue/{id}/move` la cambia). Respuesta 201: `{"order", "entries",
"estimateMs"}`. Errores: `order.invalid` (con `errors`), `limit.*`, `key.*`, `order.profile_unknown`,
`order.init_image_missing` (el `initImage` no es un archivo del proyecto), `compose.template_unknown` (400).

Modo marca (0.8.0): `"mode": "brand"` (ausente o `"free"` es el pedido de siempre) con `"piece"` (tipo de pieza de la
hoja), `"subject"` (no vacío, hasta 4000 caracteres) y `"cleanZone"` (opcional). La hoja arma el prompt (`brand/prompt`)
y se guarda en `order.prompt`; el perfil sale de la pieza (otro distinto, `order.profile_mismatch`; si falta se rellena)
y `seed`, `count` y el modelo salen de la pieza si el cuerpo no los da. No lleva el `style` del perfil. El pedido guarda
`mode`, `piece`, `subject`, `cleanZone` y `sheetVersion`; cada intento y cada entrada de la cola, `mode` y (en modo marca)
`sheetVersion` (los anteriores se leen como `free`). `sheetVersion` y `modeChanges` del cuerpo se ignoran. Errores
400: `order.piece_required`, `order.subject_required`, `order.brand_prompt` (en modo marca no se envía `prompt`),
`order.profile_mismatch`, `brandsheet.unknown_piece`; 422: `brand.no_sheet` (el proyecto no tiene hoja),
`brand.blocked` (el lint de la hoja falla: `errors` lleva las comprobaciones que fallan) y los `brandsheet.*` de una hoja
rota. Con hoja válida la respuesta lleva además `checks` (el lint: en modo marca los avisos; en un pedido libre, todos
avisos, nunca bloquea); sin hoja, no hay `checks`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/orders \
  -d '{"key":"fauna/lobo","profile":"banner","prompt":"un lobo en la nieve","count":2}'
```

### GET /api/projects/{p}/orders/{profile}/{key}

El pedido con sus intentos, como `order show --json`, más `deliveredTo`: ruta del archivo entregado relativa a la raíz
del proyecto, o `null` si no hay elegida. En un pedido de marca (`order.json`, que guarda `failures: {count, limit, reasons}` y
`troubleshooting: {rows, extendPending, extensions}`; uno viejo sin ellos vale) la respuesta lleva `failures` (siempre, con `count: 0`
por omisión; `limit` es el `brand.failureLimit` actual del proyecto, 3 sin él, no el guardado) y `troubleshooting: {"state": "open|blocked|extended", "extensionUsed"?, "row"?}` (`row`: la última fila). Error: `order.unknown`.

Un pedido de marca cuya `piece` es un tipo de pieza de la hoja resuelta lleva además `steps` (taller enlazado; si no, o
si la hoja no se puede resolver, el campo no está): `[{"id", "state", "reason"?, "attempt"?, "name"?}]`, en este orden:
`generate`, `choose`, los pasos de `workshop` del tipo (`crop`, `matte`, `trace`, en el orden de la hoja) y `deliver`.
`state` es `done` (hay evidencia: un intento con imagen; hay elegida; la elegida es un recorte; un borrador del taller
enlazado a la elegida tiene `emblema-alpha.png`, para `matte`, o `emblema.svg` y `emblema-mono.svg`, para `trace`; la
elegida está en la raíz de la entrega), `current`
(el primero sin hacer) o `blocked` (los posteriores). `deliver` solo depende de `choose`: con la elegida sin entregar es
`current` aunque falte un paso del taller. `reason` (solo en `blocked`) es `{"key", "params"}`, clave de i18n:
`steps.after_<paso que falta>`. `attempt` es el intento sobre el que actúa (la elegida) y `name`, en los pasos del
taller, el slug propuesto para la marca: el del borrador ya enlazado a este perfil y clave (antes el de la elegida) y,
sin él, el del último segmento de la clave; si ese slug lo tiene un borrador ajeno al pedido, `<segmento>-<perfil>`,
`<segmento>-<perfil>-2`... (máximo 60 caracteres). No se envía `href`: la interfaz lo construye.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo
```

### PUT /api/projects/{p}/orders/{profile}/{key}/text

Sustituye los textos del pedido. Cuerpo: `{"text": {"title": "…"}}` (`{}` los borra). Respuesta: el pedido. Errores:
`order.text_unknown_field`, `order.invalid`, `api.bad_param`.

```sh
curl -s -X PUT -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/text \
  -d '{"text":{"title":"El lobo"}}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts

Más intentos (otra semilla, retoque del prompt, varios seguidos, borrador). Cuerpo, todo opcional: `{"count", "seed",
"prompt", "negative", "steps", "cfg", "sampler", "draft", "template", "model", "subject", "cleanZone", "mode"}` (`negative`: prompt negativo retocado; `""` lo quita; `template`: id de una plantilla de
`GET …/profiles/{profile}/templates`, la de los intentos nuevos; sin él, `default`; `model`: id de `GET /api/models`
que sustituye al del perfil en estos intentos, como `gvig attempt new --model`). Respuesta 202: `{"entries",
"estimateMs"}`; cada entrada lleva su `template`. Errores: `order.count_invalid`, `order.prompt_too_long`, `limit.*`,
`order.unknown`, `compose.template_unknown` (400, antes de encolar nada), `model.unknown` (400), `limit.steps` si
el modelo no cabe en el perfil de máquina.

En un pedido de modo marca, `subject` y `cleanZone` (`""` la quita) rearman el prompt con la hoja actual y lo lintan
(`brand.blocked`, 422, sin tocar el pedido); sin ellos se rearma con los guardados. Se actualizan `subject`,
`cleanZone`, `prompt` y `sheetVersion` del pedido. `prompt` en un pedido de marca es `order.brand_prompt`, salvo con
`"mode": "free"` («Pasar a imagen libre»): el pedido pasa a libre con ese prompt (se le añade el `style` del perfil
como siempre) y se anota en `modeChanges: [{"from", "to", "at"}]`; el pedido pierde `piece`, `subject`, `cleanZone` y
`sheetVersion` (sus intentos conservan los suyos); `mode: "free"` sin `prompt` o con `subject` o
`cleanZone` es `order.mode_conflict`. En un pedido libre, `subject`, `cleanZone` o `mode: "brand"` son
`order.not_brand` (pasar de libre a marca no existe aquí). La respuesta lleva `checks` como la de crear el pedido.

Un pedido de marca con tantos fallos seguidos como su límite está en troubleshooting: `order.troubleshooting` (409, con `count` y
`limit`; también al enviar otra vez el pedido, aunque cambie el sujeto) hasta una fila de troubleshooting, un cambio a libre o `…/troubleshooting/extend`.
Sus entradas ya encoladas quedan retenidas (`held`, en `GET /api/queue`) y el trabajador no las arranca; cambiar el sujeto en un pedido que no
está bloqueado pone el contador a cero.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts -d '{"count":2,"seed":7}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/mark

Marca un intento. Cuerpo: `{"state": "new|candidate|discarded", "reason"?: {"trait", "text"?}}`. `reason` es el «No» con motivo
(solo con `discarded`; los rasgos de la hoja u `other` con `text`) y se guarda en el intento. Al descartar, el intento lleva
`discardedAt`, que se quita al dejar `discarded`. Cuando todos los intentos de una tanda de
marca están descartados (la tanda tiene los `size` intentos: una entrada cancelada o fallida por el motor no cuenta) la tanda falla: un fallo
en `failures`, con el motivo del último. Respuesta: el intento. Errores: `order.reason_invalid` (400),
`order.state_invalid`, `order.discard_chosen` (409), `order.file_missing` (409, al sacarlo de `discarded` su imagen no está ni en `attempts/` ni en `discarded/`), `order.attempt_unknown`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/mark -d '{"state":"candidate"}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/batches/{id}/fail

«Ninguno vale»: la tanda `id` (la de su primera entrada de la cola, la de `order.json` `batches`) de un pedido de marca falló. Descarta sus
intentos (el elegido no: `order.discard_chosen`), marca la tanda `failed` con su `reason` y suma un fallo al pedido. Cuerpo:
`{"reason": {"trait": "<rasgo de la hoja u other>", "text": "nota"}}` (`other` necesita `text`; los rasgos son los de
`acceptance.traits` y `acceptance.unmeasured` de la hoja). Respuesta: `{"failures": {"count", "limit", "reasons"},
"troubleshooting": {"state", "row?"}}`. Solo cuentan los pedidos de marca: suman el fallo a mano y, con la nota calibrada, una tanda sin ningún intento de 5 o más; un fallo
técnico del motor o una cancelación no suman. El contador por pedido llega al límite (3, `brand.failureLimit` de la configuración del
proyecto lo cambia) y el pedido queda en troubleshooting; lo pone a cero un intento con nota de 5 o más, cambiar el sujeto o una fila de
troubleshooting. Errores: `order.reason_invalid` (400), `order.not_brand` (400), `order.batch_unknown` (404),
`order.batch_failed` (409, la tanda ya cuenta), `order.discard_chosen` (409). CLI: `gvig order fail <proyecto> <clave> <perfil> <tanda> --reason RASGO [--note TEXTO]`.
Una tanda de borradores solo se descarta: no queda `failed` ni suma un fallo, tampoco al descartar sus intentos uno a uno.
Fallo por nota: solo con `brand.gradeCalibrated: true` (sin calibrar, la nota baja es informativa), un intento con nota menor de 5 suma un fallo si ningún intento de su tanda llega a 5 (una vez por tanda, motivo `score`); un intento de 5 o más que salga después en la tanda lo retira y pone el contador a cero. Las entradas que queden en la cola de esa tanda no se cancelan solas (`POST /api/queue/batches/{id}/cancel`) y, si es ese fallo el que llega al límite, se siguen generando.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/batches/3/fail -d '{"reason":{"trait":"horizon"}}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/discard-proposal

El descarte propuesto («Descartar los N»): `{"enabled", "below", "attempts": [{"id", "score"}]}`. Solo vale para pedidos de marca
(`enabled: false`, `attempts: []` en los demás) y no necesita la nota calibrada: decide la persona (solo el descarte automático espera
a `brand.gradeCalibrated`). Lista los intentos con nota menor que `below`
(7, o `brand.discardBelow`) que no están descartados ni son el elegido. Con `?batch=<n>` (la tanda, el id de su primera entrada), solo los de esa tanda; sin él, los de todas, y una tanda sin intentos da `attempts: []`. No cambia nada. Errores: `api.bad_param` (400, `batch` no es un entero no negativo), `project.unknown`, `order.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/discard-proposal
```

### POST /api/projects/{p}/orders/{profile}/{key}/discard-proposal

Aplica el descarte propuesto: marca como descartados los intentos de `GET` (con motivo `{"trait": "score", "text": "<nota>"}`) y
devuelve lo mismo que `GET` con lo descartado. Con la propuesta apagada no hace nada (`attempts: []`). Cuerpo: `{}` (todas las tandas) o `{"batch": <n>}` (solo esa tanda, como `?batch=` de `GET`; `api.bad_param`, 400, si no es un entero). Descartar mueve la
imagen del intento (y la cruda) de `attempts/` a `discarded/` del pedido; volver a marcarlo `new` o `candidate` la devuelve a su sitio.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/discard-proposal -d '{}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/score

Recalcula la nota de marca de un intento con la hoja actual y devuelve el intento. Cuerpo: `{}`. Solo cambia `score`: no cambia el
estado, no descarta, no cuenta fallos ni para tandas. Una tarea pesada a la vez (409 `api.heavy_busy`). Errores:
`grade.not_gradable` (409: un borrador, o una imagen libre de un proyecto sin hoja), `grade.no_score` (409: sin paleta ni
referencias con las que comparar), `measure.*`, `order.*`, `brandsheet.*`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/score -d '{}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/scores

Las notas caducadas del pedido (calculadas con otra versión de la hoja): `{"stale": [{"key", "profile", "id"}]}`. Sin hoja de
marca, vacía.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/scores
```

### POST /api/projects/{p}/orders/{profile}/{key}/scores

Recalcula las notas caducadas del pedido, una a una. Cuerpo: `{}`. Respuesta: `{"recalculated": [{"key", "profile", "id"}],
"failed": [{"key", "profile", "id", "error": {"code", "message", "params"}}]}`; las fallidas siguen caducadas. Con la ranura de
tareas pesadas ocupada, 409 `api.heavy_busy`: lo ya recalculado queda guardado y repetir sigue con el resto.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/scores -d '{}'
```

### GET /api/projects/{p}/scores

Como el del pedido, para todos los pedidos del proyecto.

```sh
curl -s $B/api/projects/mi-proyecto/scores
```

### POST /api/projects/{p}/scores

Como el del pedido, para todos los pedidos del proyecto.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/scores -d '{}'
```

### GET /api/projects/{p}/auto-discard

El descarte automático del proyecto: `{"enabled", "calibrated", "below"}`. `enabled` es lo que obedece el trabajador: vale `true`
solo con la nota calibrada (`brand.gradeCalibrated: true`) **y** el interruptor encendido. El interruptor lo guarda gvig en sus
datos (`<datos>/projects/<p>/settings.json`, nunca en la configuración ni en la hoja); si nunca se ha tocado, vale
`acceptance.autoDiscard` de la hoja. `below` es el umbral (7, o `brand.discardBelow`). Encendido, el trabajador descarta cada intento
de marca con nota menor que `below` (motivo `{"trait": "score", "text": "<nota>"}`), nunca el elegido; un descarte automático no
cuenta como «tanda descartada entera» (el fallo por nota de una tanda sin ningún intento de 5 o más sí cuenta). Errores: `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/auto-discard
```

### POST /api/projects/{p}/auto-discard

Enciende o apaga el interruptor. Cuerpo: `{"enabled": true|false}`. Respuesta: la de `GET`. Errores: `brand.not_calibrated` (409,
encender sin la nota calibrada; apagar vale siempre), `api.bad_param`, `project.unknown`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/auto-discard -d '{"enabled":true}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/troubleshooting/extend

«Una tanda más» para un pedido en troubleshooting: la siguiente llamada a `attempts` (o el envío del pedido) se acepta aunque el pedido
esté bloqueado. Las entradas de esa tanda llevan `extended: true` (no se retienen) y la ampliación queda apuntada en
`order.json` `troubleshooting.extensions` (`{at, batch}`); acabada la tanda, el pedido sigue bloqueado si el contador no bajó.
Solo una por ciclo de fallos (el ciclo acaba cuando el contador vuelve a cero); mientras tanto `troubleshooting` lleva
`extensionUsed: true`. Cuerpo: `{}`. Respuesta: `{"failures", "troubleshooting"}` (`state: "extended"`). Errores:
`order.not_blocked` (409), `order.extend_pending` (409, ya hay una sin usar), `order.extend_used` (409, ya se usó en este
ciclo). CLI: `gvig troubleshoot extend <proyecto> <clave> <perfil>`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/troubleshooting/extend -d '{}'
```

### GET /api/projects/{p}/troubleshooting

Las filas de troubleshooting de todos los pedidos del proyecto, de la más antigua a la más reciente: `[{"piece", "key", "profile",
"problem", "attempts": [..], "redesign", "terms": [..], "at", "by"}]`. Errores: `project.unknown`. CLI:
`gvig troubleshoot list <proyecto>`.

```sh
curl -s $B/api/projects/mi-proyecto/troubleshooting
```

### POST /api/projects/{p}/troubleshooting

Escribe una fila en el pedido que dice `key` + `profile`. Cuerpo: `{"key", "profile", "problem", "attempts"?: [ids], "redesign"?,
"terms"?: [..], "by"?}` (`by` por omisión `person`). Respuesta 201: la fila. Pone el contador de fallos del pedido a cero, con lo que lo
retenido en la cola se libera, y gvig genera el Markdown (`brand.troubleshootingMarkdown` del proyecto, relativo a su raíz; sin él,
`troubleshooting.md` en la carpeta de datos del proyecto). Errores: `api.bad_param` (400), `order.unknown` (404), `order.not_brand`
(400), `order.attempt_unknown` (404). CLI: `gvig troubleshoot add <proyecto> <clave> <perfil> --problem TEXTO [--attempt N]
[--redesign TEXTO] [--term T] [--by NOMBRE]`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/troubleshooting \
  -d '{"key":"fauna/lobo","profile":"banner","problem":"el islote sale plano","attempts":[1,2],"terms":["islet"]}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/note

Nota del intento. Cuerpo: `{"text": "…"}`. Respuesta: el intento. Error: `order.note_invalid`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/note -d '{"text":"buenas alas"}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/choose

Elige un intento y entrega su PNG y el manifiesto al proyecto. Cuerpo: `{"attempt": <id>}` (entero). Respuesta:
`{"old", "new", "deliveredTo"}`; `deliveredTo` es relativa a la raíz del proyecto. Errores: `order.choose_*` (409),
`delivery.*`, `order.attempt_unknown`.

**Proyecto con hoja de marca** (entrega por carpetas, también para sus pedidos libres): la carpeta base es
`pieceTypes.<pieza>.delivery` (pedido de marca cuya pieza la declara) o `delivery.dir`; la elegida va en su raíz con
`delivery.template`, y `aprobadas/`, `pendiente/`, `descartes/` (archivos `<nombre>-q<intento>.png`) y `LEEME.md` son
comunes a todas las piezas. `svg/` queda sin usar: gvig no tiene un SVG por intento. La respuesta añade `replaced`:
`{"attempt", "movedTo"}` o `null`. El cuerpo admite `"force": true`: sin él, un archivo de la entrega que gvig no puso o
que se cambió a mano es `delivery.foreign_file` (409) y no se toca nada; con él se guarda una copia en `aprobadas/`
(`LEEME.md`, a su lado como `.bak`) y se sigue. El manifiesto apunta en `files` la huella de cada archivo entregado. El
`GET` del pedido añade `delivery: {root, approved, pending, discards, svg, paths}` (rutas desde la raíz del proyecto).
Marcar, descartar y «Ninguno vale» ponen al día las carpetas; si eso falla, el cambio queda y la respuesta lleva
`deliveryError`. Una nota o un descarte automáticos del trabajador también ponen al día las carpetas (y `pendiente/` se limpia si la pieza deja de cumplir). Un `files` del manifiesto que no es un objeto de huellas da `delivery.manifest_corrupt`; `deliveredTo` sigue al manifiesto.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/choose -d '{"attempt":1}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/undo

Vuelve a la elegida anterior (o a ninguna, y entonces retira lo entregado; con hoja, lo retirado queda en
`aprobadas/`). Cuerpo: `{}` (con hoja, opcional `{"force": true}` y la respuesta lleva `replaced`). Respuesta: `{"old", "new",
"deliveredTo"}` (`null` si ya no hay elegida). Errores: `order.history_empty`, `order.undo_*` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/undo -d '{}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/approve

«Aprobar sin elegir»: copia el intento (ni descartado ni borrador) a `aprobadas/` sin tocar la raíz y lo apunta en el
intento (`approved`). Solo proyectos con hoja (`brand.no_sheet`, 422). Cuerpo: `{}` u `{"force": true}`. Respuesta: el
intento.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/approve -d '{}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/delivery/readme

`{"path", "text"}` del `LEEME.md` de la carpeta de entrega del pedido (`text` vacío si aún no se entregó nada). Solo
proyectos con hoja.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/delivery/readme
```

En la CLI: `gvig choose|undo … [--force]`, `gvig approve <proyecto> <clave> <perfil> <intento> [--force]`,
`gvig delivery sync|readme <proyecto> <clave> <perfil>` (`sync` pone al día las carpetas y admite `--force`).

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/compose

Recompone el texto y el logo sobre el intento (necesita ffmpeg y rsvg-convert). Cuerpo opcional: `{"text": {"campo":
"valor"}, "template": "id", "layout": {"title": {"x", "y", "w", "h"}}}`. Con `template` se compone con esa plantilla y
el intento la conserva (`compose.templateId`); sin él, con la que ya tenía (si no, `default`). `layout` mueve los
elementos de la plantilla (`id="gvig-<nombre>"` con `data-gvig-box`), en píxeles enteros del destino, y el intento lo
conserva (`compose.layout`, solo lo movido); `{}` vuelve a la plantilla, y sin `layout` se mantiene el del intento salvo
que cambie la plantilla (entonces se vacía). `compose.contrast` guarda el contraste de cada texto sobre la imagen base.
Respuesta: el intento (con `delivered` si es la
elegida). Una sola tarea pesada a la vez: la segunda espera hasta 60 s y da 409 `api.heavy_busy`. Errores:
`compose.busy` (409), `compose.template_unknown` (400; una `templateId` guardada que ya no existe también falla, sin
cambiar a otra), `compose.element_unknown`, `compose.bad_layout`, `compose.bad_element` (400, antes de cambiar nada si
el `layout` viene en la petición), `compose.*`.

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/attempts/1/compose -d '{"text":{"title":"El lobo"}}'
```

### POST /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/crop

Recorta el intento con una caja y guarda el trozo como **intento derivado**; el original no se toca. Cuerpo: `{"box":
[x0, y0, x1, y1], "lockRatio": true, "to": {"profile": "p", "key": "k"}}`. `box` son cuatro enteros en píxeles de la
imagen cruda del intento (`x1` e `y1` no se incluyen); `lockRatio` (por defecto `true`) exige que la caja tenga la
proporción del perfil de destino (1 % de margen) y da exactamente su `width`×`height`; con `false` el derivado tiene el
tamaño de la caja, sin remuestrear. Al reducir se promedia el área y al ampliar es bilineal. `to` (opcional) lleva el
trozo a otro pedido del proyecto; si no existe se crea con el `prompt` del pedido de origen, y el perfil tiene que
existir. El derivado queda en estado `new`, con `image` `attempts/<id>.png`, la semilla, el prompt, los `params` (con
el nuevo `width` y `height`), las referencias, el negativo y el borrador del origen, y `derivedFrom`: `{"profile",
"key", "attempt", "box", "lockRatio"}`; se elige con `choose` como cualquier otro. Respuesta: `{"attempt": {…},
"profile": "p", "key": "k", "created": false}` (`created` es `true` si el pedido de destino era nuevo). Una sola tarea
pesada a la vez: la segunda espera hasta 60 s y da 409 `api.heavy_busy`. Errores: `crop.bad_box` (400: no son cuatro
enteros o la caja no tiene área), `crop.outside` (400: sale de la imagen), `crop.ratio_mismatch` (400), `crop.compose_unsupported` (400: the destination profile composes),
`crop.bad_target` (400), `order.unknown` y `order.attempt_unknown` (404), `order.profile_unknown` (404, también el del
destino).

```sh
curl -s -X POST -H 'Content-Type: application/json' \
  $B/api/projects/mi-proyecto/orders/portada/fauna%2Flobo/attempts/1/crop -d '{"box":[0,64,1536,928]}'
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/image

PNG del intento; `?raw=1` da la imagen cruda (sin composición). Con `ETag`: `If-None-Match` devuelve 304. Error:
`api.not_found`.

```sh
curl -s -o intento.png "$B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/image?raw=1"
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/log

`text/plain` del log del intento. Error: `api.not_found`.

```sh
curl -s $B/api/projects/mi-proyecto/orders/banner/fauna%2Flobo/attempts/1/log
```

### GET /api/projects/{p}/orders/{profile}/{key}/attempts/{id}/measure

Mide la imagen del intento como `gvig measure --json`, con la paleta de `brand`. Query: `raw=1` (la cruda, tal cual) o
`base=1` (la imagen base: la cruda llevada al destino, sin la capa; con `zone` en píxeles del destino, que se lleva a la
cruda con `compose.zone_to_raw`, y la respuesta repite esa `zone`), y juntas `zone=x,y,w,h` y `text=%23RRGGBB`. `raw=1`
y `base=1` no van juntos (`api.bad_param`). Una tarea pesada a la vez (409 `api.heavy_busy`). Errores: `measure.*`, `api.bad_param`.

```sh
curl -s "$B/api/projects/mi-proyecto/orders/og/fauna%2Flobo/attempts/1/measure?zone=40,40,600,120&text=%23FFFFFF"
```

### GET /api/projects/{p}/profiles/{profile}/templates

Las plantillas de composición del perfil: `[{"id", "template", "logo", "fields", "zone"?, "textColor"?, "source",
"default"}]`, `default` primero y el resto por id (`logo` y `zone`/`textColor` heredados como dice `compose.effective`).
`source` dice de dónde sale: `config` (`compose.templates`), `project` (`<compose.templatesDir>/<perfil>/`) o `local`
(`<datos>/projects/<p>/templates/<perfil>/`); un id repetido entre fuentes vale el de la primera. Un perfil sin
`compose` da `[]`. Cada entrada trae además `"elements"`: lo que lee `compose.elements` en su SVG
(`[{"id", "kind": "text|logo|ornament", "box": {x, y, w, h}, "color"?}]`), `[]` si el `viewBox` no es el del destino, si no
hay elementos o si el SVG no se puede leer (el resto de la lista sale igual). Es la misma lista que `gvig templates --json`.
Si el perfil admite guardar en el proyecto lo dice `compose.templatesDir` de la configuración (`GET /api/projects/{p}`).
Error: `order.profile_unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/profiles/og/templates
```

### POST /api/projects/{p}/profiles/{profile}/templates

Guarda como plantilla nueva la de un intento con su `layout` aplicado y los huecos sin sustituir. Cuerpo: `{"from":
{"key": "<pedido>", "attempt": <id>}, "name": "<id nuevo>", "dest": "local|project"}` (`dest` por defecto `local`).
`local` escribe `<datos>/projects/<p>/templates/<perfil>/<name>.svg`; `project`, `<compose.templatesDir>/<perfil>/<name>.svg`
dentro del proyecto. Al lado va `<name>.json` con `base` (la plantilla de origen) y lo heredado (`logo`, `fields`,
`zone`, `textColor`). Respuesta 201: la entrada nueva de la lista de plantillas. Nunca sobrescribe. Errores:
`compose.template_exists` (409, el nombre ya existe en cualquier fuente), `compose.templates_dir_missing` (400, `project`
sin `templatesDir`), `compose.bad_name`, `compose.bad_dest`, `compose.element_unknown`, `compose.template_unknown`
(400), `order.unknown`, `order.attempt_unknown`, `order.profile_unknown` (404), `api.bad_param`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/profiles/og/templates \
  -d '{"from":{"key":"fauna/lobo","attempt":1},"name":"lobo-izquierda","dest":"local"}'
```

### GET /api/projects/{p}/profiles/{profile}/assets/{kind}

El SVG declarado en `compose` del perfil; `{kind}` es `template` o `logo`. Con `?id=<plantilla>`, el de esa plantilla
(sin `id`, el de `default`). Se sirve con una CSP que impide ejecutar script. Errores: `compose.template_missing`,
`compose.logo_missing`, `compose.template_unknown` (400), `api.not_found`.

```sh
curl -s "$B/api/projects/mi-proyecto/profiles/og/assets/template?id=claro"
```

### GET /api/queue

La cola: cada entrada con `progress`, `errorText`, `held: "troubleshooting"` (una entrada `queued` de un pedido de marca en troubleshooting: el
trabajador no la arranca hasta resolverlo o cancelarla; la de una tanda `extended` no), `gpuWait` (`{app, pid, entry, sinceS}`: solo mientras la entrada `running` espera a que otra aplicación suelte la GPU; `app`, `pid` y `entry` son `null` si no se conocen; texto de otro programa, la interfaz lo pinta como texto), `ollamaWait` (`{models, sinceS, limitS}`: solo mientras la entrada `running` espera a que Ollama suelte los modelos que tiene en memoria; `models` es la lista de sus nombres, también texto ajeno, y a los `limitS` segundos la entrada vuelve a la cola con `engine.ollama_loaded` y la cola se pausa; nunca va junto a `gpuWait`), y `estimateMs` si procede (sin la ruta de la vista previa). Una entrada `queued` también lleva `errorText` si el trabajador la devolvió a la cola con un motivo (por ejemplo, el archivo de recursos roto). Query:
`state=queued|running|done|failed|cancelled`. Error: `queue.bad_state`. La respuesta lleva la cabecera
`X-Queue-Paused: 1|0` (la cola está en pausa o no, como `paused` de `/api/health`); el cuerpo sigue siendo la lista. En la CLI, `gvig queue list [--state E] [--id N]`
(`--id` repetible: solo esas entradas, también con `--json`; la API no tiene ese filtro).

```sh
curl -s "$B/api/queue?state=running"
```

### GET /api/queue/{id}/preview

PNG de la vista previa mientras la entrada corre (`Cache-Control: no-store`). Error: `api.not_found`.

```sh
curl -s -o preview.png $B/api/queue/3/preview
```

### POST /api/queue/{id}/cancel

Cancela una entrada. Cuerpo: `{}`. Respuesta: la entrada. Errores: `queue.unknown`, `queue.not_cancellable` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/3/cancel -d '{}'
```

### POST /api/queue/{id}/move

Mueve una entrada que espera (`queued`) en la fila de la que toma el trabajador. Cuerpo: `{"to": "up|down|top"}`
(`up`/`down` un puesto; `top` la primera). Respuesta: la entrada. Errores: `queue.unknown`, `queue.not_movable` (409,
no está `queued`), `queue.bad_move` (400). CLI: `gvig queue move <id> up|down|top`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/5/move -d '{"to":"top"}'
```

### POST /api/queue/batches/{id}/move

Mueve una tanda entera. Una tanda son las entradas de un mismo envío de pedido o de una misma llamada a `attempts`;
las de modo marca siempre forman una (también de una), las libres solo si son más de una. Cada entrada de tanda lleva
`batch: {"id", "index", "size"}` (`id` es el de su primera entrada; también sale en `GET /api/queue`), el intento que
genera lleva `batch: <id>` y `order.json` guarda `batches: [{id, size, mode, subject?, cleanZone?, draft?, warnings, createdAt}]`.
Las entradas `queued` de la tanda se mueven juntas, como un bloque: `up`/`down` pasan por encima de una entrada u otra
tanda vecina; `top` las pone primeras. Cuerpo: `{"to": "up|down|top"}`. Respuesta: `{"entries": [...]}` (las movidas).
Errores: `queue.batch_not_found` (404), `queue.batch_not_movable` (409, ninguna `queued`), `queue.bad_move` (400). CLI:
`gvig queue move --batch <id> up|down|top`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/batches/4/move -d '{"to":"top"}'
```

### POST /api/queue/batches/{id}/cancel

Cancela las entradas `queued` de la tanda y pide la cancelación de la que corre (como `cancel`). Cuerpo: `{}`.
Respuesta: `{"entries": [...]}` (todas las de la tanda). Errores: `queue.batch_not_found` (404), `queue.batch_not_cancellable`
(409, ya no queda ninguna `queued` ni `running`). CLI: `gvig queue cancel --batch <id>`. Parada por nota: cuando un
intento de marca de la tanda termina con `score.value` >= 9 (`queue.STOP_SCORE`; el trabajador la calcula con `gvig grade` y la guarda con `orders.set_score`), el trabajador cancela
las entradas `queued` que quedan de su tanda y les pone `stoppedBy: <id del intento>`.

Nota informativa: en un proyecto con hoja de marca, los intentos libres (`mode` distinto de `brand`) también llevan `score`, con la misma forma. Solo informa: no para la tanda, no suma fallos, no entra en el descarte (propuesto ni automático) y no mueve archivos a `pendiente/`. Sin hoja no se calcula.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/batches/4/cancel -d '{}'
```

### POST /api/queue/clear

Cancela todas las entradas `queued` (solo las de `project`, si se da); nunca toca una `running`. Cuerpo:
`{"project"?}`. Respuesta: la lista de entradas canceladas. CLI: `gvig queue clear [--project P]`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/clear -d '{"project":"mi-proyecto"}'
```

### POST /api/queue/pause

Pausan y reanudan la cola (cuerpo `{}`, con `Content-Type: application/json`). Con la cola en pausa el trabajador termina la imagen en curso y no
coge otra, y el servicio no lanza trabajador; al reanudar lo relanza en su siguiente latido (unos segundos). Respuesta:
`{"paused": bool, "changed": bool}` (`changed` es `false` si ya estaba así). El estado se lee en `paused` de
`GET /api/health`. Con la cola en pausa, lo que espera en ella no mantiene vivo el servicio: se apaga por inactividad
como sin cola, y `gvig queue resume` lo vuelve a arrancar si queda algo en cola. CLI: `gvig queue pause` y
`gvig queue resume`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/pause -d '{}'
```

### POST /api/queue/resume

Quita la pausa (cuerpo `{}`); respuesta `{"paused": false, "changed": bool}`. Ver `POST /api/queue/pause`. CLI: `gvig queue resume`.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/queue/resume -d '{}'
```

### GET /api/models

El catálogo de modelos (`gvig/models.json`) frente al perfil de máquina: `[{"id", "license", "defaults": {"steps",
"cfg", "sampler"}, "installDefault", "allowed", "reason"?}]`. Si `allowed` es `false`, `reason` es `{"code",
"message"}` del `limit.*` que lo impide (hoy `limit.steps`: los pasos por defecto del modelo superan `maxSteps`).

```sh
curl -s $B/api/models
```

### GET /api/projects/{p}/check

Las comprobaciones de `gvig doctor` que tocan al proyecto (fuentes de `compose.fonts`, archivos de plantillas y
logos, elementos editables y `viewBox`): `[{"id", "status": "ok|warn|fail", "message", "fix"?}]`.
Con hoja de marca (o sin ella, avisando) añade las filas `sheet.present`, `sheet.valid`, `sheet.extends` y `sheet.contrast` (tinta y tono hondo del acento sobre el papel, mínimo 4,5:1; una hoja o configuración del padre rota sale en `sheet.extends`). Con hoja válida y `brand.sheetMarkdown` en la configuración (ruta relativa a la raíz, el `hoja.md` con el bloque de `gvig brand md`), añade `sheet.markdown`: OK si el bloque coincide con los datos (en `es` o en `en`), FAIL si difiere, no tiene marcadores o no se lee. Error: `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/check
```

### GET /api/projects/{p}/brand

Los borradores de marca del proyecto: `[{"slug", "files": [claves presentes], "modified", "link"}]` (`link`:
`{"profile", "key", "attempt", "piece"}` del pedido para el que se hizo, o `null`). El taller de cada marca es
`<datos>/projects/<p>/brand/<slug>/` (slug = nombre sin acentos, minúsculas y guiones); las claves son las de los archivos
del sistema: `emblema-alpha.png`, `emblema.svg`, `emblema-mono.svg`, `wordmark.svg`, `lockup-h.svg`, `lockup-v.svg`,
`contactos.png`. Cada paso pisa su copia en el taller y nunca toca el intento de origen. Error: `project.unknown`.

```sh
curl -s $B/api/projects/mi-proyecto/brand
```

### GET /api/projects/{p}/brand/sheet

La hoja de marca resuelta (con la herencia de `extends` aplicada): `name`, `version`, `chain` (proyectos, el propio primero),
`roles` (`{papel: {"hex", "name"}}` de `paper`, `ink`, `accent`, `halo`, `grid`), `palette` (los tokens), `registers`,
`closing`, `paletteSentence` y `paletteSentenceText` (con los colores puestos), `vetoes`, `pieceTypes` (lista, cada tipo con `profileProject` como en `GET /api/projects/{p}`), `acceptance`,
`promptWords` y `origin`: por cada valor (ruta con puntos, p. ej. `palette.paper.$value`; las excepciones de vetos, por su
posición en la lista fusionada) `{"origin": "own|inherited", "project", "file"}`. Además: `fileVersion` (sha256 de los bytes de `marca.json`; es la `base` de la edición), `children` (`[{"name", "direct"}]`, los proyectos que heredan de este, directos e indirectos), `undo` (`{"available", "last"}`: copias para deshacer y la fecha ISO de la última) e `inheritable` (las rutas de `origin` de la hoja resuelta del padre, ordenadas; `[]` sin `extends`: donde «Volver a heredado» tiene a qué volver). Errores: `brandsheet.none` y
`brandsheet.missing` (404), `brandsheet.invalid`, `brandsheet.unreadable`, `brandsheet.extends_missing`, `brandsheet.extends_broken`,
`brandsheet.extends_cycle`, `brandsheet.incomplete`, `brandsheet.unknown_register`, `brandsheet.no_tone` (sin tono del acento con contraste 4,5:1 sobre el papel), `brandsheet.markdown_marker_in_data`, `brandsheet.bad_placeholder`, `brandsheet.bad_hex` y cualquier otro `brandsheet.*` sin estado propio (422), `project.unknown`.

**`?edit=1`** (la vista de la que parte la edición, §2.12 de `docs/interfaz/marca.md`): la misma respuesta más `valid` y `errors`. Con la hoja bien, `valid: true` y `errors: []`. **Una hoja con errores de contenido** (de esquema, `brandsheet.invalid`, o de la hoja resuelta: `brandsheet.incomplete`, `brandsheet.unknown_register`, `brandsheet.no_tone`…) **ya no da 422: responde 200 con la hoja propia sin resolver** para que se pueda editar: `valid: false`, `errors` (las líneas del error, las mismas de `sheet.errors` en `GET /api/projects/{p}`), `version: null`, `chain` solo con el proyecto, `inheritable: []`, todo `origin` propio y `paletteSentenceText` sin los colores puestos; un valor que no es del tipo que pide el esquema (un objeto donde va una lista, un número donde va un texto) se omite. El guardado (`POST`) parte del archivo sin validar y valida el resultado: se niega con `brandsheet.invalid` mientras queden errores de esquema. Siguen dando error con `?edit=1`: `brandsheet.none`, `brandsheet.missing`, `brandsheet.unreadable` (no es un objeto JSON) y los de un padre que no se encuentra (`brandsheet.extends_*`): no se edita. Sin `?edit=1` la respuesta no cambia (422).

```sh
curl -s $B/api/projects/mi-proyecto/brand/sheet
curl -s "$B/api/projects/mi-proyecto/brand/sheet?edit=1"
```

### POST /api/projects/{p}/brand/sheet

Edita la hoja **propia** del proyecto (su `marca.json`, nunca la del padre). Cuerpo: `{"base": "<sha256>", "set": {ruta: valor}, "unset": [ruta], "dryRun": false}`;
`base` es obligatorio y es el `fileVersion` de `GET .../brand/sheet` (los campos desconocidos y los tipos malos dan `api.bad_param`); `set` y `unset`, al menos uno.
Las rutas llevan puntos y son las de `origin`: claves de objeto por su nombre; `vetoes.groups.<id>[.campo…]` direcciona el grupo con ese `id` (si no existe, se añade `{"id": id}`);
`vetoes.exceptions` solo entera (las excepciones del padre no se tocan); las listas se ponen enteras. `name`, `schemaVersion`, `extends` y `$schema` no se editan.
Se aplican primero todos los `unset` y luego los `set`; un `unset` de lo que la hoja propia no tiene es `brandsheet.not_own`, y los objetos que quedan vacíos se podan.
Cuando la edición crea un objeto propio en un hijo (un papel de la paleta, un registro, un tipo de pieza, un grupo de vetos, un `label`, `promptWords`), los campos que el esquema exige y faltan
se rellenan con lo que el proyecto hereda en esa misma ruta (solo esos); salen en `changes`.
Antes de escribir se valida el esquema de la hoja nueva y su resolución (422 con sus códigos), y se calcula el bloque generado de la `hoja.md` del proyecto y de cada hijo (directo o indirecto) que declare
`brand.sheetMarkdown`; si algo falla, no se escribe nada. Todo con un cerrojo único de gvig para cualquier edición o deshacer de cualquier hoja (en los datos de gvig; una edición escribe la `hoja.md` de los hijos): si `base` no es el `fileVersion` actual, `brandsheet.changed` (409, con `current`).
Se guarda una copia del `marca.json` anterior en los datos de gvig (`brand-history/`, las 10 últimas) y la escritura es todo o nada. `marca.json` se reescribe con sangría de 2 y el orden de claves que tenía: un formato hecho a mano se pierde.
Devuelve `{"project", "fileVersion" (el nuevo), "version" (la resuelta nueva), "changes": [{"path", "before", "after"}] (valores de la hoja propia, `null` si no existían), "files": [{"project", "path", "kind": "sheet|markdown"}],
"children": [{"name", "direct", "markdown"}], "noMarkdown": [proyectos sin `brand.sheetMarkdown`], "dryRun"}`; con `dryRun: true` no se escribe nada y `fileVersion` es el actual.
Errores: `brandsheet.field_locked`, `brandsheet.bad_path`, `brandsheet.not_own`, `brandsheet.nothing_to_edit` (400), `brandsheet.changed`, `brandsheet.markdown_markers` (una `hoja.md` del proyecto o de un hijo con las marcas del bloque rotas) (409), `brandsheet.invalid` y los de resolución (422), `path.*` (400, una `brand.sheetMarkdown` que sale de su raíz), `api.bad_param`, `brandsheet.none` (404), `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/sheet -H 'Content-Type: application/json' \
  -d '{"base": "<fileVersion>", "set": {"pieceTypes.icon.seed": 99}, "unset": ["closing"], "dryRun": true}'
```

### POST /api/projects/{p}/brand/sheet/undo

Deshace el último guardado: la copia más reciente de `brand-history/` vuelve a ser `marca.json` (tal cual) y se regenera la `hoja.md` del proyecto y de sus hijos con `brand.sheetMarkdown`; la copia se quita (se puede deshacer varias veces).
Cuerpo: `{"base"?: "<sha256>"}` (si va y no es el `fileVersion` actual, `brandsheet.changed`). Aun sin `base`, se niega con `brandsheet.changed` (409, con `current`) si `marca.json` no es lo último que escribió gvig (cada edición y deshacer apunta su sha256 en `brand-history/last-written`): un cambio a mano se perdería sin copia. Con el mismo cerrojo único que la edición.
Devuelve `{"project", "fileVersion", "version", "restored" (fecha ISO UTC de la copia), "remaining", "files"}`.
Errores: `brandsheet.history_empty`, `brandsheet.changed`, `brandsheet.markdown_markers` (409), los de resolución (422), `path.*` (400), `api.bad_param`, `project.unknown`.
La copia se comprueba como un guardado antes de escribir: una que no pasa el esquema (la hoja con errores que se arregló) no se restaura, da `brandsheet.invalid` (422, con `errors`) y no se escribe nada.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/sheet/undo -H 'Content-Type: application/json' -d '{}'
```

### GET /api/projects/{p}/brand/resources

Los recursos del proyecto, calculados (0.10.0): `{sheet, fileVersion, references: {own, project}, resources: [...]}`. `references.project` es el dueño de la lista de `acceptance.references` (el proyecto o uno del que hereda). Cada recurso: `{path, source: delivered|approved|workshop|reference|chosen, inside, exists, referable, reference: own|inherited|null, referenceProject?, order?: {profile, key, attempt}, score?, workshop?: {slug, file}}`. Una entrada por archivo (gana el primer origen de ese orden; `reference` se marca igualmente). `path` es relativa a la raíz del proyecto (o a la del dueño, en las referencias heredadas) y es `null` en los `chosen` (intento elegido sin entregar) y en los borradores del taller (`workshop`, su imagen sale por `GET …/brand/files/{name}/{file}`). `referable`: dentro de la raíz, existe y es PNG, JPEG o WebP; una referencia heredada (de otro proyecto) sale siempre con `inside: false` y `referable: false`. Al quitar (y al añadir) las rutas se comparan por el archivo al que apuntan, no por cómo están escritas (`./a.png` es `a.png`). Una referencia que ya no existe sale con `exists: false`. Sin hoja: `sheet: false` y sin referencias. Registros ilegibles del manifiesto se saltan.

```sh
curl -s $B/api/projects/mi-proyecto/brand/resources
```

### GET /api/projects/{p}/brand/resources/image

Parámetros `?path=<ruta>&from=<proyecto>` (`from` opcional). La imagen (`.png .jpg .jpeg .webp .svg`; el SVG con `Content-Security-Policy: sandbox`) de `path` dentro de la raíz del proyecto, o de la raíz de `from`, que tiene que estar en la cadena `extends` del proyecto (las referencias heredadas). Una ruta que sale de la raíz, un `from` fuera de la cadena o un sufijo no admitido dan `api.not_found` (404).

```sh
curl -s -o ref.png "$B/api/projects/mi-proyecto/brand/resources/image?path=marca/logo.png"
```

### POST /api/projects/{p}/brand/resources/references

Cambia la lista de referencias de la hoja; escribe con el mismo guardado que `POST …/brand/sheet` y devuelve su respuesta. Cuerpo: `{"action": "add"|"remove"|"inherit", "path"?: "<ruta>", "base"?: "<sha256>", "dryRun"?: false}`. `add` exige un archivo PNG, JPEG o WebP dentro de la raíz; en un hijo con la lista heredada, `add` deja la lista propia solo con la nueva y `remove` de una heredada la deja vacía (Q-47: las listas sustituyen al heredar); `inherit` borra la lista propia.

```sh
curl -s -X POST -H 'Content-Type: application/json' -d '{"action":"add","path":"marca/logo.png"}' \
  $B/api/projects/mi-proyecto/brand/resources/references
```

Errores: `resources.not_found` (404), `resources.not_image`, `path.*` (400), `resources.already_reference`, `resources.not_reference`, `resources.no_parent` (409), los de `POST …/brand/sheet` (`brandsheet.changed`, `brandsheet.none`, …), `api.bad_param`.

CLI: `gvig brand resources <proyecto> [--json]` y `gvig brand ref add|remove|inherit <proyecto> [ruta] [--base HEX] [--dry-run] [--json]`.

### POST /api/projects/{p}/brand/prompt

Monta el prompt de una pieza de marca y lo comprueba, sin efectos y sin pasar por la cola: lo mismo que
`gvig brand prompt --json`. Campos: `piece`, `subject`, `cleanZone` (opcional). Devuelve `{"prompt", "words", "segments",
"checks", "blocked", "defaults", "known"}` (`known`: `[{"term", "row"}]`, los términos de las filas de troubleshooting del proyecto que aparecen
en el sujeto, palabra entera y sin distinguir mayúsculas, cada uno con su fila); cada comprobación lleva `message: {"key", "params"}` (clave de i18n). `from`
(convertir un prompt libre) aún no existe: `brandsheet.convert_unsupported` (400). Errores: `brandsheet.unknown_piece`
(400), `api.bad_param`, los de la hoja de `GET .../brand/sheet`, `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/prompt -H 'Content-Type: application/json' \
  -d '{"piece": "cover", "subject": "Un zorro en la nieve", "cleanZone": "arriba a la izquierda"}'
```

### POST /api/projects/{p}/brand/lint

Comprueba un prompt escrito a mano contra la hoja, en modo libre (los errores bajan a avisos; nunca `blocked`). Campos:
`prompt`, `piece` (opcional). Devuelve `{"checks"}`. Errores: `brandsheet.unknown_piece` (400), `api.bad_param`, los de la
hoja, `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/lint -H 'Content-Type: application/json' \
  -d '{"prompt": "a red fox in the snow", "piece": "cover"}'
```

### POST /api/projects/{p}/brand/matte

Quita el fondo plano de un intento del proyecto. Campos: `name` (nombre de la marca), `source`
(`{"profile", "key", "attempt"}`, resuelto como `attempt_image`), `tol` (60), `soft` (110), `border` (6), `grow` (3, de 0 a 32), `holes` (false: con `true` también se vacían las regiones de color de fondo no conectadas al borde, como un anillo encerrado; en cualquier caso, un píxel ya transparente de la entrada vacía lo conectado a él, si el borde tiene color opaco).
`link` (opcional, `{"profile", "key", "attempt", "piece"}`) enlaza el borrador a un intento de un pedido de marca de ese
tipo de pieza; su `profile`, `key` y `attempt` son los de `source`. Se guarda en el borrador (`link.json`) y un recorte
sin `link` borra el de uno anterior. `background` (opcional, hex) es el color de fondo a quitar; sin él, el `chroma` del
tipo de pieza del `link`, y si no hay `link` o el tipo no tiene, el color del borde; `""` es el color del borde aunque
haya `link`. Un hex mal formado da `brand.bad_option`.
Escribe `emblema-alpha.png` y devuelve lo que `gvig brand matte`. Errores: `api.bad_param` (también un `link` mal
formado o cuyo pedido no es de marca de esa pieza), `brand.bad_name`, `brand.empty_text`, `brand.no_matte`,
`order.unknown` (404), `order.attempt_unknown` (404), `api.not_found` (404), `project.unknown`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/matte -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "source": {"profile": "og", "key": "fauna/lobo", "attempt": 1}}'
```

### POST /api/projects/{p}/brand/trace

Pasa el emblema recortado a SVG. Campos: `name`, `mode` (`color` o `mono`), `colors` (solo `color`, de 1 a 64), `usePalette`
(solo `color`; toma `brand.palette` del proyecto y excluye a `colors`), `dp_tol` (1,2), `min_island` (12). Escribe
`emblema.svg` o `emblema-mono.svg`. Errores: `brand.missing_piece` (409, falta el recorte), `brand.no_palette`,
`brand.bad_option`, `api.bad_param`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/trace -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "mode": "color", "usePalette": true}'
```

### POST /api/projects/{p}/brand/wordmark

Dibuja el nombre a trazos. Campos: `name`, `font` (familia instalada, p. ej. `Cinzel`; se resuelve con `fc-match`, nunca
una ruta), `text` (por defecto el nombre en mayúsculas), `weight` (800), `spacing` (según la familia: 0,01 Big Shoulders Display, 0,12 las demás). Escribe `wordmark.svg`. Errores:
`brand.font_unknown`, `brand.font_unreadable`, `brand.tool_missing` (500), `brand.wordmark_no_fit`, `brand.text_too_long`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/wordmark -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "font": "Cinzel", "weight": 700}'
```

### POST /api/projects/{p}/brand/lockup

Junta emblema y wordmark del taller. Campos: `name`, `layout` (`h` o `v`), `cap` (0,45), `gap` (0,25), `width` (1,6).
Escribe `lockup-h.svg` o `lockup-v.svg`. Errores: `brand.missing_piece` (409, faltan `emblema.svg` o `wordmark.svg`),
`brand.bad_option`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/lockup -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "layout": "h"}'
```

### POST /api/projects/{p}/brand/save

Hoja de contactos y sistema completo (7 archivos con el prefijo del slug). Campos: `name`, `dest` (`data`: carpeta
`brand-out/<slug>/` de los datos del proyecto; `project`: la carpeta `brand.dir` de su configuración, dentro de la raíz,
como `compose.templatesDir`), `force` (false). Devuelve `{name, slug, dest, out_dir, files, contact_size, overwritten}`.
Un borrador enlazado a un tipo de pieza distinto de `logo` exige y copia solo los archivos de los pasos `workshop` de ese
tipo (`matte`: `emblema-alpha.png`; `trace`: `emblema.svg` y `emblema-mono.svg`), sin hoja de contactos
(`contact_size`: `null`; `brandsheet.unknown_piece` si el tipo ya no está en la hoja). Se guarda el sistema completo, como
sin enlace, si el borrador ya tiene `wordmark.svg` o algún lockup, o si el `workshop` del tipo no tiene `matte` ni `trace`.
Errores: `brand.missing_piece` (409), `brand.exists` (409, sin `force`), `brand.dir_missing` (400, `dest: project` sin
`brand.dir`), `path.outside` (400, `brand.dir` que sale de la raíz por un enlace), `brand.bad_option`.

```sh
curl -s -X POST $B/api/projects/mi-proyecto/brand/save -H 'Content-Type: application/json' \
  -d '{"name": "Mi Marca", "dest": "project", "force": true}'
```

### GET /api/projects/{p}/brand/files/{name}/{file}

Un archivo del taller: `name` es el slug y `file` una de las claves de arriba (`emblema.svg`, no el nombre con prefijo);
cualquier otro nombre da `api.not_found` (404). Los SVG llevan `Content-Security-Policy: sandbox` y `nosniff`; la caché
es `no-cache` con ETag. Un slug mal formado da `brand.bad_name`.

```sh
curl -s $B/api/projects/mi-proyecto/brand/files/mi-marca/emblema.svg
```

## Tarea de bandeja (contrato, 0.11.0)

`gvig/schemas/agent-task.schema.json` fija desde 0.8.0 la forma de una tarea de la bandeja del agente; la bandeja
(`gvig agent todo/answer` y esta API; la pestaña llega en 0.11.0). Una tarea lleva `schemaVersion`, `id`, `type`, `state`
(`pending`, `answered`, `applied`, `rejected`, `expired`), `question`, `order` (`{key, profile}`; ausente en `sheet`),
`context`, `answer`, `answeredBy` (`claude`, `ollama`, `person`), `rejection`, `createdAt` y `answeredAt`; en el listado, una `answered` cuyo pedido cambió lleva además `changed: true`.

Cada `answer` es **el cuerpo de una ruta que ya existe**, para que formulario y `gvig agent answer` compartan forma
(el validador de gvig no tiene palabras condicionales: `answer` se valida contra la definición que nombra `type`):

| `type` | Definición | Cuerpo |
|---|---|---|
| `subject` | `answerSubject` | `subject` y `cleanZone` de `POST …/attempts` y `POST …/brand/prompt` |
| `judgment` | `answerJudgment` | `{attempt, human: {<rasgo>: ok\|bad}}`; cada `bad` es un `reason.trait` de `POST …/attempts/{id}/mark` |
| `redesign` | `answerRedesign` | el cuerpo de `POST /api/projects/{p}/troubleshooting` |
| `choice` | `answerChoice` | `{attempt, reason}`: `attempt` es el cuerpo de `POST …/choose`; `reason` se queda en la tarea |
| `sheet` | `answerSheet` | `{sheet}`: una hoja entera según `brand-sheet.schema.json` (no se siguen referencias entre archivos) |

`tests/test_agent_task.py` comprueba que lo que el esquema da por válido lo acepta la función de la API y que lo que
esta rechaza, el esquema también.

### GET /api/projects/{p}/tray

Las tareas de la bandeja del proyecto por id: `{"tasks": [..], "lastRead": {"by", "at"} | null}`. `?state=` (`pending`,
`answered`, `applied`, `expired`) filtra; `lastRead` es quién y cuándo leyó la bandeja con `gvig agent todo`. Errores:
`project.unknown` (404), `api.bad_param` (400), `tray.bad_file` (500: el `tray.json` del proyecto está dañado; esta ruta, `count`, `ask`, `answer`, `reject`, `apply` y `expire` lo dan con ese estado, salvo que `count` salta el proyecto dañado). CLI: `gvig agent todo [--project P] [--state S] [--by claude|ollama|person]`
imprime en JSON las tareas (`pending` por omisión) de uno o de todos los proyectos, con `project` en cada una. Apunta la lectura (`lastRead`) solo con `--state pending` **y** `--by`: sin `--by` no hay valor por omisión y la lectura a mano de la persona no queda como de nadie. Sin `--project`, la bandeja dañada de un proyecto se avisa por la salida de error y se sigue con los demás; con `--project` el error se mantiene (`tray.bad_file`).

```sh
curl -s "$B/api/projects/mi-proyecto/tray?state=pending"
```

### GET /api/tray/count

Las tareas pendientes de todos los proyectos: `{"total": 3, "projects": {"mi-proyecto": 3}}` (solo los proyectos con
alguna). Es lo que lee la pastilla de la cabecera.

```sh
curl -s $B/api/tray/count
```

### POST /api/projects/{p}/tray

Crea una tarea. Cuerpo: `{"type", "question"?, "order"?: {"key", "profile"}, "context"?}`. Sin `question`, una frase por
omisión del tipo (en el idioma de la petición). `subject`, `judgment`, `redesign` y `choice` piden `order` y que exista; el
servidor rellena `context` con lo que el pedido y la hoja tienen, sin inventar: `subject`, `brief`/`subject`/`prompt`/`cleanZone`
del pedido y `sheet` (pieza y grupos vetados); `judgment`, los intentos con rasgos `unmeasured` y su nota; `redesign`,
`failures` (cuenta, límite y motivos); `choice`, los intentos con nota >= 7 y su nota. `sheet` no lleva pedido. Todo
`context` lleva `stamp` (`{attempts, failures, troubleshooting, ids, chosen, subject, prompt}` y, solo en `judgment` y `choice`, `notes` (las notas de los intentos); es el estado del pedido al preguntar, y una tarea cuyo `stamp` no trae una clave la ignora, así que cambiar una nota no caduca una tarea `subject` ni `redesign`). Si ya hay una tarea
`pending` del mismo tipo y pedido, devuelve esa. Respuesta 201: la tarea. Errores: `tray.order_required`, `tray.bad_type`
y `api.bad_param` (400), `tray.bad_file` (500), `tray.sheet_exists` (409: pedir `sheet` con una hoja ya usable), `order.unknown` y `project.unknown` (404).
Antes de crear, se caducan las tareas obsoletas, así que una `pending` vieja del mismo tipo y pedido no se devuelve: se crea una nueva.

**Caducidad.** Una tarea `pending` con `stamp` caduca (`expired`) cuando el `stamp` de su pedido cambia o el
pedido ya no existe, y una `sheet` cuando la hoja ya existe y se resuelve (una hoja ilegible o inválida no la caduca); lo comprueban `GET …/tray`, `GET /api/tray/count`, `gvig agent
todo` y `answer`, así que nadie ve como válida una tarea caducada. Contestar una tarea cuyo pedido cambió da
`tray.expired` (409). Una tarea sin `stamp` (creada con la API de Python) no caduca por el pedido. Una tarea `answered` **no caduca** por un cambio del pedido: `GET …/tray` y `gvig agent todo` le añaden `changed: true` (calculado, no guardado) y la persona decide; `apply` sigue funcionando.
CLI: `gvig agent ask --project P --type T [--order PERFIL/CLAVE] [--question TEXTO]` imprime la tarea en JSON.

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/tray \
  -d '{"type":"choice","order":{"key":"fauna/lobo","profile":"banner"}}'
```

### POST /api/projects/{p}/tray/{id}/answer

Contesta una tarea `pending`. Cuerpo: `{"answer": {..}, "by": "claude"|"ollama"|"person"}` (la persona usa `person`);
`answer` se valida contra la definición de su `type` (tabla de arriba). Respuesta: la tarea, ya `answered`. Errores:
`tray.unknown_task` (404), `tray.not_pending` (409), `tray.invalid_answer` y `tray.bad_answerer` (400), `api.bad_param` (400), `tray.bad_file` (500).
CLI: `gvig agent answer ID --by claude|ollama|person (--file F | --answer '{..}') [--project P]`; sin `--project` busca el
id en todos los proyectos y, si está en varios, da `tray.ambiguous_task` (409).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/tray/1/answer \
  -d '{"answer":{"attempt":3,"reason":"la composición más limpia"},"by":"person"}'
```

### POST /api/projects/{p}/tray/{id}/reject

La persona rechaza una tarea `answered`: vuelve a `pending` con `rejection` y se descarta la respuesta. Cuerpo:
`{"reason": "texto"}` (1 a 500 caracteres). Errores: `tray.unknown_task` (404), `tray.not_answered` (409), `api.bad_param` (400), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/tray/1/reject \
  -d '{"reason":"el lobo no encaja"}'
```

### POST /api/projects/{p}/tray/{id}/apply

**Solo marca** como `applied` una tarea `answered`; no aplica nada: aplicar la respuesta lo hace la persona con los
formularios y rutas de siempre. Cuerpo: `{}`. Errores: `tray.unknown_task` (404), `tray.not_answered` (409), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/tray/1/apply -d '{}'
```

### POST /api/projects/{p}/tray/{id}/expire

Cierra como `expired` una tarea `pending` o `answered` (a mano; la caducidad automática solo toca las `pending`). Cuerpo: `{}`. Errores: `tray.unknown_task` (404),
`tray.closed` (409), `tray.bad_file` (500).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/projects/mi-proyecto/tray/1/expire -d '{}'
```

## La aplicación (0.12.0)

Lo que hace `gvig app status` y `gvig app update` (`gvig/appinstall.py`), para la pantalla «Aplicación» de la interfaz
(`#/app`, enlace «Aplicación» de la cabecera). **No hay ruta para desinstalar**: eso es de la terminal (`gvig app uninstall`).

### GET /api/app

Dice qué versión hay instalada y cuál está publicada. Pregunta a GitHub: solo esta petición espera (hasta ~35 s; cada
petición va en su hilo), y **sin red no falla**: `published` y `upToDate` son `null`. Respuesta: lo de `gvig app status --json`
(`installed`, `version`, `installedAt`, `published`, `upToDate`) más `installedFrom` (`"app"` si este servidor corre desde
`<datos>/app/<versión>/`, `"repo"` si corre desde un repositorio), `runningVersion` (la versión del código que corre, para
saber si hay que reiniciar: instalada distinta de en marcha) y, solo con `installedFrom: "app"`, `serviceVersionsInUse` (las
versiones que puede estar usando un servicio en marcha; `null`: cualquiera, p. ej. con un trabajador vivo). Errores: los
`app.*` de la consulta que no son de red (502).

```sh
curl -s $B/api/app
```

### POST /api/app/update

Instala la versión publicada si es más nueva que la instalada (descarga el `.tar.gz`, comprueba `SHA256SUMS`, extrae y cambia
`current`); la petición tarda lo que tarde la descarga. Cuerpo: `{}`. Respuesta: la de `gvig app update --json`
(`updated`, `version`, `previous` y los avisos `launcherSkipped`, `desktopDirect`) más `installedFrom` y `runningVersion`.
Si `updated` es `true`, lleva siempre `restartService: true`: este servidor sigue con el código que cargó, así que hay que
pararlo (`gvig serve --stop`, con la cola vacía) y abrir la interfaz otra vez (`gvig ui`). Errores: 409 `app.not_installed`
(el servidor corre desde un repositorio y no se actualiza a sí mismo), 409 `app.busy` (ya hay una actualización en curso: no espera, contesta al momento), 409 `app.bad_path` (una ruta local con salto de línea no cabe en el `.desktop`), 409 `app.write_failed` (no se pudo escribir en el disco: permisos o disco lleno; no es un archivo corrupto), 502
`app.no_network`, `app.release_not_found`, `app.rate_limited`, `app.bad_release`, `app.asset_missing`, `app.sha_missing`, `app.sha_mismatch`, `app.unsafe_archive`,
`app.bad_archive`, `app.bad_url`, `app.too_large`, `app.archive_too_large` (la release o la red fallaron; no se ha cambiado nada).

```sh
curl -s -X POST -H 'Content-Type: application/json' $B/api/app/update -d '{}'
```

## Interfaz

`GET /` sirve `gvig/ui/index.html` y `GET /ui/<ruta>` los archivos de `gvig/ui/` (extensiones `.html .css .js .svg
.png .woff2 .ttf .json`), con una CSP sin JS en línea ni recursos externos.
