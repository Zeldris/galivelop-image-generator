# Hoja de estilo mínima: galivelop-ade (GVADE)

> **Producto de la familia Galivelop.** GVADE sigue la hoja del Portal ([`../portal/hoja.md`](../portal/hoja.md),
> «Identidad vigente», «Familia Galivelop: lo que heredan los productos» y «Decisiones de la persona (2026-11-12)») y
> solo pone **su acento y lo propio de una app de escritorio**. Donde esta hoja y la del Portal digan cosas distintas en
> algo heredado, **manda la del Portal** y esta se corrige. Todo gráfico nace de `gimg` (FLUX para bocetos y
> composición, Z-Image para calidad); nada se dibuja a mano.

**Hoja escrita el 2026-12-15, abierta.** Sale de la hoja de marca del propio repo (`docs/marca.md`, decisiones Q-38 a
Q-45 de su `docs/questions.md`, investigación en `docs/research/brand.md`). Estados como en
[`../README.md`](../README.md): **heredado** remite a la hoja del Portal y no repite sus valores salvo donde hacen falta
para comprobar; **propio** solo vale para GVADE; **calculado** es un ratio o tono calculado, aquí o en el repo del
producto; **[P]** es propuesta de esta hoja; *(suposición)* se comprueba en la primera ronda. Lo que el repo no dice
queda como «no hay».

Commits de referencia: galivelop-ade, rama `t10-terminal` `557043f` (2026-12-15), leído con `git show`, **sin
modificar nada** (se ignora `galivelop-ade-spike`, copia de este); Portal, el que cita su hoja (`7fc0357`); este repo
`4a2f6335` (`claude/fm-i`).

**Lo primero que hay que saber:** GVADE **no tiene ninguna pieza de marca**: el monograma está por dibujar (hasta
entonces, un cuadrado liso del acento con el chaflán a 45° y sin texto: `docs/marca.md`, «Name and monogram») y el repo no trae
logo, portada ni `og`. Sí tiene **tokens** (`design/tokens.json`, de ahí sale `crates/gvade-core/src/tokens.rs`) y
una interfaz **oscura por defecto**, contra la regla 1 del Portal (decisión Q-38).

---

