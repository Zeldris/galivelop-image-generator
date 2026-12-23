# Marca de Galivelop IG

Hoja madre: `docs/marca.md` del repo `portal-galivelop` (Portal). **Lo que no está aquí sale de allí**; esta página
dice solo lo que cambia en este proyecto: en la familia Galivelop, el acento del proyecto va donde el Portal usa el alga.
El detalle y los cálculos están en [`marcas/galivelop-image-generator/hoja.md`](marcas/galivelop-image-generator/hoja.md)
(la «hoja»; su r10 se declara propuesta, y la interfaz ya lleva sus colores, `gvig/ui/css/tokens.css`).

## Nombre y monograma

- Nombre de marca: «Galivelop IG», siglas «GVIG» (`docs/plan.md`, D38). La orden y el paquete son `gvig`, antes `gimg`
  (renombrado en la 0.15.0, `tests/test_gvig_rename.py`).
- Monograma: **«GVIG»** (decisión de la persona, 2026-12-23; sustituye al «IG» del 2026-11-12). Lo recoge también la hoja
  madre, «J. Monogramas de los proyectos». El SVG está en el Portal,
  `public/marca/monogramas/galivelop-image-generator.svg`; en este repo aún no hay copia. `gvig/ui/assets/gvig.svg` es el
  símbolo anterior (hoja, D25): no usarlo en piezas nuevas.

## Acento

| Tono | Hex | Uso | De dónde sale |
|---|---|---|---|
| Vivo | `#7C5CD6` | filetes, puntos, lo elegido | hoja, «Acento»; `examples/galivelop-image-generator/marca.json` |
| Hondo | `#7C5CD6` (el mismo) | bloques con texto blanco (4,82:1) | hoja, «Acento» |
| Texto, tema claro | `#7453cc` | acento cuando es texto | `gvig/ui/css/tokens.css` |
| Texto, tema oscuro | `#9577f3` | acento cuando es texto | `gvig/ui/css/tokens.css` |

Una sola cosa en violeta por pantalla: lo elegido (hoja, sección 3).

## Temas

Sin cambios: los de la hoja madre, claro por defecto (hoja, «Interfaz»).

## Tipografías

Sin cambios: las de la hoja madre. Archivos en `gvig/ui/fonts/`: `BigShouldersDisplay.ttf` (títulos), `Literata.ttf`
(texto) y `JetBrainsMono.ttf` (datos), licencia en `OFL.txt`.

## Formas y movimiento

Sin cambios: los de la hoja madre. Solo son redondos el punto de estado y el indicador de espera (hoja, «Interfaz»).

## Motivo

**La fila de miniaturas y la elegida** (decisión de la persona, 2026-12-23): una ventana de aplicación con una fila de
miniaturas; una se marca con un visto y se pone violeta. El violeta va en la elegida y en nada más. Es lo que se mueve en
los vídeos del proyecto. Elige la persona, no la IA: la escena no puede sugerir lo contrario. Si lleva una cifra
(intentos hechos, elegidos), es real.

## Arte

La portada del proyecto en la web: `public/proyectos/galivelop-image-generator/portada.webp` del repo `portal-galivelop`
(hoja madre, «Entregados», «32 (mar q1670)»). En este repo no hay ilustración grande de la identidad vigente.

## Voz

Técnica, sobria y honesta con el estado real; nunca vende ni habla de «magia»; frases cortas, datos antes que adjetivos
(hoja, sección 1). Palabras del proyecto: pedido, intento, candidata, elegida, cola, entrega (`GLOSSARY.md`); evitar
render, job y cliente (hoja, sección 1). El lema «Pide, prueba, elige.» es propuesta, **pendiente** (hoja, sección 1).

## Prohibido

Además de lo que prohíbe la hoja madre (hoja, secciones 2 y 3):

- Cámaras, pinceles, paletas, lienzos, chispas o «magia» de IA, artistas sustituidos y obras reconocibles.
- El celeste del Portal como acento, salvo el enlace «parte de Galivelop».
- Texto en tinta sobre el acento, violeta neón o magenta, y los violetas anteriores (`#5B34C9`, `#A78BFA`, `#8B5CF6`)
  en piezas nuevas.

## Dónde se aplica

Interfaz (`gvig/ui/`), README, textos y piezas del proyecto (`docs/plan.md`, D38), vídeos incluidos (skill
`gw-media-video`).
