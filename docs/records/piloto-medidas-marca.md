# Piloto: qué estadística separa lo aprobado de lo descartado (Portal, 2026-12-10)

Motivo (la persona): casi todo lo generado se ha dado por bueno a ojo y `gimg grade` lo puntúa 5,5-7,1; quizá mide
cosas que no son «cumplir la marca». Piloto con 10 imágenes que ya teníamos (5 finales aprobados y 5 descartes de las
mismas piezas) y 6 nuevas de esta serie, sin etiqueta. Muestra pequeña: señala, no prueba.

| Imagen | NOTA | paleta | lumin. | grabado | pal@5 | pal@15 | YAVG | azul % | simAp |
|---|---|---|---|---|---|---|---|---|---|
| APROB 06-portada-desarrollo | 6,9 | 3,7 | 4,9 | 9,7 | 0,0 | 9,4 | 158 | 60 | 75 |
| APROB 06-portada-diseno | 6,5 | 2,4 | 6,5 | 6,9 | 0,0 | 8,7 | 151 | 71 | 67 |
| APROB 06-portada-publicado | 6,4 | 3,3 | 7,3 | 4,2 | 0,0 | 9,4 | 147 | 83 | 77 |
| APROB 13-cabecera-productos | 5,7 | 3,0 | 7,2 | 0,0 | 0,0 | 8,8 | 121 | 73 | 29 |
| APROB 10-como-funciona | 4,5 | 0,8 | 0,0 | 7,0 | 0,0 | 9,3 | 214 | 9 | 67 |
| DESC portada-diseno q583 | 6,4 | 6,8 | 0,0 | 9,0 | 0,1 | 9,1 | 189 | 34 | 44 |
| DESC portada-diseno q595 | 6,4 | 6,7 | 0,0 | 9,2 | 0,6 | 9,5 | 182 | 44 | 43 |
| DESC portada-publicado q584 | 6,2 | 5,4 | 2,9 | 4,8 | 0,1 | 9,1 | 167 | 60 | 41 |
| DESC portada-publicado q585 | 6,4 | 6,5 | 0,6 | 8,6 | 0,8 | 8,9 | 178 | 41 | 42 |
| DESC cabecera-productos q324 | 5,9 | 5,7 | 0,0 | 8,1 | 0,1 | 8,8 | 192 | 42 | 38 |
| NUEVA mar q1670 | 6,4 | 5,6 | 3,8 | 5,9 | 0,3 | 9,6 | 163 | 61 | 72 |
| NUEVA 65-b q2026 | 6,5 | 3,5 | 7,1 | 4,6 | 0,0 | 9,6 | 148 | 84 | 80 |
| NUEVA 72-b q2029 | 6,2 | 3,5 | 7,6 | 2,7 | 0,1 | 9,5 | 146 | 86 | 80 |
| NUEVA 66-d q2031 | 5,9 | 4,4 | 7,2 | 0,0 | 0,5 | 9,1 | 147 | 73 | 64 |
| NUEVA b2 borrador q2035 | 7,8 | 6,5 | 5,7 | 8,2 | 1,3 | 9,5 | 154 | 74 | 37 |
| NUEVA b2 completo q2042 | 5,7 | 6,2 | 4,6 | 0,0 | 0,2 | 9,3 | 160 | 65 | 51 |

`pal@N` = paleta con tolerancia ΔE2000 N (el medidor usa 10). `azul %` = píxeles con matiz azul y algo de color.
`simAp` = parecido de histograma de color (0-100) a las 5 imágenes más parecidas de los finales aprobados del Portal,
sin contar la propia.

## Lectura

- **La nota total no separa**: aprobadas 4,5-6,9 (media 6,0); descartes 5,9-6,4 (media 6,3).
- **La paleta, tal como se mide (ΔE 10), va al revés**: aprobadas 0,8-3,7, descartes 5,4-6,8. Con ΔE 5 todo da ~0 y con ΔE
  15 todo da ~9: no discrimina a ninguna tolerancia; está midiendo otra cosa.
- **La luminancia sí separa** (aprobadas 4,9-7,3 salvo la crema «como funciona»; descartes 0-2,9): los descartes son
  demasiado claros (maquetas con panel crema, YAVG 167-192).
- **El grabado no separa** (aprobadas 0,0-9,7).
- **`simAp` separa 9 de 10** (aprobadas 67-77 salvo la placa de circuito 29; descartes 38-44). Sale del parecido con lo
  ya aprobado, no de 4 referencias sueltas.
- Los mares de esta serie con mejor nota (b2 7,8) son los **menos** parecidos a lo aprobado (simAp 37-51); 65-b y 72-b,
  que puntuaban 6,2-6,5 y rehicimos, son los **más** parecidos (80).

## Límites

- 5 + 5 imágenes; los descartes son sobre todo maquetas de interfaz (otro tipo de imagen), así que `simAp` puede estar
  separando contenido y no marca. Hay que repetirlo con los 46 aprobados frente a los 86 descartes y con descartes de
  la misma clase (mar con objeto).
- Los descartes se descartaron por motivos distintos (no solo de marca).
- Nada de esto mide colocación, coherencia ni calidad: eso es juicio visual (bloques 1-2 de la propuesta).
