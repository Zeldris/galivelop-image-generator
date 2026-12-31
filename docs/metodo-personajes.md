# Método: un personaje de fantasía en su escena

Receta sacada de Gorhorn (P-dm34gg, 25 y 26-12-2026), para repetir el mismo orco en otras posturas y acciones, y para
hacer otros orcos de las llanuras. Todo nace de GVIG: las imágenes de Tarkor o de ChatGPT solo sirven para mirar y
comparar.

- **Textos, semillas y fuerzas:** `docs/records/gorhorn/pedidos.json`.
- **Scripts de montaje:** `docs/records/gorhorn/`. Son los de esta escena, con sus coordenadas y rutas a
  `~/.cache/gvt/gorhorn/`: se leen como ejemplo, no se lanzan tal cual.
- **Bases del orco:** `examples/tarkor/entrega/referencias/gorhorn/`, en este equipo y fuera de git. GVIG las puede usar
  como `initImage`. Las originales, en `~/.local/share/gvig/projects/tarkor/orders/video/`.

## Qué está probado y qué no

| Parte | Estado |
|---|---|
| Figura entera desde texto y zonas rehechas de cerca | Probado: 8/10 de la persona (`gorhorn-t9-final.png`) |
| Paisaje propio desde una maqueta 3D | Probado: «la calidad ya es buena» se dijo de la escena anterior; esta cuenca entró en la escena entregada |
| Cambiar el entorno sin recortar la figura | Hecho en la escena de P-dm34gg (`gorhorn-t43-final.png`): entregada con un 7-8/10 de la persona |
| El mismo orco en otra postura y escena | Hecho: sentado (9/10 de la persona) y encendiendo la hoguera (no vale: menos corpulento y más simio); solo mirando a la izquierda |
| Otros orcos de las llanuras | Sin probar |

## Los pasos

### 1. Entender el encargo antes de generar

**Paso 0, siempre, también en una prueba rápida: buscar en el juego la imagen de lo que se va a pintar** (edificio, objeto, criatura,
ropa, lugar). Si la hay, se usa. Si no la hay, se pregunta a la persona cómo lo quiere. No se copia igual: el diseño es el del juego y el
realismo y el detalle tienen que superarlo (la persona, 31-12). Nunca se inventa: la choza `cho1` (31-12)
salió bien pintada y no era del juego. Un edificio con una estructura concreta no
sale fiel desde solo texto (`cho2`): primero su maqueta 3D propia (`choza3d.py`, 40 s) y se pinta encima (`choza_i2i.py`). `turno.sh` no pinta sin `<clave>.ref`, con la ruta de esa imagen o «persona: …».

Elegir una zona que exista en el mundo del cliente, con su ficha y su cielo, y confirmarla con la persona: la primera
hoguera salió en un cauce inventado y se notó. Mirar las imágenes del cliente del lugar (mapa, banner) y de cada objeto, solo lectura. Describir a la persona el lugar,
dónde está el personaje y qué se ve detrás, y esperar su confirmación. La Hondonada se rehízo varias veces por no
hacerlo: es una cuenca enorme con cuevas en la pared, no un valle.

### 2. La figura, desde texto

- Z-Image, perfil `panorama`, 8 pasos. El texto empieza como un fotograma de cine («Live-action film still… 35mm…
  practical creature make-up»). Con «render 3D» o «pintura» salió peor.
- Escribir la palabra «orc» y describir el cuerpo por partes. Evitar comparaciones con objetos: «wine bottle» dibujó una
  botella.
- La luz se decide aquí: a contraluz, con polvo dorado y luz rebotada del suelo. **Todo lo demás tendrá que obedecerla.**
- De esta fase se elige el cuerpo y la postura, no la cara ni los objetos.

### 3. Las zonas, de cerca

Recortar una zona pequeña (336×192 para la cara, 700×400 para el torso), ampliarla a 1344×768 y rehacerla con img2img y
un texto que hable **solo de esa zona**. Se devuelve a la escena ampliada a 2688×1536, con el borde muy difuminado y el
tono igualado.

| Zona | Fuerza |
|---|---|
| Cara | 0,6 |
| Torso | 0,5 |
| Boca y colmillo | 0,38 |
| Escena entera, para fundir | 0,25 |

### 4. El paisaje, desde una maqueta propia

1. Blender: volúmenes sencillos con la cámara de la escena (`maqueta.py`).
2. img2img sobre la maqueta a 0,66: da el material y respeta la forma.
3. Pasadas de detalle sobre recortes: 0,5 para la pared y las cuevas; **0,38 si hay que conservar la escala** (a 0,5 se
   pierden las piedras y las cuevas pequeñas).
