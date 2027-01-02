# Poblado Maktor: edificios de varios tipos y alturas (P-hrfeqw)

**Tamaños aprobados por la persona el 2027-01-01** («lo veo bien los tamaños!»). Cada edificio tiene su ficha
(`docs/metodo/fichas/`: `tienda-llanuras`, `atalaya-llanuras`, `gran-totem-maktor`, `gran-salon-maktor`) y su maqueta
(`poblado.py`), **sin pintar hasta que apruebe las formas** (`design_ok`). Alturas a escala: `esquema_poblado.py SALIDA.png`. Orco de pie, 2,3 m; choza aprobada
(`cho8`, 7/10), 5,75 m de alto y 8 m de ancho.

| Edificio | Alto × ancho | Para qué | De qué | De dónde sale en el juego |
|---|---|---|---|---|
| 1. Tienda | 3 × 4 m | cazadores y visitas; lo más bajo | dos pares de palos cruzados, pieles cosidas, cerco de piedras rojas | `construccion/campamento-base-orco-llanuras-banner.png` |
| Choza (hecha) | 5,75 × 8 m | una familia | costillares y pieles | `construccion/choza-basica-orco-llanuras-banner.png` |
| 2. Atalaya | 10 × 4 m | ver venir a quien se acerca | cuatro troncos, aspas, plataforma y techo de piel; cuerda de tendón | receta `torre-vigia`; mapa y estandarte Serhu |
| 3. Gran tótem | 8 m | insignia del clan; preside la plaza | tronco de ciénaga con un animal por piso: gargantúa, corredor de cauce y cruzavientos | `lore-mundo/razas.md:95`, `item/totem-maktor-banner.png`, `fauna/*-macho-banner.png` |
| 4. Gran salón | 11 × 15 m | donde el clan se reúne | ocho costillares de gargantúa, zócalo de piedra roja, pieles, corona de colmillos | fondo de `faction/clan-serhu-banner.png`; círculo central de `zona/restos-de-maktor-mapa.png` |

**El juego no describe el poblado Maktor en pie.** Estos edificios son de las llanuras (Serhu) o de sus ruinas; las alturas
son propuesta de este repo. Serhu tiene empalizada de 4-5 m; en las ruinas de Maktor no se ve rastro de ninguna.

**Empalizada:** la persona no la ha mencionado; se sigue sin ella, que era lo recomendado, hasta que diga otra cosa.

**Mejoras que heredan de la choza:** huesos más gruesos y de una pieza, techo cerrado, contraluz más fuerte.

**Tótem por animales (persona, 2027-01-01):** un piso por bestia, en lugar de las caras inventadas. En el juego la gargantúa es
sagrada y el corredor, «presa sagrada» (`llanuras-del-viento-rojo.md:44-57`); del cruzavientos solo dice que avisa de la tormenta.
El emblema de Maktor es otro: un colmillo mellado por un Canizor (`clanes-orcos.md:252`).

**Correcciones (persona, 2027-01-01):** tienda, atalaya y gran salón, aprobados; del tótem, el animal de en medio no es un roedor: ni hocico
puntiagudo ni dientes fuera. La miniatura del juego y el banner son dos animales distintos: vale el banner (cabeza roma, escamas, boca cerrada).
Los paños llevan el emblema de Maktor, pintado plano con ceniza, en lugar del signo inventado.

**Las tres cabezas, con la misma receta (2027-01-01):** la persona pidió para la gargantúa y el cruzavientos el salto que dio el corredor.
Lo que lo hizo bueno, y vale para cualquier animal tallado (`carve` en `poblado.py`):
1. mirar el banner grande del juego y apuntar los cinco o seis rasgos que lo distinguen, no la descripción ni la miniatura;
2. la cabeza es una pieza aparte, con su perfil de lado y de frente; un relieve sobre el tronco no llega;
3. el relieve se mide desde cada rasgo (ojo, boca, nariz), así las arrugas los rodean;
4. la postura del animal: la gargantúa lleva la cabeza gacha, y hasta inclinarla no se veía su casco;
5. ojo pequeño y hundido bajo el ceño; grande y redondo, parece un dibujo animado;
6. lo de verdad (cuernos, colmillos, púas) sale de un punto de la piel, nunca del aire.

