# Nota de marca y autoaprobación (desde 2026-11-29)

Regla de la persona (2026-11-29): **toda imagen que saque 9/10 o más sobre la nota de la marca se aprueba sin
preguntar**; por debajo, se rehace o se le presenta. El corte empezó en 8 y la persona lo subió a 9 el mismo día; lo
ya aprobado con 8 (og GVIG q1573, icono artifacts q1520) se queda. gimg no da nota (`gimg measure` solo da números, sin veredicto):
la pone el agente con esta rúbrica, sacada de §12 «Aceptación» y §14 de cada `docs/marcas/<marca>/hoja.md` y de
«Prohibido en toda la familia» (`docs/marcas/portal/hoja.md`).

| Criterio | Puntos | Qué se mira |
|---|---|---|
| Composición pedida | 3 | elementos y cuentas del pedido, posición, zonas vacías donde el pedido las pide |
| Tintas | 2 | solo las tintas de la hoja y el acento del proyecto (`gimg measure --palette`); el acento no domina |
| Prohibidos | 2 | nada de «Prohibido en toda la familia» (texto, degradados, resplandor, esquinas redondeadas, color fuera de las tintas…) |
| Estilo de la serie | 2 | casa con lo ya aprobado de la serie (og: mar grabado con aros; iconos: una tinta, sin relleno, nodos huecos) |
| Técnica | 1 | sin artefactos; iconos recortables del croma y legibles a 24 px |

Los umbrales YAVG 45-65 / SATAVG 13-19 del Portal son de sus piezas oscuras (r4-r5) y no se aplican a la serie og
clara de los productos; para Tarkor, los suyos de §12.

## Notas

| Fecha | Pieza | Intento | Nota | Resultado |
|---|---|---|---|---|
| 2026-11-29 | og GVIG etapa 2 (24i) | q1573 | 8,5 | aprobada; q1148 a `aprobadas/` |
| 2026-11-29 | og GVIG etapa 2 | q1575 / q1574 / q1576 | 8 / 7,5 / 7 | en gimg (q1574 sombra difusa, q1576 artefacto) |
| 2026-11-29 | og Developer etapa 2 (24g) | q1569-1572 | 7 | no: banderín verde bosque (`#0b5a3a`), no el acento `#0e9a93`; rehecho en 24g-70 (fuerza 0,7, prompt del color) |
| 2026-11-29 | icono artifacts (23) | q1520 | 8 | aprobado; PNG 512² y SVG en cobre `#b0683a` (matte `--holes`, trace color) |
| 2026-11-29 | icono artifacts | q1521 / q1522 | 7,5 / 6 | esquinas redondeadas / relleno |
| 2026-11-29 | og client-catcher etapa 1 (24j) | q1530 | elegida para la etapa 2 | 24k 1587-1590 |
| 2026-11-29 | icono client-catcher | q1527-1529 | 0 | verde sobre croma verde; rehecho en magenta (1577-1579) |