4. La escala la dan muchas piedras pequeñas que menguan con la distancia y las cuevas a varias alturas.

### 5. Los objetos

Hacha, tótem y similares se hacen aparte, mirando antes la imagen del objeto en Tarkor. Al entrar en la escena se
oscurecen hasta la luz de la figura: un objeto con su propia luz delata el montaje.

**Añadir un objeto a una imagen ya aprobada** (hacha y tótem de `gorhorn-reposo-1.png`, aprobada por la persona el 27-12):

1. **Maqueta 3D propia** del objeto (`hacha66.py`, medio minuto en Blender): fija silueta, inclinación y tamaño, que es lo que el
   texto no acierta. Se coloca en la imagen con su sombra (`pon66.py`).
2. **img2img a 0,38 del trozo a tamaño real** (perfil `lateral`, 704x1344): pone hierro, madera y cuero. Repara lo roto y cambia
   las tallas: la rotura y las mellas se cortan después a mano (`une67.py`) y el tótem se repone.
3. **Segunda pasada a 0,27**, que une los cortes con la materia; a 0,36 borra las mellas.
4. **Volver a la imagen aprobada solo con los objetos** (`monta69.py`): pared y figura originales, sombra calculada sobre el lienzo
   entero, mismo grano.
5. **Asiento:** pasada del suelo a 0,30 y de ella solo la tierra junto a las bases (`monta70.py`). Sin esto, flotan.

Para que un arma se lea como **rota**: silueta reconocible entera y un trozo que falta, con borde dentado y mellas.

### 6. La unión: manda la figura aprobada

- **No se recorta la figura.** Su imagen es la base y se cambia lo que hay alrededor. Ninguna unión recorre su contorno.
- El fondo se adapta a ella: mismo cielo, mismo tono de tierra, bruma que crece con la distancia, grano y desenfoque.
- Las uniones se cierran con pasadas de cerca a 0,3-0,42 **con la figura dentro del recorte**, para que el modelo
  resuelva el contacto con una sola luz. Después se devuelven los píxeles aprobados de la figura, salvo en los contactos.

- El recorte de una pasada **no corta objetos por la mitad**: con media hacha dentro, el modelo la convirtió en una mano
  peluda. Si no cabe entera, se repone después desde la base.
- De cada pasada se aprovecha solo lo suyo (la cuenca de una; el hacha, el mango y las manos de otra), con una máscara
  propia. A 0,42 la pasada de la cuenca unió pared, suelo, losa y pierna; a 0,3 el hierro perdió el canto recortado y la
  mano agarró el mango (`funde42.py`).

La escena t36 falló aquí: cielo, suelo, hacha y fondo se cambiaron por separado, cada uno con su luz, y la persona vio
«el corta y pega» aunque cada pieza era buena.

### 7. Comprobar antes de enseñar

La nota y la comparación con la referencia: `docs/metodo-notas-imagenes.md`.

- Comparar con la imagen aprobada en primeros planos: pelo, manos, pies y bordes.
- Medir la luz y el detalle de la figura, del fondo y del suelo (`mide.py`).
- Mirar la escena en pequeño: si algo se ve pegado, se arregla antes de enseñarla.

La escena t43 siguió este orden: `escena40.py` (base y cuenca), `ini41.py` (tótem y recortes), `funde42.py` (tres pasadas)
y `une43.py` (hierro de cerca a 0,45, limpieza y comprobación del orco: solo cambia el 0,01 % de sus píxeles lejos de los
contactos). Con otra sesión usando la memoria, `insiste.sh` reencarga lo que falle.

## El mismo orco en otra postura

### Llevarlo a otra escena (hoguera en la Tundra Negra Refleja, 27-12)

**`gorhorn-hoguera-tundra.png`, rechazada por la persona (27-12): ni la calidad ni los colores de la del 9/10.** Medido a tamaño
real (`mide57.py`): la pasada de unión repintó pelo, pieles, collar y torso, con un tercio menos de detalle fino en pecho y
collar; saturación del pecho, de 0,38 a 0,68 (todo naranja). Dos errores: reponer solo la cara y comparar en
gris y en reducido, donde no se ven ni el color ni el detalle.

