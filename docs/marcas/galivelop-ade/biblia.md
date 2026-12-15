# Biblia de estilo: Galivelop ADE (GVADE)

Todo lo que hace falta para crear una pieza de GVADE sin volver a leer su repo. **Abierta, 2026-12-15.** GVADE es un
producto de la familia Galivelop: hereda del Portal papel, tinta, tipografías, lockup común y estilo de imagen; lo único
propio es el acento y las reglas de una app de escritorio. El detalle y los ratios están en [`hoja.md`](hoja.md); ante
cualquier diferencia manda la sección «Familia Galivelop» de [`../portal/hoja.md`](../portal/hoja.md). Estados como en
[`../README.md`](../README.md): sin marca sale del repo (`galivelop-ade`, rama `t10-terminal`, `557043f`); **[P]** es
propuesta; *(suposición)* se comprueba en una ronda.

## 1. Esencia

- **Qué es:** un entorno de desarrollo con agentes (ADE), ligero y local, de escritorio: agentes por CLI, APIs y modelos
  locales en una interfaz propia, junto a repos, diffs, git y GitHub (`README.md`). Linux (Deck incluida) y Windows.
- **Lema:** no hay.
- **Para quién:** quien trabaja horas con terminales y editores y quiere control de lo que hacen los agentes.
- **Valores:** control (aprobaciones, reglas, guardas), ligereza (180 MB de memoria en reposo), un solo modelo interno
  de agente.
- **Nunca se muestra:** lo vetado en la familia, rojo, logos de agentes o proveedores mayores que su texto, texto o
  cifras inventadas dentro de ventanas.

## 2. Paleta

| Rol | Hex | Uso |
|---|---|---|
| Fondo | `#0d171e` (claro `#fbfcfd`) | **Oscuro por defecto**; heredado |
| Tinta | `#e6eef3` (claro `#13212b`) | Línea y texto; heredado |
| Cerúleo | `#0072a8` (y sus tonos en grabados) | El mar; la tinta de color de la familia; heredado |
| **Acento vivo, «petróleo»** | `#0097ac` | Barras, puntos, marcador activo, borde de selección; texto de acento en oscuro (5,20:1 sobre `--fondo`) |
| **Acento hondo** | `#008094` | Texto de acento en claro (4,53 sobre `--fondo`); bloques con texto blanco (4,65) |

- **Por qué este acento:** matiz OKLCH 211, el hueco libre más ancho de la familia, entre el teal de developer (189) y el
  celeste del Portal (233).
- **El acento no significa nada.** Los estados (reposo, en marcha, espera, fallo, hecho, cancelado) tienen sus colores y
  siempre icono más texto.
- **Sin rojo:** el peligro es magenta `--peligro` con glifo.
- **En imagen generada:** cerúleo, papel y tinta; el acento, «a touch of», con la duda de que se parece al cerúleo.
- **Prohibidos:** texto de acento claro sobre `--superficie-2` (4,27:1), degradados, resplandores, colores fuera de las
  tintas, rojo.

## 3. Tipografía

Heredada: **JetBrains Mono** 400/500 (interfaz, código, terminal, datos), **Literata** 400/600 (prosa de agente y
Markdown), **Big Shoulders Display** 700/800 solo en bienvenida, «acerca de» y estados vacíos. Escala compacta; ligaduras
desactivadas por defecto. Ninguna imagen lleva texto.

## 4. Logo

- **No hay ninguno.** No se dibuja a mano: todo nace de `gimg`.
- **Símbolo:** monograma **GVA** sobre el cuadrado con chaflán de 28/128, trazo 12/128. Hasta que se dibuje, un cuadrado
  liso del acento con el chaflán y sin texto. Tres letras: *(suposición)* por comprobar a 16-32 px.
- **Lockup:** el común de la familia, de `gimg brand lockup`; nombre en tinta, nunca en el acento.
- **Mínimos:** `S` ≥ 32 px en horizontal, ≥ 48 px en vertical; símbolo solo hasta 16 px.
- **Prohibido:** degradado, sombra, redondeo, estirar, rotar.

## 5. Forma e iconografía

Heredado: chaflán de 45° arriba a la derecha (10 px en botones, 14 px en tarjetas) **solo en botones y tarjetas**; el
resto, recto. Retícula de 24 px visible solo en estados vacíos, bienvenida y «acerca de». Una sola sombra para capas
flotantes. Iconos de línea simple, una tinta, nodos huecos. Sin spinners ni parpadeos.

## 6. Voz y frases

- **Tono:** sobrio y corto; tú informal; términos del glosario; cifras con su unidad («12 k tokens», «3 min», «45 %»);
  sin exclamaciones ni emoji; nada prometido que no exista.
- **Campo semántico [P]:** sesión, agente, aprobación, worktree, rama, diff, regla, guarda. **Fuera:** magia,
  «copiloto».
- **Frases:** no hay lema; las frases se escriben en la primera ronda.

## 7. Estilo de imagen (para gimg)

- **Dos registros, los del Portal:** grabado de carta náutica a dos tintas para lo grande; línea simple para iconos.
  Z-Image (`zimage-turbo-q6`, 8 pasos, cfg 1.0); FLUX para bocetos.
- **Motivo propio: no hay.** **[P]**: varias líneas paralelas que parten de un punto, sobre el mar grabado, con un toque
  del acento (sesiones en paralelo).
- **Sí:** agua en calma, isobatas, zonas limpias en positivo. **No:** rojo, ventanas con texto, logos de agentes,
  personas, resplandores, cielo ni horizonte, marcos.
- **Palabras vetadas:** las del Portal (`transparent`, `exactly`, `sky blue`, `ethics`, `nautical`) y `red`.
- **Croma de recorte:** `#ff00ff` *(suposición)*.

## 8. Prompts

Ninguno (no hay ronda). Plantilla para uno nuevo:

```
[sujeto y dónde está] [zona limpia, en positivo] [bloque del registro: MAR, PAPEL o LÍNEA, literal] No photographic
rendering, no glow, no gradient, no text, no letters, no numbers, no watermark, full-bleed edge to edge, no border, no
frame. Palette strictly limited to medium cerulean ocean blue #0072a8 and its tints and shades, off-white #fbfcfd, ink
grey #13212b and a touch of petrol teal #0097ac.
```

## 9. Formatos y piezas

Perfiles del Portal; los pedidos, al proyecto `portal` con clave `marca/…`. Todas **[P]**, sin encolar.

| Pieza | Perfil | Destino |
|---|---|---|
| Símbolo y lockup | sin generar (`gimg brand`) | SVG |
| Icono de la app | `icono` | PNG y `.ico` |
| `og` (y tarjeta social de GitHub) | `social` | 1200×630 (1280×640) |
| Portada en el Portal | `portada` | 1600×900 |
| Cabecera del README | `cabecera` | 1600×500 |

**Primera ronda:** símbolo, icono de la app, `og`.

## 10. Fuentes

- galivelop-ade `557043f` (`t10-terminal`): `docs/marca.md`, `docs/questions.md` (Q-38 a Q-45), `docs/research/brand.md`,
  `design/tokens.json`, `README.md`.
- Portal, por su hoja: `docs/marcas/portal/hoja.md` (este repo `4a2f6335`).