## Identidad vigente (2026-12-15): lo que gimg necesita

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Paleta | Obl. | **Heredado:** cerúleo `#0072a8`, papel `#fbfcfd`, tinta `#13212b`; oscura, fondo `#0d171e` y líneas `#e6eef3`; los grabados admiten «tints and shades» del cerúleo; iconos de una sola tinta. **Propio: el acento «petróleo» ocupa el lugar del alga `#5d7a6a`**, solo como «a touch of». Frase final de todo prompt **[P]**: «Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and shades, off-white #fbfcfd, ink grey #13212b and a touch of petrol teal #0097ac.» (sin «and its tints and shades» en línea simple). `brand.palette` propuesto: `#0072a8`, `#1aa6df`, `#fbfcfd`, `#13212b`, `#e6eef3`, `#0d171e`, `#0097ac`, `#008094` | Portal, filas «Paleta» y «Qué cambia»; el nombre «petrol teal» es *(suposición)*: la primera ronda mide con `gimg measure` si da ese hex. **Aviso:** el petróleo (matiz 211) queda a 22° del celeste (233) y su vivo cerca del cerúleo del mar; puede no distinguirse como «toque» *(suposición)* |
| Acento: tonos | Obl. | **Vivo `#0097ac`**, **hondo `#008094`** (texto en tema claro), **claro `#0097ac`** (texto en tema oscuro: es el vivo). Matiz OKLCH 211: el hueco libre más ancho de la familia, entre el teal de developer (189) y el celeste del Portal (233) | vivo y hondo, **calculados en el repo** con la regla OKLCH del Portal (pasos de 0,005 hasta 4,5:1; `docs/marca.md`, «Accent»); decisión Q-39 a Q-45 *(la numeración exacta de cada una, en `docs/questions.md`)* |
| Tipografía | Obl. | **Heredado:** JetBrains Mono 400/500 (código, terminal, datos, interfaz), Literata 400/600 (prosa de agente y vistas Markdown), Big Shoulders Display 700/800 solo en titulares grandes (bienvenida, «acerca de», estados vacíos). **Ninguna imagen lleva texto** | Portal, fila «Tipografía»; `docs/marca.md`, «Typography» (Q-42) |
| Modelo y parámetros | Rec. | **Heredado:** calidad con `zimage-turbo-q6`, 8 pasos, cfg 1.0, euler, `draft {scale 0.5, steps 4}`; FLUX (`flux2-klein-4b-q8`, 6 pasos) para bocetos y fijar composición; Qwen-Image no hace falta. Sin prompt negativo con cfg 1.0 | Portal, fila «Modelo y parámetros» |
| Mar y tecnología | Rec. | **Heredado:** el mar pone el dónde, la tecnología el qué; ningún motivo náutico protagonista sin decisión de la persona. **El qué propio de GVADE: no hay** (el repo no fija un motivo gráfico). **[P]** a decidir en la primera ronda: un puesto de trabajo, el espacio donde conviven varias sesiones sobre el mismo mar grabado | Portal, fila «Mar y tecnología»; el motivo, **[P]** |
| Dos registros de dibujo | Rec. | **Heredado, con los bloques literales del Portal:** grabado a dos tintas para lo grande; línea simple para iconos y símbolo. No se mezclan | Portal, fila «Dos registros de dibujo» |
| Zonas limpias, recuentos, encuadre | Rec. | **Heredado sin cambio:** zona limpia en positivo; nunca «exactly N»; todo a sangre con el cierre del Portal | Portal, filas «Zonas limpias», «Recuentos», «Encuadre» |
| Fondo y recorte | Rec. | **Heredado:** lo recortado va sobre croma plano y pasa por `gimg brand matte` y `trace`. Croma `#ff00ff` *(suposición)*: el acento es azul verdoso y su borde suavizado se funde con el verde `#00ff00`; se comprueba en la primera ronda | Portal, fila «Fondo y recorte»; *(suposición)* |
| Versión oscura | Rec. | **Heredado:** iconos y símbolo por CSS (`currentColor`), sin generar; un grabado, segunda generación con la misma semilla y la frase de paleta oscura del Portal con el acento. **Aquí lo oscuro es el tema por defecto**, así que las piezas a sangre que la app enseñe llevan versión oscura desde la primera ronda | Portal, fila «Versión oscura»; Q-38 |
| Perfiles | Rec. | **Heredado:** los de `examples/portal/galivelop-images.json`; los pedidos de GVADE irán al proyecto `portal` con clave `marca/…`; GVADE no tiene aún proyecto propio | Portal, fila «Perfiles» |
| Referencias aprobadas | Rec. | Las del Portal; **propias: ninguna** (no hay ronda) | no hay |

**Cómo se escribe el prompt:** heredado entero de «Cómo se escribe el prompt» del Portal: sujeto → zona limpia → bloque
del registro → cierre → frase de paleta; negaciones solo en el cierre; ningún color fuera de las tintas; `seed` fijo y
`count` 2-4. **Propio de GVADE**, además de lo vetado en la familia:

- **Nada de rojo** en imagen (la familia no lo usa y GVADE lo prohíbe en su interfaz, Q-40): el peligro es magenta.
- **No se nombran** marcas de terceros (agentes o proveedores): `docs/marca.md`, «What is forbidden», las admite en
  la interfaz solo más pequeñas que el texto que rotulan. **[P]**
- **El acento no tiene significado**; en imagen es el toque, nunca un estado.
- **Nada que parezca un fotograma de terminal con texto:** vetado `terminal window` y `editor window` del Portal
  salvo como icono en línea simple (excepción heredada).

