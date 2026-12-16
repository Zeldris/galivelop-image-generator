# Hoja de estilo mínima: galivelop-shared-dealer (GVSDealer)

> **Producto de la familia Galivelop.** GVSDealer sigue la hoja del Portal ([`../portal/hoja.md`](../portal/hoja.md),
> «Identidad vigente», «Familia Galivelop: lo que heredan los productos» y «Decisiones de la persona (2026-11-12)») y
> solo pone **su acento y lo propio de su app**; el modelo de app de escritorio es el de GVADE
> ([`../galivelop-ade/hoja.md`](../galivelop-ade/hoja.md)). Donde esta hoja y la del Portal digan cosas distintas en
> algo heredado, **manda la del Portal** y esta se corrige. Todo gráfico nace de `gimg` (FLUX para bocetos y
> composición, Z-Image para calidad); nada se dibuja a mano.

**Hoja escrita el 2026-12-15, abierta.** Sale de la hoja de marca del propio repo (`docs/marca.md`, decisiones Q-45 a
Q-47 de su `docs/questions.md`). Estados como en [`../README.md`](../README.md): **heredado** remite a la hoja del
Portal y no repite sus valores salvo donde hacen falta para comprobar; **propio** solo vale para GVSDealer;
**calculado** es un ratio o tono calculado en el repo del producto; **[P]** es propuesta de esta hoja;
*(suposición)* se comprueba en la primera ronda. Lo que el repo no dice queda como «no hay».

Commits de referencia: galivelop-shared-dealer, rama `claude/v0.5-pedidos` `c9ec568` (2026-12-15), leído con `git
show`, **sin modificar nada**; Portal, el que cita su hoja (`7fc0357`); este repo `4a2f6335` (`claude/fm-i`).

**Lo primero que hay que saber:** a diferencia de GVADE, GVSDealer **ya tiene piezas entregadas** por `gimg` y por el
Portal (`docs/marca.md`, «Recursos para los generadores»): monograma GVSD (R1, `docs/marca/gvsd.svg`), icono de la app
(R2), arte de Steam (R3, `docs/marca/steam/`: cápsula 600×900, cabecera 460×215, fondo 1920×620) y cabecera y lateral
del instalador (R4 y R5). Faltan en la ventana y el `.exe` el icono. Esta hoja las registra; no las rehace.

---

