# Lecciones para llegar a nota 8,5-10 en la serie del Portal

Objetivo (la persona, 2026-12-09): cumplir lo que pide el cliente (el Portal) con la nota más alta posible, con la
exigencia de 8,5-10 y **sin cambiar la paleta, la nota ni el pedido** para que salga. La nota es `gimg grade`
(paleta, luminancia, saturación, marco, grabado; 0-10); ≥ 9 se aprueba, 8,5-9 se presenta, < 8,5 se rehace.

## Lo medido (2026-12-09)

| Qué | Nota | Dato |
|---|---|---|
| Primeros intentos 65, 66, 68, 69, 72 (img2img 0,55 sobre el mar q1670) | 6,1-7,1 | paleta 2,4-3,3 en todos |
| Repeticiones (semilla nueva, prompt corregido, fuerza 0,45-0,55) | 6,0-6,5 | no mejoran: repetir sin cambiar de método no sube la nota |
| 66 con trazo grueso y solo las tintas de la paleta, fuerza 0,65 (q2031) | 5,9 | la paleta sube a 4,4 pero el grabado cae a 0,0 |
| Mar base q1670 sin objetos | 6,3 | paleta 5,6, luminancia 3,5: el techo de la serie lo pone la base |
| Piezas ya aprobadas del Portal (og artifacts, developer, client-catcher, GVE) | 5,5-6,4 | aprobadas a ojo antes de existir la nota |
| 6 mares en borrador, 3 prompts de paleta | 5,2-7,8 | el mejor (b2): cinco colores exactos; la luminancia es lo más flojo |

## Lecciones

1. **Repetir con otra semilla no sube la nota.** Las repeticiones de 65, 68, 69 y 72 quedaron igual o peor. Antes de
   repetir hay que cambiar algo que la subnota baja pueda notar: base, prompt de color o fuerza.
2. **Mirar la subnota, no la nota.** La nota global esconde qué falla: la paleta (2,4-3,3) y el grabado (0-5 en
   img2img) explican casi todo. Cada intento se lee por subnotas antes de decidir.
3. **La base manda.** Con img2img sobre un mar que ya puntúa 6,3, el techo de las piezas es ese. Hay que subir la
   nota del mar (luminancia y paleta) antes de colocar objetos encima.
4. **Nombrar los colores exactos en el prompt ayuda más que «y sus tintas».** «Cerulean y sus tintas» deja azules
   intermedios fuera de la paleta; listar los cinco colores y prohibir los intermedios subió la paleta de 5,6 a
   6,5-6,8 en mares puros.
5. **Un mar con dos tintas sobre papel es peor** (5,2-5,9): luminancia 0,5-1,3. No usar.
6. **El trazo grueso y plano quita el grabado** (0,0): el medidor reconoce el grabado por la textura fina. Palette y
   grabado se compensan, hay que subir las dos a la vez.
7. **Los borradores no sirven de base**: salen con horizonte y cielo, que el Portal prohíbe. Sirven solo para
   comparar notas entre prompts.
8. **No se toca la paleta ni la nota para aprobar** (la persona): se cumple el pedido tal cual; una nota baja se
   arregla generando mejor.

