# Biblia de estilo: Galivelop Terminal (GVTerm)

Todo lo que hace falta para crear una pieza de GVTerm sin volver a leer su repo. **Escrita el 2026-12-15.** GVTerm es un
producto de la familia Galivelop: hereda del Portal papel, tinta, tipografías, lockup común y estilo de imagen; lo propio
es el acento índigo, el monograma GVT y las reglas de terminal. El detalle y los ratios están en [`hoja.md`](hoja.md);
ante cualquier diferencia manda la sección «Familia Galivelop» de [`../portal/hoja.md`](../portal/hoja.md). Estados como en
[`../README.md`](../README.md): sin marca sale del repo (`galivelop-terminal` `0aa1cb4`, `docs/marca.md`); **[P]** es
propuesta; *(suposición)* se comprueba en una ronda.

## 1. Esencia

- **Qué es:** Temas de terminal con la paleta de la familia, un Instalador y un mod (T5, T7, T9). **Nombre:** «Galivelop
  Terminal»; corto, «GVTerm» (órdenes `/gvterm`, paquete).
- **Carácter:** el del Portal: técnico, sereno, atlántico, artesano, abierto.
- **Voz:** tuteo y frases cortas, llano, sin prometer lo que no existe; cifras con unidad («12 k tokens», «3 min»); sin
  exclamaciones ni emojis. Así sí: «2 subagentes en marcha».
- **Nunca se muestra:** lo vetado en la familia; propios: movimiento (ni spinners ni parpadeo), colores fuera de la hoja,
  color de Estado sin icono, significado dado al acento, el rojo (el fallo es magenta), emojis.
- **Lema:** no hay.

## 2. Paleta

| Rol | Hex (claro / oscuro) | Uso |
|---|---|---|
| Papel | `#fbfcfd` / `#0d171e` | Fondo; heredado (el Instalador, claro; el Tema, oscuro) |
| Tinta | `#13212b` / `#e6eef3` | Texto; heredado |
| Alga | `#5d7a6a` / `#8fb09e` | Texto secundario; heredado |
| Filete | `#b9cbd6` / `#2b3d49` | Bordes; nunca texto; heredado |
| **Índigo vivo** | `#6C5CE7` | Barras, puntos, monograma, cursor. 4,73:1 sobre papel; 3,73:1 sobre `#0d171e` (calculado) |
| **Índigo claro** | `#8f82ee` | Texto sobre fondo oscuro (5,69:1) |
| **Índigo hondo** | `#5341c9` | Texto sobre fondo claro (6,89:1) y banda del Instalador con blanco encima (7,08:1) |
| Estado, verde | `#2e7d57` / `#3fb27f` | Bien o terminado, con ✓. Propio |
| Estado, celeste | `#0072a8` / `#1aa6df` | En marcha, con ●. Heredado |
| Estado, ámbar | `#8a5a00` / `#e0a526` | Atención, con ◌. Propio; distinto del acento de Galivelop Runtime (`#E3A008`) a propósito |
| Estado, magenta | `#a3135f` / `#e0559a` | Fallo o peligro, con ✗. Tono oscuro propio |

- **ANSI:** 16 colores que repiten los de esta tabla (rojo = magenta, verde = verde, amarillo = ámbar, azul = índigo,
  magenta = magenta, cian = celeste); lo brillante repite lo normal. Cursor índigo vivo; selección, fondo filete con texto
  tinta.
- **En imagen generada:** cerúleo, papel y tinta; el índigo, solo «a touch of», en el lugar del alga del Portal.
- **Prohibidos:** el acento con significado, el rojo, colores fuera de la hoja, degradados (salvo la retícula de 24 px
  del Instalador), resplandores, esquinas redondeadas.

## 3. Tipografía

En la **terminal**, JetBrains Mono (recomendada, no impuesta). Fuera de ella (Instalador, README, web), heredada: Big
Shoulders Display 800 en mayúsculas (interlineado 1,02) y Literata; datos en JetBrains Mono. Ninguna imagen lleva texto.

## 4. Logo

- **Símbolo:** monograma **GVT** aprobado (pieza 59, 2026-12-05): G, V y T en una fila, remates rectos, trazo 12/128, en
  un cuadrado de 128 con chaflán 28/128 arriba a la derecha, GVT blanco sobre índigo vivo. La copia del Portal
  (`monogramas/galivelop-terminal.svg`, GV sobre T) es otro dibujo y no vale.
- **En el repo del producto:** `installer/app/iconos/fuente.svg` (símbolo), `gvt-una-tinta.svg` (`currentColor`),
  `icon.ico`, PNG, BMP del NSIS.
- **Lockup:** el común de la familia (`gimg brand lockup`); no consta uno propio.
- **Prohibido:** texto en la imagen, degradado, esquinas redondeadas, estirar o rotar.

## 5. Forma e iconografía

Heredado: chaflán de 45° solo arriba a la derecha (fichas 14 px, botones 10 px, banda 28 px), radios 0, retícula de 24
px. Iconos de Estado: solo ✓ ● ◌ ✗. Antetítulo mono de 12 px, `.06em`, con filete de 28×1 px.

## 6. Voz y frases

Tuteo, frases cortas, términos del glosario (en inglés, su texto de pantalla). Frases de marca: no hay. Así no:
«¡Todo listo! 🎉».

## 7. Estilo de imagen (para gimg)

- **Heredado del Portal:** grabado de carta náutica a dos tintas para lo grande; línea simple para iconos y símbolo; Z-Image
  (`zimage-turbo-q6`, 8 pasos, cfg 1.0); FLUX para bocetos; bloques [MAR], [PAPEL] y [LÍNEA] literales.
- **Propio:** índigo como único toque; sin texto, sin movimiento, sin rojo. Motivo de escena propio: no hay **[P]**.
- **Palabras vetadas:** las del Portal (`transparent`, `exactly`, `sky blue`, personas, manos, rostros) y `red`, `emoji`,
  `spinner` **[P]**.
- **Frase de paleta propuesta:** «Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and
  shades, off-white #fbfcfd, ink grey #13212b and a touch of indigo violet #6C5CE7.» *(suposición el nombre del color)*.

## 8. Prompts

Ninguno propio pendiente: el GVT y las piezas del repo se entregaron con P-pjh5mp (image-generator `09f8801`). Plantilla
para uno nuevo, la del Portal con el índigo en el lugar del alga.

## 9. Formatos y piezas

| Pieza | Destino | Estado |
|---|---|---|
| GVT de una tinta (SVG) | cabecera y banda del Instalador | guardado; la cabecera aún usa el provisional |
| Símbolo GVT (SVG 128) | `installer/app/iconos/fuente.svg` | puesto |
| Iconos PNG 16-512 y `.ico` | `installer/app/iconos/` | puestos 32, 64, 128 y 512; `.ico` puesto |
| BMP del NSIS 150×57 y 164×314 | `installer/app/iconos/` | puestas |
| Imagen social 1280×640 | vista previa de GitHub | en la Entrega; falta subirla |

Capturas del Instalador y del Mod: las hace el repo. Audio: ninguno.

## 10. Fuentes

- galivelop-terminal `0aa1cb4`: `docs/marca.md` entero.
- Portal, por su hoja: `docs/marcas/portal/hoja.md` (este repo `4a2f6335`).
- Ratios recalculados con `gimg.brandsheet.contrast`; método de tonos en `../galivelop-evaluator/tonos.py` (da hondo
  `#6554de` y oscura `#786bf7`, distintos de los del repo; manda el repo).
