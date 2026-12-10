# Piezas del Instalador de GVTerm (P-pjh5mp, 2026-12-08)

Todas desde el monograma GVT aprobado (pieza 59, `59-icono-terminal.svg`: G, V y T en una fila, trazo 12/128, remates
rectos e ingletes). La copia del Portal (`public/marca/monogramas/galivelop-terminal.svg`) es otro dibujo (GV sobre T,
trazo 9, remates redondeados): no se ha usado.

| # | Archivo | Qué es | Va a `installer/app/iconos/` como |
|---|---|---|---|
| 1 | `1-gvt-una-tinta.svg` | GVT en `currentColor`, `viewBox` recortado al dibujo | — |
| 2 | `2-simbolo-gvt.svg` | cuadrado de 128 `#6C5CE7`, chaflán 28/128, GVT blanco (escala 0,7: trazo 8,4/128) | `fuente.svg` |
| 3 | `png/icono-<lado>.png` | 16, 24, 32, 48, 64, 128, 256 y 512 px, de `rsvg-convert` sobre el 2 | `32x32.png`, `64x64.png`, `128x128.png`, `icon.png` (= 512) |
| 4 | `4-icono.ico` | un PNG por tamaño, 16 a 256 (`gimg export`) | `icon.ico` |
| 5 | `5-nsis-cabecera.bmp`, `5-nsis-lateral.bmp` | BMP de 24 bits sin alfa, 150×57 y 164×314, papel `#fbfcfd` con el símbolo | `nsis-cabecera.bmp`, `nsis-lateral.bmp` |
| 6 | `6-social-1280x640.png` | la base sin texto de la OG de Terminal del Portal (q1999, 1200×630) escalada a 1280×672 y recortada 16 px arriba y abajo | — (la sube la persona en GitHub) |

A 16 px el GVT se lee justo; a 24 y más, bien.
