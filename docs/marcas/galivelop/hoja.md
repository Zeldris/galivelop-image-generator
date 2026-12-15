# Hoja de estilo mínima: Galivelop, web corporativa (galivelop.com), línea de empresa

> **Una marca con dos líneas.** Galivelop tiene un **núcleo común** (el del Portal) y dos caras: la **línea de taller**
> (el Portal, papel claro, carta náutica) y la **línea de empresa** (esta web, oscura, barras planas). Esta hoja es la de
> la **línea de empresa** y hereda del Portal ([`../portal/hoja.md`](../portal/hoja.md), «Identidad vigente» y «Familia
> Galivelop: lo que heredan los productos») el núcleo; solo pone lo que la web de empresa cambia. Donde esta hoja y la del
> Portal digan cosas distintas en el **núcleo**, manda la del Portal y esta se corrige; en lo que es **línea de empresa**
> (tema, texto corrido, motivo, imagen), manda esta. Todo gráfico de marca nace de `gimg`; la **fotografía** y las
> capturas de producto no (son trabajo real de la persona).

**Hoja escrita el 2026-12-15.** Fuente: `galivelop/docs/marca.md` («Marca: línea de empresa», decisión de la persona del
2026-12-13) y `galivelop/docs/contenido.md` §11 (decisiones 1-7), leídos sin modificar nada. Estados como en
[`../README.md`](../README.md): **heredado** remite a la hoja del Portal; **propio** vale solo para la línea de empresa;
**[P]** es propuesta del agente sin ver por la persona; *(suposición)* se comprueba en una ronda; «no hay» donde la
fuente no dice nada. **No hay validador de `hoja.md`** (el de la plantilla, sección 14, es `gimg doctor --project`, aún no
implementado; `gimg brand md` solo genera el bloque de datos desde un `marca.json`): la lista de comprobación se pasó a
mano (final de la hoja).

Commits de referencia: `galivelop` rama de trabajo (sin commit citado: la fuente se leyó en el árbol de trabajo del
2026-12-15); Portal por su hoja de este repo (`7fc0357` según ella); este repo `4a2f6335` (`claude/fm-i`).

**Para las imágenes OG de galivelop.com (resumen):** fondo `#03090f` (`--noche`, el del Portal para escenarios de
imagen), tintas celeste `#1aa6df` (domina) y hondo `#0072a8`, nada más; motivo: líneas finas, nodos, círculos y cubos en
contorno, simétrico, con centro limpio; sin texto, retícula, carta náutica, degradados, resplandor, personas, pantallas ni
redes neuronales. **No es la línea de taller del Portal** (papel claro `#fbfcfd`, tinta `#13212b`, grabado náutico a dos
tintas, retícula, isobatas): no se mezclan en una misma pieza; la única banda de taller de la web es la última de Inicio.

**Lo primero que hay que saber:** la web corporativa no tiene acento propio. **El celeste `#1aa6df` es el único color
propio** y es del núcleo común. Lo que distingue la línea de empresa del Portal es el **tema oscuro por defecto**, el
texto corrido en IBM Plex Sans, las **barras planas de celeste** y la **fotografía real**; no una paleta nueva.

---

## Identidad vigente (2026-12-15): lo que gimg necesita

