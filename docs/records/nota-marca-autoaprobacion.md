# Nota de marca y autoaprobación (desde 2026-11-29)

Franjas de la persona (2026-11-29, 2026-12-08): **≥ 9 se aprueba sin preguntar; 8,5 a 9 se le presenta; < 8,5 se
rehace sin presentarla**. Un retoque determinista (recolor, recorte de marco) se puntúa tras el retoque y se presenta
siempre. Lo aprobado con 8 antes del corte a 9 (og GVIG q1573, icono artifacts q1520) se queda. gimg no da nota
(`gimg measure` solo da números): la pone el agente con esta rúbrica, de §12 «Aceptación» y §14 de cada
`docs/marcas/<marca>/hoja.md` y de «Prohibido en toda la familia» (`docs/marcas/portal/hoja.md`).

**Escenas de Tarkor** (la persona, 2026-12-30): se puntúan contra una referencia aprobada, con los criterios de
`docs/metodo-notas-imagenes.md`; las franjas de nota no cambian.

**Peticiones de otro repo** (la persona, 2026-12-24): el visto bueno lo da el Origen, no la persona. Antes de entregar, un
script comprueba cada punto pedido; si todo cumple se entrega, y lo que no se pueda cumplir se dice en el hilo.

**Un intento por pedido** (la persona, 2026-11-29): con la nota, tres intentos por tanda ya no compensan; se cancelaron
los intentos segundo y tercero de todo lo que estaba en cola (127) y los pedidos nuevos llevan una sola semilla. Una
«ronda» es ahora un intento: tras dos sin 9, lo mejor en 8,5 se presenta a la persona.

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
| 2026-11-29 | og GVIG etapa 2 (24i) | q1573 | 8,5 | aprobada y retirada a `pendiente/` (estilo plano, ver abajo); vuelve q1148 |
| 2026-11-29 | og GVIG etapa 2 | q1575 / q1574 / q1576 | 8 / 7,5 / 7 | en gimg (q1574 sombra difusa, q1576 artefacto) |
| 2026-11-29 | og Developer etapa 2 (24g) | q1569-1572 | 7 | no: banderín verde bosque (`#0b5a3a`), no el acento `#0e9a93`; rehecho en 24g-70 (fuerza 0,7, prompt del color) |
| 2026-11-29 | icono artifacts (23) | q1520 | 8 | aprobado; PNG 512² y SVG en cobre `#b0683a` (matte `--holes`, trace color) |
| 2026-11-29 | icono artifacts | q1521 / q1522 | 7,5 / 6 | esquinas redondeadas / relleno |
| 2026-11-29 | og client-catcher etapa 1 (24j) | q1530 | elegida para la etapa 2 | 24k 1587-1590 |
| 2026-11-29 | icono client-catcher | q1527-1529 | 0 | verde sobre croma verde; rehecho en magenta (1577-1579) |
| 2026-11-29 | og Developer 24g-70 | q1591 / q1592 | 8 / 8 | banderín ya turquesa, pero reflejo bajo el casco; rehecho en 24g-65 (sin reflejo) |
| 2026-11-29 | og artifacts etapa 2 (24k) | q1585 | 9 | aprobada y retirada a `pendiente/` (estilo plano) |
| 2026-11-29 | og artifacts etapa 2 | q1583 / q1584 / q1586 | 8 / 7,5 / 8,5 | arcos sueltos fuera de los aros |
| 2026-11-29 | og client-catcher etapa 2 (24k) | q1587-1590 | 7,5 | flotador verde bosque, no esmeralda; rehecho en 24k-70 |
| 2026-11-29 | icono client-catcher (magenta) | q1578 | 9 | aprobado; q1577 con relleno (6), q1579 olas fundidas (8) |
| 2026-11-29 | icono forge | q1536 | 9 | aprobado; q1534-1535 macizos (6) |
| 2026-11-29 | icono models | q1541 | 9 | aprobado (con cinta); q1542-1543 sin cinta (7,5) |
| 2026-11-29 | icono runtime | q1550 | 9 | aprobado; q1548-1549 con relleno (6) |
| 2026-11-29 | icono watch | q1555-1557 | ≤ 8 | parece una escalera; rediseño 23b (un tubo que se estrecha) |
| 2026-11-29 | icono worlds | q1580-1582 | 7 | relleno y halo; rediseño 23b (dos curvas y punto) |
| 2026-11-29 | og etapa 1 (24j) | forge q1537, models q1544, runtime q1552, watch q1558, worlds q1566 | elegidas | etapas 2 (24k) en cola; worlds: las demás parecían un huevo frito |
| 2026-11-29 | Tarkor ronda -b (q1484-1519, 36) | mejores: madera q1516 8,5; reputación q1508 8; riel q1510 8; resto 6-7,5 | < 9 | ninguna aprobada (puntuó un subagente sonnet con hojas y mosaicos 2×2); rediseño -c por Fable: oro como línea incrustada y no moneda, todo plano, en positivo; 16 pedidos -c en cola |
| 2026-11-29 | portada 32, mar 32i (img2img 0,45 sobre q984) | q1670 | 9 | aprobada: línea grabada más fina y limpia que q984; q1672 con manchas blancas |
| 2026-11-29 | og developer 24r | q1674-1676 | 7 | banderín verde hierba (no verde azulado), reflejo del barco, agua pintada |
| 2026-11-29 | og gvig 24r | q1677-1679 | 6 | tarjetas planas sobre agua casi foto; sin grabado |
| 2026-11-29 | og artifacts 24r | q1681 | 8 | grabado rico; sombra y reflejo bajo la botella |
| 2026-11-29 | og client-catcher 24r | q1684 / q1683 | 7,5 / 6 | reflejo de la boya; q1683 con marco |
| 2026-11-29 | icono watch 23b | q1594 | 8 | se lee como tubo o pila, no como catalejo |
| 2026-11-29 | icono worlds 23b | q1596-1598 | 6 | manchas; además el Portal pide esfera con meridiano y punto (fila 45) |
| 2026-11-29 | og watch 24r | q1695 | 7,5 | catalejo pintado, reflejo oscuro |
| 2026-11-29 | og developer 24s | q1732 (recortado el marco) | 8,5 | verde azulado correcto y grabado; queda una franja de cielo arriba y un reflejo tenue; q1731 y q1733 con marco y cielo |
| 2026-11-29 | og gvig 24s | q1734 / q1735 | 8 / 7,5 | grabado y violeta bien; tarjetas en rombo de pie y centradas, sin tercio izquierdo libre; q1736 cancelado (mismo fallo de prompt) |
| 2026-11-29 | og artifacts 24s | q1737 (marco recortado) | 9 | aprobada: grabado rico, tapón cobre, sin reflejo oscuro; q1738-1739 cancelados |
| 2026-11-29 | og client-catcher 24s | q1740 / q1741 / q1742 | 7,5 / 8 / 7,5 | esmeralda bien y grabado; reflejo verde y sombra oscura bajo la boya, marco ancho; tanda sin 9, a rediseño |
| 2026-11-29 | icono watch 23c | q1743 / q1744 / q1745 | 8 / 7,5 / 8,5 | q1743 catalejo con relleno amarillo (segundo color); q1744 sombreado 3D, parece trompeta; q1745 plano de un color y limpio, pero un cono con anillos, sin tramos escalonados ni lente; tanda sin 9 |
| 2026-11-29 | icono worlds 23c | q1746 / q1747 / q1748 | 6,5 / 6,5 / 6 | globo de cuadrícula completa (tres paralelos, dos meridianos) en lugar de anillo, un meridiano y punto; el punto, diminuto o pegado al anillo; verde neón; la palabra «globe» arrastra la cuadrícula: rediseño sin ella |
| 2026-11-29 | og gvig 24t | q1749 / q1750 / q1751 | 8 / 8,5 / 7,5 | mar grabado bueno y tres tarjetas legibles con la marca; centradas y de pie, sombra leve; q1749 violeta pálido y marco; q1750 sin marco y violeta más firme; q1751 tarjetas gruesas como libros, pequeñas; tanda sin 9 |
| 2026-11-29 | og client-catcher 24t | q1752 / q1753 / q1754 | 8 / 7 / 8,5 | q1752 a sangre, boya esmeralda en su sitio, con sombra a la derecha y reflejo tenue; q1753 casquete verde mínimo, reflejo largo, sombra y filete de marco; q1754 esmeralda firme, a sangre, grabado rico, pero reflejo bajo la boya; tanda sin 9 (tercera ronda con reflejo) |
| 2026-11-29 | og developer 24t | q1755 / q1756 | 8 / 9 | q1755 reflejo claro del barco y filete de marco; **q1756 aprobada**: barco y banderín turquesa, sin cielo, a la derecha con el tercio izquierdo tranquilo; solo un reflejo muy tenue (como q1343); marco recortado; q1757 cancelada |
| 2026-11-29 | og watch 24t | q1758 / q1759 / q1760 | 7 / 7 / 7,5 | q1759 igual, el naranja solo en la punta; q1760 aros naranjas, mismo tubo; tanda sin 9, catalejo a troubleshooting; q1758 se lee como un tubo flotando, de grosor uniforme, no catalejo; naranja solo en dos aros; casi centrado; reflejos bajo el tubo |
| 2026-11-29 | icono watch 23d | q1761 / q1762 / q1763 | 8,5 / 7,5 / 6,5 | q1763 silueta de botella, sin tramos; q1762 cono liso con dos aros, como megáfono, amarillo; q1761 tramos escalonados y lente vaciada, un solo naranja; le sale un buscador encima y un sombreado leve en 3D |
| 2026-11-29 | icono worlds 23d | q1764 / q1765 / q1766 | 7,5 / 7,5 / 7,5 | q1765 y q1766 igual; tanda sin 9; q1764 sin cuadrícula, tres elementos y punto bien puesto; pero el óvalo sale relleno y sin tocar el anillo: parece un ojo de gato; verde aún vivo |
| 2026-11-29 | og watch 24u (faro) | q1767 | 8,5 | el faro se lee al instante, grabado, a la derecha con el tercio izquierdo tranquilo; naranja algo óxido, reflejo bajo el islote y filete de marco |
| 2026-11-29 | og watch 24u (faro) | q1768 | 6 | naranja bueno, pero una línea blanca cruza el mar como horizonte, trazos de espuma sueltos y fantasmas, grabado roto, reflejo y marco |
| 2026-11-29 | og watch 24u (faro) | q1769 | 8 | faro limpio y naranja justo, a la derecha; agua más pintada que grabada en el centro, reflejo tenue y filete de marco. Tanda 24u watch sin 9: mejor q1767 (8,5) |
| 2026-11-29 | og client-catcher 24u (boya hundida) | q1770 | 8,5 | agua grabada rica, verde justo y boya a la derecha con el tercio izquierdo tranquilo; reflejo tenue, media luna de sombra oscura junto a la boya y filete de marco |
| 2026-11-29 | og client-catcher 24u (boya hundida) | q1771 | 8,5 | sin marco y agua grabada rica hasta los bordes, verde justo; reflejo rayado bajo la boya más visible que en q1770 |
| 2026-11-29 | og client-catcher 24u (boya hundida) | q1772 | 7,5 | boya centrada (sin tercio izquierdo libre) y reflejo verde marcado. Tanda 24u sin 9: segunda ronda en 8,5, se presenta a la persona (q1770, q1771) |
| 2026-11-29 | icono watch 23e (faro) | q1773 | 7,5 | faro limpio y legible en naranja justo, pero silueta rellena: la serie es de línea de un grosor sin relleno (forge, models, runtime). Primero se le dio 9 y se cortó la tanda; se corrigió al compararlo con la serie. Sigue 23f en línea |
| 2026-11-29 | icono worlds 23e (arco) | q1776 | 7 | línea de un grosor como la serie, pero el arco no toca el aro y con el punto se lee como una cara que guiña; verde más vivo que #5aa832 (el trazado lo iguala) |
| 2026-11-29 | icono worlds 23e (arco) | q1777 | 7 | mismo fallo que q1776: arco suelto + punto = cara que guiña. q1778 cancelada; cuarta ronda sin 9, cambio de motivo (23f) |
| 2026-11-29 | icono watch 23f (faro en línea) | q1782 | 8 | línea de un grosor como la serie y cúpula clara; pero torre de dos rieles con travesaños: se lee también como escalera o torre eléctrica; naranja tirando a ámbar (el trazado lo iguala) |
| 2026-11-29 | icono watch 23f (faro en línea) | q1783 | 9 | **aprobado** (comparado con forge y runtime): faro legible con galería, linterna, cúpula y base de losa, línea de un grosor, naranja justo; q1784 cancelado |
| 2026-11-29 | icono worlds 23f (cordillera) | q1785 | 8,5 | dos picos y banderín legibles, trazo de un grosor como forge y watch; el banderín va relleno (la serie es solo línea) |
| 2026-11-29 | icono worlds 23f (cordillera) | q1786 | 7 | silueta rellena en verde con contorno oscuro: fuera de la serie de línea |
| 2026-11-29 | icono worlds 23f (cordillera) | q1787 | 8 | más fina que la serie y banderín relleno; ronda sin 9 (mejor q1785, 8,5): 23g pide el banderín hueco |
| 2026-11-29 | icono worlds 23g (cordillera, banderín hueco) | q1902 | 6,5 | montañas y banderín rellenos pese al pedido; dos rondas de cordillera sin 9: se cancela la tanda y q1785 (8,5) pasa a la persona |
| 2026-11-29 | icono worlds 23f | q1785 | 8,5 | **aprobado por la persona** (8,5 tras dos rondas); entregado en `galivelop-worlds/` con su SVG |
| 2026-11-29 | portada workflow 31h (cadena de discos, grabado rico) | q1779 | 8,5 | mar grabado de borde a borde y cinco discos en cadena; el disco cobalto final apenas destaca y el visto es diminuto |
| 2026-11-29 | portada workflow 31h (cadena de discos, grabado rico) | q1780 | 8,5 | cadena en diagonal, más grande; el disco cobalto destaca más que en q1779, pero el visto sigue siendo diminuto y los discos parecen platos |
| 2026-11-29 | portada workflow 31h | q1779 | — | **aprobada por la persona** (8,5); tanda 1779 cancelada con q1781 en marcha |
| 2026-11-29 | portada models 38 (atlas en el mar) | q1701 | 6 | atlas enorme y centrado (se pedía pequeño arriba a la derecha), tercio inferior ocupado, mar pintado y no grabado, banderín en un mástil sin boya; ronda 2: 38b, img2img 0,65 sobre el mar q1670 y atlas a un quinto del ancho |
| 2026-11-29 | og models 39 (atlas en el mar) | q1704 | 6,5 | atlas a la derecha pero grande, banderín clavado en el libro y no en la boya, mar pintado y sombra; ronda 2: 39b, img2img 0,65 sobre el mar og q1670 |
| 2026-11-29 | portada models 38b (atlas, img2img) | q1905 | 7 | mar grabado, aros y tamaño bien; pero un segundo libro (prohibido), banderín otra vez en un libro y páginas en azul; dos rondas sin 8,5: rediseño del motivo |
| 2026-11-29 | og models 39b (atlas, img2img) | q1906 | 7,5 | mar grabado, un libro y banderín en la boya; pero atlas centrado en la mitad baja (se pedía arriba a la derecha, tercio inferior libre) y sombra del banderín; dos rondas sin 8,5: rediseño del motivo |
| 2026-11-29 | tarjeta forge 42 (yunque en pilotes) | q1707 | 8 | yunque, lingote y bermellón como se pidió, a la derecha; reflejo bajo la plataforma, mar medio pintado y banderín grande; ronda 2: 42b, img2img 0,65 sobre el mar q1670, prompt corto (Opus), el bermellón pasa al lingote y sin banderín |
| 2026-11-29 | portada models 38c (tres boyas de bola) | q1907 | 7,5 | motivo nuevo bien leído (tres bolas por tamaño, la pequeña en orquídea, mar grabado); pero la fila centrada a la izquierda y más ancha que un quinto, y reflejo bajo cada bola; ronda 2: 38d, fila en el cuarto superior derecho y agua grabada bajo las bolas |
| 2026-11-29 | og models 39c (tres boyas de bola) | q1908 | 7,5 | aros grabados buenos y motivo bien leído; fila cruzando el centro, reflejo bajo las bolas y filete de marco; ronda 2: 39d, como 38d y sin filete |
| 2026-11-29 | tarjeta forge 42b (yunque, img2img, prompt corto) | q1909 | 8,5 | mar grabado rico, yunque limpio, lingote bermellón y sin banderín; plataforma algo grande y cerca del centro, reflejo leve de los pilotes; dos rondas en 8,5: se presenta a la persona |
| 2026-11-29 | tarjeta forge 42b | q1909 | — | **aprobada por la persona** (8,5); entregada en galivelop-forge/42-tarjeta-forge.png |
| 2026-11-29 | portada models 38d (boyas arriba a la derecha) | q1910 | 7,5 | fila más a la derecha y reflejo más leve, pero bolas desniveladas y a media altura, no en el tercio superior; el modelo no respeta la posición pedida con img2img 0,65 |
| 2026-11-29 | og models 39d (boyas arriba a la derecha) | q1911 | 7 | tamaños desordenados, fila desnivelada a media altura, reflejo y una firma diminuta abajo a la izquierda; ronda siguiente 38e/39e: tres círculos ya pintados en su sitio sobre el mar q1670 (ffmpeg geq), img2img 0,6 |
| 2026-11-29 | tarjeta runtime 44 (esclusa, prompt largo) | q1710 | 5 | cielo y horizonte, mar pintado, cuatro boyas todas en ámbar, esclusa enorme y banderín; ronda 2: 44b, prompt corto (Opus) sobre el mar q1670, ámbar en la boya más cercana a la compuerta |
| 2026-11-29 | portada models 38e (círculos pintados en la referencia) | q1913 | 9 | fila nivelada en el sitio exacto de los círculos, tamaños en orden, orquídea en la pequeña, mar grabado, sin reflejo: **autoaprobada** y entregada; el truco de los círculos se usa en las piezas siguientes |
| 2026-11-29 | og models 39e (círculos pintados en la referencia) | q1912 | 9 | igual que la portada 38e: fila nivelada arriba a la derecha, tamaños en orden, orquídea en la pequeña, mar grabado: **autoaprobada** y entregada (`galivelop-models/39-og-models.png`) |
| 2026-11-29 | tarjeta runtime 44b (esclusa, prompt corto sobre q1670) | q1914 | 7,5 | muros de lado a lado que hacen de horizonte; ámbar en la boya más lejana a la compuerta; dos rondas sin 8,5: se cambia la esclusa por el motivo de la og 50b (tres boyas iguales con cabo, ámbar a la derecha), formas colocadas (44c) |
| 2026-11-30 | tarjeta watch 54b (faro colocado) | q1915 | 9 | faro de bandas naranjas legible, grabado, arriba a la derecha; solo reflejo muy tenue: **autoaprobada** (`galivelop-watch/54-tarjeta-watch.png`) |
| 2026-11-30 | tarjeta artifacts 53b (botella colocada) | q1916 | 9 | botella tumbada con tapón de cobre, como la og q1737; aros de onda: **autoaprobada** (`galivelop-artifacts/53-tarjeta-artifacts.png`) |
| 2026-11-30 | tarjeta runtime 44c (boyas colocadas) | q1946 | 9 | tres boyas en fila arriba a la derecha, ámbar en la de la derecha, mar grabado: **autoaprobada** (`galivelop-runtime/44-tarjeta-runtime.png`) |
| 2026-11-30 | og forge 48b (yunque colocado) | q1919 | 9 | yunque en pilotes con lingote bermellón, arriba a la derecha, tercio izquierdo tranquilo: **autoaprobada** (`galivelop-forge/48-og-forge.png`) |
| 2026-11-30 | og runtime 50b (boyas colocadas) | q1918 | 8,5 | motivo bien y ámbar a la derecha, pero reflejo oscuro bajo cada boya; ronda 2: 50c, otra semilla y «no reflection» |
| 2026-11-30 | og worlds 52b (esfera armilar colocada) | q1917 | 7 | sale un globo de mesa con peana, bola grande y sombra larga; además no casa con el icono aprobado (cordillera con banderín): se decide con la 46b |
| 2026-11-30 | og runtime 50c (boyas, sin reflejo) | q1947 | 9 | tres boyas en el cabo, ámbar a la derecha, sin reflejo oscuro: **autoaprobada** (`galivelop-runtime/50-og-runtime.png`) |
| 2026-11-30 | tarjeta worlds 46b (islote y esfera armilar) | q1920 | 7 | el islote sale como el lomo de una ballena y la esfera es un ojo con aros; no casa con el icono aprobado: **cambio de motivo** a la cordillera con banderín verde (46c y 52c, triángulos colocados) |
| 2026-11-30 | portada Tarkor 55 (colmillos atados) | q1921 | 6,5 | un tercer colmillo suelto abajo, los dos de arriba con las raíces anudadas y la cuenta roja brillante, no naranja: 55b con fuerza 0,5, «exactamente dos» y cuenta mate |
| 2026-11-30 | og worlds 52c (cordillera colocada) | q1949 | 9 | islote de dos picos con banderín verde, como el icono, arriba a la derecha: **autoaprobada** (`galivelop-worlds/52-og-worlds.png`) |
| 2026-11-30 | tarjeta worlds 46c (cordillera colocada) | q1948 | 8,5 | motivo bien y banderín verde, pero una estela oscura baja del islote por el agua y salen rocas sueltas; 46d: otra semilla, sin estela ni rocas (si no llega a 9, q1948 pasa a la persona) |
| 2026-11-30 | portada toVeriAI 56 (manómetro colocado) | q1922 | 8 | boya-manómetro con aguja verde, bien colocada, pero con corona arriba, aguja de dos puntas y corona de marcas: se lee como cronómetro o brújula; 56b con fuerza 0,5 y sin corona |
| 2026-11-30 | portada Tarkor 55b (colmillos, fuerza 0,5) | q1950 | 6 | otra vez un colmillo grande en el tercio inferior (sale de la espuma blanca del mar) y los de arriba en V: 55c con colmillos pintados más grandes y la espuma nombrada como espuma |
| 2026-11-30 | tarjeta worlds 46d (cordillera, sin estela) | q1951 | 9 | islote limpio con banderín verde, sin estela ni rocas: **autoaprobada** (`galivelop-worlds/46-tarjeta-worlds.png`) |
| 2026-11-30 | portada Tarkor 55c (colmillos grandes colocados) | q1952 | 8,5 | dos colmillos atados con cordón y cuenta, sin colmillo en la espuma; la cuenta sale rojo brillante (200,63,4), no naranja mate #e0703a. Tres rondas: **pasa a la persona** (`tarkor/pendiente/55-portada-tarkor-q1952.png`) |
| 2026-11-30 | portada desarrollo 06-a9 (faro en obras) | q1842 | 8 | faro con andamio bien grabado, pero estela oscura bajo el faro, manchas oscuras como nubes arriba y una grúa rara; a9b con la torre pintada arriba a la derecha y sin grúa |
| 2026-11-30 | portada toVeriAI 56b (manómetro, fuerza 0,5) | q1953 | 7,5 | otra vez reloj de bolsillo con corona y anillo; dos rondas sin 8,5: **rediseño** 56c, medio dial (inclinómetro) pintado, sin círculo completo |
| 2026-11-30 | portada desarrollo 06-a9b (faro colocado) | q1954 | 8 | faro con andamio arriba a la derecha, bien; otra vez estela larga bajo el faro y la espuma en trazos ondulados. Dos rondas sin 8,5: **rediseño** a9c, roca ancha pintada bajo la torre |
| 2026-11-30 | portada diseño 06-a9 (boya y rumbo) | q1845 | 8,5 | grabado sin cielo, boya de cono con banderín y rumbo de trazos: mucho mejor que la entregada (7); estela oscura bajo la boya y demasiados anillos: a9b, otra semilla |
| 2026-11-30 | portada desarrollo 06-a9c (faro sobre roca ancha) | q1958 | 9 | faro con andamio sobre roca ancha, arriba a la derecha, sin estela marcada, sin cielo: **autoaprobada**; sustituye a q628 (a `aprobadas/`) |
| 2026-11-30 | portada diseño 06-a9b (boya y rumbo) | q1957 | 8 | otra vez estela y sombra oscura bajo la boya. Dos rondas, mejor q1845 (8,5): **pasa a la persona** (`portal/pendiente/06-portada-diseno-q1845.png`) |
| 2026-11-30 | portada publicado 06-a9 (barco de papel) | q1848 | 8 | barco con estela de espuma y banderín verde alga, pero reflejo grande bajo el barco: a9b con el barco pintado arriba a la derecha |
| 2026-11-30 | icono 07b-a9 (papel-ventana) | q1851 | 8,5 | un solo contorno, trazo limpio, pero cuatro líneas de texto en vez de tres. Dos rondas en 8,5 (q651 y esta): **pasa a la persona** (`portal/pendiente/07b-icono-papel-ventana-q1851.png`) |
| 2026-11-30 | portada toVeriAI 56c (medio dial) | q1959 | 7,5 | el medio dial vuelve a salir con corona, anillo y marcas: cuarto intento de dial sin 8,5. **Rediseño:** 56d, nivel de burbuja pintado sobre un mar sin espuma |
| 2026-11-30 | portada publicado 06-a9b (barco colocado) | q1960 | 6,5 | barco y banderín bien arriba a la derecha, pero la espuma de abajo se vuelve un segundo barco grande. Dos rondas (8 y 6,5): **rediseño** a 06-a9c sobre el mar sin espuma |
| 2026-11-30 | icono 07c-a9 (documento-check) | q1854 | 8,5 | trazo limpio y de un grosor, check dentro de la hoja, pero cuatro líneas en vez de tres. Dos rondas en 8,5: **pasa a la persona** (`portal/pendiente/07c-icono-documento-check-q1854.png`) |
| 2026-11-30 | portada toVeriAI 56d (nivel de burbuja) | q1961 | 8,5 | por fin sin reloj: nivel flotando con anillos y burbuja; la burbuja sale verde vivo, el vial teñido de verde y marcas de más en los extremos. 56e: verde apagado, vial off-white, extremos lisos |
| 2026-11-30 | portada publicado 06-a9c (mar sin espuma) | q1962 | 8,5 | sin segundo barco: la base sin espuma funciona; barco, banderín y estela bien, pero una sombra oscura bajo el casco. a9d: franja de agua clara pintada bajo el casco |
| 2026-11-30 | icono 07d-a9 (compás) | q1857 | 7,5 | se lee como compás, pero patas de doble contorno y travesaño, que el prompt prohíbe. Dos rondas sin 8,5 (6,5 y 7,5): **rediseño** 07d-b, el icono pintado con formas sobre blanco y img2img a 0,35 |
| 2026-11-30 | portada publicado 06-a9d (agua clara bajo el casco) | q1963 | **9** | barco de papel con banderín alga y estela larga, sin sombra ni segundo barco; solo un reflejo claro muy tenue. **Autoaprobada** (`portal/06-portada-publicado.png`; q795 a aprobadas/) |
| 2026-11-30 | portada toVeriAI 56e (verde apagado) | q1964 | 8 | el verde sale aún más vivo y el vial lleno de líquido verde. Dos rondas, mejor q1961 (8,5): **pasa a la persona** (`toveriai/pendiente/56-portada-toveriai-q1961.png`) |
| 2026-11-30 | icono 08d-a9 (ramas unidas) | q1860 | 6 | estructura rota: dos diagonales largas cruzan el icono y los círculos cuelgan de ramas sueltas. Dos rondas, mejor la entregada (8,5): **la decide la persona**, se queda la actual |
| 2026-11-30 | icono 09b-a9 (bombilla) | q1863 | 8,5 | trazo uniforme, sin halo ni bordes borrosos, pero filamento dentro del cristal. Dos rondas (7 y 8,5): **pasa a la persona** (`portal/pendiente/09b-icono-bombilla-q1863.png`) |
| 2026-11-30 | icono 07d-b (compás pintado) | q1965 | 8 | calca las formas pintadas, sin travesaño, pero trazo más fino que la serie y fondo con un panel gris. 07d-c: trazo pintado más grueso, puntas redondas, fuerza 0,45 |
| 2026-11-30 | panorámica 10-a9 (cómo funciona) | q1866 | **9** | grabado rico de carta náutica, cuatro medallones de bisel con sus dibujos bien leídos; el marco (prohibido) se recorta (caja 104,40 1392×522) y la rama sale con tres puntas. **Autoaprobada** (`portal/10-como-funciona.png`, 1200×450; q798 a aprobadas/) |
| 2026-11-30 | cabecera 13-a9 (archipiélago) | q1869 | 7 | carta en la marca, pero seis islas en vez de siete, y con el sombreado de la costa parecen escarabajos con patas; regla y marco. Dos rondas en 7: **rediseño** 13-b, islas lisas sin trazos que salgan de la costa |
| 2026-11-30 | icono 07d-c (compás pintado, trazo grueso) | q1966 | 8,5 | trazo de la serie, limpio, sin travesaño; un panel más claro detrás del icono. Dos rondas del rediseño (8 y 8,5): **pasa a la persona** (`portal/pendiente/07d-icono-compas-q1966.png`) |
| 2026-11-30 | marco 17-a9 (regla) | q1872 | 8 | cuatro lados con regla, pero otra vez esquinas con un trazo en diagonal. Dos rondas sin 9 (8,5 y 8): **rediseño** 17-b, el marco dibujado con `drawbox` de ffmpeg sobre blanco e img2img a 0,3 |
| 2026-11-30 | formulario 19-a9 (barco que se aleja) | q1875 | 8 | sin cielo, barco grabado, pero sombra oscura bajo el casco y espuma gruesa abajo. **Rediseño** 19-b: barco pintado con agua clara debajo sobre el mar sin espuma |
| 2026-11-30 | cabecera 13-b (islas lisas) | q1967 | 7,5 | islas lisas sin patas y ruta discontinua, pero cinco islas, un halo azul oscuro saturado en cada costa y marco con regla. 13-c: contornos pálidos sin halo; el marco se recorta |
| 2026-11-30 | icono Tarkor 23-a9 (Portal) | q1878 | 6 | colmillo macizo y torcido, sin cordón ni cuenta. Se queda q1417, **aprobada por la persona** el 2026-11-17: no hay más rondas |
| 2026-11-30 | formulario 19-b (barco pintado) | q1969 | **9** | barco de papel grabado que se aleja con estela fina, sin sombra ni cielo; franja clara arriba, recortada. **Autoaprobada** (`portal/19-enviado.png`; q339 a aprobadas/) |
| 2026-11-30 | marco 17-b (drawbox) | q1970 | **9** | regla igual en los cuatro lados, esquinas rectas; el panel más claro del centro se aplana a #fbfcfd. **Autoaprobada** (`portal/17-marco-retrato.png`; q539 a aprobadas/) |
| 2026-11-30 | og 24-portal-a9 | q1881 | 7 | disco con rosa bien, pero sale una aguja verde vertical como un pincho; mar plano. Rediseño: disco pintado sin aguja (`24-og-portal-b`, q1971) |
| 2026-11-30 | og 24-tarkor-a9 | q1884 | 8 | colmillos atados con la cuenta, pero fundidos en una media luna con las puntas arriba. Rediseño: colmillos «( )» pintados (`24-og-tarkor-b`, q1972) |
| 2026-11-30 | cabecera 13-c | q1968 | 7 | islas aún con halo oscuro y marco de tinta; tercera ronda bajo 8,5. Rediseño: islas y anillos pintados en plano (`13-cabecera-productos-d`, q1973) |
| 2026-11-30 | marcador 26c-a9 | q1887 | 8 | aro limpio pero azul marino sobre crema. Se cierra sin rondas: el aro aprobado q839 pasa por `brand matte --holes` y tinta #13212b y queda igual que 26a y 26b (`portal/26c-marcador-pendiente.png`; la crema a aprobadas/) |
| 2026-11-30 | og 24-portal-b | q1971 | 7,5 | disco pintado bien, pero vuelve la aguja verde de pie. Rediseño: la punta norte se describe plana en la cara, en tinta y verde, nada sube del disco (`24-og-portal-c`) |
| 2026-11-30 | og 24-tarkor-b | q1972 | 6,5 | los colmillos salen de pie, como tocones cortados. Rediseño: colmillos tumbados en horizontal, uno junto al otro (`24-og-tarkor-c`) |
| 2026-11-30 | cabecera 13-d (islas pintadas) | q1973 | 8 | islas limpias de costa fina, anillos claros y rumbo discontinuo; pero el resto de la carta queda en blanco, sin isobatas ni sondas, e islas muy ovaladas. Otra ronda con más fuerza (`13-cabecera-productos-e`, 0,74) |
| 2026-11-30 | og 24-portal-c | q1975 | 8,5 | disco plano sin aguja, grabado rico, ondas finas; la rosa entera tira a verde en vez de una sola punta. Segunda ronda de 8,5 (`24-og-portal-d`, las otras siete puntas en tinta) |
| 2026-11-30 | og 24-tarkor-c | q1974 | 7 | colmillos tumbados con cordón y cuenta, pero los extremos gruesos parecen bocas de tubo y uno se rellena de azul. Rediseño: remates sin aro (`24-og-tarkor-d`) |
| 2026-11-30 | estado vacío 27-a9 | q1890 | **9** | ventana vacía con cursor sobre curvas de nivel ricas; el marco de la hoja se recorta. **Autoaprobada** (`portal/27-estado-vacio.png`, 480×360; q815 a aprobadas/) |
| 2026-11-30 | og 24-portal-d | q1978 | 8,5 | disco plano sin aguja, rosa en tinta con la punta norte apenas verde, grabado rico. Segunda ronda de 8,5: **a la persona** (`portal/pendiente/24-og-portal-q1978.png`) |
| 2026-11-30 | og 24-tarkor-d | q1977 | 6 | un colmillo de pie, el otro tumbado, extremos huecos y un aro enorme. Cuatro rondas sin pasar de 8 (q1884): **se queda la entregada**, q1438, aprobada por la persona |
| 2026-11-30 | aviso error 28-a9 | q1893 | **9** | ventana vacía, enchufes desconectados bien grabados, curvas de nivel; el marco se recorta. **Autoaprobada** (`portal/28-aviso-error.png`, 480×360; q817 a aprobadas/) |
| 2026-11-30 | banda 29-a9 | q1896 | 8,5 | cabo grande y bien grabado (lo que faltaba), pero la mitad izquierda es una cuadrícula casi vacía; marco recortado. Segunda ronda de 8,5: **a la persona** (`portal/pendiente/29-banda-participar-q1896.png`) |
| 2026-11-30 | cabecera 13-e | q1976 | 8 | islas limpias y rumbo, pero la carta sigue en blanco con 0,74. Otra ronda a 0,86 (`13-cabecera-productos-f`); si no pasa de 8, se queda la entregada |
| 2026-11-30 | avatar Tarkor e01-a9 | q1788 | **9** | cielo índigo, franja de polvo de estrellas de abajo a la izquierda arriba a la derecha, empalizada con puerta entre dos agujas desiguales y dintel en oro viejo; nítido, sin viñeta. **Autoaprobada** (`tarkor-final/e01-avatar-q1788.png`; q1127 a aprobadas/) |
| 2026-11-30 | cabecera 30-a9 | q1899 | 8 | botella con el rollo bien grabada, mar rico; pero una cinta de alga verde y sombra oscura bajo el vidrio. Rediseño: botella pintada sobre agua clara (`30-cabecera-novedades-b`, q1980) |
| 2026-11-30 | cabecera 13-f | q1979 | 8 | islas finas y rumbo; la carta sigue casi en blanco. Cinco rondas sin pasar de 8: **se queda la entregada** (q500) |
| 2026-11-30 | cápsula Tarkor e04-a9 | q1791 | **9** | franja de polvo de estrellas rica y nítida, empalizada en silueta con puerta y dintel de oro viejo, agujas en los bordes. **Autoaprobada** (`tarkor-final/e04-capsula-q1791.png`; q1130 a aprobadas/) |
| 2026-11-30 | esquina de oro Tarkor ui/08-a9 | q1794 | 6 | sale una «C» con remates, no una L. **Se queda la entregada** (q1005) |
| 2026-11-30 | cabecera 30-b | q1980 | **9** | botella limpia con rollo y corcho, ondas, sin sombra, mar grabado rico; el lacito verde que volvió se pasa a gris tinta solo en sus píxeles. **Autoaprobada** (`portal/30-cabecera-novedades.png`; q846 a aprobadas/) |
| 2026-11-30 | barra de sed Tarkor ui/12-a9 | q1800 | 8,5 | gota de cristal limpia sobre escudo de madera con aro de bronce; las salpicaduras de oro alrededor parecen manchas. **A la persona** (`tarkor-final/pendiente/12-barra-sed-q1800.png`; sigue valiendo q1051) |
| 2026-11-30 | categoría accesorio Tarkor ui/15-a9 | q1803 | **9** | anillo de oro con zafiro, se lee como anillo a cualquier tamaño (el entregado era un aro). **Autoaprobada** (`tarkor-final/15-categoria-accesorio-q1803.png`; q1070 a aprobadas/) |
| 2026-11-30 | categoría consumible Tarkor ui/15-a9 | q1806 | **9** | frasco de cristal con líquido azul y corcho sobre placa de oro; se lee al instante (el entregado era una petaca dorada). **Autoaprobada** (`tarkor-final/15-categoria-consumible-q1806.png`; q1079 a aprobadas/) |
| 2026-11-30 | categoría cosmético Tarkor ui/15-a9 | q1809 | **9** | espejo de mano y tarro de ungüento: se lee como cosmético (el entregado, un puchero, parecía de cocina). **Autoaprobada** (`tarkor-final/15-categoria-cosmetico-q1809.png`; q1081 a aprobadas/) |
| 2026-11-30 | categoría madera Tarkor ui/15-a9 | q1812 | 7 | troncos pequeños bajo una mancha de oro con forma de mapa; peor que la entregada. **Se queda la entregada** (q1091) |
| 2026-11-30 | sello Tarkor ui/e09-a9 | q1815 | **9** | lacre rojo con relieve y estrella de oro sobre madera (el entregado era un disco liso). **Autoaprobada** (`tarkor-final/e09-sello-q1815.png`; q1112 a aprobadas/) |
| 2026-11-30 | insignia Tarkor ui/e10-a9 | q1818 | 7 | banda alargada con manchas de oro y placa gris; ni estandarte ni insignia. **Se queda la entregada** (q1115) |
| 2026-11-30 | estado hecho UX-41 03-a9 | q1821 | 8,5 | aro liso y redondo, tablas sin musgo, como pedía; la punta larga sale en flecha con muesca, no roma. **A la persona** (`tarkor-final/pendiente/ux41-03-estado-hecho-q1821.png`; sigue valiendo q1217) |
| 2026-11-30 | pestaña enciclopedia UX-41 07-a9 | q1824 | **9** | libro abierto de oro en V con tres líneas por página y cinta, sin ojo; se lee a cualquier tamaño. **Autoaprobada** (`tarkor-final/ux41-07-pestana-enciclopedia-q1824.png` + SVG; q1329 a aprobadas/) |
| 2026-11-30 | pestaña personaje UX-41 10-a9 | q1827 | **9** | busto de guerrero de oro con yelmo, cara tallada y hombreras; se lee como «personaje» (el yelmo sale cerrado, no abierto). **Autoaprobada** (`tarkor-final/ux41-10-pestana-personaje-q1827.png` + SVG; q1238 a aprobadas/) |
| 2026-11-30 | pestaña misiones UX-41 13-a9 | q1830 | **9** | pergamino pequeño con rollos, tres líneas y sello de lacre rojo, dentro del aro (el entregado se salía). **Autoaprobada** (`tarkor-final/ux41-13-pestana-misiones-q1830.png` + SVG; q1367 a aprobadas/) |
| 2026-11-30 | HUD hambre UX-41 16-a9 | q1833 | 8,5 | muslo en diagonal con hueso abajo a la izquierda, como pedía; la carne sale grumosa, sin contorno limpio y con un agujero. **A la persona** (`tarkor-final/pendiente/ux41-16-hud-hambre-q1833.png`; sigue valiendo q1376) |