---

## Acento: los tres tonos, calculados en el repo

| Tono | Hex | Uso | Ratios (los que da `docs/marca.md`) | Estado |
|---|---|---|---|---|
| **Vivo** | `#0097ac` | barras, puntos, marcador activo, borde de selección | tinta `#13212b` encima 4,70 | calculado en el repo |
| **Claro** (texto en oscuro) | `#0097ac` | texto de acento en tema oscuro | 5,20 sobre `--fondo`; 4,81 sobre `--superficie`; 4,54 sobre `--superficie-2` | calculado en el repo; es el vivo |
| **Hondo** (texto en claro) | `#008094` | texto de acento en claro; bloques grandes con texto blanco | 4,53 sobre `--fondo`; 4,65 sobre `--superficie`; blanco encima 4,65 | calculado en el repo |

- El acento marca títulos, el elemento activo y la selección. **No significa nada**; los estados tienen sus colores.
- En claro, el texto de acento **nunca** sobre `--superficie-2` (4,27:1): ahí va la tinta.
- Aquí **no hay `tonos.py`**: la regla OKLCH del repo da el hondo `#008094`, y el `tonos.py` del evaluator, con la
  suya, da `#0e8091` (el mismo tono, croma recortada distinto). Hasta aclarar cuál es la referencia, **valen los hex
  del repo** (los que ya usan sus tests de contraste) y esta hoja los marca «calculado en el repo».
- A comprobar en pantalla, según el repo, junto al teal de developer y el celeste del Portal (spike 0.0).

## Interfaz: tokens y reglas

**Heredado sin cambiar un valor** (nombres de token del Portal): `--fondo`, `--superficie`, `--superficie-2`,
`--filete`, `--borde-campo`, `--tinta`, `--tinta-2`, `--texto-3`, peligro, «hecho», retícula de 24 px, chaflán 10 px
(botones) y 14 px (tarjetas), tipografía por papel.

**Propio:**

| Regla | Valor | Estado |
|---|---|---|
| Tema | Oscuro por defecto; sigue el del sistema si lo dice; el claro se mantiene y se cuida | propio (Q-38), contra la regla 1 del Portal |
| Sin rojo | El peligro, el fallo y las líneas borradas, en magenta `--peligro`, siempre con glifo (`-`/`+`, cruz). Las añadidas, en el verde de «hecho» | propio (Q-40) |
| Movimiento | Sin ruedas ni parpadeos, tampoco el cursor; «en marcha» es el círculo relleno fijo y el tiempo en texto; con movimiento reducido, nada se mueve | propio (Q-41) |
| Esquinas y sombra | Chaflán solo en botones y tarjetas; paneles, listas, pestañas, campos, tooltips y terminal, rectos; la única sombra del Portal solo en capas flotantes | propio (Q-43) |
| Ventana | Diseñada a 1280×800 (la Deck), usable desde 960×600 hasta 4K, en píxeles lógicos con la escala del sistema; ratón, teclado y táctil; objetivo táctil de 44 px | propio (Q-43, Q-100) |
| Terminal | Sus 16 colores ANSI, cursor y selección son los de GVTerm (`../galivelop-terminal/docs/marca.md`) | heredado de GVTerm; el repo compara una copia con la suya |
| Sintaxis | Solo con colores de la familia (acento, celeste, alga, ámbar, magenta, neutros); ninguno carga significado | propio |

**Estados** (siempre icono + texto, nunca solo color; los ratios, sobre `--fondo`/`--superficie`/`--superficie-2`,
`docs/marca.md`, «States»):

