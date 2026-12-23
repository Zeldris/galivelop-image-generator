# Galivelop IG

[English](README.md)

**Galivelop IG** (siglas **GVIG**) es el nombre del producto; el repositorio sigue siendo `galivelop-image-generator`; el paquete y la orden son `gvig` (se llamaban `gimg` antes de la 0.15.0, D38). Los nombres antiguos `GIMG_*` de las variables de entorno se siguen leyendo hasta la 1.0.0.

Generador de imágenes con IA local: un servicio por máquina que comparten varios proyectos (D1, D2). Usa
stable-diffusion.cpp como motor y la Steam Deck como máquina de referencia (D4). Sin dependencias: Python 3 solo con
la biblioteca estándar (D6).

## Estado

Versión **0.15.0**, fases **F0-F4 hechas** y en `main`: proyectos, pedidos, intentos, elegida y entrega, cola
persistente, CLI, motor real (`sd-cli`, con `instalar.sh`), composición y medida de marca, API HTTP local e interfaz en
el navegador; del proceso de marca (FM), recortar (0.6.0), la hoja de marca como datos (0.7.0) y la pieza de marca
(0.8.0). Quedan comprobaciones manuales en la Deck (rondas del piloto, recorrido de la interfaz en el navegador),
el piloto con proyectos reales (F5) y lo que sigue (ver «Próximos pasos»). El motor de pruebas (`fake`, imágenes de
color liso) sigue siendo el de por defecto hasta que `instalar.sh` elige el real.

| Fase | Qué trae |
|---|---|
| F0 Esqueleto | Esquemas de configuración, pedido y perfil de máquina; textos es/en; README; tests |
| F1 Núcleo | Proyectos, pedidos, intentos, elegida, entrega, cola persistente y CLI `gvig` básica |
| F2 Motor real | Envoltorio de `sd-cli` con el perfil de máquina, `instalar.sh`, catálogo de modelos, composición, medida de marca y `gvig doctor` (0.3.0) |
| F3 API y arranque | API HTTP local (`gvig serve`), arranque bajo demanda y `gvig ui` (0.3.0) |
| F4 Interfaz | Tres pantallas en el navegador, es/en, con plantillas elegibles y editor de elementos (0.4.0) |
| FM Proceso de marca | Recortar (0.6.0), hoja de marca como datos (0.7.0), pieza de marca (0.8.0), nota y descarte (0.9.0) y taller, recursos y entrega (0.10.0) hechas; la bandeja del agente, en 0.11.0 |
| F5 Piloto WMF | Configuración de ejemplo, guía de integración y medidas |
| F6 Director local | Opcional: un LLM local (Ollama) redacta prompts y ayuda a elegir |
| F7 Compatibilidad | Última fase: cualquier equipo, no solo Vulkan (CPU, CUDA, ROCm, Metal), otros Linux, Windows y quizá macOS |

Detalle, decisiones D1-D41 y criterios de cierre en [`docs/plan.md`](docs/plan.md).

### Próximos pasos

Hoja de ruta por versiones (detalle en [`docs/plan/fm.md`](docs/plan/fm.md), «Versiones»);
los arreglos de lo publicado salen antes, como parche:

| Versión | Qué |
|---|---|
| 0.9.0 | **Nota y descarte**: nota del trabajador, descarte propuesto y recuperable |
| 0.10.0 | **Taller, recursos y entrega**: pasos al taller por tipo de pieza, recursos del proyecto, editar la hoja y entrega por carpetas |
| 0.10.3 | **Comprobación de reglas de marca**: `gvig check` con informe por regla y evidencia, regla blanda de portada del Portal; aún sin enganchar al trabajador (FC.5 aplazada) |
| 0.11.0 | **Bandeja**: la bandeja del agente (`todo`/`answer`), API y pestaña Bandeja |
| 0.13.0 | **GPU compartida**: gvig se turna en la GPU con las demás aplicaciones de Galivelop |
| 0.14.0 | **Estado en JSON**: `gvig --json serve --status` con el contrato `gvig.status/1` para las demás aplicaciones |
| 0.15.0 | **De `gimg` a `gvig`**: la orden, el paquete, las variables y las carpetas; `gimg` sigue como alias hasta la 1.0.0 |
| 0.16.0 | **Instalador gráfico** en Freya |
| después | **Interfaz nativa** en Freya, en su propia versión; F5 piloto WMF, F6, F7 y, al final, mando y táctil, hasta la 1.0.0 |

