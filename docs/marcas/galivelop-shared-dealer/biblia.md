# Biblia de estilo: GVSDealer (Galivelop Shared Dealer)

Todo lo que hace falta para crear una pieza de GVSDealer sin volver a leer su repo. **Abierta, 2026-12-15.** GVSDealer es
un producto de la familia Galivelop: hereda del Portal papel, tinta, tipografías, lockup común y estilo de imagen; lo único
propio es el acento y las reglas de su app (modelo: GVADE). El detalle y los ratios están en [`hoja.md`](hoja.md); ante
cualquier diferencia manda la sección «Familia Galivelop» de [`../portal/hoja.md`](../portal/hoja.md). Estados como en
[`../README.md`](../README.md): sin marca sale del repo (`galivelop-shared-dealer`, rama `claude/v0.5-pedidos`,
`c9ec568`); **[P]** es propuesta; *(suposición)* se comprueba en una ronda.

## 1. Esencia

- **Qué es:** coordina el trabajo entre repositorios: un repo pide algo a otro por GVSDealer, que guarda el mensaje, lo
  entrega y sigue su estado hasta cerrarlo (`README.md`). Beta v0.4.
- **Lema:** no hay.
- **Para quién:** quien trabaja con varios repos de la familia y quiere pedidos trazables entre ellos.
- **Valores:** trazabilidad del mensaje (estado visible, el valor de la CLI tal cual), herramienta de ratos largos.
- **Nunca se muestra:** lo vetado en la familia y el rojo.

## 2. Paleta

| Rol | Hex | Uso |
|---|---|---|
| Fondo | `#0d171e` (claro `#fbfcfd`) | **Oscuro si el sistema no dice otro**; heredado |
| Tinta | `#e6eef3` (claro `#13212b`) | Línea y texto; heredado |
| Cerúleo | `#0072a8` (y sus tonos) | El mar; heredado |
| **Acento vivo, «azul acero»** | `#4391d7` | Marcador activo, borde de selección, filete bajo la barra; texto de acento en oscuro (5,41:1 sobre `--fondo`) |
| **Acento hondo** | `#2577bb` | Texto de acento en claro (4,61); bloques con texto blanco (4,74) |

- **Por qué este acento:** matiz OKLCH 248, croma 0,13, entre el celeste del Portal (233) y workflow (263); los huecos
  más anchos (ámbar, magenta, rojo) tenían otro significado en la familia.
- **El acento no significa nada.** Los estados del Mensaje (`open`, `seen`, `waiting`, `accepted`, `delivered`, `closed`,
  `rejected`, `withdrawn`, `published`) tienen sus colores, con icono y texto.
- **Sin rojo:** fallo, rechazo y peligro, en magenta `--peligro` con ✗.
- **En imagen generada:** cerúleo, papel y tinta; el acento, «a touch of», con la duda de que se parece al cerúleo.
- **Prohibidos:** texto de acento claro sobre `--superficie-2` (4,35:1), degradados, resplandores, colores fuera de las
  tintas, rojo.

## 3. Tipografía

Heredada: **JetBrains Mono** (interfaz, ids, repos, fechas, tablas), **Literata** (cuerpo de un Mensaje); Big Shoulders no se
usa. Escala 12 / 14 / 18 px. Ninguna imagen lleva texto.

## 4. Logo

- **Hay monograma:** GVSD (cuadrado de 128 con chaflán de 28 arriba a la derecha, acento de fondo, trazo blanco),
  `docs/marca/gvsd.svg` en el repo del producto; entregado por el Portal con `#4391d7` (R1).
- **Lockup:** no hay; el común de la familia, de `gimg brand lockup`.
- **Mínimos:** `S` ≥ 32 px en horizontal, ≥ 48 px en vertical; símbolo solo hasta 16 px.
- **Prohibido:** degradado, sombra, redondeo, estirar, rotar, nombre en el acento.
- **Icono de la app:** entregado por Galivelop IG (PNG 32 a 512 px y `.ico`); aún falta en la ventana y el `.exe`.

## 5. Forma e iconografía

Esquinas rectas en todo salvo el chaflán de 10 px de los botones (esquina superior derecha, 45°). Borde de 1 px `--borde`;
ninguna sombra en la v0.1. Iconos de línea simple, una tinta, nodos huecos. Nada se mueve solo; «cargando» es texto.

## 6. Voz y frases

- **Tono:** corto, de herramienta; tú informal; términos de `GLOSSARY.md`; sin exclamaciones ni emoji.
- **Campo semántico:** mensaje, petición, repo, entrega, estado, repo de datos. Fuera: no hay.
- **Frases:** no hay lema; las frases se escriben en la primera ronda.

## 7. Estilo de imagen (para gimg)

- **Dos registros, los del Portal:** grabado de carta náutica a dos tintas para lo grande; línea simple para iconos.
  Z-Image (`zimage-turbo-q6`, 8 pasos, cfg 1.0); FLUX para bocetos.
- **Motivo propio: no hay.** Lo entregado: el grabado de la familia con el acento.
- **Sí:** agua en calma, isobatas, zonas limpias en positivo. **No:** rojo, personas, resplandores, cielo, horizonte,
  marcos, texto.
- **Palabras vetadas:** las del Portal (`transparent`, `exactly`, `sky blue`, `ethics`, `nautical`) y `red`.
- **Croma de recorte:** `#ff00ff` *(suposición)*.

## 8. Prompts

Ninguno en este repo: los de lo entregado están en `entregas/gvsdealer/` de Galivelop IG (no leído aquí). Plantilla:

```
[sujeto y dónde está] [zona limpia, en positivo] [bloque del registro: MAR, PAPEL o LÍNEA, literal] No photographic
rendering, no glow, no gradient, no text, no letters, no numbers, no watermark, full-bleed edge to edge, no border, no
frame. Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and shades, off-white #fbfcfd, ink
grey #13212b and a touch of steel blue #4391d7.
```

## 9. Formatos y piezas

| Pieza | Perfil / medidas | Estado |
|---|---|---|
| Monograma GVSD (R1) | SVG 128×128 | entregado |
| Icono de la app (R2) | PNG 32 a 512 px, `.ico` 16 a 256 px | entregado; falta en la ventana y el `.exe` |
| Arte de Steam (R3) | cápsula 600×900, cabecera 460×215, fondo 1920×620 | entregado |
| Cabecera del instalador (R4) | BMP 24 bits 150×57, fondo blanco | entregado |
| Lateral del instalador (R5) | BMP 24 bits 164×314, fondo `#0d171e` | entregado |
| Lockup | sin generar (`gimg brand lockup`) | pendiente |
| `og` y tarjeta social | `social` 1200×630 (1280×640) | no hay |

## 10. Fuentes

- galivelop-shared-dealer `c9ec568` (`claude/v0.5-pedidos`): `docs/marca.md`, `docs/questions.md` (Q-45 a Q-47), `README.md`.
- Portal, por su hoja: `docs/marcas/portal/hoja.md` (este repo `4a2f6335`); GVADE: `../galivelop-ade/hoja.md`.
