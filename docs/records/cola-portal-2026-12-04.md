# Cola del pedido del Portal del 2026-12-04

Fuente (solo lectura): `Zeldris/Portal-Galivelop`, rama `ccr-365f3b87-34eiag`, `docs/records/pedido-generador-2026-12-04.md`
y `docs/marca.md` sección H (filas 38, 39 y 57-61). En la nube no hay motor real (`gimg doctor`: motor `fake`, sin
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
| 5 | 57 | Galivelop Terminal, portada + `-mini` | **por confirmar** (`#6C5CE7` o `#3B5BDB`) | terminal de papel con banda en el acento y barco de papel en la línea de estado; aros en el agua | `src/img/galivelop-terminal/57-portada-terminal.png` | **retenida: no generar hasta confirmar el acento** |
| 6 | 58 | Galivelop Terminal, OG | por confirmar | la terminal con su barco, a la derecha | `tools/og/fuentes/galivelop-terminal/og-base.png` | retenida |
| 7 | 59 | Galivelop Terminal, icono SVG | por confirmar | ventana de terminal con galón `>` y línea de estado con barco de papel pequeño | `public/proyectos/galivelop-terminal/icono.svg` | retenida |

Acento de Terminal: `#6C5CE7` queda muy cerca del violeta del generador (`#7C5CD6`); si no se distinguen en la prueba,
usar `#3B5BDB` y avisar al Portal para cambiar el acento de su ficha.

Al acabar cada pieza: apuntar su intento (`q…`) en la columna «Estado» y devolverlo a la persona para anotarlo como
«entregado» en el Portal.