## Identidad vigente (2026-12-15): lo que gimg necesita

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Paleta | Obl. | **Heredado:** cerúleo `#0072a8`, papel `#fbfcfd`, tinta `#13212b`; oscura, fondo `#0d171e` y líneas `#e6eef3`; grabados con «tints and shades» del cerúleo; iconos de una sola tinta. **Propio: el acento «azul acero» ocupa el lugar del alga `#5d7a6a`**, solo «a touch of». Frase final de todo prompt **[P]**: «Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and shades, off-white #fbfcfd, ink grey #13212b and a touch of steel blue #4391d7.». `brand.palette` propuesto: `#0072a8`, `#1aa6df`, `#fbfcfd`, `#13212b`, `#e6eef3`, `#0d171e`, `#4391d7`, `#2577bb` | Portal, filas «Paleta» y «Qué cambia»; el nombre «steel blue» es *(suposición)*: la primera ronda mide con `gimg measure`. **Aviso:** el azul acero (matiz 248) queda a 15° del celeste (233) y muy cerca del cerúleo del mar; puede no leerse como «toque» *(suposición)* |
| Acento: tonos | Obl. | **Vivo `#4391d7`**, **hondo `#2577bb`** (texto en claro), **oscuro `#4391d7`** (texto en oscuro: es el vivo). Matiz OKLCH 248, croma 0,13: el hueco entre el celeste del Portal (233) y workflow (263). Descartados por la hoja del repo: ámbar (choca con «esperando»), magenta (es `--peligro`), rojo (la familia no lo usa) | calculados en el repo con la regla OKLCH del Portal (pasos de 0,005 hasta 4,5:1); Q-45 a y Q-47 a. La alternativa descartada, jade `#0ca387`/`#08836c`, consta en Q-47 |
| Tipografía | Obl. | **Heredado:** JetBrains Mono (interfaz, ids, repos, fechas, tablas), Literata (cuerpo de un Mensaje); Big Shoulders **no se usa** en la app (no hay titulares grandes). Escala 12 / 14 / 18 px. Ninguna imagen lleva texto | Portal, fila «Tipografía»; `docs/marca.md`, «Tipografía» |
| Modelo y parámetros | Rec. | **Heredado:** calidad con `zimage-turbo-q6`, 8 pasos, cfg 1.0, euler, `draft {scale 0.5, steps 4}`; FLUX (`flux2-klein-4b-q8`, 6 pasos) para bocetos y fijar composición; Qwen-Image no hace falta. Sin prompt negativo con cfg 1.0 | Portal, fila «Modelo y parámetros» |
| Mar y tecnología | Rec. | **Heredado:** el mar pone el dónde, la tecnología el qué. **El qué propio: no hay** fijado en el repo. Lo entregado (R3 y R5) es «el grabado de la familia con el acento» sin motivo propio descrito | Portal, fila «Mar y tecnología»; `docs/marca.md`, R3 y R5 |
| Dos registros de dibujo | Rec. | **Heredado, con los bloques literales del Portal:** grabado a dos tintas para lo grande; línea simple para iconos y símbolo | Portal, fila «Dos registros de dibujo» |
| Zonas limpias, recuentos, encuadre | Rec. | **Heredado sin cambio** | Portal, filas «Zonas limpias», «Recuentos», «Encuadre» |
| Fondo y recorte | Rec. | **Heredado:** croma plano y `gimg brand matte` y `trace`. Croma `#ff00ff` *(suposición)* | Portal, fila «Fondo y recorte» |
| Versión oscura | Rec. | **Heredado:** iconos y símbolo por CSS; el lateral del instalador (R5) ya es sobre `--fondo` `#0d171e`. La app es **oscura por defecto** | Portal, fila «Versión oscura»; `docs/marca.md`, «Temas» |
| Perfiles | Rec. | **Heredado:** los del Portal. Las medidas de los recursos entregados (icono 32…512 px y `.ico`; Steam; BMP del instalador) son propias, ver «Recursos» | Portal, fila «Perfiles»; `docs/marca.md` |
| Referencias aprobadas | Rec. | Las del Portal; propias: las entregas de Galivelop IG (`79f673f`, `entregas/gvsdealer/`, fuera de este repo) y R1 del Portal (`2539982`); el grabado de partida de Steam, `r3-cabecera-q2013.png` | `docs/marca.md`, «Recursos» |

**Cómo se escribe el prompt:** heredado entero de «Cómo se escribe el prompt» del Portal. **Propio de GVSDealer**,
además de lo vetado en la familia:

- **Nada de rojo.** El fallo y el rechazo son magenta `--peligro`, siempre con ✗.
- **El acento no significa nada** (`docs/marca.md`, «Lo prohibido»); no es el color de un estado.
- **Ninguna pieza con texto** (la app no tiene voces: «ninguna por ahora»).

---

## Acento: los tonos, calculados en el repo

| Tono | Hex | Uso | Ratios (los que da `docs/marca.md`) | Estado |
|---|---|---|---|---|
| **Vivo** | `#4391d7` | marcador activo, borde de selección, filete bajo la barra | tinta `#13212b` encima 4,90 | calculado en el repo |
| **Oscuro** (texto en oscuro) | `#4391d7` | texto de acento en tema oscuro | 5,41 sobre `--fondo`; 5,01 sobre `--superficie`; 4,73 sobre `--superficie-2` | calculado en el repo; es el vivo |
| **Hondo** (texto en claro) | `#2577bb` | texto de acento en claro; bloques con texto blanco | 4,61 sobre `--papel`; blanco encima 4,74 | calculado en el repo |

