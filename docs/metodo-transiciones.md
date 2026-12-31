# Método de transiciones: el mismo personaje en imágenes seguidas

Para cualquier serie en la que un personaje se mueve de una imagen a la siguiente (pasos, caída, giro, gesto). Nace del
31-12 (P-hrfeqw): la persona vio que «entre cada escena uno tiene bota y otro no, y parece que cambia la pierna».
Una imagen suelta se hace con `docs/metodo-personajes.md`; su nota, con `docs/metodo-notas-imagenes.md`.

## Por qué falló

- Cada pose se generó aparte, con el mismo texto y la misma semilla. El modelo no recuerda la imagen anterior: cada
  vez inventa otras vendas, otro cuello, otro cinturón y otras trenzas.
- Cada pose se comparó con la figura aprobada y **ninguna con la anterior**. Sueltas parecían buenas.
- El segundo paso se sacó reflejando las piernas del primero: lo que llevaba la derecha pasó a la izquierda.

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

## Control antes de enseñarla

La hoja de `docs/records/apertura/continuidad.py` pone toda la serie a la misma escala, aclarada y en fila, con los pies
debajo. La de `escena.py`, la secuencia en su sitio. **Se mira cada imagen con la anterior**, por este orden:

| Zona | Qué se comprueba |
|---|---|
| Pies y piernas | Qué pierna avanza; vendas: mismo alto, color y cruces, en su lado; dedo gordo hacia dentro |
| Dobladillo y túnica | Mismos jirones; la mancha, en el mismo sitio; ningún trozo suelto sobre la pierna |
| Cinturón | Mismo cordón y nudo, en el mismo lado |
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
  se toma solo la parte alta y el resto del pelo sigue siendo el suyo (`cabeza.py`).
- **Pasada de cerca sobre una pose ya montada:** a 0,35 une bien, pero repinta pelo, trenzas y cuello. Como mucho 0,2, y
  solo se toma la unión.
- **Un brazo alzado no sale girando el brazo caído**: se ve recortado. Se genera la figura entera con los brazos en alto
  y se toman solo los brazos, que son piel desnuda, con el tono del suyo; el hombro sube con ellos. El mismo brazo, con
  el codo doblado, sirve para la pose anterior (`alzado` en `muneco.py`).
- La tela se pliega, no cuelga de nuevo. Viento o arrugas nuevas serían una pasada suave (0,22) sobre el montaje, que
  **no está probada en esta serie** y tendría que pasar otra vez el control.
