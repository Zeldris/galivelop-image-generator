# Método de transiciones: el mismo personaje en imágenes seguidas

Para cualquier serie en la que un personaje se mueve de una imagen a la siguiente (pasos, caída, giro, gesto). Nace del
31-12 (P-hrfeqw): la persona vio que «entre cada escena uno tiene bota y otro no, y parece que cambia la pierna».
Una imagen suelta se hace con `docs/metodo-personajes.md`; su nota, con `docs/metodo-notas-imagenes.md`.

## Por qué falló

- Cada pose se generó aparte, con el mismo texto y la misma semilla. El modelo no recuerda la imagen anterior: cada
  vez inventa otras vendas, otro cuello, otro cinturón y otras trenzas.
- Cada pose se comparó con la figura aprobada y **ninguna con la anterior**. Sueltas parecían buenas.
- El segundo paso se sacó reflejando las piernas del primero: lo que llevaba la derecha pasó a la izquierda.

## Por qué Gorhorn sentado es un 9 y el niño un 6

Pregunta de la persona (31-12). Comparadas las dos imágenes, a 2688×1536:

| | Gorhorn sentado | El niño |
|---|---|---|
| Tamaño en la imagen | unos 1150×1470 píxeles | 272×720: unas nueve veces menos superficie |
| Cómo se pintó | figura entera desde texto y luego cara, torso y manos de cerca | pequeño, dentro de un paisaje; las poses, con recortes de esa figura |
| Luz | contraluz de sol bajo que dibuja pelo, piel y volumen | penumbra plana, que borra la textura |
| Qué se mueve | nada del cuerpo: pelo, tela y capas | el cuerpo entero, así que cada pose descubre partes que la madre no enseña |

El error fue de orden: se montaron ocho poses sobre una madre de 6. **Una serie nunca es mejor que su madre.** Orden aceptado por la persona,
aún sin probar entero: 1) la madre en grande y de cerca, con nota de la persona, antes de ninguna pose; 2) pocas poses clave, cada una pintada
en grande con la guía medida; 3) entre poses, movimiento por capas y no cuerpos nuevos; 4) reducir al lienzo una sola vez, al final.

## Reglas

1. **Una sola imagen madre.** Toda la serie sale de los píxeles de la figura aprobada, cortada en piezas (cabeza y pelo,
   túnica, cada brazo, cada pierna). Se mueven las piezas; no se vuelve a generar al personaje.
2. **Ficha de continuidad antes de empezar**: qué lleva, de qué color y **en qué lado del personaje** (su izquierda y su
   derecha, no las de la imagen). La de Gorhorn niño, abajo.
3. **No se refleja nada que lleve algo puesto.** Solo se puede reflejar piel desnuda (un brazo, una planta), con el
   tono de luz de su lado, y se apunta. La pieza sigue siendo de su lado: tras el reflejo, el dedo gordo queda hacia dentro.
4. **Lo que la madre no enseña** (una planta, una mano tapada) se trae de otra imagen, igualado de color, y es la misma
   pieza en toda la serie. No aparece de golpe: si en la madre está tapado, sigue tapado hasta que el gesto lo descubra.
5. **Las poses generadas de texto son solo guía de postura.** Nunca van a la serie.
6. **La base se limpia una vez**, antes de cortar: un resto de fondo se ve en cuanto la pieza se mueve.
7. **El mundo también recuerda**: huellas donde pisó, sombra que lo sigue, el mismo fondo y los mismos fuegos. El pie que
   avanza alterna y el que se apoya no resbala.

8. **Primero la acción, después las poses.** Antes de montar nada se escribe qué hace el personaje, en qué orden y
   cuánto aguanta cada momento, y se confirma con la persona. Aquí se dio por hecho un grito con los brazos caídos.
   La de Gorhorn (31-12): cae, se queda mirando al suelo; a los dos segundos alza los brazos de rabia y grita al cielo.

9. **El cuerpo se mide, no se mira.** Un hueso no cambia de largo de una imagen a la siguiente. Antes de enseñar la
   serie se miden brazo, antebrazo y espinilla en todas las poses, quitando la escala de la cámara, contra la primera:
   como mucho un 5 % de diferencia en el largo y un 12 % en el ancho. Lo hace `medidas.py`, que sale con error si algo se
   pasa. El 31-12 los antebrazos de `alzando` y `grito` medían un 50 % más y nadie lo vio en las hojas: lo vio la persona.
10. **Una pierna que se dobla no se acorta**: se dobla la rodilla y se ve en escorzo. Encoger la espinilla (un 7 % y un
   15 % en `cayendo-1` y `cayendo-2`) se nota como una pierna que mengua.