**2026-11-29, estilo de serie:** el punto «estilo» se puntuaba contra la serie og plana nueva y no contra el grabado rico de la familia (portada de voice q909, og de Developer q1343). La persona decide volver al grabado rico: las og planas salen a `pendiente/` y las tandas planas en cola se cancelan. Desde ahora, «estilo» se mide contra q909 y q1343.

**2026-11-29, parar al primer 9:** cuando un intento llega a 9, se cancelan los que quedan de su tanda (`gimg queue cancel --batch`), para ahorrar cola.

**2026-11-29, 8,5 tras dos rondas:** el corte sigue en 9 (la persona). Si tras dos rondas lo mejor de una pieza es un 8,5, no se lanza una tercera: se le presenta en una hoja para que apruebe o rechace. Por debajo de 8,5, se rediseña el motivo y se apunta en troubleshooting. Motivo: entre 8,5 y 9 hay menos que el margen de la nota (±0,5), y en las og flotantes la tercera ronda casi nunca mejora.

## Auditoría de lo entregado (2026-11-29)

A petición de la persona, todo lo ya entregado del Portal (`portal-web-final/portal/` y `tarkor/`; las variantes
`-oscura` y `-64` siguen a su pieza) y de Tarkor (`tarkor-final/`, raíz) se puntúa con la misma rúbrica. Lo que
queda por debajo de 9 vuelve a la cola con pedido nuevo (sufijo `-a9`), escrito tras diagnosticar el fallo; la pieza
entregada sigue en su sitio hasta que la nueva saque 9 (o 8,5 tras dos rondas, que ve la persona).