1. **Escena desde texto** (#2256): postura, luz y una zona real de Tarkor; se elige la que coincida con la referencia en
   tamaño y giro. De cerca, lo que no coincide (#2257), y pasada entera a 0,25 (#2258): da fondo, piernas, brazo y
   **bordes de pelo y pieles**, no la figura.
2. **Encima, píxeles originales de la referencia en toda la mitad de arriba**, a 2688 (`cuerpo58.py`). En pieles y pelo de
   atrás la máscara se encoge y el borde suelto lo pone la pasada: sin silueta recortada ni halo.
3. **Luz por relieve, no por tinte** (`luz59.py`): normales sacadas de la silueta y del propio relieve; el fuego se suma
   solo donde mira hacia él y cae con la distancia; el resto, penumbra fría. Se conservan los colores originales. El borde
   claro que ya traía la referencia pasa a ser la luz del fuego: elegir la escena para que coincida ese lado.
4. **Lo que viene de la escena** (brazo, piernas) se rehace de cerca a tamaño real: recorte de 1344x768 de la imagen de 2688 ya
   montada, img2img a 0,38 (#2259), y vuelve **debajo** del cuerpo original (`monta61.py`). De esa generación solo se toman
   brazo y piernas: el torso, el pelo y el collar los cambia. Lo que invente (hebillas, adornos) se tapa con la escena.
5. **Una sola gama de piel**: torso, brazos y piernas con saturación parecida (0,3-0,4); luces altas con hombro suave, nunca
   cortadas; el borde encendido, más bajo que la llama.
6. **Comparar a tamaño real, en color** (`mide61.py`), además de en gris: detalle fino, saturación y tono por zonas. Ninguna
   pasada después de poner los píxeles de la referencia.
7. **Contorno exacto de la cabeza** (`cabeza63.py`): sigue pelo, frente, nariz y barba, y el color del borde se toma de dentro. Con
   una máscara a grandes rasgos quedan trozos del paisaje viejo en el pelo, la oreja y el colmillo. Detrás se borra la
   cabeza que traía la pasada.
8. **El fondo, también a tamaño real** (2688): cielo rehecho sin ampliar (`cielo64.py`), suelo y horizonte por recortes de
   1344x768. Un fondo ampliado al doble se ve de peor calidad que la figura.
9. **Una sola luz y una sola curva para figura y fondo** (`monta65.py`): penumbra fría donde no llega el fuego, los mismos negros,
   el mismo grano y la luz del fuego también en el hielo.

**Resultado:** `gorhorn-hoguera-tundra-2.png` (comparación: `compara-hoguera-2.png`) y, con los pasos 7 a 9,
`gorhorn-hoguera-avance-3.png`: **7/10 de la persona (27-12), prueba lograda y cerrada.** El paso 8 quedó a medias: el cielo está
rehecho; el suelo y el horizonte siguen ampliados.

| Zona | Detalle fino: 9/10 → hoguera | Saturación: 9/10 → hoguera |
|---|---|---|
| Cara | 0,138 → 0,138 | 0,38 → 0,36 |
| Pecho | 0,156 → 0,161 | 0,38 → 0,31 |
| Piernas y pieles | 0,232 → 0,228 | 0,35 → 0,36 |

**Límite:** la cara y el torso conservan el giro y la expresión de la referencia. Para otra postura de la cabeza hace falta otra
referencia de la misma calidad; esta vía no la da.

### Ensayos anteriores (la hoguera v49, rechazada: perdía corpulencia y cara)

**Primer ensayo (26-12, sentado, #2244, semilla 8001, solo texto con el mismo bloque de identidad):** `p1-sentado-q2244.png`.

- **Se mantiene:** calidad de foto, luz, piel, complexión, pelo, pieles de los hombros, faldón, manos y pies.
- **No se mantiene:** la cara. Colmillos mucho más grandes, nariz y mandíbula distintas, sin la cicatriz de la mejilla; el
  collar y las vendas de las piernas cambian, y la hebilla sale con trazos que parecen letras.
- **Lo que dijo la persona (26-12): «9/10 casi 10», y le gusta más que el entregado.** Es más joven y se acerca más a los
  veinte años de Gorhorn; el otro parecía un orco adulto. Único defecto: colmillos demasiado largos. **Esta es desde ahora
  la cara de referencia**, no `cara-q2156.png`.
- **Lección:** un ensayo se juzga contra la ficha del personaje (edad, carácter) además de contra la imagen anterior.
- **Colmillos y hebilla:** `colmillos44.py` escala los colmillos sobre su raíz en la propia imagen, tapa el hueco con la roca
  y la barba de al lado, y alisa la hebilla; después, una pasada de cerca (`gorhorn-p2-boca-a` a 0,32 y `-b` a 0,45), de la que
  solo se toma la boca. La fuerza baja no acorta un colmillo por sí sola: el tamaño va ya cambiado en la imagen inicial.
  Resultado, `gorhorn-p1-colmillos.png` (`une45.py`): a 0,32 la cara aguanta; a 0,45 ya es otra.

**Segunda prueba, otra escena (26-12, encendiendo una hoguera al anochecer, #2247-2249, mismo bloque de identidad):** en las
tres se mantienen complexión, piel, pelo, pieles, collar, faldón y vendas; la cara sale mayor y los colmillos, hacia abajo o
sueltos. La misma semilla (8001) da la cara más parecida. 

**Receta para llevar a Gorhorn a otra escena** (resultado, `gorhorn-hoguera-v49.png`):

**No vale todavía: la persona ve que perdió corpulencia y recuperó el aspecto de simio (26-12), y la comparación a igual
tamaño de cabeza lo confirma.** Medido a ojo: antebrazo un 35-40 % más fino, hombros un 20 % más estrechos, cintura
mucho menor. Cara: el paso 5 cambió los rasgos (frente más baja por el pelo rizado, ceja corrida, más distancia de nariz
a boca). Postura: encorvado, sin cuello y con la cabeza baja. Para la próxima: torso erguido, cuello visible y cámara
baja; partir también del cuerpo de la referencia, no solo de la cabeza; girar poco la cabeza; y tras la pasada de unión,
volver a poner los rasgos de la referencia. Comparar siempre cuerpo y cara a la misma escala y en gris antes de enseñar.

1. Tres escenas solo con texto, con el bloque de identidad y «two short thick ivory tusks»; una con la semilla 8001.
2. `cara46.py`: cabeza entera de `gorhorn-p1-colmillos.png` (pelo incluido), girada hacia donde mira y con el color de la
   luz nueva. Solo la cara, sin el pelo, no encaja si la referencia está de perfil y la escena de frente.
3. Pasada de cerca a 0,42 (a 0,52 ya es otra persona); de ella se usan pelo, hombros y luz.
4. `funde47.py` y `limpia48.py`: encima, rasgos y colmillos de la referencia igualados a la luz de la pasada.
5. Pasada de unión a 0,25 con cabeza y hombros (`une49.py`): quita el corta y pega, pero cambia los rasgos.

Coste: ocho generaciones, cerca de una hora. **Límite:** solo hay referencia de tres cuartos mirando a la izquierda (girando
la cabeza sirve también hacia abajo). De frente, de espaldas o hacia la derecha está sin probar.

1. Usar el bloque de identidad de `pedidos.json` (encargo 2154) sin cambiar una palabra; cambiar solo la postura, la
   acción y el lugar. Mantener la misma luz.
2. Elegir por la postura y el cuerpo.
3. Rehacer la cara de cerca con el texto del encargo 2156 y comparar con `cara-q2156.png`: ceño, nariz, colmillos,
   cicatriz y trenzas.
4. Si la cara no es la misma: poner la cara aprobada en su sitio cuando el ángulo coincida y fundirla a 0,3-0,4. Si el
   ángulo es otro, hace falta un LoRA del personaje entrenado con imágenes propias aprobadas (`galivelop-evaluator`,
   P-tkp2qw).
5. Seguir con los pasos 4 a 7.

## Otros orcos de las llanuras

- **Se mantiene:** el inicio de cine, la luz, el barro seco agrietado, la piel pardo rojiza, los colmillos, las orejas y
  los materiales (cuero, plumas, piel de animal, hueso).
- **Cambia:** edad, complexión, cara, pelo, cicatrices, oficio y objetos.
- **Solo de Gorhorn:** la punta de hielo del colmillo, el hacha rota y el tótem.

## Poses de espaldas (31-12, P-hrfeqw)

**Para imágenes seguidas manda `docs/metodo-transiciones.md`:** generar cada pose de texto, como se cuenta aquí, cambia la
ropa de una a otra. Lo de esta sección vale para una pose suelta o como guía de postura.

- **Contar solo lo que se ve por detrás:** coronilla, espalda, talones, plantas. Nombrar el grito, la cara o las rodillas
  gira la figura hacia la cámara, aunque el texto diga «strictly from behind» (`grit` #2414, `cayt` #2415).
- **Huellas:** el relieve (solo la luz) de las de una imagen propia aprobada, en su mismo sitio. Dibujadas quedan como
  manchas, y pedidas al modelo de cerca, como costras levantadas.
- **Recorte:** contra un cielo liso basta la distancia de color; contra tierra del color de la piel, silueta a mano.
- **Pedir la postura física, no la acción:** «sus piernas ceden» dio otro paso (`cayt2` #2418).
- **Montar una serie** (`docs/records/apertura/montap.py`): media y contraste de cada pose igualados a la aprobada, y
  escala y altura de los pies desde el horizonte (`y = 808 + 502·s`), para que alejarse no parezca flotar.