## Cómo se conecta un proyecto

Cada proyecto lleva en su repo un archivo `galivelop-images.json` (D12):

```json
{
  "$schema": "https://raw.githubusercontent.com/Zeldris/galivelop-image-generator/main/gvig/schemas/project-config.schema.json",
  "minVersion": "0.1.0",
  "name": "example-world",
  "delivery": { "dir": "uploads/images", "template": "{key}-{profile}.png" },
  "profiles": {
    "banner": { "width": 1280, "height": 512, "steps": 6, "cfg": 1.0, "sampler": "euler", "model": "flux2-klein-4b-q8" }
  }
}
```

- `$schema`: esquema contra el que se valida el archivo.
- `minVersion`: versión mínima del generador que entiende esta configuración (D24).
- `name`: nombre del proyecto.
- `delivery.dir`: carpeta de entrega, relativa al repo del proyecto.
- `delivery.template`: nombre del archivo entregado; `{key}` es la clave del pedido y `{profile}` el perfil.
- `profiles`: perfiles de generación con nombre (tamaño, pasos, `cfg`, muestreador y modelo; `tileable`: `"xy"`, `"x"` o `"y"` pide textura sin costura, `--circular`/`--circularx`/`--circulary` de sd-cli).

Un pedido pide una imagen con una clave y un perfil:

```json
{"key": "fauna/red-howler", "profile": "banner", "prompt": "...", "references": ["refs/wolf.png"], "seed": 42}
```

- `key`: identifica la imagen dentro del proyecto; puede llevar subcarpetas.
- `profile`: perfil de la configuración del proyecto que se aplica.
- `prompt`: descripción de la imagen.
- `negative`: prompt negativo, opcional (qué no debe salir); vacío es lo mismo que ausente. Se pasa a `sd-cli` como `--negative-prompt` y queda en los metadatos del intento. Sirve el bloque negativo de la hoja de estilo de cada marca.
- `references`: imágenes de referencia (el perfil de máquina limita cuántas).
- `seed`: semilla, para repetir un resultado.

La elegida se entrega en `uploads/images/fauna/red-howler-banner.png` (D21).

Esquemas:
[configuración del proyecto](gvig/schemas/project-config.schema.json),
[pedido](gvig/schemas/order.schema.json),
[hoja de marca](gvig/schemas/brand-sheet.schema.json),
[perfil de máquina](gvig/schemas/machine-profile.schema.json) y
[tarea de bandeja](gvig/schemas/agent-task.schema.json) (la bandeja, en 0.11.0: `gvig agent todo|answer|ask`, véase [`docs/api.md`](docs/api.md)).
El preajuste de la Steam Deck está en [`gvig/machine_profiles/steam-deck.json`](gvig/machine_profiles/steam-deck.json)
(D15).

## Pieza de marca

Un proyecto puede declarar su **hoja de marca** como datos: `brand.sheet` en `galivelop-images.json` apunta a un
`marca.json` dentro de su raíz (paleta por papeles, registros, vetos, tipos de pieza y aceptación), que puede heredar de
otro proyecto registrado con `extends`. Ejemplo: [`examples/portal/marca.json`](examples/portal/marca.json).
`gvig brand init` la crea, `brand prompt` monta el prompt de un tipo de pieza desde su sujeto, `brand lint` comprueba un
prompt contra ella y `brand md` genera el bloque de `hoja.md` (`brand.sheetMarkdown`; `gvig doctor` lo comprueba).

Un pedido de **modo marca** lleva el sujeto en vez del prompt:

```
{"key": "portadas/faro", "profile": "portada", "mode": "brand", "piece": "cover", "subject": "...", "cleanZone": "..."}
```

El servidor monta y comprueba el prompt (si falla, `brand.blocked`); el perfil es el del tipo de pieza (otro distinto
se rechaza) y la semilla, `count` y el modelo salen de él si el pedido no los da (`cover` y `portada` son de ejemplo:
los definen la hoja y el proyecto). Sin `mode`, o con `"free"`, es un pedido libre como el de
arriba. Con `attempt new --mode free --prompt …` («Pasar a imagen libre») un pedido de marca pasa a libre y queda
apuntado. Los intentos salen en **tandas**, que la cola y la galería agrupan y que se mueven o cancelan enteras. Los
fallos se cuentan, los de mano (el «No» con motivo en toda una tanda, o «Ninguno vale») y los de nota (con la nota
calibrada, una tanda sin ningún intento de 5 o más): al tercero seguido
(`brand.failureLimit`) el pedido se bloquea hasta apuntar una fila de troubleshooting
(`brand.troubleshootingMarkdown`), con «una tanda más» una sola vez por ciclo de fallos.