**Portal, 9:** 04b rosa-vientos, 05b sello-taller, 07a código, 07e mundos, 08a candado, 08b mira, 08c historial,
09a ramas, 09c terminal, 12 separador (y transparente), 18-404, 25a-25e iconos de pestaña, 26a hecho, 26b en curso.

| Pieza | Nota | Fallo |
|---|---|---|
| 06-portada-desarrollo | 7,5 | estilo antiguo: cielo, horizonte y brújula en la esquina |
| 06-portada-diseno | 7 | mar casi plano con horizonte y motas verdes |
| 06-portada-publicado | 8,5 | buen grabado, pero banda de cielo |
| 07b icono papel-ventana | 8,5 | borde interior doble |
| 07c icono documento-check | 8,5 | trazo pesado, bordes algo borrosos |
| 07d icono compás | 6,5 | cabeza rellena encima de una rejilla: no se lee |
| 08d icono ramas-unidas | 8,5 | tallo desproporcionado |
| 09b icono bombilla | 7 | halo cuadrado de fondo y bordes borrosos |
| 10-como-funciona | 8,5 | correcto, sin la riqueza del grabado de la familia |
| 13-cabecera-productos | 7 | placa de circuito saturada con remolinos: fuera de la marca |
| 17-marco-retrato | 8,5 | esquina en diagonal que no casa con la regla |
| 19-enviado | 8,5 | barco bien grabado, pero cielo y horizonte |
| 24-og-portal | 7,5 | mar casi fotográfico, no grabado rico |
| 26c marcador pendiente | 8 | sobre crema y en pizarra, cuando 26a y 26b van transparentes y casi negros |
| 27-estado-vacio | 7,5 | ventana con interior emborronado; hoja verde en la esquina |
| 28-aviso-error | 7,5 | interior emborronado; cables en azul saturado |
| 29-banda-participar | 8,5 | cuerda muy pequeña en una banda casi vacía |
| 30-cabecera-novedades | 8 | botella sobre mar casi fotográfico |
| tarkor/23-icono-tarkor | 8 | trazo irregular y borde difuso; no casa con la serie de iconos |
| tarkor/24-og-tarkor | 7 | cerúleo plano, sin grabado |

