# Hallazgos leves — `ccr-85e9d14e-zt7p8b` (relevo de `portal-marca`, 2026-11-11)

De la revisión del diff contra `origin/main` (fase 1). No se arreglan en este pull request ni vuelven a revisarse en él.

- ~~`brandshop.resolve_font` llama a `fc-match` sin el peso y rechaza las `.ttc`.~~ ya estaba hecho (visto el 2026-11-17: `family:weight=N` y `.ttc`/`.otc`).
- ~~Los límites de los campos del taller no casan con los del servidor: borde mínimo 0 (el servidor pide 1 o más), texto
  del nombre con `maxlength` 100 (`MAX_TEXT` es 60), tolerancias hasta 255 (la distancia llega a ~441).~~ ya estaba hecho (visto el 2026-11-17).
- ~~Validaciones y datos repetidos: peso y espaciado en `brand.wordmark` y `brand.system`; la exclusión
  `--palette`/`--colors`; la expresión de color frente a `trace._COLOR`; `PIECES` en JS frente a `brand.SYSTEM_FILES`;
  `brandshop.save` llama al privado `brand._write`.~~ ya estaba hecho (visto el 2026-11-17: `_check_weight_spacing`, la guarda de paleta, `_trace._COLOR`, test de `PIECES`, `brand.write_file`).
- ~~`brand.matte` calcula `border_color` dos veces~~ ya estaba hecho (`remove_bg(bg=…)`; visto en el barrido del 2026-11-16).
- Sin verificar (confianza baja): la fuente de reserva en `wordmark`; `_place` redondea la escala a 3 decimales;
  `png.read_rgba` ignora `tRNS`; `--circular` junto a `--vae-tiling` no está probado.
- El camino completo con `rsvg-convert` (wordmark, lockup, `system` y luego `save`) solo corre en el CI: este
  contenedor no lo tiene.

Fase 1 de 2026-11-13 (diff contra `origin/main` sobre `9844344`):

- ~~`brand lockup --force` reutiliza la clave de ayuda `cli.arg.brand_force_square` (`gimg/cli.py:136`); mejor una
  genérica `cli.arg.brand_force`.~~ ya estaba hecho (visto el 2026-11-17).

## Tandas 1-5 (2026-11-13/14), sacados de la bitácora el 2026-11-15 (retro de la sexta tanda, P1)

- **Leves de la fase 1 de `ccr-85e9d14e-zt7p8b` (2026-11-13), de la segunda fase 1, de la tercera tanda, de la fase 1 para el PR y de la fase 3 (2026-11-14):** hechos en la cuarta tanda (2026-11-14) salvo: los tests de 8 de `tile` usan texturas sintéticas y el test de `brand system` simula el fallo con un mock. El de `<use>` en el negro implícito de `brand` no aplica: `_read_svg` rechaza `<use>`. **Leves de la fase 1 de la cuarta tanda:** el aviso de marco oscuro de `trace` sale por `warnings.warn` (una vez por proceso, en inglés, sin llegar a la API); `square` no copia atributos de la raíz entre comillas simples; el test de limpieza del gancho pasa también sin el arreglo. **Leves de la quinta tanda (2026-11-14):** `trace`: solo mono cubre la diagonal (color y silueta siguen «sin forma»), con `max_side` 512 sale un SVG vacío, `warnings` sin documentar ni test de UI y en la lengua del servidor; `brand square`: exponentes, `hsl(none …)` y `rgb` mezclando % y número sin cubrir; `matte`: CHROMA_BAND solo se prueba en el test de equivalencia, islas semitransparentes sueltas vacían vecinos; `tile`: `.gimg-tile-*` tras SIGKILL, una copia cuyo borrado falló puede resucitar un original viejo, `_backup_prefix` sensible a mayúsculas en Windows/macOS, `recovered`/`.gimg-bak-*` sin documentar, sin tests de carreras; tests del gancho: comentarios sin tildes; fase 1 de la quinta: `recover_backups` fuera del try que pone `exc.recovered` (lo restaurado antes de un fallo no se informa), `<line>` hereda el fill de la raíz y lo cuenta, el aviso de rollback incompleto sale de la librería sin `lang`, `cli.py` duplica `tile.describe_recovery`, `_sets(attrs,'fill')` duplica `_has_fill`, la pasada 2 de `tile` rehace `_spots` por fila; gancho de hojas: la clave por ppid falla abierta con una shell intermedia o en Windows (límite aceptado y documentado en `.claude/hooks/intentos-en-hoja.py`, sin arreglo). **Leves de la cuarta tanda (2026-11-14), hechos en la quinta:** `trace`: una diagonal de 1 px vuelve como píxeles sueltos (solo con `min_island` bajo), el aviso de marco oscuro (tinta ≥60 %) da falso positivo en la rama «oscuro fuera» y no llega a la UI ni a `brand.trace`; test de foco de la UI: aplana `@media` (solo da rojo de más); `sides()`: em=16 y auto=0 son supuestos; el `refreshNow` del test de `paused: null` no se comprueba; `tile`: ~1,55 s a 1024², destino ilegible, un SIGKILL a mitad deja `.gimg-bak-*`, los errores del rollback se tragan, sin test de tamaños impares pequeños; `brand`: `rgb` con separadores mezclados, valores fuera de rango, unidades `turn`/`rad`, un `stroke` de la raíz cuenta, `fill-opacity`/`opacity` se ignoran.
- **Leves de la revisión de `ccr-85e9d14e-zt7p8b` (2026-11-13):** los de la interfaz y los de R1, la ayuda y el barrido, hechos (el último lote en `35adba0`). El del gancho de hojas (captura suelta legítima; `.jpg`/`.webp`), hecho el 2026-11-14 con la confirmación de la persona: la primera captura suelta de la sesión pasa sin aviso y avisa desde la segunda; también `.jpg`, `.jpeg` y `.webp`.