| Campo | Valor | Estado |
|---|---|---|
| Paleta (núcleo) | Celeste `#1aa6df`, celeste hondo `#0072a8`, tinta `#13212b`; sin degradados, resplandores ni desenfoques. Oscuro: fondo `#0d171e`, línea y texto `#e6eef3`; enlace sobre oscuro `#5cc8f2` (Portal 9,49:1). Claro disponible (papel `#fbfcfd`) pero **no es el tema por defecto** | heredado: Portal, filas «Paleta» y «Enlace en oscuro»; `marca.md` «Núcleo común» |
| Fondo en imagen (oscuro) | **`#03090f`** (`--noche` del Portal: «fondo de los escenarios de imagen; no es el fondo de la página oscura»). La **página** web sigue en `#0d171e`. Las OG de GV-9/GV-15 ya se pidieron con `#03090f`, y con `#0d171e` el modelo derivó a gris carbón *(suposición: la nota de autoaprobación lo cuenta de q2065 con `#03090f`, no de `#0d171e`)*. Antes figuraba como discrepancia: no lo es, el Portal ya define los dos. Queda solo decidir si una imagen a sangre que se funde con la página debe usar `#0d171e` | heredado: Portal, fila `--noche` y «Tokens»; `#0d171e` de la página, `marca.md` |
| Tipografía | Titulares Big Shoulders Display y datos JetBrains Mono (comunes); **texto corrido IBM Plex Sans** (OFL, autoalojada), propio. Titulares más grandes (h1 hasta ~120 px). **Ninguna imagen lleva texto**: lo pone la web | titulares y datos heredados; Plex, propio (`contenido.md` §11.2) |
| Motivo gráfico | **Barras planas de celeste** que cortan el borde de las secciones y bandas a todo el ancho; **sin retícula**. En imagen generada: líneas finas, nodos redondos y círculos sobre el oscuro, con **un centro limpio vacío** (así salieron las OG de GV-15); nada de carta náutica en la línea de empresa | propio (`marca.md`); lo de la imagen, lo que enseñó GV-9/GV-15 (**[P]**) |
| Forma | Chaflán (10/14/28 px) en botones, tarjetas y la foto; bandas rectas a todo el ancho; **nunca esquinas redondeadas**; líneas antes que sombras | heredado (núcleo) y propio (dónde) |
| Imagen | **Fotografía real** (trabajo de Álvaro hecho) y capturas de producto sobre oscuro, sin filtros; sin vídeo propio por ahora. Del Portal solo lo pedido en GV-31: marco de carta en la foto, ilustraciones del 404 y de «mensaje enviado», banda del cabo e isobatas. **`gimg` genera**: las OG de 1200×630 y fondos abstractos oscuros; **no genera** la foto ni las capturas | propio (`marca.md`; `contenido.md` §11.4-7) |
| Densidad y movimiento | Más aire: una idea por pantalla, 120-160 px entre secciones, ≤ 3 tarjetas por fila. Movimiento solo con CSS (`animation-timeline: view()`), quieto con `prefers-reduced-motion`; curva `cubic-bezier(0.2, 0.7, 0.3, 1)`, hover 200 ms y 2-3 px. No afecta a las imágenes | propio y heredado (`marca.md`) |
| Modelo y parámetros | **Heredado:** `zimage-turbo-q6`, 8 pasos, cfg 1.0, euler, `draft {scale 0.5, steps 4}`; FLUX (`flux2-klein-4b-q8`) para bocetos y composición; con cfg 1.0 no hay prompt negativo. Las OG de GV-15 salieron de **bocetos paramétricos** (`docs/records/bocetos-parametricos-gv15.py`) y Z-Image en img2img sobre ellos | Portal, «Modelo y parámetros»; GV-15 |
| Recuentos, encuadre, croma | **Heredado:** nunca «exactly N»; todo a sangre («full-bleed edge to edge, no border, no frame»); lo que se recorta, sobre croma `#00ff00` (`#ff00ff` si la pieza lleva verde) | Portal, filas «Recuentos», «Encuadre», «Fondo y recorte» |
| `brand.palette` (para `gimg measure`) | `#0d171e`, `#03090f`, `#1aa6df`, `#0072a8`, `#5cc8f2`, `#e6eef3`, `#13212b`, `#fbfcfd` (8, ≤ 16). `#03090f` es el fondo que se pide en la OG; `#5cc8f2` está solo para medir lo que el modelo tiende a dar; no todos se piden en un prompt. Ni `#03090f` ni `#5cc8f2` están hoy en el `brand.palette` de `portal` (7 hex) | **[P]** (la lista); `#03090f` heredado (`--noche`) |