**Tarkor, 9:** 06 cielo, 10 marco-ranura, pestañas compañeros, diario, equipo, inventario y reino, barras de energía,
fases (combate, dinámico, encuentro, muerte, pensando), 14 dado, categorías arma, armadura, documento, especial,
herramienta, hueso, ropa y valor, 17 en curso, e02, e05, e06, e07 (pista y relleno), e11 (los dos marcos), e12, i1, i3,
i6 y de ux41: aviso, error, ocupado, elección, medicinal, mapa, leyendas, energía, fin, bebida, comida, hierba,
ingrediente, mena, montura, mueble, munición, poción, semilla, veneno y las tres barras.

| Pieza | Nota | Fallo |
|---|---|---|
| 08-esquina-oro | 8,5 | extremos de estaca y espinas: recargada |
| 11-pestana-habilidades | 8,5 | disco dorado de fondo: rompe la serie de madera |
| 12-barra-sed | 8,5 | igual: disco dorado de fondo |
| 15-categoria-accesorio | 8,5 | anillo pequeño que pisa el borde |
| 15-categoria-consumible | 8 | se lee como reloj de bolsillo, no como frasco |
| 15-categoria-cosmetico | 8,5 | olla de cocina, no tarro de afeite |
| 15-categoria-madera | 8,5 | troncos que se salen del medallón |
| e01-avatar | 8,5 | viñeta plana con la vía láctea, sin el horizonte de la serie |
| e04-capsula | 8 | casi vacía: degradado sin motivo |
| e09-sello | 8,5 | lacre liso sin marca |
| e10-insignia | 8 | estandarte diminuto en un lienzo ancho |
| ux41-03-estado-hecho | 8,5 | fondo verdoso y borde dentado: fuera de la serie |
| ux41-07-pestana-enciclopedia | 8 | ojo en la tapa: se lee raro |
| ux41-10-pestana-personaje | 8,5 | capucha vacía, abstracta |
| ux41-13-pestana-misiones | 8,5 | estandarte que se sale del medallón; diana sin sentido de misión |
| ux41-16-hud-hambre | 8,5 | muslo deforme |
| ux41-17-categoria-gema | 8 | diamante raro con gema pequeña debajo |
| ux41-23-og-cielo | 8 | estela de cometa en vez de vía láctea |