En la interfaz: conmutador Marca/Libre en el pedido nuevo y en el retoque, lista de comprobaciones, marcador de fallos,
aviso «ya falló antes» y la pestaña Marca (Hoja, Probar un sujeto, Comprobación,
Troubleshooting y Taller).

## Uso (CLI)

Se lanza con `python3 -m gvig …` desde la carpeta del repo (Python 3.10+, sin instalar nada), o con `gvig` tras
`./instalar.sh`. Con `GVIG_ENGINE=fake` las imágenes son de prueba (`sdcpp` es el motor real). `--lang es|en` elige el
idioma y `--json` da la salida en JSON para integrarlo desde otro programa (la forma está en `docs/plan.md`).

```sh
python3 -m gvig project add ~/mi-proyecto            # registra la carpeta con galivelop-images.json
python3 -m gvig order submit mi-proyecto pedido.json  # crea el pedido y encola `count` intentos ("-" lee de stdin)
python3 -m gvig work                                  # procesa la cola (--once: una sola entrada)
python3 -m gvig order show mi-proyecto fauna/red-howler banner
python3 -m gvig attempt mark mi-proyecto fauna/red-howler banner 1 candidate   # new | candidate | discarded
python3 -m gvig attempt note mi-proyecto fauna/red-howler banner 1 "buenas alas"
python3 -m gvig choose mi-proyecto fauna/red-howler banner 1   # entrega el PNG y el manifiesto al proyecto
python3 -m gvig undo mi-proyecto fauna/red-howler banner       # vuelve a la elegida anterior (o a ninguna)
python3 -m gvig attempt new mi-proyecto fauna/red-howler banner --count 2 --steps 8   # más intentos
python3 -m gvig order list mi-proyecto --unchosen
python3 -m gvig queue list                            # estado de la cola, con los errores (--id N: solo esa entrada, repetible)
python3 -m gvig queue cancel 3                        # --batch ID cancela la tanda entera
python3 -m gvig queue move 5 top                      # up | down | top (--batch ID top: la tanda entera)
python3 -m gvig queue pause                           # y queue resume; queue clear [--project P] vacía lo que espera
python3 -m gvig compose mi-proyecto fauna/red-howler banner 1 --template cartel   # recompone sin generar
python3 -m gvig templates mi-proyecto banner          # plantillas de composición del perfil
python3 -m gvig measure imagen.png --project mi-proyecto   # paleta, contraste y distancia a la marca
python3 -m gvig measure imagen.png --family "madera=#1b130c,#332415" --family "oro=#b8862b,#f2c45a"   # % de píxeles por familia de color (+ otros)
python3 -m gvig grade imagen.png --project mi-proyecto   # nota de 0 a 10 con desglose por rasgo (paleta, luminancia, saturación, marco, grabado)
python3 -m gvig sheet --out hoja.png a.png b.png      # hoja de contactos para revisar una ronda
python3 -m gvig crop mi-proyecto fauna/red-howler portada 3 --box 0,64,1536,928   # recorta el intento 3 a un intento derivado (el original no se toca; --free suelta la proporción, --to y --to-profile lo llevan a otro pedido; en la interfaz, «Recortar» en Más acciones)
python3 -m gvig export a.png a.webp --size 960x540  # copia a WebP, ICO o BMP (la entrega sigue en PNG)
python3 -m gvig export a.png b.png --crop 64,0,768,1152 --size 600x900   # recorte declarado (X,Y,W,H del original) y luego reducción
python3 -m gvig export a.png b.png --size 1536x384 --anchor top   # recorte de la proporción arriba|abajo|izquierda|derecha (o top-left…), por defecto al centro
python3 -m gvig tile textura.png --preview vista.png   # textura sin costura (hasta 4,2 Mpx en total, p. ej. 2048×2048): textura-tile.png y la vista 4×4 (--blend, --preview-side, -o, --force)
python3 -m gvig brand init --project mi-proyecto      # crea la hoja de marca (--extends OTRO, --force)
python3 -m gvig brand prompt --project mi-proyecto --piece cover --subject "..."   # monta el prompt (--clean-zone)
python3 -m gvig brand lint --project mi-proyecto --prompt "..."   # o --file RUTA (--piece, --mode brand|free)
python3 -m gvig attempt mark mi-proyecto portadas/faro portada 1 discarded --reason horizon   # el «No» con motivo
python3 -m gvig order fail mi-proyecto portadas/faro portada 3 --reason horizon   # «Ninguno vale» de la tanda 3 (--note)
python3 -m gvig troubleshoot add mi-proyecto portadas/faro portada --problem "..."   # pone el contador a cero; list | extend
python3 -m gvig attempt new mi-proyecto portadas/faro portada --subject "..."   # rearma el prompt (--clean-zone)
python3 -m gvig brand matte logo.png                  # quita el fondo plano: logo-alpha.png (el original no se toca)
python3 -m gvig brand fit banda.png -o banda-fit.png --anchor right --min-x 1000   # reencuadra: el motivo cae en la zona, el resto es papel con los bordes fundidos (--max-x, --margin, --paper, --tol, --feather, --feather-y, --max-scale, --json)
python3 -m gvig brand trace logo-alpha.png --mode color|mono|silhouette   # PNG a SVG (--palette, --colors, --matte, --ink-only [--paper #HEX]; en mono, sin transparencia, el papel es todo color que ocupe >= 20 % del borde y lo demás es tinta; con un marco oscuro que llena el borde, quita antes el fondo con --matte o usa el modo color: la CLI no elige la tinta, solo la API `ink=`)
python3 -m gvig brand wordmark TARKOR --font Cinzel.ttf -o wordmark.svg   # el nombre a trazos, sin <text> (--weight, --spacing)
python3 -m gvig brand lockup emblema.svg wordmark.svg --layout h|v   # emblema y nombre en un SVG (--cap, --gap, --width, --margin, --color, -o)
python3 -m gvig brand overlay base.svg motivo.svg -o salida.svg   # el motivo centrado sobre la base (--fit 0.5, --box x,y,w,h, --recolor #HEX|currentColor, --skip-rect)
python3 -m gvig brand md mi-proyecto --write hoja.md   # bloque de hoja.md generado desde la hoja de marca; --check ARCHIVO lo comprueba
python3 -m gvig brand square ig.svg --fill '#7C5CD6' --ink '#fbfcfd' --png 512,128,32   # el símbolo: cuadrado con chaflán 28/128 y el dibujo en una tinta (--chamfer, --pad, -o, --force)
python3 -m gvig brand rose -o rosa.svg --png rosa.png   # rosa de los vientos dibujada por código, un solo grosor (--points 4|8|16, --size, --stroke, --ink, --accent, --paper, --no-ring, --ticks, --margin; currentColor en --ink y --accent da una sola tinta)
python3 -m gvig brand system emblema.png --name Tarkor --font Cinzel.ttf --out-dir marca/   # los siete archivos del logo (--weight, --spacing, --palette, --colors, --text, --cap, --gap, --width, --margin, --mono para el lockup en una tinta, --force pisa)
python3 -m gvig doctor                                # comprueba el motor, los modelos y las herramientas (--verify)
python3 -m gvig serve                                 # servicio local en 127.0.0.1:8737 (--detach, --status, --stop, --port, --idle-min)
python3 -m gvig ui                                    # abre la interfaz en el navegador (arranca el servicio si hace falta; --no-browser)
./arrancar.sh                                         # lo mismo, con doble clic o desde el sandbox de VS Code (fija GVIG_CONFIG_HOME y GVIG_DATA_HOME)
python3 -m gvig project list | project remove mi-proyecto | version
```