**Montaje (2027-01-01):** `terreno.py` (tierra de `lla1`, cielo y primer plano aprobados) → `monta_poblado.py` (15 edificios a escala) →
`incendio.py` (fuego, humo y resplandor en capas). Una llama es luz y se suma, pero contra un cielo claro tiene que tapar lo de detrás o sale rosada;
sin humo ni interiores encendidos, el fuego parece pegado. Cielo: `terreno.py SALIDA --nubes` (un cielo
pintado trae suelo: se recorta por el horizonte). La luz del fuego en el suelo va en charcos sueltos; pareja, parece una alfombra. Borrador, sin aprobar:
`pendiente/apertura/fondo-antes-y-ahora.png`. **Por decidir con la persona:**
cerca o lejos (`pendiente/apertura/cerca-o-lejos.png`). Cerca, los brazos del grito se pierden contra la choza y la atalaya; `aleja.py TERRENO POBLADO
ENCENDIDO SALIDA .66 830` lleva todo el poblado más lejos y a la izquierda, como pide el lore, y deja al niño contra cielo limpio. **Regla:** un fondo se
juzga con la figura puesta, en su pose más abierta, no vacío.

**El fondo se rediseña para el poblado (persona, 2027-01-01):** los edificios pintados gustan y se quedan; falla el fondo. El poblado, **lejos**, con chozas y
tiendas a distintas distancias y más espacio entre ellas; nada de vista frontal sobre un plano plano. **Causa:** con la cámara del niño (0,91 m) y suelo
plano, de 100 m en adelante toda base cae a menos de 24 px del horizonte, así que separar los edificios no se ve. Hay que bajar el suelo del poblado
respecto al niño (una loma) y darle relieve. Mapa del juego (`zona/restos-de-maktor-mapa.png`): grupos sueltos unidos por senderos, plaza redonda, cárcava y
roca; horizonte de mesetas. Ficha: `maktor-terreno`.

### Tres perspectivas sin pintar (01-01)

| | A, loma baja | B, loma alta | C, diagonal |
|---|---|---|---|
| El poblado queda por debajo del niño | 7 m | 16 m | unos 8 m, y sube por la ladera hasta su altura |
| Distancias | 117-408 m | 143-440 m | 116-354 m |
| Franja de las bases (px) | 132 | 235 | 340 |
| Falla | casi frontal; matorral de lado a lado | edificios más pequeños; llano a la derecha y al fondo | la cresta cruza detrás de los brazos en el grito |

Recomendada: B con algo del relieve de C. Antes de pintar: bancal a la derecha, plaza más marcada, grietas más finas e
irregulares, suelo de delante tan oscuro como el niño y más nubes.

**Elegida: la C** (persona, 01-01: «La c, sin tanto espacio entre edificio y alguna choza y tienda mas (2 o 3), un suelo terraformado… que se note que ahi hubo una guerra, huellas y restos de batalla, un muro bajo de madera (troncos) casi totalmente destruido que cerca la tribu… caminos entre los edificios (casi borrados de la batalla)»).

Lo que dice el juego de esa batalla (consultado el 01-01, `docs/rpgtarkor/lore-mundo/` y `worldCatalog.ts`):
- **Quién:** los Goirntes aniquilan el poblado en el año 4000, con fuego; los Serhu miran. Sin cifras, ni magia, ni monturas, ni máquinas escritas: no se pinta ningún casco.
- **Restos orcos:** hacha de hierro negro con mango de tiras de cuero, maza de hueso con remaches, lanzas con punta de hueso. Estandarte Maktor: colmillo mellado con un zarpazo (el de la gargantúa es Serhu). Sin escudo escrito.
- **Restos goirntes:** escudo de torre curvado, pica larga y espada corta recta, de aleación gris. Su imagen los pinta con placas negras: el texto manda.
- **Huellas:** orcos descalzos, pie ancho; goirntes, suela con clavos.
- **Muro:** de Maktor no se dice que tuviera; lo pide la persona. Técnica de la empalizada Serhu (troncos en bruto atados con fibra, puntas afiladas), más baja.
- **Caminos:** plaza redonda y unas seis salidas; anillos entre grupos.
- **Caídos** (persona, 01-01): todos orcos; los goirntes ganaron y recuperaron a los suyos. Lejos y sin detalle, con rastros de sangre y algún charco donde hay varios juntos.

Prueba gris de la C2 (01-01): colocación y cresta, bien. A corregir: huellas enormes (como mucho 1,6 veces el pie del niño), muro de valla de jardín, bancales de bordes paralelos, sendero como una banda lisa y plaza que parece un socavón.

C2 calculada sin pintar (01-01), pendiente de la persona: `perspectiva-c2-SIN-PINTAR.png`; capas y máscaras en `~/.cache/gvt/gorhorn2/poblado/c2/`. Vale: 16 chozas y tiendas, hueco medio de 22 m (antes 39), muro roto y quemado, cresta fuera de los brazos. Flojo: las armas de la izquierda pesan demasiado y tapan una choza; plaza, senderos, sangre y caídos apenas se leen; hoyo redondo tras el niño; loma de arena lisa. Propuesta: sacar el hacha, quitar el hoyo, y aclarar y agrandar sangre, charco y senderos en la maqueta antes de pintar.

