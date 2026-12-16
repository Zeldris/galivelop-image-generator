# Hoja de estilo mínima: galivelop-terminal (GVTerm)

> **Producto de la familia Galivelop.** GVTerm sigue la hoja del Portal ([`../portal/hoja.md`](../portal/hoja.md),
> «Identidad vigente», «Familia Galivelop: lo que heredan los productos») y solo pone **su acento (índigo), su monograma
> (GVT) y lo propio de una terminal**. Donde esta hoja y la del Portal digan cosas distintas en algo heredado, **manda la
> del Portal** y esta se corrige. Todo gráfico nace de `gimg`; nada se dibuja a mano.

**Hoja escrita el 2026-12-15.** Estados como en [`../README.md`](../README.md): **heredado** remite a la hoja del Portal;
**propio** solo vale para GVTerm y sale de su repo; **calculado** sale de `gimg.brandsheet.contrast` / de
[`../galivelop-evaluator/tonos.py`](../galivelop-evaluator/tonos.py); **[P]** es propuesta pendiente de la persona;
*(suposición)* se comprueba en una ronda.

Commits de referencia, leídos con `git show`, **sin modificar nada**: galivelop-terminal `0aa1cb4` (2026-12-15),
`docs/marca.md`; Portal, el que cita su hoja (`7fc0357`); este repo `4a2f6335` (`claude/fm-i`).

**Lo primero que hay que saber:** GVTerm **sí tiene marca propia**: acento índigo (`#6C5CE7` vivo, `#8f82ee` claro,
`#5341c9` hondo) y monograma **GVT** (aprobado, pieza 59, 2026-12-05: G, V y T en una fila, remates rectos). Las imágenes
ya están entregadas (P-pjh5mp, 2026-12-09, image-generator `09f8801`, `entregas/galivelop-terminal/`). No se piden más
desde aquí salvo lo que cambie la persona.

---

## Identidad vigente: lo que gimg necesita

| Campo | Valor | Estado |
|---|---|---|
| Paleta | **Heredado:** papel `#fbfcfd` / `#0d171e`, tinta `#13212b` / `#e6eef3`, alga `#5d7a6a` / `#8fb09e`, filete `#b9cbd6` / `#2b3d49`, celeste `#0072a8` / `#1aa6df`, magenta (peligro) `#a3135f` / `#f27ab0` (el Portal; GVTerm usa `#e0559a` sobre oscuro, propio). **Propio: el índigo ocupa el lugar del alga como toque en imagen**, nunca bloque grande. Frase final propuesta: **«Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and shades, off-white #fbfcfd, ink grey #13212b and a touch of indigo violet #6C5CE7.»** | Portal «Paleta» y relación «Acento secundario»; `docs/marca.md` (`0aa1cb4`); el nombre «indigo violet» es *(suposición)*: se mide con `gimg measure` en la primera ronda |
| Acento: tres tonos | Vivo `#6C5CE7`, claro `#8f82ee` (texto sobre oscuro), hondo `#5341c9` (texto sobre claro) | **propio**, del repo; ratios recalculados: vivo 4,73 sobre papel y 3,73 sobre `#0d171e`; claro 5,69 sobre `#0d171e`; hondo 6,89 sobre papel; blanco sobre hondo 7,08 (calculado) |
| Tipografía | **Heredado:** Big Shoulders Display (titulares), Literata (texto), JetBrains Mono (datos). En la **terminal**, solo JetBrains Mono, recomendada y no impuesta. Ninguna imagen lleva texto | Portal; `docs/marca.md`, «Tipografía» |
| Modelo y parámetros | **Heredado:** Z-Image `zimage-turbo-q6`, 8 pasos, cfg 1.0, euler; FLUX para bocetos | Portal «Modelo y parámetros» |
| Mar y tecnología | **Heredado.** Motivo propio de GVTerm: no hay (el repo no fija ninguno; el monograma es la pieza central) | Portal «Mar y tecnología»; motivo propio **[P]**, lo decide la persona |
| Dos registros de dibujo | **Heredado:** grabado a dos tintas para lo grande; línea simple para iconos y símbolo | Portal |
| Zonas limpias, recuentos, encuadre, versión oscura | **Heredado sin cambio** | Portal |
| Fondo y recorte | **Heredado.** Croma: `#00ff00` por defecto; el índigo no se confunde con el verde *(suposición)* | Portal «Fondo y recorte» |
| Perfiles | **Heredado:** los de `examples/portal/galivelop-images.json`; destinos propios en sección 9 | Portal «Perfiles» |
| Referencias aprobadas | Propia: el monograma GVT (pieza 59). Familia: las del Portal | `docs/marca.md`, «Nombre y monograma» |

