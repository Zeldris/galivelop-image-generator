# El taller y la cola, y el banco de trabajo (P-9nygag)

- **Modelo:** Z-Image Turbo (`z_image_turbo-Q6_K.gguf`), con GVIG, en local, 8 pasos.
- **Licencia:** Apache 2.0; permite publicar.
- **Tamaño:** se generan a 1344×768 y 768×1152; el PNG está ampliado al doble (Lanczos), sin detalle añadido. En el WebP, las de 16:9 miden 1600 px de ancho y los artesanos, 1536.
- **Punto de partida:** imágenes propias del mismo encargo (`examples/portal/referencias/`), nunca de otros autores.
- **Personas:** inventadas; no son retratos.

| Archivo (.png y .webp) | Qué es | Tamaño del PNG | Pedido e intento | Semilla | Nota |
|---|---|---|---|---|---|
| `85-taller-fragua-encendida` | Taller vacío, fragua encendida | 2688×1512 | `85-taller-encendido`, #2280 | 8510 | 9 |
| `85-taller-fragua-apagada` | Mismo encuadre, fragua apagada | 2688×1512 | `85-taller-apagado`, #2293 | 8530 | 9 |
| `85-artesano-voz` | Quien da voz, con bocina | 1536×2304, transparente | `85-artesano-voz-3`, #2289 | 8521 | 9 |
| `85-artesano-pintura` | Quien pinta, con el lienzo a la espalda | 1536×2304, transparente | `85-artesano-pintura-3`, #2292 | 8522 | 9 |
| `85-artesano-musica` | Quien hace música, con laúd | 1536×2304, transparente | `85-artesano-musica-3`, #2290 | 8523 | 9,5 |
| `85-artesano-imagen` | Quien proyecta imágenes, con linterna mágica | 1536×2304, transparente | `85-artesano-imagen-3`, #2291 | 8524 | 9 |
| `86-banco-trabajo` | El banco de trabajo | 2688×1512 | `86-banco-trabajo-d`, #2294 | 8622 | 9 |
| `85-escena-montada-referencia` | Los cuatro juntos, solo de referencia | 2688×1512 | montaje de las capas | — | — |

## Cómo montar las capas

En la referencia, sobre 2688×1512, cada figura va recortada a su contorno. Posición del centro (x), alto de la figura y línea de los pies (y):

| Artesano | x | Alto | Pies |
|---|---|---|---|
| voz | 235 | 930 | 1452 |
| pintura | 600 | 905 | 1440 |
| musica | 965 | 885 | 1430 |
| imagen | 1410 | 865 | 1420 |

La sombra bajo los pies es una elipse oscura y difuminada; no está en las capas sueltas.

## Textos

### 85-taller-fragua-encendida (#2280, semilla 8510, sobre imagen propia a fuerza 0.5)

Retocada por script sobre #2280: fuera las manchas oscuras, luz de la fragua más limpia.

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. The inside of an old stone craftsmen's workshop at night, empty, with nobody in it, wide frontal view, eye level, filling the picture to every edge: a plain back wall of large stones, thick wooden roof beams, a flat floor of wide stone slabs. On the right, one large brick forge with a wide hood and a bright fire in its open hearth, an anvil on a wooden block in front of it. In the back wall, one small arched window with the dark sea outside, and a long low workbench under it. The whole left half is a wide clear floor before a plain stone wall, quiet and dark. The fire is the only light, warm gold #b8862b on the bricks, the anvil, the beams and the slabs near it, fading to the left into very dark blue black #0d171e, where only thin cerulean #0072a8 and off-white #e6eef3 lines draw the stones. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 85-taller-fragua-apagada (#2293, semilla 8530, sobre imagen propia a fuerza 0.35)

Es la imagen de la fragua encendida, oscurecida por script, con el hogar frío de #2293. Encaja con la encendida punto por punto.

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. The inside of an old stone craftsmen's workshop late at night, empty, with nobody in it, wide frontal view, filling the picture to every edge. On the right, one large brick forge with a wide hood, its hearth cold and dark: no fire, no flame, no embers, only a few black burnt logs on grey ash. An anvil and stools near it. No lamp is lit. The whole room is in quiet, even, dim night light, very dark blue black #0d171e, drawn only with thin cerulean #0072a8 and off-white #e6eef3 lines. A small arched window with the dark sea outside. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 85-artesano-voz (#2289, semilla 8521, sobre imagen propia a fuerza 0.38)