## Séptima tanda (L7, 2026-11-15): leves de la fase 1

- `tile._mark_stale` solo se intenta tras fallar el borrado, y el renombrado suele fallar por lo mismo (carpeta sin
  escritura, archivo abierto en Windows): en ese caso la copia sigue como `.gimg-bak-*` y se da como `kept`
  (límite documentado en `_mark_stale`); una copia marcada se informa como `stale` en cada ejecución hasta que se borre.
- ~~`brand._paint_colors`: el `stroke` de un `<g>` se cuenta aunque todos sus hijos lo pisen~~ hecho (2026-11-16, barrido de `brand.py`).
- ~~El taller deja poner tolerancia ≥ borde suave (cada campo está en rango, la combinación la rechaza `remove_bg`).~~ hecho (2026-11-16, tanda L8)
- ~~`brand._check_weight_spacing` acepta `True` como peso~~ hecho (2026-11-16, barrido de `brand.py`).

## Revisión del bloque de recortar (2026-11-16): leves de la fase 1

- ~~`orders.add_derived`: temporal con prefijo genérico que un SIGKILL deja para siempre~~ hecho (2026-11-16: `.<id>.crop.*.tmp`, se limpia bajo el candado).
- ~~`cli crop`: `args.to or args.key` toma `--to ""` como si no se diera (la API da `crop.bad_target`); usar `is not None`.~~ hecho (2026-11-16, tanda L8)
- ~~`orders.add_derived` repite el registro de `add_attempt` y la escritura atómica~~ hecho (2026-11-16: `_new_record` y `fsutil.write_bytes_atomic`, que también usa `write_json`; los otros `mkstemp` de `gimg/` siguen igual).
- ~~`export.resize` al ampliar guarda listas de floats por fila (icono 512→1024: ~64 MB dentro de `_heavy`); pasada en
  flujo con dos filas de origen.~~ hecho (2026-11-16, tanda L8)
- ~~`.claude/settings.json`: dos bloques de `Read`~~ hecho en la retro del 2026-11-16 (P2).
- ~~`AGENTS.md`: el check de `.claude/gw.json` lleva una tercera orden (`ci-local.py --validate`) y AGENTS.md nombra dos.~~ hecho (2026-11-16, tanda L8)

## Revisión del bloque de la interfaz de recortar (2026-11-16): leves de la fase 1

Hechos los cinco en `4c297c1` (barrido B, 2026-11-16).

- `crop-editor.js`: cada `pointermove` hace un `refresh()` completo (incluido `drawImage` del raw entero); durante el
  arrastre, solo la caja y los campos, y la vista previa por `requestAnimationFrame` o al soltar.
- `crop-editor.js` `showError` llama además a `toastError`, que el `dialog` modal tapa: el error sale duplicado al cerrar.
- `crop-editor.js`: «Repetir» no se desactiva cuando el perfil compone (falla siempre con `crop.compose_unsupported`).
- `crop-editor.js` copia de `layout-editor.js` la trampa de foco (`FOCUSABLE`, Tab, `stopPropagation`, devolver el
  foco): un helper `trapDialog(dlg, opener)` compartido.