**Cómo se escribe el prompt:** heredado entero del Portal (`../portal/hoja.md`, «Cómo se escribe el prompt»). **Propio de
GVTerm:** sin texto dentro de las imágenes, sin degradados ni esquinas redondeadas (Q-159 a Q-161 del repo); el acento
no significa nada, no es adjetivo del sujeto fuera del toque; ni rojo (el peligro es magenta), ni emojis, ni movimiento.

**Decisiones del repo que esta hoja recoge** (no son de esta hoja): índigo como acento y GVT como monograma (Q-19 a Q-22,
Q-34 a Q-40, Q-46 a Q-48, `docs/questions.md`); pieza 59 aprobada el 2026-12-05.

---

## 0. Ficha

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nombre de marca | Obl. | «Galivelop Terminal»; nombre corto «GVTerm» (órdenes `/gvterm`, paquete) | `docs/marca.md` l.10 |
| Nombre en código | Obl. | `galivelop-terminal` | nombre del repo |
| Fuente de verdad | Rec. | `galivelop-terminal` `0aa1cb4`, `docs/marca.md` | sección 13 |
| Quién decide | Obl. | La persona | regla del flujo |
| Fecha de la hoja | Rec. | 2026-12-15 | — |
| Familia visual | Rec. | `Galivelop` | `docs/marca.md` l.3-6 |
| Hereda de | Opc. | Portal Galivelop, por su hoja (`../portal/hoja.md`, `7fc0357`) | heredado |

## 1. Identidad

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Propósito | Obl. | Temas de terminal con la paleta de la familia, un mod y un instalador para llevar Galivelop a la terminal (T5 Temas, T7 Instalador, T9 mod) | `docs/marca.md` «Dónde se aplica»; el propósito completo, en el README del repo (no leído: **[P]**) |
| Lema | Rec. | No hay | `docs/marca.md` no lo trae |
| Tono | Rec. | Técnico, sereno, atlántico, artesano, abierto (los del Portal); tuteo, frases cortas, llano, sin prometer lo que no existe | `docs/marca.md` l.3-5, «Voz» |
| Idiomas | Opc. | `es`, `en` (cambio ES/EN en el Instalador); términos del glosario, en inglés su texto de pantalla | `docs/marca.md` l.87, «Voz» |
| Campo semántico | Opc. | Dentro: Tema, Estado, Nivel, Instalador, Mod, emulador, subagente. Fuera: exclamaciones, emojis | `GLOSSARY.md` del repo (no leído) y «Voz»; lo de fuera, `docs/marca.md` |

## 2. Ética en imagen

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nunca se muestra | Obl. | Lo vetado en toda la familia (Portal) y, propio: movimiento, spinners, parpadeo, colores fuera de la hoja, un color de Estado sin icono, significado dado al acento, el rojo (el fallo es magenta), emojis y exclamaciones | heredado + `docs/marca.md`, «Lo prohibido» |
| Personas y rostros | Rec. | Nunca | heredado |
| Promesas | Rec. | No prometer lo que no existe; cifras siempre con unidad; ninguna licencia que citar desde aquí | `docs/marca.md`, «Voz» |

## 3. Paleta

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Fondo | Rec. | `#fbfcfd` (claro; el Instalador sale en claro) y `#0d171e` (oscuro; el Tema de terminal sale en oscuro) | heredado |
| Texto | Rec. | Tinta `#13212b` sobre claro; `#e6eef3` sobre oscuro. Texto secundario: alga `#5d7a6a` / `#8fb09e` | heredado |
| Acento | Obl. | Índigo: vivo `#6C5CE7`, claro `#8f82ee`, hondo `#5341c9` | **propio**, del repo (`0aa1cb4`); ratios calculados con `gimg.brandsheet.contrast` |
| Acentos en imagen | Rec. | 1) cerúleo (el mar), 2) tinta, 3) un toque de índigo. No hay más | heredado; relación 7 del Portal |
| Resto de la paleta | Rec. | Filete `#b9cbd6` / `#2b3d49` (nunca texto). **Estado:** verde `#2e7d57` / `#3fb27f` (bien), celeste `#0072a8` / `#1aa6df` (en marcha), ámbar `#8a5a00` / `#e0a526` (atención), magenta `#a3135f` / `#e0559a` (fallo). Retícula `#eef3f6` / `#121e27`. Los 16 colores ANSI salen de aquí | **propio** (verde y ámbar son excepción de terminal; la familia no los tiene); `docs/marca.md` |
| Combinaciones | Rec. | Banda índigo hondo `#5341c9` con solo blanco encima (7,08:1); papel + tinta; texto sobre imagen sobre velo plano de tinta | `docs/marca.md` l.91-93; el velo, heredado |
| Prohibidos | Rec. | Lo de la familia; además colores fuera de la hoja, el rojo, y dar significado al acento | `docs/marca.md`, «Lo prohibido» |
| Degradados | Opc. | Ninguno (única excepción del repo: la retícula de 24 px del Instalador, en una regla con nombre) | `docs/marca.md` l.94-95 |

