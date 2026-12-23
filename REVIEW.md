<!-- galivelop-workflow v0.10.2 -->
# Guía de revisión

Lo que el revisor (`/code-review`, o cualquier agente que revise un diff) comprueba en cada diff de galivelop-image-generator,
además de los fallos de siempre. Lo mecánico ya lo hacen el check (`for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`) y los ganchos de git; aquí está lo que
pide criterio. Cada regla acaba en `(check: …)`, con lo que la hace cumplir, o en `(criterio)` si no hay check; una
regla mecánica marcada `(criterio)` pide su check. La rellena el proyecto; el flujo nunca la sobrescribe una vez
creada.

## Cómo se informa

- Un diff se revisa una sola vez: `/code-review` desde la principal, sin lanzar además un `gw-reviewer` sobre el mismo diff (duplicó 0,86M de entrada de Opus el 2026-12-16).
- Renombrado mecánico: quien encarga la revisión aplica la misma sustitución al árbol de antes y el revisor lee solo la
  diferencia que queda, más la lista de nombres que se conservan a propósito, que vigila un test (como
  `tests/test_gvig_rename.py`). (criterio; retro 0.15.0: la revisión entera costó 8,6M de entrada para seis hallazgos)
- Antes de dar un hallazgo, intenta refutarlo: busca el código, el test o el gancho que ya lo cubre. Solo se informa
  de lo que sobrevive, con la ruta y la línea. (criterio)
- Los hallazgos se escriben también en un archivo fuera del árbol (el scratchpad, o
  `"$(git rev-parse --git-dir)/review.md"`), no solo en la conversación: una compactación o un relevo se los lleva, y
  de ese archivo salen los encargos de los arreglos y los leves que se apuntan en la bitácora. (criterio)
- Si el revisor no puede escribir ese archivo (una skill que solo devuelve el informe), lo escribe la sesión
  principal nada más recibirlo y antes de arreglar nada. (criterio)
- Cada hallazgo cita su **ancla**: una regla de `REVIEW.md` o de `AGENTS.md`, un criterio de aceptación de la ficha
  de la tarea (`docs/tasks/<id>.md`), una línea del plan o un fallo demostrado. Formato:
  `ruta:línea | severidad | ancla | problema. arreglo.` (criterio)
- Lo que no tiene ancla no es un hallazgo: va aparte, en una sección «Observaciones», sin severidad, y no bloquea el
  veredicto. (criterio)
- Un dato que caduca (una versión, un precio, una cuota, un límite de un servicio externo) escrito en el diff lleva su
  fecha y su fuente; si no, es un hallazgo. (criterio)
- La revisión acaba con un veredicto, uno de tres: `SHIP` (nada que arreglar), `SHIP WITH FIXES` (hay arreglos, ninguno
  bloquea) o `DO NOT SHIP` (algo grave o que rompe). (criterio)

- No se informa de lo que ya está apuntado en `docs/records/pending.md`. (criterio)

## Un dato, un sitio

- Un dato que ya vive en un sitio (un archivo de configuración, uno de datos, una constante) no se repite a mano en
  el código, la documentación ni el README; si hay que repetirlo, todas las copias cambian en el mismo commit.
  (criterio)
- Un valor por defecto que cambia (de una opción, de un campo de la API): en el mismo commit, `grep` del valor viejo
  en `docs/` y los README y se corrigen las menciones que lo dan como defecto (no los ejemplos que lo pasan a mano).
  (criterio; la doc de `spacing` siguió en 0,01 el 2026-11-14)
- La configuración del flujo vive solo en `.claude/gw.json` y solo la lee `.claude/gw/scripts/config.py`. (criterio)

## Ganchos y scripts

- La raíz del repo se saca de la ruta del script (`$(dirname "$0")`) o de `git rev-parse --show-toplevel`, nunca de
  `$CLAUDE_PROJECT_DIR` ni del directorio actual: una sesión puede arrancar fuera del repo. (criterio)