**Prohibido en imagen** (todo prompt lo respeta; los vetos van en positivo o en el cierre, nunca nombrados en el sujeto):

- **Texto de cualquier clase** (letras, cifras, código, glifos, logo, símbolo, icono): lo pone la web.
- **Degradados, resplandor, desenfoque, destellos de lente, sombras, 3D**: lo dice el núcleo.
- **Esquinas redondeadas** en marcos o paneles (chaflán, nunca redondeo); sin bordes ni marcos añadidos.
- **Color fuera de las tintas** de la pieza: en una OG oscura, solo fondo oscuro (`#03090f`), celeste `#1aa6df`
  y hondo `#0072a8`. Sin blanco puro, gris, violeta, verde, naranja ni rojo, ni como adjetivo.
- Personas, caras, manos, robots, cerebros, pantallas, fotos, redes neuronales genéricas, «magia» de IA.
- Retícula y carta náutica en la línea de empresa (son de taller); la banda del taller de Inicio es la excepción.

**Cómo se escribe el prompt de una OG oscura** (heredado de «Cómo se escribe el prompt» del Portal, adaptado):
fondo oscuro con su hex y «el mismo tono de borde a borde y en las cuatro esquinas» → centro limpio → sujeto en
líneas finas y nodos → «Only three colours in the whole image: …» con hex → cierre sin texto ni marco. 1 sujeto,
simétrico, tranquilo; perfil `social` 1344×704 → 1200×630 (Z-Image). Los tres colores pedidos son siempre del
conjunto `brand.palette`.

---

## 0. Ficha

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nombre de marca | Obl. | «Galivelop» (web corporativa, línea de empresa) | `marca.md` |
| Nombre en código | Obl. | `galivelop` | nombre del repo `galivelop`; el proyecto `gimg` **no existe aún** (ver abajo) |
| Fuente de verdad | Rec. | Repo `galivelop`: `docs/marca.md`, `docs/contenido.md` §11, `docs/research/referentes-visuales.md`; sin commit citado (árbol de trabajo, 2026-12-15) | — |
| Quién decide | Obl. | La persona (decisión de la línea de empresa, 2026-12-13); delega marca del piloto en el agente | `contenido.md` §11; memoria de la sesión |
| Fecha de la hoja | Rec. | 2026-12-15 | — |
| Familia visual | Rec. | `Galivelop`: núcleo común del Portal + línea de empresa propia | `marca.md` |
| Hereda de | Opc. | Portal Galivelop, por su hoja (`../portal/hoja.md`) y por `Portal-Galivelop/docs/marca.md` (núcleo) | heredado |

## 1. Identidad

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Propósito | Obl. | La cara de empresa de Galivelop: presenta servicios, productos, quién está detrás y contacto; el taller (Portal) es la puerta de los productos | `contenido.md` (estructura de la web); resumen del agente **[P]** |
| Lema | Rec. | No hay (no consta uno en `marca.md`; ver `contenido.md`) | — |
| Tono | Rec. | El del Portal: sin prometer lo que no existe, sin exclamaciones ni relleno; sobrio, preciso | heredado (`marca.md` «Núcleo común») |
| Idiomas | Opc. | No consta en `marca.md` *(suposición: `es`, con `en` posible)* | *(suposición)* |
| Campo semántico | Opc. | No hay | — |

## 2. Ética en imagen

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nunca se muestra | Obl. | Lo vetado en toda la familia (personas, manos, rostros, robots, cerebros, cohetes, gráficas de crecimiento, banderas, lugares reales) y, en imagen generada, redes neuronales genéricas y pantallas | heredado; lo último, GV-9 (q2065) |
| Personas y rostros | Rec. | En imagen generada, nunca. **Excepción única, fuera de `gimg`:** la foto de Álvaro en «Quién está detrás» (`public/equipo/alvaro-garcia-grana.webp`) | `contenido.md` §11.5 |
| Promesas | Rec. | Ninguna que no exista; no hay licencia que citar en la hoja | heredado |