- `crop-editor.js` `boxFor` repite el `toBox` exportado.

## Revisión de bloque (2026-11-16)

- ~~`orders.py:533` `add_derived`: el glob de limpieza `".*" + _CROP_TMP + "*.tmp"` recoge cualquier oculto con `.crop.`, no solo `.<id>.crop.`; limitarlo a `^\.\d+\.crop\..*\.tmp$`.~~ hecho (2026-11-16, tanda L8)
- ~~`orders.py:537`: `bytes(png_data)` es una copia innecesaria de un bytearray.~~ hecho (2026-11-16, tanda L8)
- ~~`brand.py:610` (`flat`): `_mute_attrs` sobre los `<g>` no tiene efecto porque `_no_paint` lo pone todo a none.~~ hecho (2026-11-16, barrido P2, `9fb7e33`)
- ~~`brand.py:643`: dos bucles casi iguales sobre fill/stroke en `_paint_colors` que repiten `_own_paint`/`_CLASS`.~~ hecho (2026-11-16, barrido P2, `9fb7e33`)
- ~~`brand.py:710` `_no_paint` duplica las sustituciones de `_mute_attrs` (y ya difieren en `prop=prop`).~~ hecho (2026-11-16, barrido P2, `9fb7e33`)
- ~~`orders.py:472` `_new_record` fija initImage/strength a None que `add_attempt` sobrescribe; pasarlos como parámetros.~~ hecho (2026-11-16, tanda L8)
- ~~brand.py `_mute`: un solo booleano mezcla `stroke-opacity` 0 y `stroke-width` 0; un hijo con ancho > 0 bajo un `<g>` con `stroke-opacity` 0 vuelve a contar su trazo (visto en la verificación de `f41df36`).~~ hecho (2026-11-16, barrido P2, `9fb7e33`)

## Fase 1 antes de `main` (2026-11-17): leves

- ~~`brand.py:743` `_mute`: llama a `_mute_attrs(attrs, fill0, op0 or w0)`, así que un `stroke-opacity` propio pisa un `stroke-width` 0 (propio o heredado) y el trazo vuelve a contar; `square()` informa `flattened` de más (la salida no cambia). Ya pasaba en `main`; pasar `w0` aparte.~~ hecho (2026-11-17, barrido de color)
- ~~`orders.py:504-505, 535-536`: `_CROP_TMP_RE` repite a mano el `.crop.` de `_CROP_TMP`; construirla con `re.escape(_CROP_TMP)` y quitar el glob.~~ hecho (2026-11-17, tanda 1 de leves)
- ~~`export.py:157, 173` `_STATS`: contador global de módulo que solo sirve a un test y se actualiza por fila en producción (compartido entre hilos); que el test parchee el paso de filas y quitarlo.~~ hecho (2026-11-17, tanda 1 de leves)
- ~~`brand-workshop.js:197`: la guarda tolerancia ≥ suavizado no mira `tol >= 0` (`numOf` no recorta al `min`); con -5/110 el botón sigue activo y el servidor devuelve el error crudo de `remove_bg`.~~ hecho (2026-11-17, tanda 1 de leves)

## Revisión del bloque de `hojas-repos` (`6398948..d877030`, 2026-11-17): leves de la fase 1

- `brand.overlay`: un `viewBox` malformado en la base (`"0 0 . 100"`) sale como traza de `ValueError`, no como
  `brand.bad_overlay_svg` (el del motivo sí se captura).
- `brand.fit`: `--min-x nan` pasa las guardas y revienta en `int(round(nan))`; `overlay` ya mira `math.isfinite`.
- `brand.fit` ignora el alfa: un PNG sin fondo toma `#000000` como papel, y el camino «sin cambios» lo deja opaco.
- `brand.overlay`: prefijo `mo-` fijo sin mirar los ids de la base; dos `overlay` seguidos con `id="g1"` chocan.
- `brand.overlay --skip-rect` quita también los `<rect>` de `<clipPath>`, `<mask>` y `<pattern>`.
- `brand.overlay`: la guarda de referencias externas solo mira `href`; `url(https://…)` en `fill`, `style` o
  `@import` pasa.
