# Método: fluidos sobre una imagen fija (viento, agua, gases)

Para mover un dibujo aprobado sin redibujarlo. Sacado de Gorhorn (P-p54apg, 28-12-2026); ejemplo de viento:
`docs/records/gorhorn/seis/viento.py`. **Probado a medias: solo viento. Agua y gases son el punto de partida, sin ensayar.**

**La fuerza se elige por escena:** poco movimiento puede ser justo lo bueno (Gorhorn en reposo, aprobado así por la
persona, 28-12). No se sube para que se note.

## Primero, la ficha del fluido

Antes de mover nada se fijan cuatro cosas: **de dónde viene**, **con cuánta fuerza** (brisa, viento, ráfaga), **su
densidad** y **qué obstáculos** rodea.

El empuje crece con la densidad, con el cuadrado de la velocidad y con la superficie que la pieza le ofrece; lo frenan su
peso y su rigidez.

| Fluido | Densidad | Cómo se nota | Ritmo de partida |
|---|---|---|---|
| Aire | Baja | Ondas rápidas, ráfagas; lo que no empuja cuelga por su peso | Ciclo de 1-2 s |
| Agua | Alta (unas 800 veces el aire) | Todo pesa menos y flota; ondas lentas, amplias, con inercia; pelo y tela se abren | Ciclo de 3-5 s |
| Gas visible (humo, vapor, niebla) | Casi la del aire | Se mueve el propio fluido: sube si está caliente, se posa si pesa; se enrosca y se deshace | Deriva continua, sin vaivén |

## La regla: no todo se mueve igual

Antes de mover nada, hacer la lista de piezas y decir de cada una dónde está sujeta, cuánto cuelga libre y cuánto viento
coge. Cuanto más grande y plana es una tela, más hace de vela: se mueve mucho más que un mechón.

**Empuje en la punta = largo libre (px) × coge × fuerza** (con viento normal en aire, fuerza = 1).

| Material | Coge | Cómo se mueve |
|---|---|---|
| Tela o cuero grande y plano (faldón, capa, estandarte) | 0,15 | Capa propia; ondea |
| Plumas | 0,05 | Deformación suave |
| Pelo, trenzas | 0,04 | Deformación suave |
| Cordones, flecos cortos | 0,03 | Deformación suave |
| Hierro, hebillas, correas con remaches, piel y cara | 0 | No se mueven |

Los valores de tela, plumas y pelo están probados en una sola imagen; el de cordones, sin probar.

## El camino del viento: cada pieza, su rumbo

El fluido entra por un lado (en Gorhorn, por la izquierda) y rodea lo sólido. Nunca se mueve todo en la misma dirección:

| Dónde está la pieza | Rumbo | Fuerza |
|---|---|---|
| De cara al viento, con el cuerpo detrás | Sube pegada; no atraviesa el cuerpo | Entera, sobre todo hacia arriba |
| Aire libre a sotavento | Se va con el viento, separándose | Entera |
| Resguardada tras cabeza, torso o roca | Revolotea, con vaivén de vuelta | La mitad o menos |

La ráfaga llega antes a lo de la izquierda: el desfase de cada pieza crece con su `x`.

## Tela grande: capa propia y onda

1. Trazar su contorno sobre un recorte ampliado y con más luz, con rejilla de coordenadas.
2. Rellenar lo que hay detrás (fila a fila, mezclando lo de la izquierda y lo de la derecha).
3. La sujeción no se mueve; el empuje crece hacia la punta (`s^1,4`) y una onda baja por la tela (algo más de un
   ciclo), con un desfase de lado a lado.
4. La punta, además, sube un poco (casi la mitad del empuje).
5. Los pliegues cambian de luz con la onda (±30 %): sin esto parece una pegatina que resbala.

## Piezas pequeñas: cada una en su capa

Nunca una deformación amplia sobre la imagen: arrastra la piel de alrededor y una onda que la recorre parece agua
(probado y rechazado por la persona, 28-12).

1. Contorno ceñido a los mechones o plumas, sin piel.
2. Rellenar lo de detrás y quedarse solo con lo que se distingue del relleno.
3. Doblar la capa desde la sujeción hacia la punta (`s^1,6`), sin onda, cada una con su desfase.
4. Comprobar pintando en verde los píxeles que cambian: solo pueden ser las piezas.

## Qué se entrega y qué se comprueba

- Fases sueltas (`pelo-a`, `-b`, `-c`) y una vista previa continua a tamaño completo, nunca reducida ni muy comprimida.
- Fuera de las zonas movidas, los píxeles son los de la imagen aprobada.
- Los efectos de luz, polvo o viento en el aire los pone el vídeo (`galivelop-video-generator`): aquí, solo movimiento.