Los datos van a `$GVIG_DATA_HOME` (por defecto `~/.local/share/gvig`) y el registro de proyectos a
`$GVIG_CONFIG_HOME` (`~/.config/gvig`). Los errores salen por stderr con código 1 (`GVIG_DEBUG=1` añade el traceback).

## Servicio

`gvig serve` levanta una API HTTP local en `127.0.0.1:8737` (la misma capa que la CLI) y la interfaz de `gvig/ui`;
`gvig ui` la arranca si hace falta y abre el navegador. Solo escucha en local y exige `Content-Type: application/json`
al escribir. `GVIG_PORT` cambia el puerto y `GVIG_AUTOSTART=0` apaga el arranque bajo demanda. Rutas, cuerpos, errores y
ejemplos `curl` en [`docs/api.md`](docs/api.md).

### Compartir la GPU (0.13.0)

Las aplicaciones de Galivelop de una misma máquina se turnan en la GPU con un candado compartido (una copia de
`galivelop-runtime`, `grun`, dentro del paquete: no hay que instalar nada). gvig lo toma para cada imagen y lo suelta
cuando el motor termina. Mientras otra aplicación tiene la GPU, la entrada en marcha espera sin tiempo límite y dice
quién la tiene, en `gvig queue list` y en la interfaz; pausar o cancelar termina la espera. Si la GPU está libre pero Ollama
sigue con modelos en memoria, la entrada también los espera, hasta el tiempo que fija `lowMemoryWaitS` del perfil de máquina, y
luego la cola se pausa; gvig solo los descarga con `engine.ollama: unload`. `gvig doctor` dice si la GPU
está libre o quién la tiene. El estado compartido está en `~/.local/state/galivelop` (`GALIVELOP_STATE_HOME` lo cambia,
igual para todas).

