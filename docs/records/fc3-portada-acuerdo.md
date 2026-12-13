# FC.3 — acuerdo de las reglas de portada con las marcas (2026-12-13)

Marcas de la persona: `tests/golden/portada/marcas.md` (8 `si`, 12 `no`; 20 imágenes). Umbral acordado: 90 % (18 de 20).

Búsqueda (`tests/golden/portada/busqueda_umbral.py`): una regla de un umbral sobre zona libre en 12 celdas (4x3) o
proporción de 5 familias de color (azul marino, azul, claro, crema, verde).

- Mejor regla única: 16/20 = 80 % (`free_10` ≤ 66,7 o `LIGHT` ≥ 29,7). Bajo el umbral.
- Con ~100 umbrales candidatos y 20 imágenes, hasta ese 80 % puede ser sobreajuste.
- `object_box` y `safe_crop` no separan: el fondo es el mar y la caja ocupa todo el cuadro (0,0-1,1).
- Las marcas dependen de lo que la medida no ve: objeto bien formado (la boya 1-2 sí, el faro 4 no), coherencia y
  fidelidad de marca (hoja 16 sí, hoja 10 no con medidas casi iguales).

Conclusión: FC.3 **no llega** al umbral con las primitivas de FC.1. No se escriben reglas que pasen por azar.
Opciones para la persona: ver la bitácora.

## Cierre (2026-12-13, la persona confirma la opción 1)

Regla blanda `cover-sea-light` (`examples/portal/marca.json`, pieza `06-portada`): proporción de azul claro de 20 a 45 %.
Con las 5 familias de la búsqueda deja pasar los 8 `si` y marca 4 de los 12 `no` (6, 10, 13, 15). Es un filtro, no una
decisión: sobre las 20 marcas el acuerdo es 12/20. Los umbrales salen de 20 imágenes: revisar en FC.4 con `piloto/` entero.
Lo visual (objeto bien formado, coherencia, marca) → cola de revisión humana con hoja de contacto.
