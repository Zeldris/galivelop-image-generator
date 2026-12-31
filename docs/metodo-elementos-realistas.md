# Método: elementos que parecen una foto real

Para un edificio, objeto o decorado suelto que tenga que parecer fotografiado. Sale de la choza `cho3a` (q2444, 31-12): la persona
dijo «casi parece una foto del mundo real» y «el trabajo es brutal», y pidió guardarlo para el futuro. Probado con una sola pieza.

## Cuándo usarlo

- **Sí:** lo que pida realismo de foto.
- **En Tarkor, no tal cual.** La persona (31-12): Gorhorn es realista pero tira a lo fantástico, sin ser hiperrealista; esta choza
  se pasa. Sirven los pasos 1 a 3; la luz y el color se cambian (abajo).

## Pasos

1. **Referencia de diseño.** Mirar la imagen que manda (en Tarkor, la del juego) y sacar forma, estructura y materiales.
2. **Maqueta 3D propia en Blender** (`docs/records/apertura/choza3d.py`, unos 40 s). Fija lo que el modelo no respeta desde texto:
   silueta, armazón, uniones y huecos. Materiales sencillos con su color aproximado y algo de irregularidad; el elemento solo,
   grande y centrado, con cielo liso. Compararla con la referencia y corregirla antes de pintar: es lo barato.
   `blender -b -P choza3d.py -- salida.png 24`
3. **Pintar encima una sola vez** (`docs/records/apertura/choza_i2i.py`): Z-Image, perfil `panorama`, 12 pasos, **fuerza 0,60**, unos
   11 min. La maqueta se aclara un poco antes. No se da otra pasada sobre el resultado.
4. **Comparar al lado de la referencia** y decir en qué mejora y en qué no.

## Qué se escribe en el pedido

- «Live-action film still, 35mm film, real full-size film set construction, razor sharp focus».
- **Cada material con su desgaste**, no solo su nombre: hueso amarillento, seco, agrietado a lo largo, con mugre en los poros;
  cuero rígido, mate, arrugado y manchado; cuerda deshilachada, con nudos desiguales y cabos sueltos.
- Cómo se une cada parte: costuras gruesas, muchas vueltas de cuerda, tiras colgando.
- **Luz fría, suave y sin dirección, sombras blandas, colores apagados**: es lo que más lo acerca a una foto de día nublado.

## Qué falló antes

- **Solo texto** (`cho2`, q2443): huesos de plástico apoyados en una carpa de cuero nuevo. El modelo pinta su idea del objeto.
- Aún flojo en `cho3a`: menos huesos que la referencia, más claros y limpios, y las puntas de arriba demasiado largas.

## Para llevarlo a lo fantástico (hipótesis, sin probar)

Mismos pasos, con luz baja y de lado, sombras hondas, color más rico y formas algo exageradas ya en la maqueta. Medida: Gorhorn sentado.

La persona (31-12), al ver la maqueta de fantasía: más alta y voluminosa, y **sin perder los detalles realistas**, «bien casados con los
toques fantásticos», como un vídeo de WoW o la intro de un juego. Por eso en el pedido de fantasía (`choza_fantasia.py`) el desgaste de cada
material se escribe entero, igual que en el realista, y no se pone «painterly»: solo cambian luz, color, proporciones y densidad.
Las maquetas se enseñan diciendo que están sin pintar: parecen un resultado sin detalle.