**Qué relación del Portal no se cumple o se desvía:** el vivo `#6C5CE7` da 3,73 sobre `#0d171e` (el Portal pide ≥ 4,5:1 al
vivo sobre el papel oscuro): GVTerm lo usa solo en barras, puntos, monograma y cursor, y el texto sobre oscuro es el
claro `#8f82ee` (5,69). Calculado con el método de `tonos.py`, el hondo saldría `#6554de` y la variante oscura `#786bf7`:
son distintos de los del repo; manda el repo y se apunta en las dudas.

## 4. Logo

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Símbolo SVG | Obl. | **Monograma GVT aprobado** (pieza 59, 2026-12-05): G, V y T en una fila, remates rectos, trazo 12/128, cuadrado de 128 con chaflán 28/128 arriba a la derecha, GVT blanco sobre índigo vivo. En el repo: `installer/app/iconos/fuente.svg` (puesto) y `gvt-una-tinta.svg` (`currentColor`, guardado). La copia de `Portal-Galivelop/public/marca/monogramas/galivelop-terminal.svg` es otro dibujo (GV sobre T) y **no vale** | `docs/marca.md` l.11-13, «Recursos» filas 1-2 |
| Lockup | Rec. | El común de la familia, de `gimg brand lockup`; no consta uno propio | heredado; no hay propio |
| Variante clara y oscura | Rec. | Una de una tinta por `currentColor` (claro y oscuro) y el símbolo en índigo vivo | `docs/marca.md`, «Recursos» fila 1 |
| Tamaño mínimo y margen | Rec. | Legible a 24 px (el GVT de una tinta); mínimos del lockup, los del Portal | `docs/marca.md`; heredado |
| Usos prohibidos | Opc. | Texto dentro de las imágenes, degradados, esquinas redondeadas | `docs/marca.md` l.131-132 |
| Logo fuera de la paleta | Opc. | No | — |

## 5. Tipografía

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Familia de titular | Rec. | Big Shoulders Display 800 en mayúsculas, interlineado 1,02 (solo fuera de la terminal) | heredado; `docs/marca.md` l.97, «Tipografía» |
| Familia de texto | Rec. | Literata (fuera de la terminal); JetBrains Mono en terminal y datos | heredado; propio: Tema que la recomienda sin imponerla |
| Licencia y archivo | Rec. | OFL las tres; el `.ttf` de Big Shoulders no consta instalado en el equipo | como en las demás hojas de la familia *(suposición)* |
| Tracking y mayúsculas | Opc. | Antetítulo mono de 12 px, `.06em`, filete de 28×1 px | `docs/marca.md` l.96-97 |

## 6. Escenas y motivos

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Motivos Sí | Obl. | El monograma GVT y los del Portal (mar grabado, isobatas, papel). **Motivo propio de escena: no hay** | **[P]**: la decide la persona si hace falta |
| Motivos No | Obl. | Los de la familia; propios: movimiento, interfaz de terminal falsa con color fuera de la hoja, emojis | heredado + `docs/marca.md` |
| Palabras vetadas | Obl. | Las del Portal (`transparent`, `exactly`, `sky blue`, personas, rostros, manos, robots, cerebros, cohetes, gráficas de crecimiento) y `red`, `emoji`, `spinner` | heredado; las tres últimas, **[P]** desde «Lo prohibido» |
| Estilo de imagen | Rec. | Los bloques del Portal ([MAR], [PAPEL], [LÍNEA]); sin «Style: … Mood: …» | heredado |
| Lenguaje de forma | Opc. | Chaflán solo arriba a la derecha (fichas 14 px, botones 10 px, banda 28 px), radios 0, retícula de 24 px | `docs/marca.md` l.96-97 |

## 7. Luz y atmósfera

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Dirección de la luz | Rec. | No hay: grabado plano a dos tintas | heredado |
| Momento y clima | Rec. | Mar en calma; sin cielo ni horizonte | heredado |
| YAVG / SATAVG | Rec. | No hay rango propio; los del Portal, a medir | *(suposición)* |