**La persona acepta la propuesta (01-01): C3, otra maqueta sin pintar** con cuatro cambios: fuera el hacha, escudo y maza más apartados; regueros y charco visibles, con varios caídos juntos en él; senderos algo más marcados; loma dura, agrietada y pisoteada, sin el hoyo. Lo demás no cambia.

C3 calculada sin pintar (01-01), pendiente de la persona: `perspectiva-c3-SIN-PINTAR.png`; capas en `~/.cache/gvt/gorhorn2/poblado/c3/` (con máscaras de senderos y plaza). Cumple los cuatro cambios. Un fallo en la comprobación: contraste de la sangre, 13 (mínimo puesto, 15), y tira a malva; se refuerza en la pintura con `C3-m-sangre.png`. Flojo: la plaza no se ve redonda, los senderos lejanos se pierden, la maza es lo más claro de la loma (oscurecer) y la lanza y la pica se cruzan.

**La persona aprueba la C3 para pintar (01-01), salvo la maza:** «parece más bien un mamporro». Se rehace mirando antes las del juego (subagente, archivos `C3b-*`). Mientras, lo que no la lleva: `terreno_pinta.py` prepara `cie2` (cielo con nubes más pesadas, solo texto) y el llano en tres ventanas sobre la maqueta (`llc1` primero, la del charco, a 0,50; si aguanta caídos, sangre y senderos, `llc2` y `llc3`). En la base, la sangre pasa a rojo oscuro con su máscara y la tierra pisada pierde el blanco. Después: loma en dos ventanas a tamaño real, con la maza nueva; montar edificios, sombras, fuego y humo.

**Maza rehecha (01-01), sin pintar:** sale de la «Maza orca» del juego (`item/maza-orca-banner.png`): bola de piedra agrietada con pinchos de hierro negro, cuello remachado y mango con cuero, 1,16 m. La de hueso salió del texto del lore sin mirar antes sus imágenes: paso 0 saltado. Capas `C3b-*`, idénticas a la C3 fuera de la maza y su sombra; se monta con sus máscaras. Loma lista para pintar en dos ventanas (`loc1`, `loc2`, a 0,45) cuando la persona vea la maza. Cielo `cie2` puesto en la base.

**Llano, primer intento fallido (`llc1`, 3):** tres ventanas grandes a 0,50 rehacen la escena (sin caídos ni troncos, la sangre como rodadas). Camino nuevo: cinco ventanas de 672x384 sin cielo, al doble y a 0,36 (`lln1`-`lln5`); primero `lln3`, la de los caídos. Si aun así se pierden caídos o sangre, se montan desde la maqueta con sus máscaras sobre la tierra pintada.

**`lln3` (7,5) funciona:** tierra, troncos y sangre al nivel de las chozas. Los caídos salen como maderos: los otros cuatro trozos se pintan sin ellos (`rellena`) y se montan con su máscara (`terreno_pinta.py CARPETA SALIDA.png`). Por corregir en `lln3`: trastos de colores al fondo y un madero bajo el cuerpo de la derecha.

**Maza nueva aprobada por la persona (01-01, «si apruebo la maza»).** En cola la loma, `loc1` y `loc2`, a 0,40 (a 0,50 el llano perdía las piezas). **Cielo `cie2`, aprobado por la persona (01-01).**

**Loma pintada (`loc1` 8, `loc2` 7,5):** las armas aguantan a 0,40 y se montan las pintadas, no las de la maqueta. «Footprints» pinta suelas de zapatilla: en el texto no se nombran las huellas, las da la maqueta. Se arreglan sin repintar con `alisa`: se queda el hueco y el borde, y el interior pierde el dibujo y toma el grano de la tierra limpia (difuminar también el borde lo deja en mancha). `lln2`, 7,5.

**Horizonte, en cola (`hor1`-`hor3`):** tres ventanas de 1000x571 desde y 440, a 0,38; de ellas solo vale lo que no es cielo y está por encima del llano. Al terminar: montaje entero con fuego y humo, y se enseña.