| Estado | Icono | Claro | Oscuro | Origen |
|---|---|---|---|---|
| Reposo | círculo punteado | `#5a6d7a` (5,24 / 5,38 / 4,94) | `#7d919e` (5,54 / 5,13 / 4,84) | heredado |
| En marcha | círculo relleno | `#0072a8` (5,15 / 5,29 / 4,86) | `#1aa6df` (6,53 / 6,04 / 5,70) | color heredado, uso de GVTerm |
| Espera aprobación | triángulo | ámbar `#8a5a00` (5,77 / 5,93 / 5,44) | `#e0a526` (8,27 / 7,65 / 7,22) | excepción de GVTerm |
| Fallo | cruz | `--peligro` `#a3135f` (7,26 / 7,46 / 6,85) | `#f27ab0` (7,07 / 6,54 / 6,17) | heredado |
| Hecho | marca de verificación | `#3f5a4b` (7,37 / 7,57 / 6,95) | `#8fb09e` (7,66 / 7,09 / 6,69) | heredado |
| Cancelado | guion | `--texto-3` | `--texto-3` | heredado |

**Voz:** heredada del Portal y de GVTerm: «tú» informal en castellano, frases cortas, términos del glosario, cifras con su
unidad, sin exclamaciones ni emoji, nada prometido que no exista. Interfaz en castellano e inglés desde la primera
versión, según el idioma del sistema (Q-27). `docs/marca.md` está escrito en inglés.

## Lo prohibido

La lista del Portal (resplandores, desenfoque, degradados, sombras difusas, esquinas redondeadas, colores fuera de
los tokens), más: rojo; un estado por solo color; darle significado al acento; ruedas de carga, parpadeos, cursor
parpadeante; emoji y exclamaciones en la interfaz; marcas de terceros mayores que el texto que rotulan.

## Recursos: piezas

**Ninguna hecha ni pedida.** Todas **[P]**, sin encolar; los prompts se escriben en la primera ronda con los bloques
literales del Portal y la frase de paleta de arriba (no se inventan aquí).

| # | Recurso | Perfil | Modelo | Estado |
|---|---|---|---|---|
| R1 | Monograma «GVA» en el cuadrado con chaflán (hoy, cuadrado liso del acento) | sin generar: `gimg brand` | — | pendiente; ver duda 2 de «Huecos» |
| R2 | Lockup horizontal y vertical | sin generar: `gimg brand lockup` | — | pendiente |
| R3 | Icono de la aplicación (ventana, lanzador, instalador) | `icono` → PNG y `.ico` | Z-Image, línea simple | pendiente; no hay motivo elegido |
| R4 | `og` y tarjeta social de GitHub | `social` 1200×630 (1280×640 por `gimg export`) | Z-Image | pendiente |
| R5 | Portada para el Portal | `portada` 1600×900 | Z-Image | pendiente |
| R6 | Cabecera del README | `cabecera` 1600×500 | Z-Image | pendiente |
| R7 | Arte del instalador y de Steam (si se añade como juego no Steam) | no hay medidas fijadas | — | no hay: el repo no lo pide aún |

---

## Familia Galivelop: lo que hereda y cómo se comprueba

| # | Comprobación | Resultado |
|---|---|---|
| 1 | Tres hex del acento, con ratios; ninguno bajo 4,5 donde el método lo exige | **Pasa**, con los hex del repo: vivo `#0097ac`, hondo `#008094` (4,53 / 4,65), claro `#0097ac` (5,20 sobre `#0d171e`) |
| 2 | Papel, tinta, filete, retícula, tipografías y chaflanes coinciden con el Portal | **Pasa por remisión**; el repo lo comprueba con `tools/tokens.py compare` contra el Portal y GVTerm |
| 3 | Frase de paleta del Portal con el acento en el lugar del alga | **[P]**, sin prompts escritos aún |
| 4 | Logo: cuadrado plano del hondo, chaflán 28/128, trazo 12/128, salido de gimg | **Lo pide** (R1); no existe. El repo pone el vivo en el cuadrado provisional |
| 5 | Iconos de una tinta, sin relleno, nodos huecos, legibles a 24 px | **Lo pide** (R3); sin generar |
| 6 | Nada de «Prohibido en toda la familia» | **Pasa**, y se añade el rojo |