- Un gancho de subida comprueba **el commit que se sube**, no la carpeta de trabajo. (criterio)
- Los ganchos **fallan cerrados** cuando les falta un dato (un commit que el clon no tiene, una API que no responde),
  con la orden que lo arregla. Excepción razonada: las claves de rutas (`log`, `reviewMark`, `recordsDir`,
  `proposalsDir`, `ciLocalLog`) son opcionales con defecto en inglés, así que una ausente no es un dato que falte.
  (criterio)
- Los scripts de shell corren en bash 3.2 (macOS): nada de `mapfile` ni arrays asociativos. Lo mecánico (`readlink -f`,
  `mapfile`, `declare -A`, `${v,,}`, `wc` comparado como cadena) lo comprueba `tests/test_portabilidad.py`; la revisión
  mira el resto (opciones de GNU en `sed`, `date`, `stat`…). (check: `tests/test_portabilidad.py`, en parte)
- Un comando lanzado dentro de un `while read … done < archivo` (o `<<<`) lleva la entrada redirigida (`< /dev/null`):
  si la lee, se come los elementos que quedan del bucle. Su test usa al menos dos elementos. (criterio)
- Una carpeta con nombre fijo en un directorio compartido (`$TMPDIR`, `/tmp`) es por usuario, se crea con permisos 700
  y se rechaza si ya existe como symlink o de otro usuario; los archivos sueltos, con `mktemp`. (criterio)
- Un script que hace commits se prueba con los ganchos del proyecto instalados (`commit-msg` estricto incluido): un
  commit con `--no-verify` en el test esconde el rechazo que tendrá de verdad. (criterio)
- Cada cambio en un gancho o un script lleva su caso en los tests; un caso que espera un fallo comprueba el motivo,
  no solo el código de salida. Vale para los scripts propios del proyecto. (criterio)
- Los scripts de `.claude/gw/scripts/` se prueban en el repo del flujo y no se editan aquí: un cambio va al flujo
  como propuesta, con `gw-harvest` (check: `config-guard.py` pregunta antes de editarlos). (criterio)
- Un gancho que pregunta o bloquea se revisa **probando cómo saltárselo**: envoltorios con opciones que llevan valor
  (`sudo -u X`, `sudo -uX`, `env -u X`, `nice -n 5`, `timeout 5`, `xargs -I{}`), el destino de los copiadores (`cp`,
  `install`, `rsync`, `dd of=`, `-t DIR`), una carpeta antecesora de la protegida y una ruta relativa o con `..`; y
  los falsos positivos habituales (leer o copiar **desde** la carpeta, `git restore --staged`). Cada forma, su caso.
  (criterio)
- `pkill -f <patrón>` (y `pgrep -f`) casa también con la orden que lo lanza cuando el patrón va en ella
  (`bash -c "… pkill -f servidor"`), y la mata: un pidfile, `pgrep -x` o un patrón que no se case a sí mismo
  (`[s]ervidor`). (criterio)
- Un comando externo lanzado con tiempo límite (`timeout`, un plazo propio) mata **su grupo de procesos**, no solo al
  proceso directo: los hijos que deja vivos retienen la salida y el bloqueo. Se lanza como líder de grupo
  (`start_new_session`, `setsid`) y al vencer se envía la señal al grupo. (criterio)
- Un runbook o encargo que sigue una tarea programada (una sesión sin persona delante) se revisa como código, aunque
  case con `content`: lo que dice se ejecuta tal cual. (criterio)

## Tests

- Un componente que los tests sustituyen por un doble (fake, mock, stub) tiene también una prueba de humo contra el
  real: arrancarlo y hacer una llamada de punta a punta. Se omite en local si falta el real y falla en el CI.
  (criterio)
- Un test no depende de que exista lo que comprueba (`if (existsSync(...))`, `if os.path.exists(...)`): si falta, el
  test falla o se marca pendiente a la vista, no se apaga en silencio. (criterio)
