# Editar una imagen generada sin que pierda calidad (31-12-2026)

Pedida por la persona para P-hrfeqw. Leído: la guía de FLUX.2 sobre postura y la ficha de klein 4B. **El resto sale de resúmenes
de búsqueda**, sin abrir cada artículo. Nada de esto está probado aquí salvo donde se dice.

## Por qué se degrada

- Cada vuelta de imagen a modelo y de modelo a imagen pierde algo, aunque no se cambie nada (REED-VAE, arXiv 2504.18989).
- Al encadenar ediciones el personaje además se va desviando. Lo práctico: **volver siempre al original limpio** y hacer
  todos los cambios de una vez, no editar lo ya editado.
- El modelo repinta también lo que no se le pidió. Conservar de verdad una zona es devolver sus píxeles originales.

## Formas de resolverlo

| Caso | Forma | Aquí |
|---|---|---|
| Cambiar una zona pequeña | Recortarla, ampliarla al tamaño del modelo, repintarla y devolver solo esa zona con borde difuminado | Es como se hizo Gorhorn |
| Que la unión no se vea | Fuerza distinta por píxel: alta en el centro y suave hacia el borde (Differential Diffusion, arXiv 2306.00950) | sd-cli tiene `--mask`; gvig no lo usa |
| **Misma persona, otra postura** | Modelo de edición por referencias: una imagen da personaje y ropa, otra la postura. Pinta de cero, sin emborronar | FLUX.2 klein 4B, instalado y Apache 2.0. `kle1` no corrió: el perfil de esta máquina admite una sola referencia |
| Fijar solo la postura | ControlNet de postura o profundidad para Z-Image | Existe; en stable-diffusion.cpp un usuario lo cargó con un parche a mano (issue 1074) |
| Dar textura sin mover nada | Ampliar por trozos con fuerza baja, mejor con ControlNet Tile | Sin ControlNet: pasada de 0,2-0,35 |
| Muchas imágenes del mismo personaje | LoRA del personaje, entrenada con 20-60 imágenes suyas ya buenas | Se pide a galivelop-evaluator; después de tener la madre |

De la guía de FLUX.2: imagen 1, persona y ropa; imagen 2, postura; decir «Match the exact pose from image 2» y «Use the person
and clothing from image 1». Van mejor las posturas sencillas con brazos y piernas a la vista. Avisa de que no copia la estructura
al píxel, así que las medidas se comprueban después. No dice que valga para klein en concreto.

Fuentes: docs.bfl.ai/guides/usecases_editing_controlnets · huggingface.co/black-forest-labs/FLUX.2-klein-4B ·
arxiv.org/abs/2504.18989 · arxiv.org/abs/2306.00950 · github.com/leejet/stable-diffusion.cpp/issues/1074 ·
huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