- `brand.rose`: `-o x.svg --png x.svg` borra el SVG recién escrito.
- La docstring de `fit` dice que un motivo que ya cabe deja la imagen igual; con `--max-scale` > 1 la amplía.
- `overlay` repite la validación de color de `_rose_color` con otro texto de error.
- `_PAINT` nuevo (CSS) y `_PAINT_ATTR` renombrado: cuatro expresiones solapadas (`_PAINT`, `_PAINT_ATTR`, `_DECL`,
  `_STYLE`).
- `_fit_compose`: bilineal en Python puro por píxel (decenas de segundos a 2048²).
- `server.py` mapea `brand.no_ink`/`brand.empty_zone` a 400 sin ruta que llame a `fit`, y no `brand.bad_overlay_svg`.
- `brand.__all__` añade `fit` pero no `overlay` ni `rose`.

## Fase 1 del bloque desde `78975bf` (2026-11-17, barrido de color): leves

- ~~`brand.py` `_paint_value`: se queda con el último valor aunque esté mal formado; `<path fill="#f00" style="fill:rgb(1,2)">` lo pinta rojo en rsvg, pero `_paint_colors` da también `#000000` (`flattened` de más). Saltar los valores con `_norm_color == ""` antes de tomar el último.~~ hecho (2026-11-17, barrido de leves) (rsvg pinta un tono infinito como gris, sin croma: igualado)
- ~~`brand.py` `_norm_color`: con exponentes, `hsl(1e400 100% 50%)` da tono infinito y devuelve el texto crudo (cuenta como color propio). Comprobar en rsvg qué hace antes de cambiarlo (`test_a_huge_hue_does_not_crash_and_stays_raw` fija lo de hoy).~~ hecho (2026-11-17, barrido de leves) (rsvg pinta un tono infinito como gris, sin croma: igualado)
- ~~`brand.py` `_paints` y `_ink`: casi el mismo predicado; unirlos.~~ hecho (2026-11-17, barrido de leves)
- ~~`brand.py` `_paint_colors`: `_ink(near)` y `_ink(v)` se calculan dos veces por pintura heredada.~~ hecho (2026-11-17, barrido de leves)
- ~~`fill` explícito en un `<line>` cuenta como color (sexta tanda)~~ hecho (2026-11-17, barrido de leves; ya estaba arreglado, con test).
- Hechos en el commit de arreglos: `fill` duplicado en `_square_ink` con raíz `inherit`/`unset`/mal formada (medio); `unset` en `_NO_PAINT`; `stroke="none"` duplicado en `_mute` (`_paint_none`).

## Hechos que estaban en la bitácora (movidos al fusionar `main`, 2026-11-24)

- **Barrido de color/pintura de `gimg/brand.py` (0.7.0; retro del 2026-11-17, P3, aprobada): hecho (2026-11-17)**, comprobado contra `rsvg-convert` 2.58: `_mute` pasa `w0` aparte (un `stroke-opacity` propio ya no deshace un ancho 0); números con exponente; `none` (= 0) en la forma con espacios; la forma con comas pide todo número o todo `%`; un `rgb()`/`hsl()` mal formado o un paint vacío no cuenta como puesto (hereda, como en rsvg; `_square_ink` no lo recolorea). `fill` en `<line>`, `fill-opacity`/`opacity` y `turn`/`rad` ya estaban hechos. Quitado `_sets`. Fase 1 del bloque hecha (2026-11-17): un medio arreglado (`fill` duplicado en `_square_ink`) y dos leves; los otros cuatro leves, en el archivo de leves.
- **Barrido de `gimg/brand.py` (0.7.0; retro del 2026-11-16 «barrido-brand», P2): hecho (2026-11-16)**, revisado en la sesión y en la fase 1 del 2026-11-17 (un leve nuevo, en el archivo de leves): quitado `_mute_attrs` del `flat`, unidos los dos bucles de `_paint_colors`, `_mute_attrs` llama a `_no_paint` y `_mute` lleva `stroke-opacity` 0 y `stroke-width` 0 por separado. El punto 4 cambia comportamiento: una opacidad de trazo 0 heredada ya no la deshace un ancho propio. El barrido anterior (P5) y `orders.add_derived` (2), hechos.
- **Barrido B de `crop-editor.js` (retro del 2026-11-16, P3):** hecho en `4c297c1` (2026-11-16): vista previa por `requestAnimationFrame`, error solo en el diálogo, «Repetir» desactivado si el perfil compone, `trapDialog` en `dialog-trap.js` para los dos editores, `boxFor` desde `toBox`. Fase 1 hecha (`6398948`, `Findings: 5`).