11. **El montaje es guía, no acabado.** Cada recorte girado, estirado y vuelto a pegar pierde textura y deja uniones; a más
   retoques, peor. En cuanto la postura y las medidas están bien, se deja de retocar y un modelo pinta la figura entera
   (idea de la persona, 31-12). **En prueba:** las poses juntas en una sola imagen, para que compartan ropa y pelo (`hoja.py`).
12. **Un parche que no se lee no se enseña.** Media cabeza nueva sobre el pelo viejo dio una frente como una tapa
   («terriblemente mala»). Una cabeza que cambia de postura se toma entera, con su pelo.

## Control antes de enseñarla

La hoja de `docs/records/apertura/continuidad.py` pone toda la serie a la misma escala, aclarada y en fila, con los pies
debajo. La de `escena.py`, la secuencia en su sitio. **Se mira cada imagen con la anterior**, por este orden:

| Zona | Qué se comprueba |
|---|---|
| Pies y piernas | Qué pierna avanza; vendas: mismo alto, color y cruces, en su lado; dedo gordo hacia dentro |
| Dobladillo y túnica | Mismos jirones; la mancha, en el mismo sitio; ningún trozo suelto sobre la pierna |
| Cinturón | Mismo cordón y nudo, en el mismo lado |
| Largo de brazos y piernas | `medidas.py` sin ningún «MAL» |
| Brazos y manos | Dos manos enteras; nada que aparezca o desaparezca sin que el gesto lo explique |
| Cuello, pelo, orejas | Misma piel; mismas trenzas y cuentas; misma oreja iluminada |
| Tamaño y sitio | Solo encoge por la distancia (horizonte 808, pies en 808 + 502·s) |
| Suelo, luz y borde | Huellas, sombra, misma luz; sin halos ni restos del fondo anterior |

Un salto en cualquier fila: la serie no se enseña, tenga la nota que tenga cada imagen. La serie vale lo que su peor salto.

## Ficha de Gorhorn niño, de espaldas (madre: `de-pie`, de #2312)

| Pieza | Cómo es |
|---|---|
| Pierna izquierda | Venda beis de debajo de la rodilla al tobillo, con vuelta arriba y **tira cruzada**; pie descalzo hacia fuera |
| Pierna derecha | Venda beis igual de alta, **lisa**; pie descalzo |
| Cinturón | Cordón fino claro; **nudo pequeño a la derecha** del centro, sin tira colgando |
| Túnica | Pardo gris, sin mangas; **mancha roja en la cadera izquierda**; dobladillo en jirones |
| Cuello | Piel gris parda sobre los dos hombros, con las puntas rotas |
| Pelo | Negro, liso, hasta media espalda; dos trenzas con cuentas claras y dos colgantes en la punta |
| Orejas | La izquierda, larga y roja; la derecha, más corta y oscura |
| Brazos | Desnudos, sin barro; la mano derecha, tapada por la túnica mientras está de pie |

## Herramientas y límites

`docs/records/apertura/muneco.py` corta la madre y monta las ocho poses. Límites conocidos:

- Sirve si la cámara no cambia y el cuerpo sigue de espaldas. Un giro o un perfil necesitan otra madre, aprobada aparte.
- **La cabeza atrás, de espaldas**, no se lee solo con bajar el cráneo y las puntas de las orejas: sigue viéndose la nuca
  y parece que mira al frente (la persona, 31-12). Tiene que verse la coronilla, con el pelo cayendo desde ella, y la frente asomando arriba. Salió a la primera con
  una base tosca a mano sobre la propia pose (frente, cráneo y mechones en su sitio) y una pasada a 0,62 de esa zona;
  tomar solo la parte alta y dejar el pelo viejo (`cabeza.py`) **no vale**: rechazado por la persona el 31-12 (regla 12).
- **Pasada de cerca sobre una pose ya montada:** a 0,35 une bien, pero repinta pelo, trenzas y cuello. Como mucho 0,2, y
  solo se toma la unión.
- **Un brazo alzado no sale girando el brazo caído**: se ve recortado. Se genera la figura entera con los brazos en alto
  y se toman solo los brazos, que son piel desnuda, con el tono del suyo; el hombro sube con ellos. El mismo brazo, con
  el codo doblado, sirve para la pose anterior (`alzado` en `muneco.py`).
- La tela se pliega, no cuelga de nuevo. Viento o arrugas nuevas serían una pasada suave (0,22) sobre el montaje, que
  **no está probada en esta serie** y tendría que pasar otra vez el control.