**Incoherencias (01-01).** La persona vio una lanza flotando a la derecha, junto a la entrada, y pide que se detecten con un script antes de mirar. `docs/metodo/coherencia.py` (paso 5 del ciclo; sin él en limpio `turno.sh` no pinta) mira dos cosas: `escena` mide en el JSON de la maqueta lo que flota, lo que tiene una punta al aire, lo clavado de más o de menos, lo que tapa una puerta y los palos que se cruzan; `imagen` busca cortes rectos en el montaje. No ve todo (sombras, estilo, piezas pintadas raras): después se mira igual.
La colocación vieja daba 23 fallos, con la lanza de la persona entre ellos (x 2281, a 76 cm del suelo). La nueva (`C3c`, `restos` en `terreno3d.py`) da cero: lo tendido sigue el suelo, lo clavado va casi de pie, nada tapa puertas ni se cruza, y la pica del frente se quita. Borrador de la escena en 15 s: `escena.py docs/metodo/escenas/maktor-terreno.json`; al pintar la maqueta, Blender escribe la exacta (`C3c-escena.json`): cópiala encima y vuelve a pasar el filtro.

**Los parches de corte recto** salían de tapar armas y caídos con tierra copiada. Dos rellenos distintos fallaron; ahora Blender pinta también el suelo sin ellos (`C3c-limpio.png`) y sobre él se pinta el llano. Hay que repetir con esa base `lln1`-`lln5` y `loc2` (solo lanza y escudo; `loc1` se mira contra la C3c), y cambiar `monta` a las máscaras C3c (hecho en `terreno_pinta.py`, sin probar). `lln5` viejo, cancelado.
Queda por corregir en el montaje: sombras de contacto bajo los edificios y franjas negras bajo las puertas, sangre más oscura, caídos integrados, pies de la atalaya derecha en la cuesta.

**Pozos negros bajo chozas y salón (01-01):** el bloque que da la sombra de cada edificio no se ve, pero deja sin luz el
suelo que encierra, y su borde asomaba bajo las puertas. `sin_pozos` (`terreno_pinta.py`) pone ahí la tierra de
alrededor; bajo las tiendas queda una raya fina que tapa la tela. Con esa base van `lln1`-`lln5`, `loc2` y `hor2`.

**Ensayo del montaje (01-01), con el suelo viejo:** `monta` funciona con `C3c`. Primero, una vez, `monta_terreno.py
~/.cache/gvt/gorhorn2/poblado/c3/C3c ~/.cache/gvt/gorhorn2/poblado` (unos 6 min, en segundo plano: deja `C3c-edificios.png`, ya
hecho) y luego `terreno_pinta.py CARPETA SALIDA.png` (30 s). El filtro vio dos parches de borde duro, junto a la maza y
la espinillera: el difuminado se hacía sobre valores de 0 a 1 y `bl` trabaja en 8 bits; arreglado. El corte en x = 2184 es la
ventana `lln5`, sin pintar. Lo demás que marca son estacas y roca estriada de la maqueta: mirarlo otra vez ya pintado.

**Suelo repetido (02-01): `lln1b`-`lln4b` y `loc2b`.** `turno.sh` se salta toda clave que ya tenga un intento, así que de la tanda
del suelo limpio solo se pintaron `lln5` y `hor2`. Repetir una pieza pide clave nueva (sufijo `b`): `monta` usa la `b` si existe, y
`turno.sh` ahora avisa cuando no pinta.

**Remate (02-01): `remate.py MONTAJE.png …/c3/C3c SALIDA` (25 s).** Sombra al pie de edificios y caídos, piel de los caídos casada
con la tierra, y fuego y humo que salen de cada edificio de `C3c-sitios.json`, en metros. El humo salía corrido 180 px y con el
pie cortado: su centro se sacaba de la media de todo el ancho y el velo del cielo la arrastraba; ahora, del pico (`incendio.py`).
Orden al terminar el suelo: `terreno_pinta.py …/c3 M.png`, `remate.py`, `coherencia.py imagen`, mirar junto a Gorhorn y enseñar.

**Montaje entero (02-01), nota 8, enseñado a la persona.** Cinco fallos vistos de cerca y arreglados al montar, sin repintar: línea
fantasma en el filo de las mesetas (la máscara pasa 6 px del filo), rayado en diagonal de Z-Image (`sin_trama`: quita solo esa
dirección; la mediana lo emborronaba), sangre azulada, postes de la atalaya bajo el suelo (`edificios`) y umbral con filo recto
(una sombra por puerta). La sombra del niño, en capa aparte: `sombra_nino.py`.

**Aprobado (persona, 02-01, Q-128) y en capas con `capas.py`** (1 min): cielo, terreno, luz (sumar), 6 humos, 7 fuegos, suelo, suelo-pasos y
una sombra por pose; el script apila y mide la diferencia con el aprobado. Huellas: el relieve copiado de otra imagen daba una mancha;
valen **calculadas** (planta de pie en metros, misma cámara y mismo sol). Filo del terreno: se suma a la máscara solo lo más oscuro o más
rojo que el cielo; sumar todo lo distinto arrastraba un ribete claro.