## 3. Paleta

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Fondo | Rec. | **Oscuro por defecto `#0d171e`** (página); claro disponible `#fbfcfd`. En imagen oscura, `#03090f` (`--noche`) | `marca.md`; Portal (`--noche`) |
| Texto | Rec. | `#e6eef3` sobre oscuro; tinta `#13212b` sobre claro | heredado (Portal, versión oscura) |
| Acento | Obl. | Celeste `#1aa6df`: botón principal, filetes y bandas; celeste hondo `#0072a8`; `#5cc8f2` solo para enlaces sobre oscuro | `marca.md` («el celeste es el único color propio»); `#5cc8f2` heredado |
| Acentos en imagen | Rec. | 1) celeste `#1aa6df` (dominante en la OG); 2) hondo `#0072a8` (líneas y masas). Sin tercer acento | **[P]** |
| Resto de la paleta | Rec. | Las superficies, filetes, peligro y «hecho» del Portal, sin repetirlas aquí | heredado |
| Combinaciones | Rec. | Fondo oscuro + celeste en barras y botón; texto `#e6eef3`; texto sobre imagen con velo plano de tinta al 62-78 % | heredado/propio |
| Prohibidos | Rec. | Degradados, resplandores, desenfoques, sombras como recurso; cualquier color fuera de los de arriba en una pieza generada | heredado |
| Degradados | Opc. | Ninguno | heredado |

`gimg measure`: `brand.palette` de arriba. Sin umbral propio hasta que haya una OG aprobada; se compara con los rangos de
las piezas hermanas oscuras del Portal *(suposición)*.

## 4. Logo

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Símbolo SVG | Obl. | Monograma GV con filete de 1-2 px, el del Portal; no hay SVG de la línea de empresa citado: **no hay** (usa el del Portal, `../portal/logos/`) | `marca.md` «Núcleo común»; heredado |
| Lockup | Rec. | El común de la familia (`gimg brand lockup`); no hay uno propio | heredado |
| Variante clara y oscura | Rec. | El cuadrado del Portal vale sobre los dos papeles; nombre en `currentColor` | heredado |
| Tamaño mínimo y margen | Rec. | Los del Portal (símbolo ≥ 32 px horizontal, ≥ 48 px vertical; margen 0,25 de `S`) | heredado |
| Usos prohibidos | Opc. | Degradado, sombra, redondeo, nombre en el acento | heredado |
| Logo fuera de la paleta | Opc. | No | — |

## 5. Tipografía

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Familia de titular | Rec. | Big Shoulders Display (reserva `sans-serif`), h1 hasta ~120 px | heredado; tamaño propio |
| Familia de texto | Rec. | **IBM Plex Sans** (corrido, OFL, autoalojada) en vez de Literata; datos en JetBrains Mono | propio (Plex); resto heredado |
| Licencia y archivo | Rec. | OFL las tres, autoalojadas en la web; archivo concreto, no hay | `contenido.md` §11.2 |
| Tracking y mayúsculas | Opc. | No hay propio; el del Portal | heredado |