## Instalación

Sin clonar (0.12.1): `curl -fsSL https://github.com/Zeldris/galivelop-image-generator/releases/latest/download/install.sh | sh`
(opciones: `--version X.Y.Z`, `--no-engine`, `--with <id>`). Comprueba el archivo de la release con `SHA256SUMS`,
instala la app en `<datos>/app/<versión>/` con un enlace `current`, un lanzador `gvig` en `~/.local/bin` y una entrada
`.desktop`, y luego el motor y los modelos. Después:

- `gvig app status` dice la versión instalada y la publicada; `gvig app update` pasa a la última (o la pantalla
  «Aplicación», `#/app`, en la interfaz; luego reinicia el servicio con `gvig serve --stop` y `gvig ui`).
- `gvig app uninstall` quita la app y conserva tus datos y modelos; `gvig app uninstall --purge` borra además las
  carpetas de datos y configuración de gvig (y los archivos del catálogo) tras una confirmación (`--yes`, o escribir
  `purge`), y no hace nada si una carpeta contiene algo que no es de gvig.

O `git clone` de este repo y `./instalar.sh` (D24):

1. `gvig` queda en `~/.local/bin`.
2. El motor (release fija de stable-diffusion.cpp con Vulkan) y los modelos por defecto del catálogo (~7 GB) se
   descargan fuera del repo, en una carpeta del usuario compartida (D5), con comprobación de sha256.
3. `gvig doctor` dice si falta algo y cómo arreglarlo. Opciones de `instalar.sh`: `--with <id>`, `--only-cli`,
   `--models-from <carpeta>` y `--dry-run`.

### Actualizar desde la 0.14 (gimg)

La 0.15.0 cambia el nombre de la orden y del paquete de `gimg` a `gvig`. Las carpetas `~/.config/gimg` y
`~/.local/share/gimg` pasan solas a `~/.config/gvig` y `~/.local/share/gvig` en el primer arranque de la app o del
servicio (`gvig serve` o `gvig ui`) sin ningún trabajo en marcha (queda un enlace con el nombre viejo); hasta entonces
las demás órdenes siguen usando las carpetas viejas. Una 0.14 aún no tiene la orden `gvig`: la 0.15 se consigue con
`gimg app update` o volviendo a ejecutar `install.sh`. La orden `gimg` sigue funcionando, con un
aviso por stderr, hasta la 1.0.0. `gvig doctor` dice si el movimiento sigue pendiente y por qué.

Solo Linux con Vulkan (la Steam Deck es la máquina de referencia); otros equipos llegan en F7. Las comprobaciones
manuales en la Deck que faltan están en [`docs/plan.md`](docs/plan.md).

## Desarrollo

```sh
python3 -m unittest discover -s tests -t .
```

El flujo de trabajo del repo (relevos, ramas, revisión) está en [`AGENTS.md`](AGENTS.md); el vocabulario, en
[`GLOSSARY.md`](GLOSSARY.md). El código es [MIT](LICENSE); los modelos de
[`gvig/models.json`](gvig/models.json) tienen cada uno su propia licencia.

Discord de Galivelop: <https://discord.gg/aum5n9UteR>