- El acento marca la vista activa, el título y la selección. **No significa nada.**
- En claro, el texto de acento **nunca** sobre `--superficie-2` (4,35:1); el marcador activo y el filete, en el vivo.
- Aquí **no hay `tonos.py`**: el `tonos.py` del evaluator, con su regla, da el hondo `#2878bd`, no `#2577bb`; el mismo
  tono con la croma recortada distinto. Hasta aclarar cuál es la referencia, **valen los hex del repo**.

## Interfaz: tokens y reglas

**Heredado sin cambiar un valor** (neutros del Portal tal cual): `--fondo` `#0d171e`/`#fbfcfd`, `--superficie`
`#111f29`/`#ffffff`, `--superficie-2` `#16242e`/`#f1f6f9`, `--borde` `#2b3d49`/`#b9cbd6`, `--tinta` `#e6eef3`/`#13212b`,
`--tinta-2` `#9fb2bf`/`#4a5c69`, `--texto-3` `#7d919e`/`#5a6d7a` (oscuro/claro).

**Propio:**

| Regla | Valor | Estado |
|---|---|---|
| Tema | Sigue el del sistema; **sin tema del sistema, oscuro** (herramienta de ratos largos, en la Deck; contra la regla 1 del Portal). Interruptor en Ajustes: Sistema (por defecto), Claro u Oscuro; se aplica al instante y se guarda en `state.json` (`theme`) | propio (MARCA-3) |
| Tema en Linux | winit no da el tema del sistema; la app lee `org.freedesktop.appearance color-scheme` del portal XDG (`mundy` 0.2.3) | propio; comprobado en el código el 2026-12-11 (`docs/marca.md`) |
| Sin rojo | Fallo, rechazo y peligro, en magenta `--peligro`, siempre con ✗ | propio (como GVADE y GVTerm) |
| Esquinas y bordes | Rectas en todo salvo el **chaflán de 10 px en los botones** (esquina superior derecha cortada a 45°, como el de GVADE); borde de 1 px `--borde`; ninguna sombra en la v0.1 | propio |
| Ventana | Diseñada a 1280×800 (la Deck), usable desde 960×600; objetivo táctil de 44 px en botones y filas | propio |
| Movimiento | Nada se mueve solo; «cargando» es texto; sin transiciones en la v0.1 | propio |
| Campos y barras | Los de Freya, con su tema por defecto en los dos casos | propio |

**Estados de un Mensaje** (siempre icono + texto, nunca solo color; el texto es el valor de la CLI tal cual; todos
≥ 4,5:1 sobre los tres fondos de su tema, `docs/marca.md`):

| Estado | Icono | Oscuro | Claro | Origen |
|---|---|---|---|---|
| `open` | ○ | `--tinta-2` `#9fb2bf` | `#4a5c69` | propio |
| `seen` | ◐ | `--tinta-2` | `--tinta-2` | propio |
| `waiting` | ▲ | ámbar `#e0a526` | `#8a5a00` | GVTerm, vía ADE |
| `accepted` | ● | `--celeste` `#1aa6df` | `#0072a8` | Portal |
| `delivered` | ✓ | `--ok-texto` `#8fb09e` | `#3f5a4b` | Portal |
| `closed` | ✓ | `--texto-3` `#7d919e` | `#5a6d7a` | propio |
| `rejected` | ✗ | `--peligro` `#f27ab0` | `#a3135f` | Portal |
| `withdrawn` | – | `--texto-3` | `--texto-3` | propio |
| `published` | ◆ | `--tinta-2` | `--tinta-2` | propio |

«Sin actualizar» (`stale`): ▲ ámbar. Un error de la CLI: ✗ en `--peligro`, con su código y su motivo.