## Mapa de Helek (2026-11-29, noche)

Pedido de WMF `MAP-19` (`docs/marcas/tarkor/pedido-mapa.md`): los 48 pedidos se generaron el 2026-11-12 (q667-778)
y nadie los había puntuado. Puntuados con hojas de contactos por bloque, con el criterio del propio pedido (acabado
pintado, paleta de la tabla de biomas, sin luna, letras ni criaturas; fichas en la materia de la hoja). El pedido dice
que la nota la pone Álvaro y que se juzga dentro del mapa: estas notas son de la pieza suelta, con la regla del 9 de la
persona; la prueba dentro del mapa sigue siendo suya.

**9, entregadas** (`examples/tarkor/entrega/mapa/` y copia en `piloto/tarkor-final/mapa/`): 01 arena roja q668,
02 hielo q669, 07 sabana q683, 08 pradera q685, 10 caducifolio q689, 11 selva q692, 03 montaña q675, 16 cordillera
q706, 18 colina pedregosa q709, 20 pico helado q714, 21 árbol caducifolio q716, 22 conífera q718, 25 roca q724,
26 ficha base q725, 27 capital q731, 29 puerto q735, 30 ruinas q737, 31 hito q739, 32 refugio q741, 33 puesto de
control q743, 35 punto de agua q747, 36 cantera q749, 39 rosa de los vientos q755, 40 cartela q758, 46 peligro q774,
48 estandarte q778.

| Pieza | Mejor | Nota | Fallo → pedido `-b` (una semilla, en cola) |
|---|---|---|---|
| 04 mar profundo | q677 | 5 | islas y costa: no es textura de agua → «solo agua, sin tierra» |
| 05 mar costero | q679 | 5 | tierra con ríos → igual |
| 06 pedregal | q682 | 7,5 | placas de barro, sin grava → grava suelta, sin ríos |
| 09 bosque tropical | q687 | 8,5 | copas amarillas y pardas → todo verde |
| 12 bosque lluvioso | q693 | 6,5 | amarillento y hojas en estrella → musgo verde |
| 13 taiga | q695 | 6,5 | coníferas marrones, muertas → verde oscuro |
| 14 tundra | q697 | 7,5 | casi blanca, con ríos → líquen pardo con grietas |
| 15 ciénaga | q700 | 8 | juncos color paja → verdes |
| 17 colina | q708 | 8,5 | mata de hierba, no colina → cúpula de tierra |
| 19 duna | q711 | 3 | sale una **luna** (prohibida) → cresta alargada, «not crescent» |
| 23 árbol tropical | q720 | 8 | robles, no tropicales → palmeras |
| 24 juncos | q721 | 7 | parcela de tierra recortada → mata sobre charca pequeña |
| 28 asentamiento | q733 | 8,5 | se lee como caja → casas tras empalizada |
| 34 mirador | q745 | 7 | bulto de roca → atalaya sobre peñasco |
| 37 cruce de paso | q751 | 5 | huesos cruzados → poste con dos flechas |
| 38 pasto de caza | q753 | 8,5 | cuerno parece colmillo → asta de ciervo |
| 41 barra de escala | q764 | 7,5 | segmentos desiguales → cinco tramos alternos hierro/oro |
| 42 marco lado | q765 | 7,5 | manchas de oro, no filete → filete de oro continuo |
| 43 marco esquina | q767 | 7,5 | bloque cuadrado, no esquina → escuadra en L |
| 44 trazo de costa | q769 | 4 | mapa con tierra → solo agua con líneas |
| 45 tormenta | q772 | 8 | vetas de mármol, sin ojos → espirales con ojos |
| 47 niebla | q775 | 8,5 | manchas de bordes duros → bordes difuminados |

**Decisión de la persona, 2026-11-30:** aprueba las de 8,5 06 diseño q1845, 07b q1851, 07c q1854, 07d q1966, 09b q1863, og 24 Portal q1978, 29 q1896, toVeriAI 56 q1961, Tarkor 12 sed q1800, UX-41 03 q1821 y 16 q1833 (entregadas; las anteriores a aprobadas/). La portada de Tarkor 55 q1952 sigue en pendiente/.

