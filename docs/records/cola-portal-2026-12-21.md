# Cola del 2026-12-21 (P-g9ab36: Galivelop Share Dealer, filas 77 y 78)

Fuente: la petición `P-g9ab36` del buzón (Portal, filas 77-78 de su `docs/marca.md`), aceptada por la persona. Todo en
el proyecto `portal` de gimg. Pedidos en `examples/portal/orders/marca/`, escritos y validados contra el esquema por
`docs/records/bases-cola-portal-2026-12-21.py`, que también pinta las dos bases. Un intento por pedido; los
candidatos son pedidos distintos con semilla distinta.

## Tabla

**Estado (2026-12-21 09:04 UTC): encolados #2114-#2118 desde la carpeta principal, únicos en la cola y en este orden, con el servicio parado (cola sin arrancar)**. Antes de eso, no estaban encolados (ver «Por qué
no está encolada»). Las columnas «q» y «orden» se rellenan al encolar; el orden pedido es el de la tabla.

| Pieza | Petición | Pedido (clave, perfil) | Semilla | q encolada | Orden | Destino tras el acabado | Estado |
|---|---|---|---|---|---|---|---|
| 77 portada Share Dealer, a | P-g9ab36 | `marca/77-portada-shared-dealer-a`, `portada` | 7701 | #2114 | 1 | `entregas/galivelop-shared-dealer/77-portada-shared-dealer-a.png` (1600×900) y `-mini` (720×405) | encolada |
| 77 portada Share Dealer, b | P-g9ab36 | `marca/77-portada-shared-dealer-b`, `portada` | 7702 | #2115 | 2 | `…/77-portada-shared-dealer-b.png` y `-mini` | encolada |
| 77 portada Share Dealer, c | P-g9ab36 | `marca/77-portada-shared-dealer-c`, `portada` | 7703 | #2116 | 3 | `…/77-portada-shared-dealer-c.png` y `-mini` | encolada |
| 78 OG Share Dealer, a | P-g9ab36 | `marca/78-og-shared-dealer-a`, `social` | 7801 | #2117 | 4 | `entregas/galivelop-shared-dealer/78-og-shared-dealer-a.png` (1200×630) | encolada |
| 78 OG Share Dealer, b | P-g9ab36 | `marca/78-og-shared-dealer-b`, `social` | 7802 | #2118 | 5 | `…/78-og-shared-dealer-b.png` | encolada |

Destino final en el Portal (lo copia el Portal con el candidato elegido, no este repo):
`src/img/galivelop-shared-dealer/77-portada-shared-dealer.png` y `tools/og/fuentes/galivelop-shared-dealer/og-base.png`.

## Por qué no está encolada

El proyecto `portal` de gimg tiene su raíz en la carpeta principal del repo
(`~/.config/gimg/projects.json`: `…/galivelop-image-generator/examples/portal`), no en el worktree donde se escribió
esto. `order submit` contestó en los cinco «la imagen de partida (initImage) referencias/7x-…-colocado-q1670.png no
existe en el proyecto» y no encoló nada (comprobado: la cola no tiene nada esperando; los 200 trabajos de la lista
están hechos, cancelados o fallidos, y no hay servicio en marcha). No se copiaron las bases a la carpeta principal:
quedarían sin seguimiento allí y la fusión de esta rama las rechazaría. **Se encola después de fusionar la rama**,
desde la carpeta principal, con las bases ya en `examples/portal/referencias/`:

```
for n in 77-portada-shared-dealer-a 77-portada-shared-dealer-b 77-portada-shared-dealer-c \
         78-og-shared-dealer-a 78-og-shared-dealer-b; do
  GIMG_CONFIG_HOME=$HOME/.config/gimg GIMG_DATA_HOME=$HOME/.local/share/gimg GIMG_AUTOSTART=0 \
    python3 -m gimg order submit portal examples/portal/orders/marca/$n.json
done
```

Sin `--model`: manda el perfil, `zimage-turbo-q6`. Con la cola vacía, como está hoy, salen ya en ese orden; si hay
algo esperando, `gimg queue move <id> top` del último (78 b) al primero (77 a) y comprobar `position` con
`gimg queue list --json`. Ni `gimg queue resume` ni `gimg serve` desde un sandbox (arranca un servicio sin GPU).
Estimación orientativa, por las de la cola del 12-14 con Z-Image a estos tamaños: unos 7 min por pedido `social` u
`portada`, 35-40 min las cinco; la cifra buena la da `order submit`.

## Decisiones

- **Modelo: Z-Image (`zimage-turbo-q6`, el del perfil).** Es pieza de calidad sin texto dentro, y la tarjeta
  aprobada de la que sale (q2024) es de Z-Image (su registro carga `z_image_turbo-Q6_K.gguf`). FLUX queda para
  bocetos; Qwen no toca (no es fotorrealismo).