## 6. Escenas y motivos

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Motivos Sí | Obl. | 1) Barras planas de celeste que cortan el borde de la sección (en la web, CSS). 2) Para imagen generada, OG oscura: composición simétrica de líneas finas, nodos redondos, círculos y cubos en contorno con **centro limpio**; uno por sección (servicios, productos, sobre, contacto, inicio). 3) Fotografía real y capturas sobre oscuro | propio; lo 2, GV-9/GV-15 **[P]** |
| Motivos No | Obl. | Retícula y carta náutica (son de taller), personas, robots, cerebros, pantallas, redes neuronales genéricas, sobres, nubes, vídeo | `marca.md`; GV-15 (contacto sin sobre ni nube) |
| Palabras vetadas | Obl. | Las del Portal (`transparent`, `exactly`, `sky blue`, color fuera de tinta) y, para esta línea: `neural network`, `circuit`, `robot`, `brain`, `screen`, `photo`, `3D render`, `lens flare`, `person`, `hand`, `face`, `envelope`, `cloud`, `paper plane`. Lo no querido solo en el cierre | **[P]**, de GV-9/GV-15 |
| Estilo de imagen | Rec. | Plano, gráfico, visto de frente, línea fina; **no** el bloque de grabado náutico del Portal | **[P]** |
| Lenguaje de forma | Opc. | Chaflán, radios 0, barras rectas a todo el ancho | heredado/propio |

## 7. Luz y atmósfera

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Dirección de la luz | Rec. | No hay: gráfico plano, sin fuente de luz ni resplandor | heredado |
| Momento y clima | Rec. | No hay (fondo abstracto oscuro) | — |
| YAVG / SATAVG | Rec. | No hay rango propio; fondo oscuro, bajo YAVG *(suposición)*: se mide al aprobar la primera OG | *(suposición)* |

## 8. Referencias de marca

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Imágenes de marca | Rec. | No hay aprobadas propias aún. Candidata de Inicio (GV-9): q2064 (8,5, presentada a la persona); rechazada q2065. Las OG de GV-15 están en cola/en curso | `docs/records/nota-marca-autoaprobacion.md` |

## 9. Formatos y piezas

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Perfiles | Obl. | `social` (OG) 1344×704 → 1200×630, Z-Image; el resto, los del Portal (`icono`, `cuadrado`, `portada`, `tarjeta`, `cabecera`, `fondo`, `patron`, `formulario`) si se piden | heredado (`examples/portal/galivelop-images.json`) |
| Zona reservada | Obl. | Sin texto compuesto. En la OG: **centro limpio** (círculo de ~½ del alto, vacío) y cuarto exterior de cada lado liso; sin zona de texto | propio **[P]** |
| Composición por perfil | Rec. | No hay `compose`: ninguna imagen lleva texto ni logo | heredado |
| Piezas solo de logo | Rec. | No hay | — |
| Borrador | Opc. | `draft {scale 0.5, steps 4}` | heredado |
| Velo, logo en la pieza | Rec. | No hay | — |
| Palancas extra | Opc. | Boceto paramétrico + img2img (`initImage`, `strength` según el boceto) | GV-15 |
| Prioridad | Rec. | Las cinco OG de GV-15 (inicio, servicios, productos, sobre, contacto; taller en línea clara del Portal) | GV-15 |

## 10. Textos de composición

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Titular del primer perfil compuesto | Obl. | No hay pieza compuesta: la OG no lleva texto | heredado |
| Subtítulo | Rec. | No hay | — |
| Variaciones | Rec. | No hay | — |

## 11. Entrega

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Carpeta de entrega | Obl. | `entrega` (en el proyecto `gimg`); la sesión copia lo aprobado a `piloto/` | regla de la persona; **[P]** |
| Nombre del archivo | Rec. | `{key}-{profile}.png` | heredado |
| Dónde se publica | Rec. | En la web `galivelop`: `public/img/` y `public/marca/` (consta por `contenido.md` §11.6-7); OG por sección, ruta no consta | `contenido.md` §11 |
| Otras piezas que hace otro sistema | Rec. | Foto de Álvaro (`public/equipo/`), capturas de producto: no son de `gimg`. Del Portal, copiados sin cambios: `enviado-oscura.webp`, `isobatas.svg`, `no-encontrado-oscura.webp`, `banda-participar.webp`, `marco-retrato-4x5.webp` | `contenido.md` §11.5-7 |
| Conversión final | Opc. | WebP para la web | `contenido.md` |