---

## 0. Ficha

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nombre de marca | Obl. | «Galivelop ADE»; siglas «GVADE» | `docs/marca.md`, «Name and monogram» |
| Nombre en código | Obl. | `galivelop-ade`; comando y paquete `gvade`; skills y órdenes propias con prefijo `gvade-` | `docs/marca.md` |
| Fuente de verdad | Rec. | `galivelop-ade`, rama `t10-terminal`, `557043f`; sin versión publicada (el README dice «early development, no release yet»; el trabajo de la 0.1 está en `version/0.1.0`) | sección 13 |
| Quién decide | Obl. | La persona (Q-38 a Q-45 de `docs/questions.md`); lo que esta hoja marca **[P]**, ella | repo de GVADE; regla de la persona |
| Fecha de la hoja | Rec. | 2026-12-15; abierta | — |
| Familia visual | Rec. | `Galivelop` | regla de la persona; `../portal/hoja.md` |
| Hereda de | Opc. | Portal Galivelop, por su hoja (`../portal/hoja.md`, Portal `7fc0357`); y de GVTerm en terminal y estados | heredado |

## 1. Identidad

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Propósito | Obl. | Entorno de desarrollo con agentes (ADE), ligero y local, de escritorio: agentes por CLI, APIs y modelos locales en una interfaz propia, junto a repos, diffs, git y GitHub | `README.md` de `galivelop-ade` |
| Lema | Rec. | No hay | — |
| Tono | Rec. | Sobrio, corto, de herramienta de horas largas; tú informal | `docs/marca.md`, «Voice»; el adjetivo «sobrio», *(suposición)* |
| Idiomas | Opc. | `es` y `en` desde la primera versión, según el sistema | `docs/marca.md`, «Voice» (Q-27) |
| Campo semántico | Opc. | Dentro: sesión, agente, aprobación, worktree, rama, diff, regla, guarda, estado del flujo. Fuera: magia, «copiloto», autonomía total | de `README.md`; lo de fuera, **[P]** |

## 2. Ética en imagen

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nunca se muestra | Obl. | Lo vetado en toda la familia (personas, manos, rostros, robots, cerebros, cohetes, gráficas de crecimiento, banderas, lugares reales); además, propio: rojo, logos de agentes o proveedores, texto o cifras inventadas dentro de ventanas | `../portal/hoja.md`; lo propio, **[P]**, de «What is forbidden» |
| Personas y rostros | Rec. | Nunca | heredado |
| Promesas | Rec. | Ninguna pieza afirma una versión ni una fecha: el producto no tiene release | `README.md` |

## 3. Paleta

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Fondo | Rec. | Oscuro `#0d171e` (por defecto); claro `#fbfcfd` | heredado; Q-38 |
| Texto | Rec. | `#e6eef3` sobre oscuro; `#13212b` sobre claro | heredado |
| Acento | Obl. | «Petróleo»: vivo `#0097ac`, hondo `#008094`, claro `#0097ac` | calculado en el repo (`docs/marca.md`) |
| Acentos en imagen | Rec. | 1) cerúleo `#0072a8` y sus tonos (el mar); 2) tinta; 3) un toque del acento | heredado; **[P]**, con la duda sobre su parecido con el cerúleo |
| Resto de la paleta | Rec. | La del Portal (superficies `#111f29`, `#16242e`, borde `#2b3d49`, `--tinta-2`, `--texto-3`, peligro, «hecho»); ámbar `#8a5a00`/`#e0a526` solo para «espera aprobación» | heredado; GVTerm |
| Combinaciones | Rec. | Las del Portal; el texto de acento claro nunca sobre `--superficie-2` | heredado; propio |
| Prohibidos | Rec. | Lo de la familia, el rojo y el acento como color de significado | propio |
| Degradados | Opc. | Ninguno | heredado |