**Voz:** la del ADE: tú, frases cortas, términos de `GLOSSARY.md`, sin exclamaciones ni emoji.

## Lo prohibido

La lista del Portal (resplandores, desenfoque, degradados, sombras difusas, colores fuera de los tokens), más el rojo,
un estado solo por color y darle significado al acento.

## Recursos: piezas

Pedidos por `gvsd` el 2026-12-08: R1 al Portal (**P-2nwger**); R2 a R5 a Galivelop IG (**P-f74xyc**). Entregados y
copiados al repo de GVSDealer (H6). Esta hoja no tiene prompts: los de R2 a R5 son los de la entrega de Galivelop IG
(`entregas/gvsdealer/`), que este encargo no ha leído (otro repo, `79f673f`).

| # | Recurso | Medidas y forma | Dónde va (en el repo del producto) | Estado |
|---|---|---|---|---|
| R1 | Monograma GVSD con el acento `#4391d7` | SVG 128×128, la forma de §J del Portal; lo redibuja `scripts/monogramas.py` del Portal | Portal: `public/marca/monogramas/galivelop-shared-dealer.svg`; repo: `docs/marca/gvsd.svg` | entregado |
| R2 | Icono de la app | PNG 32, 64, 128, 256, 512 y `.ico` (16, 24, 32, 48, 64, 256 px; los pequeños, redibujados) | `app/crates/gvsd-app/assets/icono-<lado>.png` e `icono.ico` | entregado: en los paquetes (AppImage, `.deb`) y el instalador NSIS; la ventana y el `.exe`, aún sin icono |
| R3 | Arte de Steam | cápsula 600×900, cabecera 460×215, fondo 1920×620 | `docs/marca/steam/` | entregado (más `r3-cabecera-q2013.png`, el grabado de partida) |
| R4 | Cabecera del instalador (NSIS) | BMP 24 bits 150×57, fondo blanco, R1 a la derecha, sin texto | `app/crates/gvsd-app/assets/instalador-cabecera.bmp` | entregado |
| R5 | Lateral del instalador (NSIS) | BMP 24 bits 164×314, fondo `#0d171e`, R1 arriba y el grabado de la familia, sin texto | `app/crates/gvsd-app/assets/instalador-lateral.bmp` | entregado |
| R6 | `og` y tarjeta social de GitHub | `social` 1200×630 (1280×640 por `gimg export`) | no hay | no hay: el repo no lo pide |
| R7 | Lockup horizontal y vertical | sin generar: `gimg brand lockup` | no hay | pendiente |

La persona autorizó (2026-12-10) a pedir sin consultarle las imágenes que necesite la app o el instalador a Galivelop
IG y las voces a Galivelop VG, como Petición con `gvsd send` (skill `gvsd-send`).

---

## Familia Galivelop: lo que hereda y cómo se comprueba

| # | Comprobación | Resultado |
|---|---|---|
| 1 | Tres hex del acento, con ratios; ninguno bajo 4,5 donde el método lo exige | **Pasa**, con los hex del repo: vivo `#4391d7`, hondo `#2577bb` (4,61; blanco 4,74), oscuro `#4391d7` (5,41) |
| 2 | Papel, tinta, filete, retícula, tipografías y chaflanes coinciden con el Portal | **Pasa por remisión**; neutros tal cual. Chaflán de botones 10 px (el del Portal), sin chaflán en tarjetas (no hay) |
| 3 | Frase de paleta del Portal con el acento en el lugar del alga | **[P]**; las piezas entregadas no la citan en este repo |
| 4 | Logo: cuadrado plano del acento, chaflán 28/128, trazo 12/128, salido de gimg | **Pasa en lo hecho** (R1); el cuadrado va de fondo del acento y trazo blanco, no del hondo (`docs/marca.md`, «Nombre y monograma») |
| 5 | Iconos de una tinta, sin relleno, nodos huecos, legibles a 24 px | **Entregado** (R2, con tamaños pequeños redibujados); sin revisar aquí contra la regla |
| 6 | Nada de «Prohibido en toda la familia» | **Pasa**, y se añade el rojo |