## 12. Aceptación

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Veredicto | Obl. | La persona; ≥ 9 se autoaprueba, 8,5-9 se presenta (memoria del proyecto); se apunta en la bitácora y `docs/records/nota-marca-autoaprobacion.md`; lo aprobado va a `piloto/` | regla de la persona |
| Contraste del texto | Rec. | No hay texto en imagen; en la web, AA | heredado |
| Umbrales de medida | Rec. | No hay números propios; se mira que solo salgan los tres colores pedidos | *(suposición)* |
| Cuándo se da por bueno | Opc. | Lo que no sale en 2-3 intentos se apunta en troubleshooting y se rediseña (escalera v2 del proyecto) | regla de la persona |

## 13. Fuentes de verdad

- Repo `galivelop`, sin commit citado (árbol 2026-12-15): `docs/marca.md` (núcleo común y tabla de línea de empresa);
  `docs/contenido.md` §11 (decisiones 1-7: tema oscuro, Plex Sans, scroll por CSS, sin vídeo, foto, ilustraciones y
  recursos del Portal); `docs/research/referentes-visuales.md` (estudio de referentes).
- Portal, por su hoja en este repo: `docs/marcas/portal/hoja.md` («Identidad vigente», «Familia Galivelop»).
- Este repo `4a2f6335`: `docs/records/bocetos-parametricos-gv15.py` (`BG, AZURE, DEEP = "#03090f", "#1aa6df",
  "#0072a8"`), `docs/records/bases-cola-gv15-2026-12-15.py` (prompts con `#03090f`),
  `docs/records/nota-marca-autoaprobacion.md` l.334 (q2065).

**Lo que la configuración no refleja aún:** no existe proyecto `gimg` `galivelop` ni `galivelop-images.json` ni
`marca.json`; las OG de GV-15 se encolan hoy en el proyecto `portal` con `#03090f` fuera de su `brand.palette`.

## Comprobación (a mano)

| # | Comprobación | Resultado |
|---|---|---|
| 1 | `name` cumple `^[a-z0-9][a-z0-9-]*$` | `galivelop`: cumple (el proyecto aún no existe) |
| 3 | «Nunca se muestra» no vacío | cumple |
| 4 | `brand.palette` 3-16 hex válidos, y fondo, texto y acento nombrados | cumple (8 hex) |
| 7 | ≥ 1 motivo Sí, motivos No y palabras vetadas | cumple |
| 15 | Todo hex de fondo, texto y acento está en `brand.palette` | cumple (`#0d171e`, `#e6eef3`, `#1aa6df`) |
| 5, 6, 8-14, 16 | Símbolo SVG, tipografía instalada, prompts, perfiles | **no comprobables aún**: no hay logo propio ni prompts de la hoja aprobados |

<!-- gimg brand md: start (generated from marca.json; do not edit by hand: gimg brand md --write) -->

### Datos de la hoja

#### Ficha

- Nombre: `galivelop`
- Versión: `c441d3baff6b`
- Herencia: galivelop ← portal

#### Paleta por papeles

| Papel | hex | Nombre en el prompt | Origen |
| --- | --- | --- | --- |
| paper | `#03090f` | blue-black | propio |
| ink | `#e6eef3` | pale grey | propio |
| accent | `#0072a8` | deep cerulean blue | propio |
| halo | `#1aa6df` | bright cerulean blue | propio |
| grid | `#e3edf3` | — | heredado de portal |

- Tonos del acento (profundo / oscuro): `#1e80b6` / `#2786bd`

- Versión oscura: paper `#0d171e`, ink `#e6eef3` (heredado de portal)

- Solo para medir: `#0d171e`, `#5cc8f2`, `#e6eef3`, `#13212b`, `#fbfcfd` (propio)

- Frase de paleta montada (propio):

```
Palette strictly limited to bright cerulean blue #1aa6df and deep cerulean blue #0072a8 lines on a flat blue-black #03090f ground, nothing else.
```

#### Registros