## Prueba: las poses juntas en una sola imagen (31-12-2026, `hoja.py`, Z-Image, semilla 8001)

- **Funciona para la identidad:** de rodillas y brazos en alto, pintados a la vez sobre el montaje medido, salen con la misma
  piel, túnica, mancha, cuello de pelo y pies, y con textura nueva en vez de recorte borroso. A 0,5 y a 0,65 casi igual.
- **Falla el grito:** al ver una nariz en la guía, el modelo lo pinta de frente (cara, pecho y nudo delante) con los pies de
  espaldas, y con cara de viejo. La guía de una figura de espaldas no lleva ningún rasgo de la cara: solo pelo que cae.
- No mide la calidad final: cada figura ocupa un tercio de la imagen.
- **Aspecto del niño aprobado por la persona (31-12):** el de las dos primeras poses de `hoj1`/`hoj2`. Las guías siguientes
  salen de q2430, no de los recortes viejos.
- **Una postura no se amplía entera para hacer otra:** de rodillas el torso se ve más corto; llevada a la figura de pie por
  la altura, los brazos salían un 13 % largos. El cuerpo es el medido; del aprobado pasan pelo, cuello, cinturón y mancha.
- **Grito de espaldas, `gri1` (q2436): la cabeza atrás ya se lee, pero la imagen se descarta.** Un jirón oscuro de la guía bajo
  la túnica acabó en una tira colgando entre las piernas. Regla fija con el niño: la túnica le tapa del todo las piernas al
  arrodillarse, sin huecos ni jirones debajo, en la guía y en el texto; se mira esa zona ampliada antes de enseñar nada.
- **Nunca una pasada sobre otra (31-12, `dep1` y `dep2`).** Cada img2img sobre el resultado de otro endurece los detalles: los
  hilos finos del bajo de `mad1` son ya ramas gruesas en `dep2`, aunque iba a 0,28. La base es la primera imagen limpia; de
  las otras entra solo la zona que hace falta (`acaba.py`), y ahí se acaba. Una pasada buena por figura, con la guía ya bien.
- **El codo también se mide, no solo el brazo entero.** En `gri2` el brazo entero medía lo de de pie (+3 %), pero el antebrazo
  +31 % y el brazo -19 %. Se arregla moviendo el codo sobre la imagen (`codo` de `acaba.py`): quedan +4 % y 0 %, sin repintar.
  Las articulaciones se marcan a ojo sobre la imagen ampliada; el hombro queda bajo el cuello de pelo y es aproximado.
- **Antes de pintar, la guía se mide y se limpia:** en la de rodillas (`rodillas.py`) el antebrazo sobraba un 11 % y había
  restos oscuros bajo la túnica. Corregirlo ahí no cuesta calidad; después, sí.
- **De rodillas en grande, `rod1` (q2440): descartada.** A 0,42 y con «hide» y «real fur» en el texto, la túnica salió de pelo y se
  abrió por abajo aunque la guía la llevaba cerrada. El material se dice sin duda («tanned leather, hairless; fur only on the
  collar»), la fuerza baja a 0,32 y el bajo se pone después desde `grito` (`acabada`), que ya está comprobado.
- **Las tres poses en grande (31-12, `tres.py`; pendientes del visto bueno).** `rod2` (q2441, fuerza 0,32) sale de cuero y cerrada; la espalda
  salía demasiado nueva y lleva el desgaste del cuero de `de pie` (solo su luz fina, no su color). El cinturón es el mismo en
  las tres: una vuelta con nudo; en el grito el nudo queda bajo el pelo. De rodillas: brazo -5 %, antebrazo +6 %, marcado a ojo.
- **Aprobadas por la persona (31-12) con un 8,5: «menudo salto de calidad»** (`nino-en-grande-2.png`; el niño por recortes tenía un 6).
  Pide valorar lo mismo para el fondo: cielo y tierra solos, y edificios y detalles pintados aparte en grande y montados.
- **Vale también para los fondos (prueba del 31-12):** una choza pintada sola en 1344×768 y reducida al mismo tamaño que la del fondo (unos 200 px) gana detalle claro.
  **El diseño de esa choza no vale**: era inventado, no el del juego (la persona, 31-12). Sirve solo como prueba del método.
  Su tamaño sale de la perspectiva: con el horizonte en y=808 y la base en y=B, una choza de 2,8 m mide (B-808)×3,09 px; el tejado siempre pasa del horizonte.

Investigación de partida: `docs/records/investigacion-editar-sin-perder.md`.
