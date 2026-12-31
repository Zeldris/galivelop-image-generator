# Método: poner nota a una imagen y llegar al nivel de una referencia

Pedido por la persona el 2026-12-30, tras un fondo que puntué con 8 y se veía peor que la plancha: «no se trata de
intentarlo e intentarlo en la misma línea, es entender cómo llegar a un resultado de un pedido del que ya tenemos una
referencia mínima de la calidad». Vale para las escenas de Tarkor (imagen real de cine); los iconos y las og siguen con
la rúbrica de `docs/records/nota-marca-autoaprobacion.md`, de donde salen también las franjas (≥ 9, 8,5-9, < 8,5).

## 1. Antes de generar: leer la referencia

1. **Elegir la referencia mínima** entre lo aprobado por la persona. En Tarkor es `tarkor-3-gorhorn-hoy.png` (Gorhorn
   sentado); para la luz de noche, además, `tarkor-2-gorhorn-nino.png`.
2. **Leer su ficha** (`.md` al lado): de qué salió, en qué orden, con qué textos y fuerzas. El camino se copia; el tema, no.
3. **Escribir en tres líneas** qué la hace buena, qué pide el encargo que ella no tiene y con qué pieza se resuelve.
4. Si el camino previsto se aparta del de la referencia (otro modelo, un boceto, otra resolución), se dice por qué y se
   mide el primer resultado antes de seguir por él.

Lo que tienen en común las dos aprobadas de Tarkor, y les falta a los fondos rechazados:

| Rasgo | Aprobadas | Rechazadas |
|---|---|---|
| Origen | solo texto; lo demás se añade después, de uno en uno | todo en un texto (`fondo-1`, `-4`, `-6`) o sobre un boceto FLUX (`fondo-7`) |
| Foco | uno | varios fuegos, matas y rocas compitiendo |
| Calma | más de media imagen es cielo, arena o pared | detalle en todas partes |
| Luz | una, con bruma que come lo lejano | lo lejano, tan nítido y contrastado como lo cercano |
| Color | una familia y un acento | hierba amarilla, tierra roja y fuego a la vez |
| Ruido en lo liso | 0,31-0,41 | `fondo-7`: 1,87, heredado del boceto (2,15) |

## 2. Lo que mide el script

`~/.cache/gvig-taller/venv/bin/python docs/records/notas/compara.py REFERENCIA CANDIDATA --out hoja.png` mide el ruido en
las zonas lisas (tope 0,60) y el ancho propio (2688), y monta una hoja con recortes al 100 % junto a la referencia. Lo que
no pasa **no se puntúa: se arregla**. Pasar no da puntos: `fondo-1` y `fondo-4` tienen el ruido limpio y se rechazaron.
`gvig grade` no se usa para decidir aquí: da 8,7 a `fondo-4` y 7,9 a la del niño, aprobada. Si la imagen no tiene
ninguna zona lisa, el ruido sale alto sin serlo: se mira la hoja.

## 3. La nota: siempre contra la referencia

La referencia vale **9**. Cada criterio se decide mirando la hoja, con la pregunta «¿igual, mejor o peor que ella?», y se
escribe el motivo de cada punto que se quita.

| Criterio | Puntos | Pregunta |
|---|---|---|
| Realismo de la materia | 3 | al 100 %, ¿parece fotografiado (piedra, tela, humo, tierra) o pintado? |
| Pedido y mundo | 3 | ¿está todo lo pedido y nada que contradiga el lore o las imágenes de Tarkor? |
| Luz y unidad | 2 | ¿una sola luz, bruma con la distancia y nada que parezca pegado? |
| Foco y calma | 1 | ¿se sabe a dónde mirar y hay zonas tranquilas? |
| Acabado | 1 | ¿sin restos, repeticiones ni formas rotas a tamaño final? |

- **Topes:** peor materia que la referencia, como mucho 7; un fallo que se ve sin buscarlo (llama suelta, ventana en una
  choza), como mucho 8. Los topes mandan sobre la suma.
- La nota se escribe **antes** de enseñar la imagen y después se apunta la de la persona al lado.
- **Las dos no se comparan** (la persona, 31-12): esta mide cuánto se cumple el pedido; la suya, cuánto se acerca a lo que
  busca, que puede ir más allá de lo pedido. Esta tabla solo se corrige si se dio por cumplido algo pedido que no lo estaba.