## 4. Logo

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Símbolo SVG | Obl. | **No hay.** Monograma «GVA» (tres letras, mismo trazo 12/128 que la familia); hasta que lo dibuje `gimg`, un cuadrado liso del acento con el chaflán de 45° arriba a la derecha y sin texto | `docs/marca.md`, «Name and monogram» |
| Lockup | Rec. | **No hay.** El común de la familia, de `gimg brand lockup` | pendiente |
| Variante clara y oscura | Rec. | Una: el cuadrado del hondo vale sobre los dos papeles; el nombre, `currentColor` | heredado |
| Tamaño mínimo y margen | Rec. | `S` ≥ 32 px (horizontal), ≥ 48 px (vertical); símbolo solo hasta 16 px | heredado |
| Usos prohibidos | Opc. | Degradado, sombra, redondeo, nombre en el acento | heredado |

## 5. Tipografía

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Familia de titular | Rec. | Big Shoulders Display 700/800, mayúsculas, solo en bienvenida, «acerca de» y estados vacíos | heredado; `docs/marca.md` |
| Familia de texto | Rec. | Literata 400/600 (prosa y Markdown); JetBrains Mono 400/500 (interfaz, código, terminal) | heredado |
| Licencia y archivo | Rec. | OFL las tres; el `.ttf` de Big Shoulders Display no consta instalado en el equipo de la sesión | `../portal/hoja.md`; no se ha comprobado aquí |
| Tracking y mayúsculas | Opc. | Escala compacta sobre los pasos `--letra-*` del Portal; sin ligaduras por defecto; tamaño de código y terminal a elección de la persona | `docs/marca.md`, «Typography» |

## 6. Escenas y motivos

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Motivos Sí | Obl. | **No hay motivo fijado.** **[P]** de primera ronda: el mar grabado de la familia con una forma de «varias sesiones a la vez» (varias líneas paralelas que parten de un mismo punto) y un toque del acento | **[P]** |
| Motivos No | Obl. | Rojo, ventanas con texto inventado, logos de agentes, personas, robots, cerebros | propio + heredado |
| Palabras vetadas | Obl. | Las del Portal (`transparent`, `exactly`, `sky blue`, la lista `ethics` y `nautical`) y `red` | heredado + propio |
| Estilo de imagen | Rec. | Los bloques [MAR], [PAPEL] y [LÍNEA] del Portal | heredado |
| Lenguaje de forma | Opc. | Chaflán a 45° solo en botones y tarjetas, radios 0, un grosor en iconos, nodos huecos | heredado; `docs/marca.md` |

## 7. Luz y atmósfera

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Dirección de la luz | Rec. | No hay: grabado plano a dos tintas | heredado |
| Momento y clima | Rec. | Mar en calma; sin cielo ni horizonte | heredado |
| YAVG / SATAVG | Rec. | No hay rango propio; los del Portal, a medir; en oscuro, un rango propio a medir en la primera ronda | *(suposición)* |

## 8. Referencias de marca

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Imágenes de marca | Rec. | Propias: ninguna. De la familia: las del Portal (06) | no hay |

## 9. Formatos y piezas

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Perfiles | Obl. | Los del Portal, por «Recursos»: `icono`, `social`, `portada`, `cabecera` | heredado |
| Zona reservada | Obl. | Sin texto compuesto. Zona limpia para el texto de la web: `social`, izquierda 1/3; `portada`, izquierda 1/2 | **[P]** |
| Composición por perfil | Rec. | No hay `compose` | heredado |
| Borrador | Opc. | `draft {scale 0.5, steps 4}` | heredado |
| Prioridad | Rec. | 1) R1 símbolo; 2) R3 icono de la app; 3) R4 `og`; 4) R5 portada | **[P]** |

## 10. Textos de composición

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Titular | Obl. | No hay pieza compuesta ni lema | no hay |
| Subtítulo | Rec. | «Entorno de desarrollo con agentes, ligero y local.» (traducción del README) | **[P]** |
| Variaciones | Rec. | No hay | — |