El asa del farol está redibujada por script.

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. One single middle-aged woman, a herald, full body from cap to boots, seen from the side, walking pose at rest, turned to the right, standing alone, the whole figure inside the picture with clear space around. A big brass speaking horn with a wide bell hangs from a strap at the hip. The near hand holds the ring of a small lit oil lantern low in front, five fingers closed around the ring. Plain old working clothes: a flat cap, a leather apron, rolled sleeves, knee breeches, boots. One warm light from the right: gold #b8862b on the face, the chest and every edge that faces right; the back and all the left side in deep shadow, very dark blue black #0d171e with thin cerulean #0072a8 and off-white #e6eef3 hatching lines. Calm face with natural features, skin shaded with hatching, not white. Behind the figure, one flat plain pure green background #00ff00, the same green everywhere, with no floor, no shadow on the ground, nothing else. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 85-artesano-pintura (#2292, semilla 8522, sobre imagen propia a fuerza 0.38)

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. One single young man, a painter, full body from cap to boots, seen from the side, walking pose at rest, turned to the right, standing alone, the whole figure inside the picture with clear space around. A large blank stretched canvas, plain and empty, is strapped upright on the back with two leather straps. The near hand holds the ring of a small lit oil lantern low in front, five fingers closed around the ring. Plain old working clothes: a soft beret, a short smock, rolled sleeves, knee breeches, boots. One warm light from the right: gold #b8862b on the face, the chest and every edge that faces right; the back and all the left side in deep shadow, very dark blue black #0d171e with thin cerulean #0072a8 and off-white #e6eef3 hatching lines. Calm face with natural features, skin shaded with hatching, not white. Behind the figure, one flat plain pure green background #00ff00, the same green everywhere, with no floor, no shadow on the ground, nothing else. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 85-artesano-musica (#2290, semilla 8523, sobre imagen propia a fuerza 0.38)

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. One single old man with a short grey beard, a musician, full body from cap to boots, seen from the side, walking pose at rest, turned to the right, standing alone, the whole figure inside the picture with clear space around. A lute with a round pear-shaped body, a round sound hole and a slim neck with strings hangs on the back. The near hand holds the ring of a small lit oil lantern low in front, five fingers closed around the ring. Plain old working clothes: a knitted cap, a long pale apron, rolled sleeves, knee breeches, boots. One warm light from the right: gold #b8862b on the face, the chest and every edge that faces right; the back and all the left side in deep shadow, very dark blue black #0d171e with thin cerulean #0072a8 and off-white #e6eef3 hatching lines. Calm face with natural features, skin shaded with hatching, not white. Behind the figure, one flat plain pure green background #00ff00, the same green everywhere, with no floor, no shadow on the ground, nothing else. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 85-artesano-imagen (#2291, semilla 8524, sobre imagen propia a fuerza 0.38)

Quitado por script un resto de sombra entre las botas.

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. One single young woman with her hair tied back, a lanternist, full body from cap to boots, seen from the side, walking pose at rest, turned to the right, standing alone, the whole figure inside the picture with clear space around. A wooden magic lantern is strapped on the back: a box projector with a short straight brass lens barrel with a round glass lens pointing left and a small metal chimney on top. The near hand holds the ring of a small lit oil lantern low in front, five fingers closed around the ring. Plain old working clothes: a cap, a long dark waistcoat, rolled sleeves, knee breeches, boots. One warm light from the right: gold #b8862b on the face, the chest and every edge that faces right; the back and all the left side in deep shadow, very dark blue black #0d171e with thin cerulean #0072a8 and off-white #e6eef3 hatching lines. Calm face with natural features, skin shaded with hatching, not white. Behind the figure, one flat plain pure green background #00ff00, the same green everywhere, with no floor, no shadow on the ground, nothing else. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.

### 86-banco-trabajo (#2294, semilla 8622, sobre imagen propia a fuerza 0.72)

Tapadas por script las marcas de la placa que parecían letras.

Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast. Everything is drawn with visible parallel burin lines, like a banknote engraving. Flat lay: a dark wooden workbench seen exactly from above, the camera looking straight down, planks running from side to side and filling the whole picture to every edge, every object lying flat. In the centre, one wide empty space of bare wood in a warm gold #b8862b pool of lamplight, with nothing on it, fading smoothly into very dark blue black #0d171e wood. Near the edges, a few half-finished things from different crafts, off-white #e6eef3 with hatching: on the upper left, a rough unpainted wooden toy horse, just sawn out of a flat board, lying on its side, no eyes, no saddle, with one plain wheel on and another wheel loose beside it; on the upper right, an open sketchbook with one unfinished pencil drawing of a bird, the other page blank, and a pencil; on the right, a small bare blue #0072a8 circuit board with a few plain blank parts and one loose wire; on the left, a round unfired clay bowl seen from above as circles, with a wooden modelling stick beside it; at the bottom, a piece of plain cloth with one half sewn seam in blue thread and one thin steel needle; on the lower right, a wooden spool of blue thread. Three curled wood shavings. Inviting, lived in, neither tidy nor dirty. No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark.