---

## 0. Ficha

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nombre de marca | Obl. | «GVSDealer» (Galivelop Shared Dealer); monograma «GVSD» | `docs/marca.md`; ver duda sobre «Share» en el README |
| Nombre en código | Obl. | `galivelop-shared-dealer`; módulo y orden `gvsd` | `README.md` |
| Fuente de verdad | Rec. | `galivelop-shared-dealer`, rama `claude/v0.5-pedidos`, `c9ec568`; el README dice beta v0.4 y que la 1.0.0 la terminará | sección 13 |
| Quién decide | Obl. | La persona (Q-45 a Q-47 de `docs/questions.md`) | repo de GVSDealer |
| Fecha de la hoja | Rec. | 2026-12-15; abierta | — |
| Familia visual | Rec. | `Galivelop` | regla de la persona; `../portal/hoja.md` |
| Hereda de | Opc. | Portal, por su hoja (Portal `7fc0357`); modelo de app: GVADE | heredado |

## 1. Identidad

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Propósito | Obl. | Coordina trabajo entre repositorios: cuando un repo necesita algo de otro lo pide por GVSDealer, que guarda el mensaje, lo entrega al repo destino y sigue su estado hasta cerrarlo | `README.md` |
| Lema | Rec. | No hay | — |
| Tono | Rec. | Corto, de herramienta; tú informal | `docs/marca.md`, «Voz» |
| Idiomas | Opc. | Diseño y documentación interna en castellano; README en inglés; idioma de la app, no consta | `README.md`; no hay |
| Campo semántico | Opc. | Dentro: mensaje, petición, repo, entrega, estado, aceptado, cerrado, repo de datos. Fuera: no hay | `GLOSSARY.md` *(no leído aquí)*; estados de `docs/marca.md` |

## 2. Ética en imagen

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nunca se muestra | Obl. | Lo vetado en toda la familia (personas, manos, rostros, robots, cerebros, cohetes, gráficas de crecimiento, banderas, lugares reales); además, propio: rojo | `../portal/hoja.md`; `docs/marca.md` |
| Personas y rostros | Rec. | Nunca | heredado |
| Promesas | Rec. | Ninguna pieza afirma una versión: el README dice «beta» | `README.md` |

## 3. Paleta

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Fondo | Rec. | Oscuro `#0d171e` (por defecto); claro `#fbfcfd` | heredado; `docs/marca.md` |
| Texto | Rec. | `#e6eef3` sobre oscuro; `#13212b` sobre claro | heredado |
| Acento | Obl. | «Azul acero»: vivo `#4391d7`, hondo `#2577bb`, oscuro `#4391d7` | calculado en el repo |
| Acentos en imagen | Rec. | 1) cerúleo `#0072a8` y sus tonos (el mar); 2) tinta; 3) un toque del acento | heredado; **[P]**, con la duda sobre su parecido con el cerúleo |
| Resto de la paleta | Rec. | La del Portal (neutros de arriba, peligro, «hecho»); ámbar solo para «waiting» | heredado |
| Combinaciones | Rec. | Las del Portal; texto de acento claro nunca sobre `--superficie-2` | heredado; propio |
| Prohibidos | Rec. | Lo de la familia, el rojo y el acento con significado | propio |
| Degradados | Opc. | Ninguno | heredado |