| 2026-11-30 | portada Tarkor 55c, cuenta retocada | q1952 | **9** | la cuenta, pasada a mano a naranja mate #e0703a solo en sus píxeles; ya sin el único defecto. **Autoaprobada** (`tarkor/55-portada-tarkor.png`; el original a descartes/) |
| 2026-11-30 | categoría gema UX-41 17-a9 | q1836 | 8,5 | gema azul grande con aro de oro, se lee como gema (la entregada era oro con una gema diminuta); sale en rombo, no talla brillante, sobre una placa de oro irregular. **A la persona** (`tarkor-final/pendiente/ux41-17-categoria-gema-q1836.png`; sigue valiendo q1388) |
| 2026-11-30 | cielo og UX-41 23-a9 | q1839 | 5 | franja de estrellas y empalizada buenas, pero dibuja el emblema y la palabra TARKOR en el centro, que debía quedar vacío. **Se queda la entregada** (q1325) |
| 2026-11-30 | categoría libro UX-41 17-c | q1635 | **9** | libro de oro cerrado con broche, limpio y legible. **Autoaprobada** con SVG (q1398 de pendiente/ a descartes/) |
| 2026-11-30 | categoría llave UX-41 17-c | q1638 | **9** | llave de oro limpia, ya en el color de la serie. **Autoaprobada** con SVG (q1400 a descartes/) |
| 2026-11-30 | categoría metal UX-41 17-c | q1641 | 7 | el lingote sale como una bandeja o cuenco en perspectiva. Sin entregar; a troubleshooting |
| 2026-11-30 | categoría otro UX-41 17-c | q1644 | **9** | marco cuadrado con aspa, justo lo pedido. **Autoaprobada** con SVG |
| 2026-11-30 | categoría piedra UX-41 17-c | q1647 | 7 | roca de tres facetas, mitad oro mitad hierro, se lee mal. Sin entregar; a troubleshooting |
| 2026-11-30 | categoría piel UX-41 17-c | q1650 | 6 | pinta un toro en vez de la piel estirada. Sin entregar; a troubleshooting |
| 2026-11-30 | categoría trampa UX-41 17-c | q1653 | 8,5 | cepo cerrado de frente; se lee como aro dentado. **A la persona** (`tarkor-final/pendiente/ux41-17-categoria-trampa-q1653.png`) |
| 2026-11-30 | pestaña reputación UX-41 14-c | q1656 | **9** | balanza limpia, sin la mancha de oro de q1371. **Autoaprobada** con SVG (q1371 a descartes/) |
| 2026-11-30 | icono Evaluator 36 (Portal) | q1982 | **9** | dos barras huecas y visto, trazo único limpio; salió amarillo y se pasó a #C27A1A solo en el trazo. **Autoaprobada** (`galivelop-evaluator/36-icono-gve.png` + svg) |
| 2026-11-30 | og Evaluator 34 (Portal) | q1981 | 8 | grabado y banderola bien; franja de cielo prohibida y balanza nivelada. Rediseño 34-og-gve-b (vista cenital, inclinación reforzada), q1983 |
| 2026-11-30 | og Evaluator 34-b (Portal) | q1983 | **9** | sin cielo, balanza inclinada a la izquierda, banderola ámbar y tercio izquierdo limpio; marco fino de papel recortado. **Autoaprobada** (`galivelop-evaluator/24-og-gve.png`; q1175 a aprobadas/) |
| 2026-12-06 | portada 60 voz (cola Portal 12-04) | q1989 | 8,5 | campana con banderín rosa y aros bien, tercio izquierdo libre; reflejo gris bajo la boya; q1987 y q1988 murieron por el vigilante de memoria (1446 y 1365 MB libres) |
| 2026-12-06 | og 39f models | q1991 | 6,5 | el atlas sale pequeño y con tachones azules en lugar de cartas; boyas bien, banderín magenta correcto |
| 2026-12-06 | portada 57 terminal | q1992 | 8 | banda índigo, rayas grises sin letras y barco de papel bien; la pantalla queda plana y pegada sobre el grabado, y el índigo sale más azul que `#6C5CE7` |
| 2026-12-06 | og 58 terminal | q1993 | 7,5 | pantalla con franja inferior sobrante y reflejo bajo la base; barco pequeño |
| 2026-12-06 | tarjeta 63 ADE | q1994 | 8,5 | baliza con esquina cortada a 45°, banda y banderín en turquesa, tres boyas; las cuerdas siguen más allá de las boyas y una boya cae en el tercio inferior |
| 2026-12-06 | portada 60 voz, ronda 2 | q1997 | 8,5 | elegida por la persona (q1989 8,5 queda en gimg); el reflejo gris es igual en las dos |
| 2026-12-06 | tarjeta 63 ADE, ronda 2 | q1996 | 7,5 | esquina doblada y no cortada a 45°; boyas en el tercio inferior; la persona elige q1994 |
| 2026-12-06 | portada 57 terminal, ronda 2 | q1998 | 8 | reflejo bajo la pantalla; la persona elige q1992 (8) |
| 2026-12-06 | og 58 terminal, ronda 2 | q1999 | 8 | pantalla sobre un poste, sin franja sobrante; reflejo gris; q1993 7,5 |
| 2026-12-06 | portada 38f models, primera con éxito | q1995 | 8,5 | atlas abierto con costas y un río azules, dos boyas y banderín magenta; el #2000 (ronda 2) murió por el vigilante de memoria |
| 2026-12-06 | og 39f models, ronda 2 | q2001 | 7 | mismo atlas con líneas cruzadas en X y una marca parecida a una firma abajo a la derecha; q1991 6,5 |
| 2026-12-06 | portada 49b runtime | q2002 | 8 | tres boyas iguales, ámbar a la derecha, cabo y agua tranquila bien; franjas blancas de reflejo bajo cada boya (el pedido decía sin reflejo) |
| 2026-12-06 | portada 51b worlds | q2003 | 7,5 | islote de dos picos y banderín verde bien; reflejo invertido de las montañas bajo el islote |
| 2026-12-06 | portada 64 artifacts | q2004 | 9 | botella grande con tapón de cobre, aros y agua tranquila a izquierda y abajo; sin reflejo; autoaprobada |
| 2026-12-06 | portada 49c runtime, ronda 2 | q2006 | 8,5 | tres boyas, ámbar a la derecha, aros; casi sin reflejo, queda una franja naranja pequeña bajo la boya ámbar; q2002 8 |
| 2026-12-06 | portada 51c worlds, ronda 2 | q2007 | 7,5 | islote y banderín bien; sigue el reflejo invertido de las montañas; q2003 7,5 |
| 2026-12-06 | og 39g models, ronda 3 | q2005 | 5,5 | atlas con una X grande en cada página y mástil también en la boya izquierda; q1991 6,5, q2001 7 |
| 2026-12-06 | elección de la persona, 49 y 51 | q2006, q2003 | — | la persona elige q2006 (49c, 8,5) y q2003 (51b, 7,5, con reflejo) entre mis dos de cada una |
| 2026-12-06 | elección de la persona, 38 y 39 | q1995, q1912 | — | la persona da por buena la q1995 (atlas, 8,5) como portada 38, que sustituye a q1913, y deja las boyas q1912 como OG 39 |
| 2026-12-06 | decisión de la persona, 39 | q1995 (recorte) | — | el OG pasa a ser el atlas, recorte de la portada q1995; las boyas q1912 a aprobadas/ (ya hay muchas boyas en otras fichas) |
| 2026-12-08 | GVSDealer cápsula R3 oscura (gvsd-r3-capsula) | q2012 | 7 | mástil a media altura (pedido un quinto), una bandera triangular, azul más oscuro que `#4391d7`, marco oscuro, agua casi foto; rehecho en `gvsd-r3-capsula-b` (#2016, delante de Tarkor) |
| 2026-12-08 | GVSDealer cabecera R3 oscura (gvsd-r3-cabecera) | q2013 | 8 | grabado y composición bien (mástil a la derecha, mitad izquierda libre); banderas `#073bda` (azul real, no `#4391d7`), una sobre otra y no en la verga, marco fino; rehecho en `gvsd-r3-cabecera-b` (#2017) |
| 2026-12-08 | GVSDealer fondo R3 oscuro (gvsd-r3-fondo) | q2014 | 6,5 | mástil centrado (pedido el cuarto derecho), franja gris arriba, agua casi foto, banderas azul real; rehecho en `gvsd-r3-fondo-b` (#2018) |
| 2026-12-08 | GVSDealer cabecera R3 (gvsd-r3-cabecera-b) | q2017 | 7,5 | banderas celeste `#60c0f0` (el color se pasa al otro lado), triangulares, marco blanco; dos sin 9: se presenta q2013 (8) a la persona |
| 2026-12-08 | GVSDealer cápsula R3 (gvsd-r3-capsula-b) | q2016 | 6,5 | tres banderas triangulares celeste, mástil a media altura, marco blanco; dos sin 9: se presenta q2012 (7) a la persona |
| 2026-12-08 | GVSDealer fondo R3 (gvsd-r3-fondo-b) | q2018 | 7 | mástil a la derecha, pero una sola bandera cian, franja gris arriba; dos sin 9: se propone sacar el fondo de q2013 recoloreada |
| 2026-12-08 | Tarkor E2 cabecera (e02-cabecera-a9) | q2015 | 9 | aprobada: misma noche, empalizada y puerta que E1 q1788 y E4 q1791, tercio izquierdo libre, banda de madera con línea de oro; compuesta con el emblema |
| 2026-12-08 | GVSDealer cabecera R3, q2013 recoloreada y sin marco | q2013 | 8,5-9 | **aprobada por la persona** (Q-36) |
| 2026-12-08 | GVSDealer cápsula R3 (gvsd-r3-capsula-c, img2img 0,45 desde q2013 recoloreada) | q2019 | 8,5 | banderas `#3080d0` (casi el acento), grabado y sin marco, casa con la cabecera; pero mástil a dos tercios del alto (pedido un quinto) y sin zona libre arriba: **se presenta a la persona** |
| 2026-12-08 | GVSDealer fondo 1920×620 (recorte de q2013 recoloreada) y cápsula q2019 | q2013 / q2019 | 8,5-9 / 8,5 | **aprobadas por la persona** (Q-37, Q-39) |
| 2026-12-14 | 74 OG Tarkor en oro (P-gqhy1q) | q2054 | 7 | no: mar apagado (#439ac3 contra #2aa2d9 del original q1438) y cuenta clara y brillante (#deb75f); la candidata es el recolor determinista `entregas/tarkor/74-og-tarkor-oro-recolor.png` (cuenta #c3943c, mar fiel), que se presenta a la persona por ser retoque |
| 2026-12-14 | 76 tarjeta Marketplace (P-1ksw3b) | q2062 | 7,5 | no: cajas sueltas en el tercio inferior (no sobre el muelle), reflejo bajo la baliza, manchas con aspecto de letras en la cubierta; mar y acento bien |
| 2026-12-14 | 76 tarjeta Marketplace (P-1ksw3b) | q2063 | 8 | no: composición buena (cajas sobre el muelle, balanza, baliza a la derecha) pero el mar es denso y ruidoso, más oscuro que la serie, y el muelle flota sobre un óvalo gris; se repite como #2069 (c, semilla 7603, fuerza 0,45, mar fino y sin óvalo) |
| 2026-12-14 | GV9 OG de Inicio (P-mvhw87) | q2064 | 8,5 | centro vacío y centrado, sin texto ni brillo; los anillos exteriores tiran a azul real más claro que #0072a8, el centro a morado oscuro y los anillos llegan a los bordes superior e inferior; se presenta a la persona si b no lo supera |
| 2026-12-14 | GV9 OG de Inicio (P-mvhw87) | q2065 | 7 | no: anillo de nodos con cian casi blanco fuera de la paleta, fondo gris carbón en vez de azul negro #03090f y aire de red neuronal genérica; peor que q2064, que queda como candidata (8,5, se presenta a la persona) |
| 2026-12-14 | GV9 portada de Inicio (P-mvhw87) | q2066 | 7 | no: red de nodos de IA genérica con cian casi blanco fuera de la paleta y fondo con manchas verdosas; composición (izquierda vacía) bien |
| 2026-12-14 | GV9 portada de Inicio (P-mvhw87) | q2067 | 8 | composición buena (izquierda vacía, cubos que se deshacen en puntos hacia el centro), sin texto; el cian de las caras (#00c8ff) y el azul de las líneas son más claros que la paleta, fondo gris morado y alguna cara deformada |
| 2026-12-14 | GV9 portada de Inicio (P-mvhw87) | q2068 | 8,5 | geometría de construcción con rejilla y círculos, izquierda vacía, sin texto, la más afín al OG q2064; el cian de los círculos es más claro que #1aa6df, el fondo tira a azul marino y hay una mancha oscura morada a la derecha; mejor portada de la tanda, se presenta a la persona |
| 2026-12-14 | 76 tarjeta Marketplace (P-1ksw3b) | q2069 | 8,5 | composición exacta (tres cajas 2+1 sobre el muelle, balanza, baliza con banda y banderín azul #1a85c8, ondas en los pies); el mar es más oscuro y granulado que la serie, queda un óvalo azul bajo el muelle y trazos pequeños en dos caras; mejor de las tres, se presenta a la persona (dos rondas sin 9) |
| 2026-12-15 | og servicios GV-15 (P-fary9y) | q2070 | 7,5 | cuatro grupos (dos de nodos, dos de cubos) y sin círculos; ronda 2 con el prompt corregido (q2075) |
| 2026-12-15 | og productos GV-15 | q2071 | 7 | módulos sobre el aro y trazos que salen de él; ronda 2 con todo dentro (q2076) |
| 2026-12-15 | og sobre GV-15 | q2072 | 7 (puesta 8,5; la persona: no cumple el pedido) | un solo círculo en vez de dos solapados; composición suspendida; ronda 2 con el prompt corregido (q2077) |
| 2026-12-15 | og taller GV-15 | q2073 | 8 | carta náutica clara y limpia, pero solo curvas de nivel: pocos elementos del pedido |
| 2026-12-15 | og contacto GV-15 | q2074 | 8 | círculo abierto con nodo y arcos, pero trazo grueso (no hairline) y hueco arriba a la derecha, no a la derecha |
| 2026-12-15 | og servicios GV-15 (ronda 2) | q2075 | 7,5 | tres grupos distintos, pero diminutos, red de 4 nodos y círculos con marca de reloj; sin mejora |
| 2026-12-15 | og productos GV-15 (ronda 2) | q2076 | 6,5 | cuadrados sobre el aro, sin cubos ni líneas entre ellos; peor que la ronda 1 |
| 2026-12-15 | og sobre GV-15 (ronda 2) | q2077 | 6,5 | tres círculos (uno central grande) en vez de dos solapados; peor que la ronda 1 |
| 2026-12-15 | og taller GV-15 (ronda 2) | q2078 | 6,5 | contornos que llenan toda la imagen, sin claro ni margen, y sin cuadrícula; peor que q2073; bocetos FLUX (taller-boceto) |
| 2026-12-15 | og contacto GV-15 (ronda 2) | q2079 | 6 | círculo cerrado (sin hueco), resplandor y arcos a ambos lados; peor que q2074; bocetos FLUX (contacto-boceto) |
| 2026-12-15 | og servicios GV-15 (boceto FLUX) | q2080 | boceto bueno | tres grupos bien colocados; red de 7 nodos y trazo grueso, disco más claro al centro; sirve de base de q2090+ (Z-Image 0,5) |
| 2026-12-15 | og sobre GV-15 (boceto FLUX) | q2082 | boceto bueno | dos círculos iguales y cuadrícula; apenas se solapan y los puntos no están en los cruces; base de sobre-3 (Z-Image 0,6) |
| 2026-12-15 | og productos GV-15 (bocetos FLUX) | q2084 / q2085 | malo / base buena | q2084: 2 cubos rellenos y aro grueso; q2085: aro fino, 5 cubos unidos dentro, dos rellenos, agrupados en el centro; base de productos-3 (Z-Image 0,6) |
| 2026-12-15 | og taller GV-15 (bocetos FLUX) | q2086 / q2087 | malos | cuadrícula gruesa, contornos fuera del encuadre, sin margen; el final de taller parte de q2073 (Z-Image 0,55), no de un boceto |
| 2026-12-15 | og contacto GV-15 (bocetos FLUX) | q2088 / q2089 | malos | círculo cerrado en los dos, FLUX no hace el hueco; el final de contacto parte de q2074 (Z-Image 0,5) |
| 2026-12-15 | og servicios GV-15 (final) | q2090 | 8 | composición buena; red de 8 nodos (no 5) y velo de luz; sexta y última generación: servicios-4 (fuerza 0,7) |
| 2026-12-15 | og sobre GV-15 (final) | q2091 | 7 | dos círculos que apenas se rozan, 4 puntos fuera de los cruces, trazo grueso; sexta y última: sobre-4 (vesica piscis, fuerza 0,8) |
| 2026-12-15 | og productos GV-15 (final) | q2092 | 7 | casi idéntico al boceto q2085 (fuerza 0,6 no movió nada): 5 cubos, agrupados al centro, aro grueso; última generación reservada para probar boceto paramétrico |
| 2026-12-15 | og taller GV-15 (final) | q2093 | 6,5 | contornos de nuevo hasta los bordes, sin margen; las rondas con modelo no logran el margen; se prueba boceto paramétrico (docs/records/bocetos-parametricos-gv15.py) |
| 2026-12-15 | og productos GV-15 (final, boceto paramétrico + Z-Image 0,4) | q2097 | 8,5 | primera que cumple el pedido: 4 cubos en anillo, centro vacío, 2 rellenos, aro y trazo finos; resta: viñeta/degradado oscuro suave en el fondo y bandas verticales tenues (prohibido: degradados). Se presenta a la persona |
| 2026-12-15 | og productos GV-15 | q2097 | 8,5 aprobada por la persona | entregada en entregas/galivelop/og-productos.jpg (semilla 7872, boceto paramétrico + Z-Image 0,4); generada en proyecto portal, pendiente de reevaluar con la hoja galivelop |
| 2026-12-15 | og servicios GV-15 (boceto paramétrico + Z-Image 0,4) | q2098 | 8 en bruto; 8,5-9 con fondo plano | geometría exacta (5 nodos, 2 círculos solapados, 3 cubos); manchas de luz tenues en el fondo (prohibido: resplandor). Retoque determinista (ffmpeg lutrgb: negros < 30 al fondo plano #03090f, sin tocar las líneas) en `entregas/galivelop/propuestas/og-servicios-plano.*`; se presenta a la persona (un retoque se presenta siempre) |
| 2026-12-15 | og productos GV-15 q2097 | — | aprobación ANULADA | la persona: una nota/aprobación sobre algo que no es de la marca (galivelop.com) no vale; se retira de entregas/ a propuestas/ y se rehace en el proyecto `galivelop` tras ordenar las hojas. Las notas de GV-15 hechas en `portal` no cuentan |
| 2026-12-15 | og productos GV-15 en `galivelop` (boceto paramétrico + Z-Image 0,4, prompt de la hoja) | q2109 | 8,5 en bruto (≈9 con fondo plano) | geometría exacta (4 cubos, centro vacío, 2 rellenos, trazo fino); viñeta/degradado de fondo, quitado con `docs/records/fondo-plano-gv15.py` (retoque: se presenta a la persona) |
| 2026-12-16 | og servicios GV-15 en `galivelop` (boceto paramétrico + Z-Image 0,4) | q2110 | 7,5 en bruto (manchas de luz grandes), ≈9 con fondo plano | pentágono de 5 nodos, dos círculos con eje y 3 cubos con el de arriba relleno, todo en su sitio; solo falla el fondo, que se arregla con `docs/records/fondo-plano-gv15.py` (retoque: se presenta a la persona) |
| 2026-12-16 | og sobre GV-15 en `galivelop` (boceto paramétrico + Z-Image 0,4) | q2111 | 7 en bruto (rejilla tenue y resplandor central que no pedimos), ≈9 con fondo plano | dos círculos que se solapan, ejes en cruz y nodos en las intersecciones, bien; el retoque quita rejilla y resplandor (se presenta a la persona) |
| 2026-12-16 | og contacto GV-15 en `galivelop` (boceto paramétrico + Z-Image 0,4) | q2112 | 7,5 en bruto (halo de luz), ≈8,5 con fondo plano | círculo con hueco, punto y tres arcos, bien; los arcos exteriores quedan muy tenues (el pedido los quería de igual trazo) (retoque: se presenta a la persona) |
| 2026-12-16 | GV-15 og productos, servicios, sobre, contacto en `galivelop` | q2109-q2112 | APROBADAS por la persona (con fondo plano) | entregadas como `entregas/galivelop/og-<sección>.jpg` (20-33 KB, sin metadatos); taller pendiente en `portal` |
| 2026-12-16 | og taller GV-15 en `portal` (boceto paramétrico + Z-Image 0,4, prompt de `gimg brand prompt`) | q2113 | 8 | claro de papel al centro, 6 contornos que se apagan hacia fuera y rejilla visible, bien; papel algo gris (no el `#fbfcfd` plano), marcas de graduación y cruz central casi invisibles. El retoque de papel plano borra la rejilla: no sirve. Se presenta a la persona |
| 2026-12-16 | GV-15 og taller en `portal` | q2113 | APROBADA por la persona | entregada como `entregas/galivelop/og-taller.jpg` |
| 2026-12-17 | og servicios v2 GV-15 (dibujo paramétrico, sin modelo) | `og-parametricas-gv15.py` | 9,5 (comp. 2,5 · tintas 2 · prohibidos 2 · estilo 2 · técnica 1) | los tres dibujos dentro de x 335-866, y 69-566 (pedido: 325-875, 60-570); queda un hueco entre el grafo y los otros dos. Se presenta a la persona: no lo hizo el generador |
| 2026-12-17 | og taller v2 GV-15 (dibujo paramétrico, sin modelo) | `og-parametricas-gv15.py` | 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1,5 · técnica 0,5) | sin motas y de un solo tono; más plana que la anterior y con un leve quiebro en los costados de las isobatas (y≈330). Se presenta a la persona |
| 2026-12-17 | og contacto v2 GV-15 (dibujo paramétrico, sin modelo) | `og-parametricas-gv15.py` | 9,5 (comp. 2,5 · tintas 2 · prohibidos 2 · estilo 2 · técnica 1) | los tres arcos con contraste 6,1-6,2 sobre el fondo y sin la marca bajo el punto; el peso cae algo a la derecha. Se presenta a la persona |
| 2026-12-17 | GV-15 og servicios, taller y contacto v2 | `og-parametricas-gv15.py` | APROBADAS por la persona | entregadas como `entregas/galivelop/og-<sección>.jpg`; sustituyen a q2110, q2113 y q2112, devueltas por la web |
| 2026-12-23 | fondo de la miniatura de apertura (P-e29cfc) | q2123, recortado (caja 5,0,1339,750 del crudo, a 1280×720) | 9 (comp. 2,5 · tintas 2 · prohibidos 2 · estilo 2 · técnica 0,5) | mitad derecha lisa y oscura para el título y luz cálida a la izquierda, bien; salió un marco de cuatro lados y no dos listones. El recorte quita una tira blanca de 16 px del pie del crudo. Retoque: se presenta a la persona |
| 2026-12-23 | 77 portada Share Dealer b (P-g9ab36) | q2115, acento recoloreado | 8,5 en bruto → 9 (comp. 2,5 · tintas 2 · prohibidos 2 · estilo 2 · técnica 0,5) | botella en el cabo entre dos boyas, faro y muelle, bien; el cabo acaba en el muelle y hay reflejo debajo. Azul `#4f7df5` pasado a `#4391d7` con `recolor-acento-2026-12-23.py` (cajas 1470,72,1534,116 y 1378,300,1477,366). Retoque: se presenta a la persona |
| 2026-12-23 | 77 portada Share Dealer c (P-g9ab36) | q2116 | 7,5 | no: cabo cortado entre las boyas y botella entre boya y muelle |
| 2026-12-23 | 78 OG Share Dealer a (P-g9ab36) | q2117 | 8 | no: contorno grueso, hierro suelto en el muelle y reflejo grande |
| 2026-12-23 | 78 OG Share Dealer b (P-g9ab36) | q2118, acento recoloreado | 8,5 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1 · técnica 0,5) | composición exacta y legible en pequeño; el mar es más gráfico que el q1670. Azul pasado a `#4391d7` (cajas 1021,74,1074,103 y 975,294,1062,349). Se presenta a la persona |
| 2026-12-23 | fondo de la miniatura (q2123), 77 portada Share Dealer (q2115) y 78 OG Share Dealer (q2118) | retocadas | APROBADAS por la persona | entregadas en `entregas/galivelop-social-manage/apertura/fondo-miniatura.png` y `entregas/galivelop-shared-dealer/`; la 77 a (#2124) se cancela sin generar |
| 2026-12-23 | 79 portada Marketplace a (P-7ye3qe) | q2120 | 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1,5 · técnica 0,5) | autoaprobada, sin retoque: cajas 2+1, balanza y baliza, sin el óvalo de la q2069; barra fina sin pedir entre muelle y baliza |
| 2026-12-23 | 79 portada Marketplace b (P-7ye3qe) | q2121, acento recoloreado | 8,5 en bruto → 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 2 · técnica 0) | más grabada que la a y cercana a la 77 aprobada; saliente pequeño a la derecha de la baliza y reflejos claros. Azul `#3361b9` pasado a `#1a85c8` (cajas 1403,128,1492,188 y 1469,350,1519,418). Retoque: se presenta a la persona |
| 2026-12-23 | 80 OG Marketplace a (P-7ye3qe) | q2122 | 8,5 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1 · técnica 0,5) | tercio izquierdo limpio y legible en pequeño; contorno grueso, puntal sin pedir entre muelle y baliza, y banderín a 13 px del borde. Se presenta a la persona |
| 2026-12-23 | 79 portada Marketplace b (q2121, elegida) y 80 OG Marketplace (q2122) | b recoloreada | APROBADAS por la persona | entregadas en `entregas/galivelop-marketplace/`; la 79 a (q2120) va como segunda candidata |
| 2026-12-23 | bocetos a, b y c de P-4khz0p (FLUX, un intento; no se publican, sin describir aquí) | q2128 / q2129 / q2130 | 6,5 (comp. 2,5 · tintas 1 · prohibidos 1,5 · estilo 1 · técnica 0,5) / 6,5 (2 · 1 · 2 · 1 · 0,5) / 5,5 (1 · 1 · 1,5 · 1 · 1) | valen como bocetos para elegir enfoque, no como pieza: celeste más claro y chillón que `#1aa6df` (`#27d0ff`, `#95f2f9`, `#3ee2ff`) y contorno grueso de ilustración, no grabado fino. **Puntuadas después de entregar**, al preguntarlo la persona. `gvig grade` da 5,8 / 6,2 / 5,9, con luminancia calibrada para mares: orientativo |
| 2026-12-23 | tomas 1, 2 y 3 de P-kv6m4d (Z-Image Turbo, un intento, sin pasar por la cola; no se publican, sin describir aquí) | `piloto/gvv9-faro/` | 7,5 (comp. 2,5 · tintas 1,5 · prohibidos 1,5 · estilo 1,5 · técnica 0,5) / 8,5 (2,5 · 1,5 · 2 · 1,5 · 1) / 6,5 (2,5 · 1 · 1,5 · 1 · 0,5) | son una prueba de tiempos y vistas previas, no una pieza: papel crema (`#f7f2e7`, no `#fbfcfd`) y, en la 3, fondo `#0d1337` en vez de `#13212b` |
| 2026-12-23 | `consola` y `cierre` de P-wf1y7h, intento 1 (Z-Image Turbo sobre boceto, sin pasar por la cola; no se publican, sin describir aquí) | semillas 9201 / 9202 | 7,5 (comp. 3 · tintas 1,5 · prohibidos 1,5 · estilo 1 · técnica 0,5) / 8 (3 · 1 · 2 · 1,5 · 0,5) | se rehacen sin presentarlas: poco grabado y fondo desigual; trazo de lápiz y diferencias con la referencia |
| 2026-12-23 | `consola` y `cierre` de P-wf1y7h, intento 2 (boceto corregido, fuerza 0,4 / 0,35) | semillas 9203 / 9204, retocadas | 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1,5 · técnica 0,5) / 8,5 (3 · 1,5 · 2 · 1,5 · 0,5) | nota tras el retoque: fondo liso a `#0d171e` en una; en la otra, un objeto sustituido por el de la primera, y queda gris neutro y alguna marca suelta. Retoque: se presentan a la persona |
| 2026-12-23 | `cierre` de P-wf1y7h, retoque pedido por el Origen sobre el intento 2 | semilla 9204, `retoca.py` | 9 (comp. 3 · tintas 1,5 · prohibidos 2 · estilo 2 · técnica 0,5) | APROBADA por la persona el 2026-12-23. Los tres retoques hechos; quedan una zona baja algo empastada al ampliar y un gris oscuro que no es azul tinta |
| 2026-12-24 | las seis láminas restantes de P-wf1y7h (Z-Image Turbo sobre boceto; no se publican, sin describir aquí): `orilla`, `playa`, `isla`, `bajo-el-agua`, `faro-noche`, `miniatura` | semillas 9305 / la de `orilla` / 9307 / 9308 / 9209 / 9210, todas retocadas | 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1,5 · técnica 0,5) / 9 (2,5 · 2 · 2 · 2 · 0,5) / 9,5 (3 · 2 · 2 · 2 · 0,5) / 9 (3 · 2 · 2 · 1,5 · 0,5) / 9 (3 · 2 · 2 · 1,5 · 0,5) / 9 (3 · 2 · 2 · 1,5 · 0,5) | nota tras el retoque; APROBADAS por la persona el 2026-12-24. `playa` no tiene generación propia: usa el mar de `orilla`. Los intentos anteriores, descartados sin nota (lavado gris o foto) |
| 2026-12-24 | `programa-es`, `programa-en` y su faro, de P-wf1y7h (dibujado con el programa, un intento) | semilla 9103, 1024×1024 | 9,5 (comp. 3 · tintas 1,5 · prohibidos 2 · estilo 2 · técnica 1) | autoaprobadas (≥ 9), sin retoque, y vistas bien por la persona el 2026-12-24; el papel sale crema y no `#fbfcfd` |
| 2026-12-24 | `programa-es`, `programa-en` y su faro, de P-wf1y7h, devueltas por el Origen y rehechas con los ajustes de la toma-2 | semilla 9103, 512×512, intento q2 del programa | 8,5, la de la toma-2 (mismos píxeles) | ENTREGADAS por cumplir lo pedido, comprobado con `comprueba.py` (19 puntos); el visto bueno es del Origen. Ventana de 1024×576 con zoom 3,125 para que el dibujo ocupe el 86,9 % del alto (máximo del visor con 512 px, 87,1 %; antes 90,2 %); papel crema |
| 2026-12-26 | `tarkor-3-gorhorn-hoy` de P-dm34gg (Z-Image Turbo por piezas, montada y fundida) | `gorhorn-t43-final.png`; semillas en `docs/records/gorhorn/pedidos.json` | 7-8, nota de la persona | APROBADA por la persona el 2026-12-26 («la entregamos así»), por debajo del 9 del encargo. Para mejorar en las siguientes: cielo violeta del banner, cuevas a dos alturas, tamaño del hacha y tótem más tosco |
| 2026-12-27 | `tarkor-3-gorhorn-hoy`, segunda versión, de P-dm34gg (Z-Image Turbo; Gorhorn sentado, con hacha rota y tótem añadidos) | `gorhorn-reposo-1.png`; semillas 8001, 8101, 9001, 9101 y 9201 | 9, nota de la persona a la figura sin los objetos; la versión con hacha y tótem, aprobada sin número | APROBADA por la persona el 2026-12-27 («hecho! gran trabajo»); sustituye a la del 26-12, que pasa a `aprobadas/`. A mejorar: los objetos quedan oscuros en la sombra |
| 2026-12-27 | `83-icono-music-a` de P-fg9jnk (Z-Image Turbo, un intento, a SVG) | q2269, semilla 8301 | 9,5 (comp. 3 · tintas 2 · prohibidos 2 · estilo 2 · técnica 0,5) | ENTREGADA como candidata; comprobada con `docs/records/iconos-83-84/comprueba.py`; elige el Origen (portal). Recomendada. Corcheas y ondas, claras a 22 px; un pequeño pico donde la plica toca la cabeza |
| 2026-12-27 | `83-icono-music-b` de P-fg9jnk (Z-Image Turbo, un intento, a SVG) | q2273, semilla 8302 | 8,5 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1 · técnica 0,5) | ENTREGADA como candidata; comprobada con `docs/records/iconos-83-84/comprueba.py`; elige el Origen (portal). Alternativa. La campana con ondas se confunde con un aviso o notificación y el aro de arriba se cierra a 22 px |
| 2026-12-27 | `84-icono-video-a` de P-fg9jnk (Z-Image Turbo, un intento, a SVG) | q2271, semilla 8401 | 9,5 (comp. 3 · tintas 2 · prohibidos 2 · estilo 2 · técnica 0,5) | ENTREGADA como candidata; comprobada con `docs/records/iconos-83-84/comprueba.py`; elige el Origen (portal). Recomendada. Marco, triángulo y estrella; la estrella se cierra a 22 px, igual que la de Image Generator |
| 2026-12-27 | `84-icono-video-b` de P-fg9jnk (Z-Image Turbo, un intento, a SVG) | q2275, semilla 8402 | 9 (comp. 3 · tintas 2 · prohibidos 2 · estilo 1,5 · técnica 0,5) | ENTREGADA como candidata; comprobada con `docs/records/iconos-83-84/comprueba.py`; elige el Origen (portal). Alternativa. Se lee como cámara, pero ocupa solo la mitad del alto y queda más pequeña que sus hermanos |
| 2026-12-27 | `85-taller-fragua-encendida` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2280, semilla 8510 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. La luz del suelo y las vigas corta algo brusca |
| 2026-12-27 | `85-taller-fragua-apagada` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2293, semilla 8530 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. Encaja con la encendida (correlación de bordes 0,95); algo plana |
| 2026-12-27 | `85-artesano-voz` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2289, semilla 8521 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. Asa del farol redibujada |
| 2026-12-27 | `85-artesano-pintura` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2292, semilla 8522 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. Motas azules en el lienzo |
| 2026-12-27 | `85-artesano-musica` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2290, semilla 8523 | 9,5 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 2 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. El más claro de los cuatro |
| 2026-12-27 | `85-artesano-imagen` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2291, semilla 8524 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. Caja de la linterna mágica algo plana |
| 2026-12-27 | `86-banco-trabajo` de P-9nygag (Z-Image Turbo, tercera tanda, retoque por script) | q2294, semilla 8622 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y ENTREGADA; mirada también a 400 px. El caballo parece casi acabado; una aguja con la punta rara |
| 2026-12-27 | `organillo` de P-fnrhza (Z-Image Turbo, primer intento, retoque por script) | q2295, semilla 8710 | 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADA y avisada en el hilo; mirada también a 390 px y dentro del taller 85. Azules llevados a la gama pedida; la bocina abre hacia arriba. La imagen no se sube: repo público |
| 2026-12-28 | `tarkor-1-hondonada` de P-dm34gg (Z-Image Turbo, base y dos vistas de cerca, cuatro capas) | #2311, #2319 y #2320; semillas 8131, 8141 y 8142 | sin número | APROBADA por la persona el 2026-12-28 sobre el borrador («veo las dos bien») y ENTREGADA. Las capas aguantan solo un movimiento pequeño |
| 2026-12-28 | `tarkor-2-gorhorn-nino` de P-dm34gg (Z-Image Turbo, escena ampliada y pasada de cerca) | #2312, #2321 y #2322; semillas 8001, 8151 y 8188 | sin número | APROBADA por la persona el 2026-12-28 sobre el borrador; ENTREGADA a tamaño completo y sin la huella suelta |
| 2026-12-28 | `pelo-a/b/c` de P-p54apg (capas de la 3 movidas por script, sin generación) | sin cola ni semilla | sin número | APROBADA por la persona el 2026-12-28 sobre `viento.mp4` («lo tenemos») |
| 2026-12-30 | `fondo-7` de P-hrfeqw (Z-Image Turbo a 0,55 sobre un boceto FLUX retocado) | #2399, #2400 y #2401; semillas 9981, 9982 y 9991 | 5,3 con `docs/metodo-notas-imagenes.md`; antes puse 8 y luego 7 con la rúbrica de marca | RECHAZADA (Q-122: rehacer por otro camino). PRESENTADA con las 6 pruebas agotadas (Q-122). La persona ve peor textura que en la plancha: grano y trazo de pintura heredados del boceto FLUX; además, pocas chozas, casa grande con ventanas, llama suelta, media resolución |
| 2026-12-31 | `fondo-9` de P-hrfeqw (piezas solo de texto montadas en la plancha aprobada y tres pasadas a 0,35) | #2402, #2404 y #2405, más `zi9`, `zd9` y `zc9`; semillas 9101-9103 | 7 con `docs/metodo-notas-imagenes.md` (suma 8,3) | SIN ENSEÑAR: suelo de delante más blando que la referencia y chozas de delante algo en fila; se rehace el suelo a 0,5 |
| 2026-12-31 | `fondo-10` de P-hrfeqw (`fondo-9` con el suelo de cerca a 0,5) | `si9`, `sd9` y `sc9`; semillas 9201-9203 | 8,7 con `docs/metodo-notas-imagenes.md` | APROBADA por la persona con un **6** (Q-123, 31-12): se queda así y se mejora al hacer las imágenes del juego. Huellas añadidas en la capa del suelo; ENTREGADA a anime el 31-12 como `tarkor-apertura-fondo`, `-suelo` y `-de-pie`, con permiso de la persona («ya está entregable») |
| 2027-01-01 | `mano-intro` y `corte-mar` de P-71kwem (Z-Image Turbo; la mano montada sobre teclado por script, el mar sobre base propia a 0,55) | #2454 y #2455; semillas 7101 y 7102 | 9 y 9 (comp. · tintas · prohibidos · estilo · técnica: 3 · 2 · 2 · 1,5 · 0,5) | AUTOAPROBADAS: son bocetos y aprueba galivelop-video-generator. Medido: superficie al 35,0 %, pantalla y zona baja de un solo color, tercio izquierdo liso, hueco de 95 px; miradas a 336 px |
| 2027-01-01 | tres poses clave de P-hrfeqw (`tres.py`, colocadas con `coloca.py`; en escena y en grande) | de rodillas, #2441 | 8 de cumplimiento: ropa, cinturón y largos iguales; el pelo y la piel de los hombros cambian algo entre poses | APROBADAS por la persona con un **8,5** (31-12); ENTREGADAS a anime el 01-01 como `tarkor-apertura-clave-*`, quitadas las motas del grito |
| 2027-01-02 | poblado Maktor nuevo de P-hrfeqw (`poblado-1`, maqueta 3D propia y una pasada por ventanas; montado con `terreno_pinta.py` y `remate.py`) y sus capas (`capas.py`) | `lln1b`-`lln4b`, `lln5`, `hor1`-`hor3`, `loc1`, `loc2b`, `cie2` (#2488-#2494 las últimas) | 8 de cumplimiento: los senderos y las huellas de batalla apenas se leen; caídos lisos de cerca | APROBADA por la persona sin número (Q-128, 02-01); SE ENTREGA a anime el 02-01 como `tarkor-apertura-fondo` y capas. Las huellas del niño (en `suelo`), las sombras y las capas son posteriores a esa aprobación |
| 2027-01-02 | pose `alzando` de P-hrfeqw (`alzando.py` final, `coloca.py`; en escena, en grande y su sombra) | `alz3`, #2467 | 8 de cumplimiento: la cabeza se inclina poco, el brazo izquierdo sale casi horizontal y el cuello de pelo es más liso que en grito | APROBADA por la persona sin número (Q-130, 02-01); SE ENTREGA a anime el 02-01 como `tarkor-apertura-clave-alzando*` |
| 2027-01-02 | `aullador-salto-2` y su ojo, de P-ehs9ay (maqueta 3D propia y una pasada de Z-Image Turbo por ventanas; `pinta_salto.py` y `recorta_salto.py`) | `aus4a`-`aus4e`, #2495-#2499; semillas 9211, 9212, 9212, 9212, 9213 | 8 de cumplimiento: patas traseras pequeñas y de garras cortas, un solo ojo a la vista, punta de la cola poco suelta | APROBADA por la persona sin número (Q-133, 02-01), «aunque no estoy muy contento»: se mejorará más adelante; SE ENTREGA a video el 02-01 como `tarkor-grito-aullador-salto-2*` |
| 2027-01-02 | `tormenta-roja` de P-ehs9ay (Z-Image Turbo, solo texto; tono del pasto por script, `tormenta.py`) | `tor1`, #2464; semilla 9102 | 8 de cumplimiento | APROBADA por la persona sin número (Q-133, 02-01), con la misma reserva; SE ENTREGA a video el 02-01 como `tarkor-grito-tormenta-roja` |
