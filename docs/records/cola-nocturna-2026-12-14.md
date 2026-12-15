# Cola nocturna del 2026-12-14 (P-gqhy1q fila 74, P-1ksw3b filas 75-76, P-mvhw87)

Fuente: tres peticiones del buzón, leídas con `gvsd show <id>` (ninguna cambia de estado aquí): `P-gqhy1q` (Tarkor,
fila 74), `P-1ksw3b` (Galivelop Marketplace, filas 75 y 76) y `P-mvhw87` (web corporativa `galivelop`, tarea GV-9: OG y
portada de Inicio en la línea de empresa, oscura). Rama `claude/cola-2026-12-14`. Todo en el proyecto `portal` de gimg.

Pedidos en `examples/portal/orders/marca/`, escritos y validados contra el esquema por
`docs/records/bases-cola-portal-2026-12-14.py` (que también pinta las bases y escribe el icono). Un intento por pedido;
los candidatos son pedidos distintos con semilla distinta.

## Tabla

Estado al cerrar (2026-12-14): **toda la cola está generada** (#2054, #2062-#2069) y entregada por gvsd con la aprobación de la persona. La tabla conserva el orden de salida; la columna «Estado» ya es el final.
La columna «orden» es el orden real de salida (`position`, tras `queue move … top`).

| Pieza | Petición | Pedido (clave, perfil) | Semilla | q encolada | Orden | Destino tras el acabado | Estado |
|---|---|---|---|---|---|---|---|
| 74 OG de Tarkor en oro | P-gqhy1q | `marca/74-og-tarkor-oro`, `social` | 7401 | #2054 | 1 | `entregas/tarkor/74-og-tarkor-oro.png` (1200×630) | hecha (q2054 sacó 7; vale el recolor) |
| 76 tarjeta Marketplace, a | P-1ksw3b | `marca/76-tarjeta-marketplace-a`, `portada` | 7601 | #2062 | 2 | `entregas/galivelop-marketplace/76-tarjeta-galivelop-marketplace-a.png` y `-mini` | hecha |
| 76 tarjeta Marketplace, b | P-1ksw3b | `marca/76-tarjeta-marketplace-b`, `portada` | 7602 | #2063 | 3 | `entregas/galivelop-marketplace/76-tarjeta-galivelop-marketplace-b.png` y `-mini` | hecha |
| OG de Inicio, fondo a (anillos) | P-mvhw87 | `marca/gv9-og-inicio-a`, `social` | 7701 | #2064 | 4 | `entregas/galivelop/og-inicio-a.png` (con el monograma) | hecha |
| OG de Inicio, fondo b (red de nodos) | P-mvhw87 | `marca/gv9-og-inicio-b`, `social` | 7702 | #2065 | 5 | `entregas/galivelop/og-inicio-b.png` | hecha |
| Portada de Inicio, a (red neuronal) | P-mvhw87 | `marca/gv9-portada-inicio-a`, `portada` | 7711 | #2066 | 6 | `entregas/galivelop/portada-inicio-a.webp` | hecha |
| Portada de Inicio, b (cubos isométricos) | P-mvhw87 | `marca/gv9-portada-inicio-b`, `portada` | 7712 | #2067 | 7 | `entregas/galivelop/portada-inicio-b.webp` | hecha |
| Portada de Inicio, c (trazado de una marca) | P-mvhw87 | `marca/gv9-portada-inicio-c`, `portada` | 7713 | #2068 | 8 | `entregas/galivelop/portada-inicio-c.webp` | hecha |
| 75 icono GVMK | P-1ksw3b | sin GPU, por código | — | — | — | `entregas/galivelop-marketplace/75-icono-galivelop-marketplace-gvmk.svg` | **hecho** |
| 74 OG en oro, recolor sin GPU | P-gqhy1q | sin GPU, por código | — | — | — | `entregas/tarkor/74-og-tarkor-oro-recolor.png` | **hecho** (candidato) |

Las entradas #2055-#2061 están **canceladas a propósito**: eran las mismas siete con «sky blue» en el prompt, que la
hoja de marca prohíbe (`neverWrite`); se corrigió la palabra y se volvieron a encolar como #2062-#2068. No son fallos.
Ningún pedido falló al encolar.

**Estimación** (la que da `order submit`, sacada del historial, casi todo de Z-Image): 391 s + 2 × 414 s + 2 × 509 s +
3 × 556 s ≈ **65 minutos** las ocho. FLUX a 8 pasos no está medido en este equipo con estos tamaños: puede ser menos.

## Servicio

El encargo era dejar la cola sin arrancar. A las 00:32:24 UTC, un minuto después de encolar la #2054, el servicio ya
estaba en marcha (`gimg serve --port 8737`, pid 1092227, bajo `systemd-inhibit` «cola nocturna de imagenes»): lo
arrancó la sesión principal, no el script ni esta tanda (todas las órdenes de aquí llevan `GIMG_AUTOSTART=0`). Por eso
la #2054 empezó sola y `queue move 2054 top` contestó «no está esperando (running)»: da igual, ya era la primera.

## Decisiones

- **Modelo: `flux2-klein-4b-q8` en las ocho, con `--model` al encolar** (el JSON del pedido no lleva modelo; sin
  `--model` manda el perfil, que es `zimage-turbo-q6`). Lo ordenó la sesión principal a mitad de tarea porque Z-Image
  «no está utilizable (falta Qwen3-4B-Q4_K_M.gguf)». **No lo he podido confirmar, y lo comprobado dice lo contrario:**
  `gimg doctor` da `zimage-turbo-q6` instalado y «Todo en orden»; `~/.local/share/gimg/models/text/Qwen3-4B-Q4_K_M.gguf`
  existe (enlace creado el 8-dic a las 22:07, destino presente, 2 497 281 312 bytes); los fallos `model.not_installed`
  (#2008-#2011) son del 8-dic a las 21:06, anteriores al enlace, y después hay intentos de Z-Image terminados bien
  (hasta #2053); además FLUX usa ese mismo codificador de texto, así que si faltara fallarían los dos. La memoria del
  proyecto dice Z-Image para calidad de marca y FLUX para bocetos («graba pobre»). **Si lo de esta noche sale pobre,
  se repite con Z-Image con los mismos JSON, sin `--model`** (órdenes abajo).
- **Fila 74.** La q1438 está en el proyecto `portal` (`marca/24e-og-tarkor-img2img-50`, `social`, semilla 2491), así
  que el pedido va ahí. Su mar es casi liso, no el grabado q1670, y las cuatro rondas que rehicieron los colmillos
  sobre q1670 no salieron: lo más fiel es partir de la propia q1438. La base
  (`examples/portal/referencias/74-og-tarkor-oro-desde-q1438.png`) es el crudo de q1438 con la cuenta naranja pasada a
  oro #b8862b por código (solo los píxeles naranjas de la caja de la cuenta, conservando su sombreado), y el pedido es
  img2img a **0,35**: lo bastante bajo para que no mueva colmillos ni agua. El recolor determinista, sin pasar por el
  modelo, queda además como candidato sin GPU (`74-og-tarkor-oro-recolor.png`): es idéntico a q1438 salvo la cuenta.
  El pedido lleva la base ya en oro para que el modelo no tenga que cambiar un color (lo que peor hace).
- **Fila 75.** Rejilla y letras de GVADE (62c), como 67, 70 y 71: trazo 12, extremos rectos, una tinta #1a85c8, sin
  fondo. GV en la caja de 60 de alto (idéntica a 67/70) y MK debajo en una de 48, al mismo ancho de 104: «más pequeño»
  se resuelve en altura, no en trazo (el trazo sigue en 12, como pide la fila). `viewBox="10 34 104 116"`. A 32 px
  (`rsvg-convert -h 32`, 29×32) se lee «GV / MK». La fuente del SVG vive en el script de bases; `piloto/` está en
  `.gitignore`, así que la copia que se sube es la de `entregas/galivelop-marketplace/`.
- **Fila 76.** Base `examples/portal/referencias/76-tarjeta-marketplace-colocado-q1670.png`: sobre el mar q1670, a la
  derecha, un muelle sobre postes con tres cajas (dos y una encima, con fleje y sello, sin rótulo), una balanza de dos
  platos vacíos y una baliza con una banda y un banderín #1a85c8; agua clara bajo las formas para que no dejen estela.
  img2img a 0,55, como las tarjetas 63 y 72. Mismo prompt y misma base en a y b; solo cambia la semilla.
- **Web corporativa.** Claves `gv9-…` (por la tarea GV-9) para no chocar con filas futuras del Portal. Los prompts no
  nombran logo, letras ni monograma: el OG deja un claro vacío en el centro y el monograma GV lo pone el acabado, por
  código (copia de `galivelop/public/marca/gv-logo.svg`; difiere del de `Portal-Galivelop`). Dos fondos de OG con
  motivo distinto (anillos tipo sónar; red de nodos) y tres portadas con motivo distinto (red neuronal; retícula de
  cubos; trazado geométrico de una marca), todas con la mitad izquierda tranquila. La semilla 7703 no se usa (el
  encargo pide dos OG).
- **Palabras de la hoja de marca.** «sky blue» fuera (el celeste se nombra «blue #1a85c8», como la 72; el acento de
  empresa, «bright azure #1aa6df»). «exactly» se queda en las dos frases del método («kept exactly as it is»,
  «exactly where they are sketched»), que son las de las tarjetas aprobadas 63 y 72. El resto de avisos del lint al
  encolar son los de siempre de este método (longitud, negaciones, hex fuera de la paleta del Portal, términos vetados
  que solo aparecen negados: «no person», «no boats»).
- **Pasos.** Con `--model` el pedido toma los 8 pasos y cfg 1 del perfil (FLUX se usó antes a 6): inocuo.

## Acabado

Cuando estén generadas (se puede pasar pieza a pieza; `q` admite `2054`, `q2054` o la ruta de un PNG):

```
python3 docs/records/acabado-cola-2026-12-14.py 74-og-tarkor-oro=q2054 \
  76-tarjeta-marketplace-a=q2062 76-tarjeta-marketplace-b=q2063 \
  og-inicio-a=q2064 og-inicio-b=q2065 \
  portada-inicio-a=q2066 portada-inicio-b=q2067 portada-inicio-c=q2068
```

Los números son los de la cola; el intento de cada pedido se confirma con `gimg order show portal <clave> <perfil>`.
El script: OG de Inicio = recorte a 1200×630 + monograma GV de 220 px centrado, PNG sin metadatos bajo 300 KB (si no
cabe en color verdadero baja a paleta de 256, 128, 64 o 32 colores; con menos de 128 deja también un `.jpg`); portada
= WebP 1600×900 bajo 200 KB (calidad de 92 hacia abajo); tarjeta 76 = PNG 1600×900 y `-mini` 720×405; 74 = PNG
1200×630. Sin argumento de q: `75-icono-gvmk` y `74-og-tarkor-oro-recolor` (ya corridos). Probado con intentos viejos
(q2012, q2013, q2024, q1438) en una carpeta aparte: pesos bajo el tope y sin metadatos.

## Qué mirar al revisar

- **74:** la cuenta en oro viejo, mate; ni naranja, ni amarilla, ni brillante. Dos colmillos iguales y nada más; mitad
  izquierda solo agua. Compararla con `74-og-tarkor-oro-recolor.png`: si el modelo ha movido algo, vale el recolor.
- **76:** cajas sin letras, cifras ni etiquetas legibles; la balanza, que no salga reloj ni brújula; banda y banderín
  celestes visibles y ningún otro color; sin estela bajo la baliza ni bajo el muelle; tercio inferior e izquierdo de
  agua tranquila; que el mar siga siendo el grabado q1670 y no un mar nuevo (riesgo de FLUX a 0,55).
- **OG de Inicio:** centro vacío y oscuro (sin logo, letras ni símbolo inventados: el monograma va encima); fondo
  #03090f de borde a borde, sin viñeta gris; solo los dos azules. Tras el acabado, mirar si el PNG cayó a paleta.
- **Portada de Inicio:** mitad izquierda tranquila de verdad (va texto encima); sin personas, texto, glifos ni logos;
  sin morados ni verdes; que no parezca una foto de stock ni un render 3D.
- **En todas:** que FLUX no haya grabado pobre o metido marco. Si pasa, repetir con Z-Image:

```
GIMG_CONFIG_HOME=$HOME/.config/gimg GIMG_DATA_HOME=$HOME/.local/share/gimg GIMG_AUTOSTART=0 \
  gimg order submit portal examples/portal/orders/marca/<nombre>.json
```

## Sin hacer (no era de este encargo)

Entregar o contestar en gvsd, apuntar las filas 74-76 en `docs/marca.md` del Portal, copiar nada a los otros
repositorios y elegir entre candidatos: lo decide la persona.
