# Cola del pedido del Portal del 2026-12-04

Fuente (solo lectura): `Zeldris/Portal-Galivelop`, rama `ccr-365f3b87-34eiag`, `docs/records/pedido-generador-2026-12-04.md`
(`fd36792`) y `docs/marca.md` sección H (filas 38, 39 y 57-63). En la nube no hay motor real (`gimg doctor`: motor `fake`, sin
`sd-cli` ni modelos): **nada de esto está generado**; se genera en la Deck.

Estilo común: grabado rico sobre el mar, como q1670 y q1779 (portadas de Workflow e IG); el motivo, un objeto físico
dentro del agua; el acento del proyecto en el sitio del verde alga; **sin texto ni números en la imagen**.
Portadas: perfil `portada` (1344×768 → 1600×900), tercio inferior de agua tranquila, 2-4 candidatas, más `-mini` 720×405.
OG: 1200×630, tercio izquierdo de agua tranquila, motivo a la derecha. Icono: SVG 512 de línea simple, una tinta, con
`gimg brand trace` y `viewBox` recortado al dibujo.

## Cola, por orden

| # | Fila | Pieza | Acento | Motivo | Destino en el Portal | Estado |
|---|---|---|---|---|---|---|
| 1 | 60 | Voice Generator, portada + `-mini` | `#D9467A` | boya de campana con ondas de sonido y banderín rosa; puede partir de la tarjeta 15v (`proxima.webp`) | `src/img/galivelop-voice-generator/60-portada-voice-generator.png` | encolada #1987-1989 (`60-portada-voz`, sin generar) |
| 2 | 61 | Voice Generator, OG | `#D9467A` | la boya con sus ondas, a la derecha | `tools/og/fuentes/galivelop-voice-generator/og-base.png` | sin pedido: vale q1153; falta copiarla en el Portal |
| 3 | 38 | Model Atlas, portada + `-mini` | `#b455c8` (no el `#8A6A3B` del 2026-11-27) | atlas de cartas abierto flotando, dos boyas que marcan páginas, una con banderín en el acento | `src/img/galivelop-models/38-portada-models.png` (la `proxima.webp` q1913 es otra imagen) | encolada #1990 (`38f-portada-models`, atlas pintado, sin generar) |
| 4 | 39 | Model Atlas, OG | `#b455c8` | el mismo atlas abierto, a la derecha | `tools/og/fuentes/galivelop-models/og-base.png` | encolada #1991 (`39f-og-models`, sin generar) |
| 5 | 57 | Galivelop Terminal, portada + `-mini` | `#6C5CE7` (índigo vivo, confirmado) | terminal de papel con banda en el hondo `#5341c9` y barco de papel en la línea de estado; aros en el agua | `src/img/galivelop-terminal/57-portada-terminal.png` | encolada #1992 (`57-portada-terminal`, sin generar) |
| 6 | 58 | Galivelop Terminal, OG | `#6C5CE7` | la terminal con su barco, a la derecha | `tools/og/fuentes/galivelop-terminal/og-base.png` | encolada #1993 (`58-og-terminal`, sin generar) |
| 7 | 59 | Galivelop Terminal, icono SVG | `#6C5CE7` | monograma **GVT** (trazo 12/128, una tinta, sin cuadrado de fondo; sirve a los dos repos) | `public/proyectos/galivelop-terminal/icono.svg` | SVG por código, aprobado por la persona el 2026-12-05 |
| 8 | 62 | Galivelop ADE, icono SVG | `#0097ac` (hondo `#008094`) | monograma **GVADE** (la persona, 2026-12-05: GVA es de Artifacts), como el 59; sin degradados, desenfoques ni esquinas redondeadas | `public/proyectos/galivelop-ade/icono.svg` | SVG por código (62c, dos líneas), aprobado por la persona el 2026-12-05 |
| 9 | 63 | Galivelop ADE, tarjeta (1600×900 → 720×405) | `#0097ac` | baliza cuadrada con la esquina superior derecha cortada a 45°, unida por cabos a tres boyas pequeñas, banderín en el acento | `public/proyectos/galivelop-ade/proxima.webp` | encolada #1994 (`63-tarjeta-ade`, sin generar) |

Acento de Terminal: `#6C5CE7`, el índigo vivo de `docs/marca.md` del repo `Zeldris/galivelop-terminal` (7f79c6d; hondo `#5341c9` para texto en claro, `#8f82ee` en oscuro). Confirmado por la persona el 2026-12-04; ya no se usa `#3B5BDB`. Queda cerca del violeta del generador (`#7C5CD6`): se mira en la prueba.

## Encolado el 2026-12-05 (sin generar; Q-5 a Q-8)

- **Cola:** en pausa y sin servicio. El Portal va el primero (pedido por la persona el 2026-12-05): #1987-1994, unos
  57 min (estimado del motor: 398-437 s por intento); detrás, 3 del banco (#1984-1986) y 20 mapas de Tarkor
  (#1925-1944). `queue list` ordena por id: el orden real es `position` (`--json`). `gimg queue resume` solo con el
  servicio del equipo vivo.
- **Bases:** formas pintadas sobre el mar q1670, img2img (`bases-cola-portal-2026-12-04.py`). El aviso `hex … no es de la
  paleta` al encolar es el acento de cada proyecto.
- **38/39:** el atlas abierto falló cuatro rondas (q1701, q1704, q1905, q1906). Esta es la prueba con formas pintadas; si
  en 2-3 intentos no sale, se proponen al Portal las boyas q1913/q1912.
- **60/61:** la 60 parte de la idea de q909 (tarjeta 15v), repintada sobre q1670. La 61 es q1153 (`24-og-voz.png`): el
  Portal la copia a `tools/og/fuentes/galivelop-voice-generator/og-base.png`.
- **59/62:** SVG en `piloto/portal-marca/portal-web-final/`. Aprobados por la persona el 2026-12-05: GVT
  (`galivelop-terminal/svg/59-icono-terminal.svg`) y GVA, que es de **Artifacts**
  (`galivelop-artifacts/svg/62-icono-artifacts-gva.svg`, `#B0683A`; no sustituye aún su icono). El del ADE es **GVADE**:
  `galivelop-ade/svg/62c-icono-ade-gvade-2lineas.svg` (dos líneas, elegido en Q-10; la de una línea, en `descartes/`). El Portal y
  `galivelop-ade/docs/marca.md` aún dicen GVA para el ADE: lo corrigen sus sesiones.
- **Mirar al revisar:** las rayas grises de la terminal (que no salgan letras), los dos índigos, la banda `#008094` de la
  baliza ADE y el contorno de la campana de la 60.
- **Hojas de marca:** de los cuatro proyectos, solo Voice Generator la tiene en `docs/marcas/`; Terminal y ADE tienen
  `docs/marca.md` en su repo.
- **Por aplicar en el Portal, sin generar nada:** 35 (el entregado es q1756, la fila aún dice q1146), 39 (q1912), 48
  (q1919), 50 (q1947) y 52 (q1949).

Al acabar cada pieza: apuntar su intento (`q…`) en la columna «Estado» y devolverlo a la persona para anotarlo como
«entregado» en el Portal.