## 4. Logo

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Símbolo SVG | Obl. | `docs/marca/gvsd.svg` en el repo del producto, copia de la entrega del Portal (`2539982`); el Portal lo dibujó primero con el celeste provisional y se redibujó con `#4391d7` (R1). Este encargo no ha leído el SVG | `docs/marca.md`, R1 |
| Lockup | Rec. | No hay | pendiente |
| Variante clara y oscura | Rec. | No hay dato propio; el cuadrado va de fondo del acento y trazo blanco, igual en los dos temas *(suposición)* | `docs/marca.md`, «Nombre y monograma» |
| Tamaño mínimo y margen | Rec. | Heredado: `S` ≥ 32 px (horizontal), ≥ 48 px (vertical); símbolo solo hasta 16 px | heredado |
| Usos prohibidos | Opc. | Degradado, sombra, redondeo, nombre en el acento | heredado |

## 5. Tipografía

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Familia de titular | Rec. | No se usa en la app | `docs/marca.md`, «Tipografía» |
| Familia de texto | Rec. | Literata (cuerpo de un Mensaje); JetBrains Mono (interfaz, ids, repos, fechas, tablas) | heredado |
| Licencia y archivo | Rec. | Variables y dentro del binario (`app/crates/gvsd-app/assets/fonts/`), con su licencia OFL; la del sistema, de respaldo | `docs/marca.md` |
| Tracking y mayúsculas | Opc. | Escala 12 / 14 / 18 px (`TEXT_SMALL`, `TEXT`, `TEXT_TITLE`) | `docs/marca.md` |

## 6. Escenas y motivos

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Motivos Sí | Obl. | **No hay motivo propio fijado.** Lo entregado: el grabado de la familia con el acento. **[P]** de primera ronda: el mar grabado con una forma de «mensaje que pasa de un lado a otro» | **[P]** |
| Motivos No | Obl. | Rojo, personas, robots, cerebros | propio + heredado |
| Palabras vetadas | Obl. | Las del Portal (`transparent`, `exactly`, `sky blue`, `ethics`, `nautical`) y `red` | heredado + propio |
| Estilo de imagen | Rec. | Los bloques [MAR], [PAPEL] y [LÍNEA] del Portal | heredado |
| Lenguaje de forma | Opc. | Esquinas rectas salvo el chaflán de 45° de los botones, un grosor en iconos, nodos huecos | heredado; `docs/marca.md` |

## 7. Luz y atmósfera

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Dirección de la luz | Rec. | No hay: grabado plano a dos tintas | heredado |
| Momento y clima | Rec. | Mar en calma; sin cielo ni horizonte | heredado |
| YAVG / SATAVG | Rec. | No hay rango propio; los del Portal, a medir | *(suposición)* |

## 8. Referencias de marca

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Imágenes de marca | Rec. | Propias: `docs/marca/steam/` (cápsula, cabecera, fondo, `r3-cabecera-q2013.png`) y los BMP del instalador. De la familia: las del Portal | `docs/marca.md`; archivos del repo del producto |

## 9. Formatos y piezas

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Perfiles | Obl. | Los del Portal; los de Steam, icono e instalador, propios (ver «Recursos») | heredado + propio |
| Zona reservada | Obl. | Sin texto compuesto en lo entregado | `docs/marca.md` |
| Composición por perfil | Rec. | No hay `compose` | heredado |
| Borrador | Opc. | `draft {scale 0.5, steps 4}` | heredado |
| Prioridad | Rec. | 1) icono en la ventana y el `.exe` (hoy sin icono); 2) lockup; 3) `og` | **[P]** |

## 10. Textos de composición

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Titular | Obl. | No hay pieza compuesta ni lema | no hay |
| Subtítulo | Rec. | «Coordina el trabajo entre repositorios.» (de `README.md`) | **[P]** |
| Variaciones | Rec. | No hay | — |

