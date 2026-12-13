# FC en detalle (banco de comprobación de reglas de marca)

Pedido de la persona del 2026-12-10. **Borrador:** lo marcado «(abierta)» es de la persona.

## Por qué

`gimg grade` mide el parecido estadístico con 4 referencias (paleta, luminancia, saturación, grabado) y no mide
«cumplir la marca». Piloto (`docs/records/piloto-medidas-marca.md` y la tanda completa del 2026-12-10): con 56
aprobadas y 84 descartes del Portal, la nota total separa peor que el azar (0,37; 0,5 = azar) y ninguna estadística
global pasa de 0,61. Los conjuntos mezclan tipos de pieza (iconos, fondos crema, portadas), y los descartes no son
malos: los dejó fuera el filtro anterior. Lo que cuenta como «cumple» (la persona): calidad, requisitos de
posición, nada incoherente y respeto a la marca (≥ 80 %).

## Qué es

Un banco de pruebas para imágenes, como el de la interfaz (`tests/test_ui_browser.py`):

1. **Primitivas** (`gimg/check/`): funciones pequeñas que miden una cosa, en Python estándar con ffmpeg para leer
   (D6): zona libre, caja de la masa que no es fondo, contar elementos separados, línea de horizonte, recorte
   seguro (2,3:1 en la cabecera de Tarkor), formato/alfa/tamaño, proporción de color por familia de la paleta,
   contraste mínimo, parecido a una referencia. Texto dentro de la imagen: sin OCR es poco fiable (abierta).
2. **Reglas** por marca y tipo de pieza (en la hoja de marca, `acceptance`): `id`, tipo de pieza, primitiva y
   parámetros o pregunta visual, y `dura` (si falla no se aprueba) o `blanda` (suma).
3. **Ejecutor** `gimg check <imagen> [--rules …]`: informe por regla (cumple/no, valor medido, motivo) y una
   **imagen de evidencia** con las regiones y cajas medidas. No hay un número opaco: la nota es el % de reglas
   cumplidas, y con una dura fallida no hay nota.
4. **Conjunto de pruebas por regla** (`tests/golden/<regla>/{si,no}/`): 10-15 imágenes que marca la persona; una regla
   entra solo si su comprobador coincide con las marcas (como «un test nuevo tiene que fallar sin su arreglo»).
5. **Reglas visuales** (objeto bien formado, «parece un catalejo»): ninguna medida las ve. En el producto, medibles,
   modelo local de imágenes (abierta) o cola de revisión humana con hoja de contacto y lista de preguntas; un agente
   solo ayuda a marcar en el desarrollo (el producto no lleva agentes ni cuotas; la persona lo confirma, abierta).
6. **Regresión**: pasar `piloto/` entero con las reglas y ver qué cambia; los descartes que cumplan todo son
   candidatos a final y la persona los decide mirando una hoja.

## Primer corte

Cinco primitivas (zona libre, caja del objeto, horizonte, recorte seguro, proporción de color), el ejecutor con
informe y evidencia, y las reglas de una pieza, la portada del Portal con objeto, con su conjunto de pruebas. Después,
las demás piezas y Tarkor.

## Pasos

| Paso | Qué | Comprobación |
|---|---|---|
| FC.1 | Primitivas y su conjunto de pruebas | `tests/test_check_*.py`: cada primitiva falla sin su arreglo y coincide con las marcas |
| FC.2 | Ejecutor `gimg check` con informe y evidencia; esquema de `acceptance` | CLI = informe; el esquema valida los ejemplos |
| FC.3 | Reglas de la portada del Portal con objeto + conjunto de pruebas marcado por la persona | acuerdo con la persona ≥ el umbral que ella fije |
| FC.4 | Pasar `piloto/` (Portal y Tarkor) y proponer descartes a final | hoja de contacto para la persona. **Cerrado sin hoja** (2026-12-13): `docs/records/fc4-pasada-piloto.md` |
| FC.5 | Enganchar al worker (informe en cada intento) y a la regla de autoaprobación | decisión de la persona. **Aplazado** (2026-12-13) hasta tener reglas duras medibles |

## Orden de trabajo (la persona, 2026-12-10)

Primero cerrar el Portal con un resultado decente y publicable; después FC.1-FC.3; luego una ronda sobre todo lo ya
generado, Portal y Tarkor, reconstruyendo o valorando con las reglas nuevas: entra tal cual, entra un descarte o hay
que generar otra.
