# El método: cada imagen resuelve un encargo y mejora la siguiente

Es el flujo de trabajo de este repo aplicado a las imágenes. Vale para cualquier categoría (marca, fantasía, redes,
fotorrealismo) y para quien lo lleve: la persona, Claude, otro agente o uno local. Pedido por la persona el 2026-12-31.

**Por qué así.** Al repasar todo lo generado se ve lo mismo en marca y en fantasía: repetir con otra semilla casi nunca
subió la nota. Los saltos (el orco de 5 a 9, el niño de 6 a 8,5, la cuenca, los iconos) llegaron al parar, comparar con
lo mejor, buscar la causa y cambiar de camino. El ciclo hace que eso pase siempre, no solo cuando la persona lo pide.

## El ciclo

| Paso | Qué se hace | Lo vigila |
|---|---|---|
| 1. Entender | Qué se pide, para qué, quién lo aprueba y su referencia. **Si está claro, se sigue; si hay una duda, se pregunta antes de empezar** | `ready` |
| 2. Partir de lo mejor | La mejor pieza de su tipo y su receta (`bases.json`). Sin camino probado (menos de 8,5), se investiga y la persona aprueba el diseño | `ready` |
| 3. Diseñar | Partes, cuántas, para qué sirve cada una, de qué material; cómo se sostiene; luz; dónde hay detalle y dónde calma; qué no puede salir | `ready` |
| 4. Generar | Una mejora a propósito. Si falla, la causa; con dos fallos por un camino, se cambia el camino | `ready` |
| 5. Pasar el filtro | `coherencia.py`: en la maqueta, lo que flota, tiene una punta al aire, se cruza, tapa una puerta o no pisa; en lo montado, los cortes rectos. Lo que salga se arregla, o se acepta con su motivo en `coherence_ok` | `ready` y `show` |
| 6. Comprobar y enseñar | Junto a la mejor, a tamaño real, con nota y diciendo qué es y dónde está | `show` |
| 7. Cerrar | Retro de la pieza: qué se aprendió; se enseña a la persona la lista de sus comentarios y cada uno pasa a regla (general, de categoría, de tipo) o se queda en la pieza. Si superó a la mejor, es el nuevo punto de partida | `close` |

`python3 docs/metodo/metodo.py` sin más explica las órdenes. `turno.sh` no pinta si `ready` no sale en verde, y `ready`
no deja empezar otra pieza del mismo tipo mientras quede una con nota y sin cerrar.

**El filtro va antes que el ojo.** Una escena (`fondo` o `serie`) no se pinta sin su maqueta medida: la ficha nombra su
escena (`scene`) o dice por qué no la tiene (`no_scene`). El filtro quita lo que se puede medir; no ve una mano mal dibujada,
una sombra que falta ni una luz que no casa, así que después se sigue mirando la imagen de cerca. Una incoherencia que se
escape y se pueda medir se añade a `coherencia.py` con su test.

**Dos notas que miden cosas distintas.** La del agente es objetiva: cuánto cumple la imagen los requisitos del pedido. La de
la persona es subjetiva: cuánto se acerca a lo que busca, que puede ser una mejora o un cambio sobre lo que pidió. No se
restan ni se ajusta una a la otra. Que discrepen no es un error de puntuación: sus comentarios se convierten en requisitos
nuevos, y contra ellos se mide el intento siguiente.

**De dónde salen los requisitos.** Del pedido, y cuanto más claro, antes se llega: lo que no quede claro se pregunta antes de
pintar, no se adivina. Las reglas objetivas crecen con los casos reales, cuando uno las pide. Un fallo se separa siempre en
dos: el pedido no lo decía (se añade el requisito) o ya estaba dicho o escrito en una receta y no se cumplió (es del agente).

## Dónde vive cada cosa

- `reglas.json`: las reglas, con su porqué, las fechas en que se pidieron y quién las vigila (`script`, `agente` o `persona`).
- `bases.json`: el punto de partida de cada tipo, su receta, lo siguiente que mejorar y de dónde viene.
- `fichas/`: una por encargo. Se rellena al empezar y se cierra con su retro.
- `docs/metodo-*.md`: las recetas, con el detalle de cada camino.

## Retro del conjunto

`metodo.py retro`, al cerrar cada tanda y antes de llevar una versión a `main`. Se presenta a la persona. **Una regla que
ha habido que repetir se convierte en comprobación** siempre que un script pueda verla. Un comentario repetido añade su
fecha a la regla que ya existe; no se crea otra.

## Hacia gvig

Son datos y no prosa para que gvig los use con la 0.17.0 (categorías, `docs/plan/fm.md`). Lo de `script` lo hará gvig solo;
lo de `agente` irá a la bandeja, que ya pueden contestar una persona, Claude o un modelo local.

Este repo es público: aquí no van datos personales, frases literales de la persona ni encargos que deban esperar a publicarse.