| Imagen | Realismo | Pedido | Luz | Foco | Acabado | Nota | La persona |
|---|---|---|---|---|---|---|---|
| `tarkor-3-gorhorn-hoy` | 2,7 | 2,7 | 1,9 | 0,9 | 0,8 | **9** | 9 a la figura; aprobada con objetos |
| `fondo-1` | 1,8 | 1,2 | 1,8 | 0,4 | 0,4 | **5,6** | rechazada |
| `fondo-4` | 2 | 1,5 | 1,4 | 0,4 | 0,4 | **5,7** | rechazada |
| `fondo-7` | 1,2 | 1,8 | 1,5 | 0,6 | 0,2 | **5,3** | «peor que la plancha», sin número |
| `fondo-9` (primer montaje) | 2,3 | 2,6 | 1,8 | 0,9 | 0,7 | **7** (suma 8,3; tope de materia) | sin enseñar |
| `fondo-10` (suelo rehecho a 0,5) | 2,6 | 2,7 | 1,8 | 0,9 | 0,7 | **8,7** | **6**; aprobada para no gastar más tiempo; faltan las huellas |

Las cuatro primeras se puntuaron sabiendo ya la respuesta: ajustan la regla, no la prueban. La prueba fue `fondo-10`, y **falló en un punto: dio por cumplido un pedido al que
le faltaban las huellas**. Correcciones desde entonces:

- **Lo pedido que no se ve en la imagen que se enseña es una falta**, aunque vaya a llegar en otra capa: como mucho 7. Se
  enseña ya montado.
- **En escenas de Tarkor no hay autoaprobación**: aprueba la persona, porque lo que busca no cabe entero en los requisitos.
- Al retomar esta escena para el juego, lo primero es preguntar a la persona qué más le quitó puntos.

## 4. Si no llega: cambiar de camino, no de semilla

1. Nombrar el criterio que más baja y su **causa**, comprobada (medir el paso anterior: boceto, base, recorte).
2. Un segundo intento por el mismo camino solo si la causa es el azar de la semilla. Si es del camino, se cambia el camino.
3. Con dos intentos sin subir de nota, se vuelve al punto 1 y se compara paso a paso con la receta de la referencia.

| Lo que falla | Causa vista | Qué se cambia |
|---|---|---|
| grano, trazo de pintura | boceto FLUX como base | solo texto, o base propia limpia; de FLUX, solo mirar la composición |
| algo de grano sin boceto (0,82-1,08 en piezas de noche, solo texto) | causa sin saber: quitar «fine film grain» del texto no lo baja (`pas8b`, 1,08) | alisar solo las zonas sin detalle al montar (`limpia` de `docs/records/apertura/fondo9.py`) y medir otra vez |
| un objeto que nadie pidió (bola naranja en `pas8`) | el texto común pedía un acento de color sin nada que lo lleve | el acento se nombra solo en la pieza que tiene el fuego |
| suelo blando al 100 % | base alisada y ampliada al doble, y pasada a solo 0,35 | alisar solo el cielo; el primer plano, de cerca a 0,5 (comprobado en `fondo-10`; a esa fuerza inventa objetos, aquí grietas y palos: se tapan al montar) |
| elementos en fila, repetidos | demasiadas cosas en un texto | un texto por elemento y montaje |
| lo lejano, sin forma o de juguete | pocos píxeles | pieza propia con teleobjetivo, reducida al montarla |
| parece pegado | cada pieza con su luz | manda la imagen aprobada; pasadas de unión con el contacto dentro (`metodo-personajes.md`, paso 6) |

En las escenas de Tarkor, el paso 2 de la escalera (bocetos FLUX y Z-Image encima) queda sustituido por esto.

**Más realista no es más nota en Tarkor** (la persona, 31-12, sobre la choza `cho3a`): Gorhorn es realista pero tira a lo fantástico, sin ser
hiperrealista. Si parece una foto del mundo real, se pasa, aunque esté muy bien hecha. Se mira la luz, las sombras y la saturación.