##### `engraved`: Grabado a dos tintas (heredado de portal)

```
Richly detailed engraved antique nautical chart style, like a fine sea chart printed in two inks: many layers of fine lines and hatching, line density increasing in the darker areas to give depth and tone, lines of several weights, crisp and sharp, intricate but calm, premium print quality, high detail, elegant.
```

##### `line`: Línea simple (heredado de portal)

```
Simple line icon style: one uniform stroke width, rounded caps and joins, no shading, no hatching, no fill, no texture, bold and clear enough to read at 24 pixels, generous empty margin around each icon, a single ink colour.
```

##### `engraved-stage`: Grabado de la 06 (mar de carta) (heredado de portal)

```
Richly detailed engraved nautical chart style, like a fine antique sea chart printed in two inks: the sea built from many layers of fine wave lines and hatching, line density increasing towards the deep water to give depth, tonal bands from deep cerulean at the bottom to lighter cerulean at the top, bathymetric contour lines with small depth soundings drawn as tiny dots, a delicate compass rose with fine tick marks in a corner, subtle foam strokes and a few glints of light on the crests. Crisp sharp lines of several weights, intricate but calm, premium print quality, high detail, elegant.
```

##### `engraved-stage-night`: Grabado de la 06 nocturna (heredado de portal)

```
Richly detailed engraved nautical chart style, like a fine antique sea chart printed in two inks: the sea built from many layers of fine wave lines and hatching, line density increasing towards the deep water to give depth, tonal bands of deep dark cerulean, bathymetric contour lines with small depth soundings drawn as tiny dots, a delicate compass rose with fine tick marks in a corner, subtle foam strokes and a few glints of light on the crests. Crisp sharp lines of several weights, intricate but calm, premium print quality, high detail, elegant.
```

##### `linework-night`: Dibujo de línea nocturno (propio)

```
Fine technical line drawing in the style of an engraver's blueprint: hair-thin crisp strokes of one even weight, flat solid colour, no shading, no texture, calm, precise, premium print quality, elegant.
```

- Cierre (heredado de portal):

```
No photographic rendering, no glow, no text, no letters, no numbers, no watermark, full-bleed edge to edge, no border, no frame.
```

- Palabras del prompt: 120-200 palabras (—)

#### Vetos

##### `ethics`: Ética de la biblia (heredado de portal)

Motivo: Vetado por ética (biblia): personas, manos, rostros, robots, cerebros, magia de IA, gente en traje, apretones de manos, cohetes y gráficas de crecimiento

Términos: `person`, `people`, `hand`, `face`, `robot`, `brain`, `magic`, `suit`, `handshake`, `rocket`, `growth chart`

##### `nautical`: Motivos náuticos (heredado de portal)

Motivo: El mar pone el dónde, la tecnología pone el qué: un motivo náutico solo vale en las tres excepciones cerradas (barco de la 19, barco de la 15 de Developer, faro, boya, barco y grúa de las 06)

Términos: `anchor`, `boat`, `ship`, `lighthouse`, `oar`, `buoy`, `crane`, `sextant`, `knot`, `sail`, `sailor`

##### `glyph-windows`: Ventana de editor o terminal (heredado de portal)

Motivo: Troubleshooting q574-q607: Z-Image inventa glifos dentro de la ventana (FLUX mete marco y graba pobre); la ventana solo vale como icono en línea simple

Términos: `editor window`, `terminal window`

##### `navigation-compass`: Compás de navegación (heredado de portal)

Motivo: Troubleshooting q610, q616: sale de latón o metálico, fotográfico y con glifos en las patas

Términos: `navigation compass`

##### `camera-prefix`: Prefijo de cámara (heredado de portal)

Motivo: Troubleshooting q614: con «seen from high above looking down» el mar sale fotorrealista y se pierde el grabado; se usa «seen from slightly above»

Términos: `seen from high above looking down`

##### `clock-arrow`: Reloj con flecha (heredado de portal)