## 8. Referencias de marca

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Imágenes de marca | Rec. | Propia: GVT, pieza 59. Entregas P-pjh5mp, image-generator `09f8801`, `entregas/galivelop-terminal/`. Social 1280×640 «de la familia de la OG de Terminal del Portal»: **en la Entrega; falta subirla** a GitHub (*Settings*, la sube la persona) | `docs/marca.md` «Recursos» fila 6 |

## 9. Formatos y piezas

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Perfiles | Obl. | Los del Portal. Piezas del repo: símbolo SVG, PNG 16-512, `.ico` 16-256, BMP del NSIS (150×57 y 164×314), social 1280×640 | `docs/marca.md`, «Recursos» filas 1-6 |
| Zona reservada | Obl. | Sin texto en la imagen; zona limpia del Portal por perfil (`social`, tercio izquierdo) | heredado |
| Composición por perfil | Rec. | No hay `compose` | heredado |
| Piezas solo de logo | Rec. | Iconos PNG/ICO y BMP del NSIS desde `fuente.svg` (papel `#fbfcfd` con el símbolo) | `docs/marca.md` filas 3-5; hechas por el repo, no por el modelo |
| Borrador | Opc. | `draft {scale 0.5, steps 4}` | heredado |
| Velo, logo en la pieza, palancas extra | Rec. / Opc. | No hay | — |
| Prioridad | Rec. | Ninguna pendiente: lo hecho está en «Recursos»; falta subir el social | `docs/marca.md` |

## 10. Textos de composición

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Titular del primer perfil compuesto | Obl. | No hay pieza compuesta: ninguna imagen lleva texto | heredado |
| Subtítulo | Rec. | No hay | — |
| Variaciones | Rec. | Muestra de voz del repo: «2 subagentes en marcha» (sí); «¡Todo listo! 🎉» (no) | `docs/marca.md`, «Voz» |

## 11. Entrega

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Carpeta de entrega | Obl. | `entregas/galivelop-terminal/` en este repo; se copia al repo del producto (`installer/app/iconos/`) | `docs/marca.md` l.131 |
| Nombre del archivo | Rec. | `{key}-{profile}.png` | heredado |
| Dónde se publica | Rec. | `installer/app/iconos/` (iconos, BMP del NSIS); vista previa del repo en GitHub (falta subir); cabecera y banda del Instalador (aún provisional) | `docs/marca.md` «Recursos» |
| Otras piezas que hace otro sistema | Rec. | Las capturas del Instalador y del Mod, en el repo del producto; no se piden al generador. Audio: ninguno (se reabre con vídeo y locución, a `galivelop-voice-generator`) | `docs/marca.md` l.143-145 |
| Conversión final | Opc. | `gimg export` y los PNG/ICO/BMP del repo | heredado |

## 12. Aceptación

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Veredicto | Obl. | La persona; apunta en la bitácora de este repo | regla de la persona |
| Contraste del texto | Rec. | ≥ 4,5:1; en interfaz, los ratios de la tabla de acento y de Estado | calculado |
| Umbrales de medida | Rec. | Sin número propio *(suposición)* | — |
| Cuándo se da por bueno | Opc. | Aprobado el monograma y entregadas las piezas; falta subir el social | `docs/marca.md` |

## 13. Fuentes de verdad

- galivelop-terminal `0aa1cb4`: `docs/marca.md` (nombre y monograma l.8-13; acento l.15-24; paleta y Estado l.26-74;
  Instalador l.81-99; tipografía l.101-104; voz; prohibido; recursos l.127-145; dónde se aplica).
- Portal, por su hoja en este repo `4a2f6335`: `docs/marcas/portal/hoja.md` («Identidad vigente», «Familia Galivelop»).
- Ratios recalculados con `gimg.brandsheet.contrast`; método de tonos: `docs/marcas/galivelop-evaluator/tonos.py`.

**Lo que la configuración no refleja aún:** no hay `examples/galivelop-terminal/`; `brand.palette` del proyecto `portal`
no lleva el índigo.

---

## Dudas abiertas

1. Los tonos hondo y oscuro del repo (`#5341c9`, `#8f82ee`) no coinciden con los que da el método `tonos.py` (`#6554de`,
   `#786bf7`); manda el repo, la persona decide si se alinean.
2. El vivo no llega a 4,5:1 sobre `#0d171e` (3,73), a diferencia de lo que pide el Portal al vivo.
3. Motivo de escena propio de GVTerm: no hay; propósito y glosario del repo, no leídos.
4. Subir el social 1280×640 a GitHub (la persona).
