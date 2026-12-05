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
| 1 | 60 | Voice Generator, portada + `-mini` | `#D9467A` | boya de campana con ondas de sonido y banderín rosa; puede partir de la tarjeta 15v (`proxima.webp`) | `src/img/galivelop-voice-generator/60-portada-voice-generator.png` | por generar |
| 2 | 61 | Voice Generator, OG | `#D9467A` | la boya con sus ondas, a la derecha | `tools/og/fuentes/galivelop-voice-generator/og-base.png` | por generar |
| 3 | 38 | Model Atlas, portada + `-mini` | `#b455c8` (no el `#8A6A3B` del 2026-11-27) | atlas de cartas abierto flotando, dos boyas que marcan páginas, una con banderín en el acento | `src/img/galivelop-models/38-portada-models.png` (la `proxima.webp` q1913 es otra imagen) | por generar |
| 4 | 39 | Model Atlas, OG | `#b455c8` | el mismo atlas abierto, a la derecha | `tools/og/fuentes/galivelop-models/og-base.png` | por generar |
| 5 | 57 | Galivelop Terminal, portada + `-mini` | `#6C5CE7` (índigo vivo, confirmado) | terminal de papel con banda en el hondo `#5341c9` y barco de papel en la línea de estado; aros en el agua | `src/img/galivelop-terminal/57-portada-terminal.png` | por generar (la última de la cola) |
| 6 | 58 | Galivelop Terminal, OG | `#6C5CE7` | la terminal con su barco, a la derecha | `tools/og/fuentes/galivelop-terminal/og-base.png` | por generar |
| 7 | 59 | Galivelop Terminal, icono SVG | `#6C5CE7` | monograma **GVT** (trazo 12/128, una tinta, sin cuadrado de fondo; sirve a los dos repos) | `public/proyectos/galivelop-terminal/icono.svg` | por generar |
| 8 | 62 | Galivelop ADE, icono SVG | `#0097ac` (hondo `#008094`) | monograma **GVA**, como el 59; sin degradados, desenfoques ni esquinas redondeadas | `public/proyectos/galivelop-ade/icono.svg` | por generar |
| 9 | 63 | Galivelop ADE, tarjeta (1600×900 → 720×405) | `#0097ac` | baliza cuadrada con la esquina superior derecha cortada a 45°, unida por cabos a tres boyas pequeñas, banderín en el acento | `public/proyectos/galivelop-ade/proxima.webp` | por generar |

Acento de Terminal: `#6C5CE7`, el índigo vivo de `docs/marca.md` del repo `Zeldris/galivelop-terminal` (7f79c6d; hondo `#5341c9` para texto en claro, `#8f82ee` en oscuro). Confirmado por la persona el 2026-12-04; ya no se usa `#3B5BDB`. Queda cerca del violeta del generador (`#7C5CD6`): se mira en la prueba.

## Antes de encolar (revisado el 2026-12-05; nada encolado)

- **Pedidos:** no hay ninguno escrito para 57, 58, 60 ni 63; van en `examples/portal/orders/marca/` (perfiles `portada` y
  `social`), con formas pintadas sobre el mar q1670 (`docs/records/coloca-formas.py`) e img2img, como `38e` y `31h`.
- **38/39:** el atlas abierto falló cuatro rondas (q1701, q1704, q1905, q1906) y se cambió por las boyas q1913/q1912
  (`troubleshooting-hojas-repos.md`). Los pedidos `38e`/`39e` son los de las boyas, no los del atlas.
- **60/61:** existen q909 (tarjeta 15v, base posible de la 60) y q1153 (`24-og-voz.png`, el motivo de la 61, sin copiar a
  `tools/og/fuentes/` en el Portal).
- **59/62:** monogramas; no salen de pedidos al modelo (letras poco fiables): SVG por código.
- **Hojas de marca:** de los cuatro proyectos, solo Voice Generator la tiene en `docs/marcas/`; Terminal y ADE tienen
  `docs/marca.md` en su repo.
- **Por aplicar en el Portal, sin generar nada:** 35 (el entregado es q1756, la fila aún dice q1146), 39 (q1912), 48
  (q1919), 50 (q1947) y 52 (q1949).
- **Cola del motor:** en pausa y sin servicio; delante hay 3 del banco (#1984-1986) y 20 mapas de Tarkor (#1925-1944).

Al acabar cada pieza: apuntar su intento (`q…`) en la columna «Estado» y devolverlo a la persona para anotarlo como
«entregado» en el Portal.