## 11. Entrega

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Carpeta de entrega | Obl. | La del proyecto `portal` (`entrega`); la sesión copia lo aprobado a `piloto/` (regla de la persona) | `examples/portal/galivelop-images.json` |
| Nombre del archivo | Rec. | `{key}-{profile}.png` | heredado |
| Dónde se publica | Rec. | README y ventana de la app; no consta ficha de GVADE en el Portal | no hay |
| Otras piezas que hace otro sistema | Rec. | Los tokens (`crates/gvade-core/src/tokens.rs`) los genera `tools/tokens.py`; no son piezas de marca | `docs/marca.md`, «Where it applies» |
| Conversión final | Opc. | `gimg export` a WebP, ICO y 1280×640 | heredado |

## 12. Aceptación

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Veredicto | Obl. | La persona; lo aprobado va a `piloto/` | regla de la persona |
| Contraste del texto | Rec. | Sin texto en imagen; en interfaz, los ratios de «Acento» y «Estados» | calculado en el repo |
| Umbrales de medida | Rec. | Sin número propio: que el acento dé `#0097ac` y no pase de «un toque» | *(suposición)* |
| Cuándo se da por bueno | Opc. | Con «sí» de la persona; lo que no salga en 2-3 intentos se apunta en troubleshooting | regla de la persona |

## 13. Fuentes de verdad

- galivelop-ade `557043f` (`t10-terminal`): `docs/marca.md` (toda la hoja de marca), `docs/questions.md` (Q-38 a Q-45),
  `docs/research/brand.md`, `design/tokens.json`, `README.md`.
- Portal, por su hoja en este repo `4a2f6335`: `docs/marcas/portal/hoja.md`.
- Molde: `docs/marcas/galivelop-evaluator/hoja.md` (este repo, `4a2f6335`).

**Lo que la configuración no refleja aún:** todo. No hay `examples/galivelop-ade/` ni pedidos; `brand.palette` del
proyecto `portal` no lleva `#0097ac` ni `#008094`.

## 14. Lista de comprobación de lo obligatorio

| # | Comprobación | Resultado |
|---|---|---|
| 1 | `name` válido | `galivelop-ade`: pasa |
| 2 | Propósito en una frase | pasa (sección 1) |
| 3 | «Nunca se muestra» no vacío | pasa |
| 4 | Paleta con ≥ 3 hex y roles | pasa (8 hex propuestos) |
| 5 | Símbolo SVG | «no hay»: lo hace `gimg brand` (R1) |
| 6 | Familia de titular instalada | pendiente del `.ttf` en el equipo |
| 7 | Motivos Sí y No, vetadas | **a medias**: sin motivo propio fijado |
| 8-9 | Reglas de prompt | las del Portal |
| 10 | Perfiles múltiplos de 64 con destino | pasa (los del Portal) |
| 11-12 | Zona reservada y titular | sin piezas compuestas |
| 13 | `delivery.dir` relativa | pasa (la del Portal) |
| 14 | «Quién decide» | pasa |
| 15-16 | Hex en `brand.palette`; destinos | no: falta añadir el acento |

## 15. Huecos que tocan a este proyecto

- No hay proyecto de gimg para GVADE: los pedidos irán al del Portal y el acento no está en su `brand.palette`.
- El nombre de color «petrol teal» es *(suposición)*.
- Ninguna pieza de marca existe; el motivo gráfico propio no está decidido.
- El petróleo, en imagen, se parece al cerúleo del mar (matiz 211 frente a 233): puede no leerse como «toque».
- El monograma lleva tres letras con el trazo de la familia; los hermanos de dos letras decidieron que tres «se empastan» a 16-32 px
  (decisión 5 del evaluator): a comprobar.
- Los hondos del repo y los de la regla del `tonos.py` del evaluator no coinciden en un dígito.