- **Base: las formas de la tarjeta, no los píxeles de la q2024.** La q2024 es el intento de
  `marca/72-tarjeta-shared-dealer` (`portada`, semilla 7201), img2img a 0,55 sobre
  `72-tarjeta-shared-dealer-colocado-q1670.png`, pintada por `dealer` en `bases-cola-portal-2026-12-08.py`. Se
  reutiliza esa composición (mismo faro, mismo muelle, mismas boyas, misma frase de prompt) repintándola sobre el mar
  q1670 limpio, y no la imagen q2024 como base, por tres razones: (1) en la q2024 el modelo descolgó la botella de
  un segundo cabo hacia abajo (y ≈ 590-650 de 900) y ató una boya al muelle; la petición pide el cabo entre las dos
  boyas y la botella pasando de una a otra, y el tercio inferior (y > 600) solo de agua; (2) la portada pide la
  escena «más grande», y ampliar la q2024 es ampliar un grabado ya hecho (trama más gruesa que la del mar q1670 de las
  demás portadas); (3) regrabar a 0,55 sobre un grabado ya pasado por el modelo baja el techo («la base manda»,
  `lecciones-nota-portal.md`). La idea no cambia: solo la escala.
- **Fila 77, base** `examples/portal/referencias/77-portada-shared-dealer-colocado-q1670.png`: la escena de la 72
  un 15 % mayor (transformación −240, −20, 1,15), faro a la derecha (hasta x ≈ 1577), boyas en x ≈ 680 y 1048 con el
  cabo entre las dos y la botella encima del cabo, un 30 % mayor que en la tarjeta (en la 72 hubo que pedir un
  candidato b para que se leyera). Nada pintado por debajo de y = 608 ni a la izquierda de x = 484: tercio inferior
  y casi tercio izquierdo de agua. Mismo prompt y misma base en a, b y c; solo cambia la semilla.
- **Fila 78, base** `examples/portal/referencias/78-og-shared-dealer-colocado-q1670.png` (1200×630, mar q1670
  recortado como en los OG 66 y 69): faro y muelle a la derecha a 1,1, **una** boya a su izquierda y la botella al
  lado de la boya, un 50 % mayor que en la tarjeta para que aguante la miniatura. Sin cabo ni segunda boya: a tamaño
  de miniatura el cabo no se ve y la segunda boya invadiría el tercio izquierdo. Nada pintado a la izquierda de
  x = 411 (el tercio acaba en 400). Dos candidatos, misma base.
- **Fuerza 0,55** en los cinco, como las tarjetas 63, 72 y 76.
- **Acento.** `#4391d7` plano en el banderín y en una sola banda del faro, pintado ya en la base; el prompt lo
  nombra «blue #4391d7» (la hoja de marca veta «sky blue») y lo acota: «on the tower band and the pennant only».
  «A rayas» se resuelve con esa única banda, que es el tope que pone la petición.
- **Palabras de la hoja de marca.** «exactly» se queda en las dos frases del método («kept exactly as it is»,
  «exactly where they are sketched»), las de las tarjetas aprobadas 63, 72 y 76: el lint avisará de ella al encolar.
  Los demás avisos esperables son los de siempre del método (longitud, negaciones, hex fuera de la paleta del Portal,
  términos vetados que solo aparecen negados: «no person», «no boat»). El script de bases falla si un prompt lleva
  «sky blue» o «transparent».

## Acabado

Cuando estén generadas (`q` admite `2120`, `q2120` o la ruta de un PNG; pieza a pieza si hace falta):

```
python3 docs/records/acabado-cola-2026-12-21.py 77-portada-shared-dealer-a=q… 77-portada-shared-dealer-b=q… \
  77-portada-shared-dealer-c=q… 78-og-shared-dealer-a=q… 78-og-shared-dealer-b=q…
```

Portada = PNG 1600×900 y `-mini` 720×405 (como la fila 76); OG = PNG 1200×630. Color verdadero, sin metadatos (solo
IHDR, IDAT, IEND); el script comprueba medidas y trozos del PNG. Probado con la q2024 en una carpeta aparte, fuera del
repo: 1600×900 (2 630 KB), 720×405 (592 KB) y 1200×630 (1 460 KB), los tres sin metadatos. La petición no pone tope
de peso; si el Portal lo pide, se añade la escalera de paleta del acabado del 12-14.

## Qué mirar al revisar

- **77:** tercio inferior solo agua tranquila (va el título): ni botella descolgada, ni reflejos, ni estela bajo el
  muelle. Dos boyas y solo dos, unidas por un cabo; la botella entre las dos y que se lea como botella con papel
  dentro, sin letras en el papel. Que el cabo no acabe atado al muelle (lo hizo la q2024).
- **78:** tercio izquierdo solo agua; faro, boya y botella reconocibles reducidos a unos 300 px de ancho; una boya y
  una botella, nada más.
- **En las dos:** celeste solo en el banderín y en una banda del faro, plano, sin degradado; sin haz de luz ni
  brillo; sin cielo, horizonte ni marco; que el mar siga siendo el grabado q1670 y no un mar nuevo; que el faro sea
  el de la tarjeta y el icono (torre lisa, linterna pequeña, tejado en punta), no otro faro.
- Repetir con otra semilla no sube la nota (`lecciones-nota-portal.md`): si los tres fallan en lo mismo, se cambia
  la base o la frase, no la semilla.

## Sin hacer (no era de este encargo)

Encolar (pendiente de la fusión, arriba), arrancar la cola, entregar o contestar en gvsd, apuntar las filas 77-78 en
`docs/marca.md` del Portal, copiar nada al Portal y elegir entre candidatos: lo decide la persona.