- Un arreglo que separa dos condiciones antes unidas (dos campos de estado, dos banderas) tiene tests de cada
  una sola y en los dos sentidos, también donde vuelven a juntarse al usarse (retro 2026-11-17, P2). (criterio)
- Un archivo que escriben dos scripts o dos versiones (el lanzador `gvig` de `instalar.sh` y de `gvig app install`, y el alias `gimg` hasta la 1.0.0): cada
  uno reconoce la marca del otro y un test instala con uno encima del otro (retro 0.12.0, P3). (criterio)
- Un test de una salida generada (SVG, XML, JSON) la parsea o la compara entera, nunca solo por su principio
  (`startswith`): un atributo repetido pasaba así (retro 2026-11-17 barrido de color, P2). En `SquareTests`, toda
  salida de `_square_ink` se parsea sola (check: `tests/test_brand.py`, `SquareTests.setUp`; el resto, criterio)

## Traído de otro repo: se adapta a los contratos de este

- El código, los scripts o las reglas traídos de otro repositorio se comprueban contra **este** repo, no contra el
  original: formatos, rutas, extensiones de archivo, patrones de nombres, constantes, claves de configuración e
  identificadores de tarea. (criterio)
- Lo que viene de un proyecto que sube de otra forma (directo a la rama protegida, o por pull request) se adapta a
  cómo sube este a `main`. (criterio)
- Una tabla o un ejemplo de una guía que lee un script lo lee ese script en un test. (criterio)
- El código que lee lo que escribe un agente o una persona (la línea del selector, trailers, respuestas a preguntas)
  lleva al menos un test con una muestra real, copiada de una transcripción o de la bitácora. (criterio)

## Invariantes

- Un cambio que toca una invariante (un dato en un solo sitio, un orden de pasos, un estado que no puede darse) se
  revisa buscando **los demás sitios que la sostienen**: el cambio no debe romper ninguno. (criterio)

## Navegadores

- Lo que se mira en varios navegadores y en el móvil: APIs que no están en Safari, `100vh` (barra del navegador
  móvil), foco y teclado. (criterio)

## Idiomas visibles

- Si `languages.ui` (`.claude/gw.json`) no está vacío, todo texto nuevo que vea un usuario existe en cada uno de esos
  idiomas (etiquetas, textos alternativos, títulos de página, mensajes), y una traducción es de verdad, no el mismo
  texto. (criterio)

## Reglas del proyecto

<!-- Las rellena el proyecto: lo que nunca se publica, reglas del dominio, accesibilidad, rendimiento, seguridad. -->

- **Rutas y nombres de archivo (D25).** Todo campo o código que acabe en una ruta o un nombre de archivo tiene tests
  que rechazan `\n`, `\x00`, rutas absolutas, `~` y segmentos `..`, y la guardia de verdad resuelve la ruta (con
  enlaces) y comprueba que queda dentro; el regex de un esquema solo ayuda al editor.
- **Esquemas con semántica estándar.** Los esquemas los leen también otros validadores (ajv, el editor; D17): un
  `pattern` sigue ECMA-262 y un tipo sigue JSON Schema 2020-12. Que `gvig/schema.py` dé otro resultado que el
  estándar sobre el mismo dato es un hallazgo.
- **CHANGELOG por fase.** Un PR que cierra una fase (o trae algo visible para el usuario) añade su entrada en
  `CHANGELOG.md` y `CHANGELOG.es.md`; las notas de cada release de GitHub salen de ahí (`releases.py notes`). Que
  falte es un hallazgo medio. (criterio)
- **Tabla de estados HTTP.** `gvig/server.py` mapea todos los códigos de error, también los de órdenes solo de CLI, y
  `tests/test_server.py` lo exige: un código nuevo va a esa tabla o a la lista de 500 del test. Que esté sin endpoint
  no es un hallazgo; que falte, sí (lo pilla el test). (criterio)