## 11. Entrega

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Carpeta de entrega | Obl. | La del proyecto `portal` para lo nuevo; lo ya entregado vive en `entregas/gvsdealer/` de Galivelop IG | `docs/marca.md` |
| Nombre del archivo | Rec. | `{key}-{profile}.png` (lo nuevo); los entregados, con los nombres de su repo | heredado; `docs/marca.md` |
| Dónde se publica | Rec. | Ventana, lanzador de la Deck, paquetes AppImage y `.deb`, instalador NSIS, menú Inicio; Steam si se añade como juego no Steam; README | `docs/marca.md` |
| Otras piezas que hace otro sistema | Rec. | Los colores viven en `app/crates/gvsd-app/src/tokens.rs`; no son piezas de marca | `docs/marca.md`, «Dónde se aplica» |
| Conversión final | Opc. | `gimg export` a WebP, ICO y 1280×640 | heredado |

## 12. Aceptación

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Veredicto | Obl. | La persona; lo aprobado va a `piloto/` | regla de la persona |
| Contraste del texto | Rec. | Los ratios de «Acento» y «Estados»; dos tests del repo comprueban los de cada tema y otro rechaza colores fuera de `tokens.rs` | calculado en el repo |
| Umbrales de medida | Rec. | Sin número propio: que el acento dé `#4391d7` y no pase de «un toque» | *(suposición)* |
| Cuándo se da por bueno | Opc. | Con «sí» de la persona; lo que no salga en 2-3 intentos se apunta en troubleshooting | regla de la persona |

## 13. Fuentes de verdad

- galivelop-shared-dealer `c9ec568` (`claude/v0.5-pedidos`): `docs/marca.md` (toda la hoja de marca),
  `docs/questions.md` (Q-45 a Q-47), `README.md`, `docs/marca/gvsd.svg`, `docs/marca/steam/` (solo se listó).
- Portal, por su hoja en este repo `4a2f6335`: `docs/marcas/portal/hoja.md`; GVADE: `../galivelop-ade/hoja.md`.
- Molde: `docs/marcas/galivelop-evaluator/hoja.md` (este repo, `4a2f6335`).

**Lo que la configuración no refleja aún:** `brand.palette` del proyecto `portal` no lleva `#4391d7` ni `#2577bb`; no hay
`examples/galivelop-shared-dealer/`.

## 14. Lista de comprobación de lo obligatorio

| # | Comprobación | Resultado |
|---|---|---|
| 1 | `name` válido | `galivelop-shared-dealer`: pasa |
| 2 | Propósito en una frase | pasa (sección 1) |
| 3 | «Nunca se muestra» no vacío | pasa |
| 4 | Paleta con ≥ 3 hex y roles | pasa (8 hex propuestos) |
| 5 | Símbolo SVG | hay (`docs/marca/gvsd.svg`, R1) |
| 6 | Familia de titular instalada | no aplica: la app no usa titular |
| 7 | Motivos Sí y No, vetadas | **a medias**: sin motivo propio fijado |
| 8-9 | Reglas de prompt | las del Portal |
| 10 | Perfiles múltiplos de 64 con destino | pasa (los del Portal) |
| 11-12 | Zona reservada y titular | sin piezas compuestas |
| 13 | `delivery.dir` relativa | pasa (la del Portal) |
| 14 | «Quién decide» | pasa |
| 15-16 | Hex en `brand.palette`; destinos | no: falta añadir el acento |

## 15. Huecos que tocan a este proyecto

- No hay proyecto de gimg para GVSDealer; el acento no está en `brand.palette`.
- El nombre de color «steel blue» es *(suposición)*.
- El motivo gráfico propio no está decidido.
- El azul acero, en imagen, se parece al cerúleo del mar (matiz 248 frente a 233).
- El icono de la ventana y del `.exe` no está puesto aún.
- El nombre aparece como «Galivelop Shared Dealer» (`docs/marca.md`) y «Galivelop Share Dealer» (`README.md`).
- Los hondos del repo y los del `tonos.py` del evaluator no coinciden en un dígito.
- El monograma de cuatro letras («GVSD») con el trazo de la familia: los hermanos de dos letras decidieron que tres
  «se empastan» a 16-32 px (decisión 5 del evaluator); el repo ya lo entregó así y se ve en R2 con los tamaños pequeños
  redibujados.