Motivo: Troubleshooting q646, q647: sin flecha se lee como «hora» y con ella sale con punta en estrella y bucle; la 08c es una línea de tiempo vertical con tres nodos

Términos: `clock`

##### Excepciones

| Término | Piezas | Origen |
| --- | --- | --- |
| boat | sent, stage-cover, stage-cover-night | heredado de portal |
| lighthouse | stage-cover, stage-cover-night | heredado de portal |
| buoy | stage-cover, stage-cover-night | heredado de portal |
| crane | stage-cover, stage-cover-night | heredado de portal |
| editor window | icon, logo | heredado de portal |
| terminal window | icon, logo | heredado de portal |

- `neverWrite` (heredado de portal): `transparent`, `exactly`, `sky blue`

- `colorWords` (heredado de portal): `white`, `black`, `golden`, `gold`, `red`, `yellow`, `orange`, `purple`, `pink`, `brown`, `silver`

- `fillPhrase` (heredado de portal): `filling the whole sheet`

#### Tipos de pieza

| Pieza | Perfil | Registro | Croma | seed | count | Taller | Entrega | Cierre propio | Frase propia | cleanZone | promptWords | Origen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `logo` (Logo, sello y rosa) | cuadrado | line | #00ff00 | — | 2 | matte, trace | — | — | — | — | — | heredado de portal |
| `icon` (Icono) | icono | line | #00ff00 | — | 2 | matte, trace | — | — | — | — | — | heredado de portal |
| `divider` (Separador) | separador | line | — | — | 2 | — | — | — | — | — | — | heredado de portal |
| `cover` (Portada) | portada | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `stage-cover` (Portada de estado (06)) | portada | engraved-stage | — | — | 2 | crop | — | No realistic objects, no photographic rendering, no glow, no text, no letters, no numbers, no watermark, no horizon, no sky, no clouds, full-bleed edge to edge, no border, no frame. | — | afterClosing | 200-300 palabras | heredado de portal |
| `stage-cover-night` (Portada de estado nocturna (06 publicado)) | portada | engraved-stage-night | — | — | 2 | crop | — | No realistic objects, no photographic rendering, no yellow, no orange, no warm colors, no moon, no glow, no text, no letters, no numbers, no watermark, no horizon, no sky, no clouds, full-bleed edge to edge, no border, no frame. | — | afterClosing | 200-300 palabras | heredado de portal |
| `social` (Social y og) | social | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `coming-soon` (Próximamente (15)) | tarjeta | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `sent` (Enviado (19)) | formulario | engraved | — | — | 2 | crop | — | No photographic rendering, no glow, no text, no letters, no numbers, no watermark, no border, no frame. | — | — | 100-140 palabras | heredado de portal |
| `header` (Cabecera) | cabecera | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `wall` (Muro y banda) | muro | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `diagram` (Diagrama (10)) | panoramica | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `background` (Fondo) | fondo | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `error-page` (Página de error (18)) | ilustracion | engraved | — | — | 2 | crop | — | — | — | — | — | heredado de portal |
| `frame` (Marco de retrato (17)) | cuadrado | engraved | #00ff00 | — | 2 | matte | — | — | — | — | — | heredado de portal |
| `pattern` (Patrón (21)) | patron | engraved | — | — | 2 | — | — | — | — | — | — | heredado de portal |

#### Aceptación

- Referencias (heredado de portal): `referencias/03-portada-social.png`, `referencias/31-portada-workflow-q911.png`, `referencias/31c-portada-workflow-q941.png`, `referencias/32e-portada-gvig-q952.png`
- Sin medir (lo juzga una persona) (heredado de portal):
  - `horizon`: Horizonte, cielo o nubes
  - `repeated-motif`: Motivo repetido (otro barco de papel)
  - `glyphs`: Glifos o letras inventadas
- autoDiscard (heredado de portal): false

<!-- gimg brand md: end -->
