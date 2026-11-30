# Troubleshooting de las hojas de los repos (Tarkor)

Lo que el generador no saca bien tras dos o tres intentos se apunta aquí y se **rediseña con algo que sí sale** (regla de
la persona, 2026-11-12). Ronda de interfaz de Tarkor del 2026-11-15 (#986-1125), juzgada por el agente (delegado).

**Causa común:** el preámbulo de materiales y «warm raking light, deep cool shadows» se cuela en texturas, bandas y
placas: madera donde se pide hierro, haces de luz horneados, perspectiva. Conviene un preámbulo reducido para los
perfiles `textura`, `banda` y `tira`.

**Al reescribir (2026-11-15):** las negaciones de la columna «Rediseño» son la idea, no el texto: la regla P3 de
`docs/marcas/tarkor/hoja.md` las prohíbe (se cuelan: «no stars» pintó una estrella), así que los pedidos describen en
positivo lo que sí debe salir. Hover y pulsado de e13 se derivan del botón base; sus pedidos se borraron.

| Problema | Intentos | Rediseño |
|---|---|---|
| 02 tablón, 03 madera de fondo y 07 tablón de defensa: haces de luz y sombra azul horneados, desconchones dorados; no repiten | q986-q991, q1000-q1002 | Sin la frase de luz rasante: «flat diffuse light, no cast shadows, no gold» |
| 04 camino de polvo: salen tablones con polvo rojo | q992-q994 | Sin preámbulo: «packed dry earth ground, fine red dust, no planks, no wood» |
| 05 banda de hierro: sale madera con un parche de piedra | q995-q997 | Solo «dark forged iron plate», sin madera ni piedra; el filete dorado, por CSS |
| 09 separador con estrella: barra gruesa de hierro y madera | q1006-q1007 | Generar solo el remate de cuatro puntas (cuadrado, croma); el filete que se desvanece, por CSS (`.gold-hairline`) |
| 11 pestaña reputación: un anillo, idéntico a la categoría accesorio | q1043-q1045 | Corona de laurel en oro (o dos eslabones), sin «ring» |
| 12 barra de hambre: sale un hueso, choca con la categoría hueso | q1048-q1049 | «a roasted drumstick, thick round meat on a short bone, not a bare bone» |
| 13 fase fin: un «60» grabado; silueta rara con aro de pinchos | q1060-q1061 | Pergamino enrollado con cinta, «blank, no numbers», aro liso de hierro |
| 15 categoría alimento: los panes llevan «%» grabado | q1072-q1073 | Hogaza redonda con tres cortes, «blank surface, no symbols» |
| 15 categoría piel: sale un animal de pie | q1094-q1095 | Piel extendida vista desde arriba, «no head, no standing animal» |
| 16 medallón: haz de luz sobre el croma, piedra morada, aro cobrizo | q1100-q1101 | «flat even light, no light beam», aro #b8862b, piedra gris parda |
| e13 botón, hover y pulsado: bandeja en perspectiva o placa manchada; el pulsado no se lee hundido | q1118-q1123 | Una sola placa ortográfica, plana y lisa; hover y pulsado derivados por brillo (CSS o `gimg export`) |
| e17 tooltip: discos ovalados de madera en perspectiva | q1124-q1125 | Placa de hierro rectangular ortográfica, esquinas rectas; o resolverlo con CSS y el filete dorado |

**Familias (observaciones):** habilidades y fase elección son la misma gema; fase ocupado y estado en curso, la misma
rosa: vale si no conviven en pantalla. Los cuatro estados solo se distinguen por una gema diminuta (ámbar y rojo casi
iguales): reforzar el color por CSS. Pestañas pedidas: 12, no 13.

## Encargo UX-41 (2026-11-16, pedidos `examples/tarkor/orders/ux41/`, sin encolar)

Rediseños al escribir los pedidos, antes de generar (elegido por el agente, delegado):

| Problema | Intentos | Rediseño |
|---|---|---|
| 11 pestaña reputación: anillo (q1043-q1045); el rediseño a laurel, sin probar, es otro círculo abierto a 16-24 px | q1043-q1045 | Balanza: poste, astil recto y dos platillos (`ux41/14-pestana-reputacion`) |
| 13 fase fin: «60» grabado y silueta rara; el rediseño a pergamino choca con mapa y leyendas | q1060-q1061 | Puerta cerrada en arco, de tablones con dos herrajes (`ux41/15-fase-fin`) |
| 11 pestaña mapa: «rolled parchment» da un pergamino, igual que leyendas | q1032 | «flat unfolded map sheet» con pliegues, ruta a trazos y una X; sin «parchment» ni «scroll» |
| 15 alimento: hogaza con «%» grabado | q1072-q1073 | La categoría nueva `comida` es una cuña de queso con agujeros; el muslo queda para `hud-hambre` |
| 17 estados: solo cambiaba una gema diminuta | q1103-q1109 | Tres siluetas: triángulo con exclamación, aspa sobre sello rojo, marca de verificación sobre sello musgo |
| 08 esquina: brazos de madera finos, filo verdoso al recortar | q1005 | Toda de oro, brazos de un quinto de su largo, contorno de bronce grueso; `gimg brand matte --grow 4` |
| e07 barras: fondo de madera y piedra que hubo que recortar | q660, q662 | Bloque reducido y croma; las bajas se piden a un cuarto del alto y se reducen en vertical a 900×16 |

## Juicio del 2026-11-17 (cola #1137-1246)

Tarkor (instalador y UX-41):
- **ux41/07 enciclopedia:** el libro descrito con materiales sale suelto, sin medallón. Rediseño: medallón primero en la frase; el libro, emblema plano de oro montado en las tablas.
- **ux41/08 mapa:** el pliegue central lo lee como libro abierto a 24 px. Rediseño: hoja plana sin pliegue, borde rasgado, cuatro trazos gruesos y X grande.
- **ux41/12 dado:** con 3 semillas no cuenta puntos (P7) y mete madera. Rediseño: cubo de oro liso con caras en blanco; los puntos 1-2-3, por SVG.
- **ux41/03 hecho:** «stamped into a round seal» deforma el aro; «laid over a round seal» (error) sí funcionó.
- **ux41/06 medicinal:** la receta de categorías da un mortero de bulto que desborda; si se rehace, emblema plano montado.
- **Iconos fuera del aro:** «kept inside the rim» acierta uno de cada tres en flechas y rayos.
- **i3 portada:** con camino, puerta y estandartes el cinturón desaparece; describir primero el cinturón ancho (frase de i6) y la empalizada como silueta lejana.
- **i4 riel:** el bloque común de materiales gana a «hierro». Rediseño sin ese bloque: chapa continua `#171310` con rejilla grabada.
- **SVG de medallones:** el trazado del medallón entero sale posterizado (motas de oro en la madera, cerco verde del croma); para vector limpio, trazar solo el motivo.

Portal y GVE:
- **«deep teal #16827c» junto al cerúleo** sale azul petróleo, igual que el mar (og de Developer). Rediseño: el vivo `#0e9a93` con nombre de verde.
- **«capsule… vial of a spirit level»** en cuadrado da cápsula vertical (termómetro) las tres veces. Rediseño: figura apaisada descrita de izquierda a derecha.
- **«dark olive green #6b7509»** sobre croma magenta sale verde botella: igualar al hondo al vectorizar.
- **Cantidades vagas** («a few lines») dan 6-7 filas; aros «a lo largo» de una curva la deshacen. Mejor posiciones que cantidades.
- **Grabados sobre papel traen marco y margen** pese a «no border»: se recorta. Los de mar a sangre, no.
- **Regla de mareas:** 2 de 8 intentos con garabatos como cifras; mirarla siempre de cerca.
- **Iconos que ocupan poco cuadro** se emborronan a 28 px: recortar al motivo antes de trazar.
- **«off-white #fbfcfd» sale crema** en fondos y tarjetas, como el 12 del Portal.
- **31e portada de workflow (q1421-1424), quinta ronda:** con Z-Image los cuatro salen pintura casi fotográfica, no grabado; boyas esféricas en perspectiva baja en vez de discos vistos desde arriba; la cuerda sale por los dos bordes pese a «nothing touches the edges». Rediseño: composición con FLUX (cenital, discos, cadena dentro) y grabado con Z-Image img2img sobre ella; o dibujar la cadena por código y pedir solo el mar. El visto en la boya azul sí sale bien las cuatro veces.
- **23c icono de Tarkor (q1417), trazo a SVG (2026-11-17):** `brand trace --matte` rellena el hueco del colmillo (el croma encerrado por el trazo no toca el borde y queda como tinta). Lo que sale: sin `--matte`, `--palette '#E0703A,#10B550' --ink-only --paper '#10B550'` (el croma como papel) y `currentColor` cambiado al naranja.
- **31e rediseño → 31f (2026-11-17):** composición con FLUX (`marca/31f-portada-workflow-flux`, q1425-1428: diagrama plano cenital, cinco discos, márgenes de agua) y, sobre el mejor, grabado con Z-Image img2img a fuerza 0,5 y 0,6 (prompts de `fable`).
  Prompt de la etapa 2 (Z-Image img2img): «Antique steel engraving of a nautical chart, flat printed sheet seen straight on. Strict top-down plan view of open sea, exactly the layout of the source image: same positions, same sizes, same diagonal. Two-ink print on off-white paper #fbfcfd: cerulean blue #0072a8 in tints and shades, plus fine ink-grey line art. The sea is drawn with dense parallel engraved wave lines, fine hatching and stipple, in cerulean, calmer and sparser in the lower third. One diagonal chain of flat round buoys drawn in plan, as flat discs seen from directly above: off-white circles with a crisp engraved outline and light concentric hatching, no side view, no spherical shading. One thin engraved rope joins them, beginning at the first buoy and ending at the last. Open water surrounds the chain on every side. The last buoy, lower right, is larger, a flat disc filled solid cobalt blue #3D6FD9, with a bold off-white check mark on its face. Flat graphic print, uniform line weight, visible engraving texture. Not a photograph, not a painting, no perspective, no horizon, no depth, no cast shadows, no reflections, no foam. No text, no letters, no numbers, no compass rose, no boats, no people, no border, no frame.» Si el cobalto vira a cerúleo, quitar «Two-ink».
- **24c og de Tarkor (q1414) → 24d (2026-11-17):** Z-Image sacó un colmillo grande con grieta y raíz de cuerno hueco, otro pequeño colgado y la mitad izquierda invadida. Rediseño como 31f: composición con FLUX (`marca/24d-og-tarkor-flux`, q1429-1432: dos colmillos paralelos, bases redondeadas abajo a la derecha, izquierda vacía) y grabado con Z-Image img2img a 0,5 y 0,6.
  Prompt de la etapa 2: «Antique steel engraving of a calm sea, flat printed sheet seen straight on. Exactly the layout of the source image: same positions, same sizes, same curves, same empty areas. Two-ink print on off-white paper #fbfcfd: cerulean blue #0072a8 in tints and shades, plus fine ink-grey #13212b line art. The calm sea fills the whole image edge to edge and is drawn with dense parallel engraved wave lines, fine hatching and stipple, in cerulean, darker and deeper towards the left. The whole left half of the image is only quiet engraved water: even parallel wave lines, no object, no ripple, no foam, nothing else. In the right third, two matching ivory tusks float side by side on the water, the same size and the same gentle curve, drawn in off-white with a crisp engraved ink-grey outline and light hatching along the curve for roundness. Each tusk narrows evenly to a point; its thick end is solid, closed and smoothly rounded, with no hole, no opening, no hollow, no rim. The ivory is plain and smooth, with no cracks and no carving. A thin ink-grey cord is wound around both thick ends, tying the two tusks together, with one single small round bead filled solid burnt orange #E0703A. Around the pair, a few soft concentric ripples drawn as fine engraved off-white lines, wide flattened ovals that fade out well before the middle of the image. Open water surrounds the pair on every side; nothing touches the edges. Flat graphic print, crisp lines of several weights, visible engraving texture, intricate but calm. Not a photograph, not a painting, no horizon, no sky, no cast shadows, no reflections, no glow, no gradient. No third tusk, no small fang, no horn, no skull, no animal, no person, no boats, no text, no letters, no numbers, no compass rose, no border, no frame.» Si la cuenta vira a cerúleo, quitar «Two-ink».
- **Resultado de FLUX + img2img (31g q1433, 24e q1438; 2026-11-18):** la composición se conserva entera (posiciones, tamaños, izquierda limpia) y Z-Image corrige formas (visto en 31g a 0,5; colmillos de marfil en 24e), pero sobre un mar FLUX plano no añade grabado: el agua queda casi lisa a 0,5 y 0,6. Si se pide la textura de las placas 24: componer FLUX ya con líneas de olas paralelas densas, o una tercera pasada img2img solo de textura.

**Cola de la noche (17-18-11), juicio con hojas `gimg sheet`:**

Portal, GVE e instalador:
- **Figura apaisada en cuadrado:** describirla de izquierda a derecha (así salió el nivel de burbuja del 25e).
- **«three rows» da cuatro** (25b): se aprueba quitando la cuarta fila al recortar; en el pedido, posiciones y no número.
- **«plateau» no da meseta:** salen colinas; pedir la forma («flat-topped table mountain with sheer sides»).
- **El nombre del color manda sobre el hex** (og de Developer): elegir el nombre que dé el tono, el hex no lo corrige.
- **i3 portada aprobada (q1338)** con la ruta de la lección anterior (cinturón primero, empalizada lejana).
- **i4 riel rechazado tras dos rondas:** sin el bloque de materiales sigue saliendo rejilla de madera. Rediseño: chapa
  lisa `#171310` generada y la rejilla por CSS (no se pide a la imagen).
- Rediseños propuestos aparte: 25e trazado a SVG a mano si el vectorizado mancha; i3 alternativo con pared de troncos
  y franja recta.

ux41 (iconos de Tarkor):
- **«60 percent» se pinta como el signo «%»:** las categorías se piden sin porcentajes («fills most of the medallion»).
- **Motivo primero y emblema plano** funciona: los aprobados describen el motivo antes que el medallón.
- **«blank gold cube» sale cajón:** el dado va por SVG (cubo y puntos dibujados).
- **Balanza, L de la esquina:** la balanza no sale simétrica y la L no sale; la esquina, por código (CSS).
- **Motivos largos en diagonal se salen del aro:** pedirlos rectos o más cortos.
- **Piel, trampa y metal salen de bulto** (3D): emblema plano, silueta recortada, sin sombras.
- **La llave sale invertida** (paletón arriba): describir «bit at the bottom».
- **Perfil `tira`:** sale en perspectiva una de cada tres; repetir y escoger la frontal.
- **Perfil `og`:** usar `raw.png`, no el recorte.
- **Gema azul y favicon (21, 22):** a `pendiente/` hasta que la persona decida el símbolo.
- Rediseños propuestos: cuerda, piedra, otro, libro, instrumento, joya, fibra y reputación sin «percent» y con el motivo
  primero; dado por SVG; esquina por código; gema azul según la decisión del símbolo.

- **2026-11-29, iconos 23 de la familia con acento verde:** client-catcher (esmeralda `#159a5c`) salió en verde sobre croma verde `#00ff00` (q1527-q1529, sin recorte posible). Regla: acento verde → croma magenta `#ff00ff`, como 23b-icono-gve. Cambiados client-catcher y worlds; client-catcher reencolado (1577-1579) y la tanda de worlds 1562 cancelada y reencolada (1580-1582).

- **2026-11-29, iconos 23 de watch y worlds:** el catalejo de «tres tramos que se estrechan» sale como una escalera, y
  la isla de «tres curvas de nivel» sale rellena y con halo (q1555-1557, q1580-1582). Rediseño 23b: un solo tubo
  cónico con dos líneas que lo dividen y ocular; dos curvas con hueco ancho y punto, sin relleno ni halo dicho en
  positivo. Los acentos verdes en los og (Developer, client-catcher) tiran a verde bosque en img2img: el prompt
  nombra el tono con una comparación («laguna», «joya») y «never forest green».
- **2026-11-29, og de watch con catalejo:** el catalejo sobre el mar sale como un tubo de grosor uniforme flotando,
  con el naranja solo en los aros y reflejos debajo (24r q1695 7,5; 24t q1758-1760 7-7,5). Rediseño 24u: otro objeto
  de vigilancia que el modelo dibuja bien sobre el agua, sin catalejo (encargo a Fable). El reflejo bajo los objetos
  que flotan (boya de client-catcher en 24r, 24s y 24t) persiste con cualquier prompt; el barco de developer pasó con
  un reflejo muy tenue (q1756, 9).
- **2026-11-29, icono de watch (catalejo):** tres rondas sin 9 (23b q1594 8; 23c mejor q1745 8,5; 23d mejor q1761
  8,5, con buscador y sombreado). El catalejo plano oscila entre cono, megáfono y botella. Si el faro de la og 24u
  sale bien, el icono pasa también a faro (23e); si no, se presenta q1761 a la persona.
- **2026-11-29, icono de worlds:** sin «globe» desaparece la cuadrícula (23d q1764-1766, 7,5), pero el óvalo interior
  sale siempre relleno y suelto del anillo: ojo de gato. Rediseño 23e: el meridiano como un solo arco de trazo (media
  elipse) o una barra recta que toque el anillo arriba y abajo, que el modelo sí dibuja como línea.

- **2026-11-29, icono watch 23e:** el pedido pidió silueta rellena («flat solid icon») y la serie de iconos es de línea; un pedido de icono copia siempre el registro de `23-icono-forge.json`. Se rehace en 23f.
- **2026-11-29, icono de worlds (aro + arco + punto):** 23e q1776-1777 (7): el arco no toca el aro y con el punto se lee como una cara que guiña. Cuatro rondas (23b-23e) sin pasar de 7,5 con isla, globo y aro: se cambia el motivo a una cordillera de dos picos en contorno con banderín (23f), sin círculos ni puntos.
- **2026-11-29, portada 38 y og 39 de models (atlas abierto en el mar):** cuatro intentos sin 8,5 (q1701 6, q1704 6,5,
  38b q1905 7, 39b q1906 7,5). Sin img2img el atlas sale enorme y el mar pintado; con img2img 0,65 sobre el mar q1670
  el mar sale grabado, pero el modelo añade un segundo libro, pinta las páginas de azul, clava el banderín en el libro
  y baja el atlas a la mitad inferior. Un libro sobre el agua no lo compone bien: rediseño 38c/39c sin libro (encargo a
  Fable), con prompt de 120-200 palabras (los de 38/39 tenían unas 600).
- **2026-11-29, posición en img2img sobre el mar liso:** con el mar q1670 de partida, el modelo coloca el motivo donde
  quiere aunque el prompt pida «upper right quarter» (models 38c, 38d, 39c, 39d, 7-7,5: fila centrada, desnivelada,
  tamaños cambiados). Prueba 38e/39e: se pintan antes los tres círculos en su sitio sobre la referencia (`ffmpeg -vf
  geq` con `hypot`, `referencias/38e-…` y `39e-…`) y se genera a 0,6 para que el modelo los convierta en boyas.
  **Funciona:** 38e q1913 sacó 9 con la fila justo donde estaban los círculos. Se usa en las piezas siguientes (script en `docs/records/coloca-formas.py`; formas: círculo, elipse y rectángulo con su color).
- **Tarjeta runtime, esclusa (44, 44b; 2026-11-29):** dos rondas (5 y 7,5): cielo y horizonte, luego muros de lado a lado
  que hacen de horizonte y el ámbar en la boya equivocada. Se cambia el motivo por el de la og 50b (tres boyas iguales
  con cabo, la de la derecha en ámbar), con las formas pintadas antes en la referencia (44c, `coloca-formas.py`).
- **Tarjeta 46b y og 52b de worlds, esfera armilar (2026-11-30):** q1917 y q1920 (7): sale un globo de mesa con peana o un
  ojo con aros, y el islote suave parece el lomo de una ballena. Se cambia al motivo del icono aprobado: islote de dos
  picos con banderín verde, pintado con triángulos (`coloca-formas.py`, forma `v`) en 46c y 52c.
- **Portada 55 de Tarkor, colmillos (2026-11-30):** q1921 (6,5): un tercer colmillo suelto abajo, raíces anudadas y la
  cuenta roja. 55b: fuerza 0,5 (más fiel a las formas), «exactamente dos colmillos» y cuenta naranja mate.
- **Portada 55 de Tarkor, colmillo en la espuma (2026-11-30):** q1950 (6) repite el colmillo grande abajo a fuerza 0,5:
  el modelo convierte la espuma blanca del tercio inferior en marfil. 55c: colmillos pintados más grandes (el motivo
  ya ocupa su sitio) y el prompt llama espuma a esas líneas. Si vuelve a salir, cambiar de base a un mar sin espuma.
- **Portada 56 de toVeriAI, manómetro (2026-11-30):** q1922 (8) y q1953 (7,5): un dial redondo de cara se lee siempre como
  reloj de bolsillo (corona, anillo de marcas), aunque el prompt lo prohíba. 56c: medio dial (inclinómetro) pintado con
  la forma `h` nueva de `coloca-formas.py`.
- **Faros y boyas altas, estela (2026-11-30):** 06-a9 q1842 y a9b q1954 (8): bajo una forma alta el modelo dibuja una estela
  oscura aunque el prompt diga «no reflection». a9c: roca ancha pintada bajo la torre, para que debajo no haya agua.
- **Portada 56 de toVeriAI, medio dial (2026-11-30):** q1959 (7,5): el medio dial también sale con corona y anillo. Se
  deja el dial: 56d es un nivel de burbuja (barra off-white con vial y burbuja verde), pintado con formas.
- **Espuma del tercio inferior (2026-11-30):** la espuma blanca de abajo del mar q1670 se convierte en objetos (colmillo
  en la 55, segundo barco en la 06 publicado q1960). Base nueva `referencias/mar-sin-espuma-q1670.png`: la banda
  y 360-630 volteada sobre y 630-900 (ffmpeg). La usan 56d y 06-portada-publicado-a9c.
- **Sombra bajo el barco (2026-11-30):** q1962 (8,5), ya sin espuma abajo, deja una sombra oscura bajo el casco. a9d:
  elipse de agua clara (150,190,215) pintada bajo el casco, como la roca bajo el faro.
- **Icono 07d, compás (2026-11-30):** q1857 (7,5) tras q-anterior (6,5): el modelo dibuja las patas con doble contorno y
  añade travesaño. 07d-b: el icono entero pintado con formas (`coloca-formas.py` sobre `referencias/blanco-768.png`)
  e img2img a 0,35 solo para darle el trazo.
- **Cabecera 13, islas (2026-11-30):** q1869 (7): con «band of fine hatching along its shore» las islas salen con trazos
  hacia fuera y parecen escarabajos. 13-b: islas lisas de papel con costa fina y anillos de contorno, nada que salga.
- **Marco 17 y formulario 19 (2026-11-30):** el marco sigue saliendo con esquinas en diagonal (q1872) y la 19 con sombra
  bajo el barco (q1875). Se dibujan antes: el marco con `drawbox` de ffmpeg (`referencias/17-marco-retrato-b-colocado.png`)
  y el barco de la 19 con `coloca-formas.py` sobre el mar sin espuma, con agua clara bajo el casco.
- **og 24 y cabecera 13 (2026-11-30):** el disco de la og del Portal sale con una aguja vertical (q1881), los colmillos
  de Tarkor se funden en una media luna (q1884) y las islas de la 13 siguen con halo oscuro tras tres rondas (q1968).
  Se pintan antes con `coloca-formas.py`: disco con rosa sin aguja, colmillos «( )» pintados sobre la imagen traspuesta
  (`transpose=1`, el arco `t` queda vertical) e islas con costa fina y anillos claros sobre crema.
- **og 24 de Tarkor, colmillos (2026-11-30):** cuatro rondas (q1884, q1972, q1974, q1977) sin pasar de 8: de pie salen
  tocones, tumbados salen con bocas de tubo o uno de pie. Se deja la entregada (q1438, aprobada por la persona); no
  se reintenta sin otra idea de forma.
- **Cabecera 13, islas (2026-11-30):** pintadas en plano salen limpias, pero el img2img no rellena la carta de isobatas
  ni a 0,86 (q1973, q1976, q1979: 8). Se queda la entregada (q500); otra idea sería pintar también las isobatas.
- **Cielo del og de Tarkor (UX-41 23-a9, q1839):** al pedir el centro vacío «para el logo», el modelo pinta el emblema y la palabra TARKOR. Se queda q1325; si se rehace, el prompt no nombra el logo ni el nombre (solo «a calm empty patch of sky in the centre»).
- **Categorías UX-41 17 metal, piedra y piel (`-c`, 2026-11-30):** el lingote sale como bandeja (q1641), la roca facetada a medias de oro (q1647) y la piel estirada como un toro entero (q1650: nombrar «hide» trae al animal). Tras 2-3 intentos se cambia el motivo: metal por un yunque, piedra por un ladrillo o sillar, piel por un rollo de cuero atado; sin entregar ninguna mientras tanto.
- **og Evaluator 34 (q1981, 2026-11-30):** «seen from slightly above» trae franja de cielo aunque el prompt diga «no horizon, no sky», y las boyas salen a la misma altura. Rediseño 34-og-gve-b: vista cenital con el agua hasta el borde de arriba y la inclinación dicha dos veces.