9. **Pedir «vista cenital, sin horizonte, agua pálida» a tamaño completo falla** (#2038-2041, 4,1-4,9): el modelo
   ignora «sin horizonte» (los cuatro salen con horizonte y nubes), pinta ondas finas y densas, y la luminancia
   queda en 0,0 y el grabado en 0-3,7. La paleta sí sube (5,1-7,2). Cambiar a la vez vista, luminosidad y colores
   empeora: se cambia **una cosa por prueba** y se compara con su control.
10. **Los borradores mejores (a1 7,5, b2 7,8) eran el prompt original con los cinco colores nombrados**: la
    variante que funciona es la pequeña, no la reescrita.

11. **La nota de un borrador no se conserva a tamaño completo** (#2042, b2 con la misma semilla): borrador 7,8 →
    completo 5,7. Luminancia (5,7 → 4,6) y paleta (6,5 → 6,2) casi igual; el grabado cae de 8,2 a 0,0.
12. **El grabado mide la densidad de bordes y el mar completo tiene demasiados, no pocos** (medido con
    `grade.edge_density`): objetivo = mediana de las 4 referencias del Portal = 0,182 (tolerancia 0,15; las
    referencias van de 0,049 a 0,478). Mares: b2 borrador 0,209 y a1 borrador 0,172 (dentro, grabado 8-9);
    b2 completo 0,354, d1 0,348 (fuera, grabado 0,0). La textura fina que el modelo pinta a tamaño completo
    cuenta como bordes. Para subir el grabado hay que **menos textura fina**: olas más anchas y menos
    ondulación, no líneas más gruesas.
13. **El objetivo de grabado depende de solo 4 referencias muy dispares** (0,049-0,478): la mediana es frágil. Es una
    limitación del medidor (`EDGE_GRAD`, «a calibrar»), no del pedido; se apunta, no se toca la nota.

14. **«Olas anchas, sin ondulación fina» baja poco los bordes y cuesta paleta y luminancia** (#2043, b2 + esa
    frase): bordes 0,354 → 0,308 (objetivo 0,18), grabado 0,0 → 1,6, pero paleta 6,2 → 5,5 y luminancia 4,6 → 3,4;
    nota 5,6 (control 5,7). Una frase de prompt no cambia la textura que el modelo pinta a tamaño completo.

15. **Ampliar un borrador conserva la nota exactamente** (ffmpeg lanczos 704×384 → 1600×900): b2 7,8 y a1 7,5, mismos
    bordes (0,209 y 0,172). Es esperable: `grade._grid` reduce toda imagen al ancho `PALETTE_WIDTH` antes de medir, así
    que el medidor ve lo mismo. **Cuidado:** esto no demuestra calidad; una imagen ampliada de 704 px sale blanda, y la
    nota no lo ve. No se usa como atajo para aprobar: se entrega solo si la persona la ve y la acepta.
16. **El techo de un mar puro con el prompt actual es ~7,8**: lo que falta para 8,5 es luminancia (5,7) y paleta
    (6,5), no grabado (8,2-9,3).

17. **Me equivoqué de dirección con la luminancia: el mar ya era demasiado claro.** Las referencias del Portal tienen
    luminancia media 131,5 (104,7-147,1; tolerancia 40); b2 148,6 (nota 5,7), a1 155,6 (4,0), b2 completo 153,1.
    Al pedir «más claro» (#2044-2045: 184,1 y 179,5) la luminancia cayó a 0,0. Antes de cambiar una subnota se mide
    **en qué lado del objetivo está**; con `grade.signalstats` y las referencias se hace en segundos.
18. **Nombrar la proporción de color funciona para la paleta** (prop1 y prop2: paleta 7,8; luz: 7,5-7,8; control b2 6,5)
    y mantiene el grabado (8,1-9,2). Es la variante buena; lo que sobra es claridad (173-179 frente a 131).

19. **«Tono medio» en el prompt no oscurece si la frase de proporción dice que casi todo es papel** (#2048-2049): luminancia
    182,9 y 180,9 (objetivo 131,5), nota 6,8 y 5,9; paleta 8,0 y 7,4, grabado 9,9 y 5,9. La frase «casi toda la imagen
    es `#e6eef3` y `#fbfcfd`» (lección 18) es la que aclara: la proporción manda sobre el adjetivo. La paleta y el
    grabado ya están en 8-10; la luminancia es lo único que separa de 8,5.
20. **La luminancia media de la paleta del Portal está en sus azules**: `#0072a8` y `#1aa6df` son los tonos medios; el
    objetivo (131,5) se alcanza con agua mayoritariamente azul y el papel solo en las crestas.

## Siguiente (propuesta)

Cambiar la proporción, no el adjetivo: «agua casi toda en `#1aa6df` y `#0072a8`, `#e6eef3` y `#fbfcfd` solo en las
crestas y el espacio de arriba». Misma base prop1, 2 semillas, borradores. Objetivo: YAVG ~130, paleta y grabado
sin bajar de 7,5 y 8.
