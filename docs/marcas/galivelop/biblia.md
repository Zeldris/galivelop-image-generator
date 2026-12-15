# Biblia de estilo: Galivelop, web corporativa (línea de empresa)

Todo lo que hace falta para crear una pieza de la web `galivelop.com` sin volver a leer su repo. **Escrita el
2026-12-15.** Galivelop es **una marca con dos líneas**: un núcleo común (el del Portal) y una línea propia para la
empresa (esta web) y otra para el taller (el Portal). El detalle, la prohibición en imagen y `brand.palette` están en
[`hoja.md`](hoja.md); ante cualquier diferencia en el **núcleo** manda [`../portal/hoja.md`](../portal/hoja.md). Estados
como en [`../README.md`](../README.md): sin marca sale del repo `galivelop` (`docs/marca.md`, `docs/contenido.md` §11);
**[P]** es propuesta; *(suposición)* se comprueba en una ronda.

## 1. Esencia

- **Qué es:** la cara de empresa de Galivelop; deja ver servicios, productos, quién está detrás y contacto, y manda
  hacia el Portal (el taller) en la última banda de Inicio.
- **Tono:** el del Portal: sin prometer lo que no existe, sin exclamaciones ni relleno.
- **Qué la distingue del Portal:** tema oscuro, texto corrido en IBM Plex Sans, barras planas de celeste, fotografía
  real, más aire. El núcleo (monograma GV, celeste, hondo, tinta, Big Shoulders y JetBrains Mono, chaflán) es común.
- **Nunca se muestra:** personas generadas, rostros, manos, robots, cerebros, redes neuronales genéricas, pantallas,
  esquinas redondeadas, degradados y resplandores. La única persona es la foto real de Álvaro.

## 2. Paleta

| Rol | Hex | Uso |
|---|---|---|
| Fondo oscuro (por defecto) | `#0d171e` | Fondo de la web y de las OG; heredado del Portal («versión oscura») |
| Fondo de imagen, variante | `#03090f` | **Discrepancia abierta:** usado en las OG de GV-9/GV-15; no está en la hoja de la web ni (hasta ahora) en el `brand.palette` de `portal`. **[P]** |
| Celeste | `#1aa6df` | El único color propio: botón principal, filetes, bandas, la tinta dominante de la OG |
| Celeste hondo | `#0072a8` | Líneas y masas; heredado |
| Enlace sobre oscuro | `#5cc8f2` | Solo texto de enlace; heredado |
| Texto sobre oscuro | `#e6eef3` | Heredado |
| Tinta / papel (tema claro) | `#13212b` / `#fbfcfd` | El claro es opcional; heredado |

## 3. Tipografía

Big Shoulders Display (titulares, hasta ~120 px el h1), IBM Plex Sans (texto corrido, propio de esta línea),
JetBrains Mono (datos). Todas autoalojadas, OFL. Ninguna imagen lleva texto.

## 4. Logo

El monograma GV con filete de 1-2 px, del Portal. No hay logo propio de la línea de empresa.

## 5. Forma y motivo

- **Chaflán** (10/14/28 px) en botones, tarjetas y la foto; **nunca esquinas redondeadas**; líneas antes que sombras.
- **Barras planas de celeste** que cortan el borde de las secciones, y bandas rectas a todo el ancho. Sin retícula
  (la retícula es del taller).
- Movimiento solo CSS, quieto con `prefers-reduced-motion`.
- Una excepción: la última banda de Inicio es de línea de taller (papel claro, retícula, isobatas).

## 6. Estilo de imagen (gimg, OG 1200×630)

- **Fondo oscuro permitido**, con su hex exacto y repetido en el prompt: `#0d171e` (el de la web) o, por la discrepancia
  de arriba, `#03090f`; «el mismo tono de borde a borde y en las cuatro esquinas».
- **Motivo:** una composición simétrica de líneas finas, nodos redondos, círculos y cubos en contorno, con un
  **centro vacío** (círculo de ~½ del alto) y el cuarto exterior de cada lado liso. Una pieza por sección.
- **Tintas:** solo fondo oscuro, celeste `#1aa6df` y hondo `#0072a8`; el celeste domina, el hondo da las masas.
- **Prohibido en imagen:** texto, cifras, código, glifos, logo, degradados, resplandor, desenfoque, destellos, sombras,
  3D, esquinas redondeadas, bordes y marcos, color fuera de las tintas (blanco, gris, violeta, verde, naranja, rojo),
  personas, pantallas, redes neuronales.
- **Perfil:** `social` 1344×704 → 1200×630, Z-Image (8 pasos, cfg 1.0), borrador a 0,5 y 4 pasos; boceto paramétrico
  y Z-Image en img2img si hace falta fijar la composición.
- **`brand.palette` para `gimg measure`:** `#0d171e`, `#03090f`, `#1aa6df`, `#0072a8`, `#5cc8f2`, `#e6eef3`,
  `#13212b`, `#fbfcfd`.

## 7. Qué no es `gimg`

La **fotografía real** (la foto de Álvaro, trabajo hecho), las capturas de producto y las ilustraciones copiadas del
Portal (`enviado-oscura`, `no-encontrado-oscura`, `banda-participar`, `isobatas`, `marco-retrato-4x5`). Van a
`public/` de la web, no se generan.

## 8. Fuentes

- Repo `galivelop`: `docs/marca.md`, `docs/contenido.md` §11, `docs/research/referentes-visuales.md` (árbol del
  2026-12-15, sin commit citado).
- Portal por su hoja: [`../portal/hoja.md`](../portal/hoja.md).
- Este repo `4a2f6335`: `docs/records/bocetos-parametricos-gv15.py`, `docs/records/bases-cola-gv15-2026-12-15.py`,
  `docs/records/nota-marca-autoaprobacion.md`.
