---
name: gvig-portal
description: Recoge las peticiones de imágenes del Portal, las encola con el Portal el primero y puntúa y entrega lo generado.
disable-model-invocation: true
---

# gvig-portal

If `.claude/gw/gvig-portal.md` exists in the project, read it first: it holds what is specific to the project.

Es el otro extremo de `gw-portal-content` del Portal: aquí **entran** sus pedidos de imagen y **salen** las piezas
puntuadas. El repo del Portal (`Zeldris/Portal-Galivelop`) solo se lee, nunca se escribe. La persona manda sobre
las notas: lo de ≥ 9 se autoaprueba (`docs/records/nota-marca-autoaprobacion.md`), el resto se le presenta.

## Pasos

1. **Leer el Portal** con un subagente ligero (`gw-worker`, `gw-orchestrate-dealer`) que devuelve un resumen con
   rutas, sin traer archivos enteros. Con `gh api repos/Zeldris/Portal-Galivelop/...`, no con `git fetch` en su
   carpeta: una escritura, aunque sea de referencias, rompe «solo se lee». Mira, de las ramas con commit más reciente
   (`compare/main...<rama>`), `docs/records/pedido-generador-*.md` y las filas de `docs/marca.md` sin «entregado».
   Hecho cuando cada petición tiene fila, proyecto, pieza, perfil, acento, motivo y ruta de destino.
2. **Restar lo ya cubierto.** Cruza cada petición con `docs/records/cola-portal-*.md` (columna «Estado»), con
   `gimg order list portal` y con `piloto/portal-marca/portal-web-final/<slug>/` (LEEME). Hecho cuando cada petición
   cae en una sola casilla: **nueva**, **encolada**, **generada sin puntuar**, **elegida** o **por aplicar en el
   Portal** (una pieza ya entregada que solo hay que copiar). Lo que no se pueda casar va a `questions.py add` con recomendación.
3. **Pedir lo nuevo.** Una sola semilla por pedido. Las portadas y los OG parten de una base pintada sobre el mar q1670
   (img2img; modelo: `docs/records/bases-cola-portal-2026-12-04.py`); los iconos, SVG por código o
   `gimg brand trace`. Los prompts siguen la hoja de marca del proyecto (`docs/marcas/<marca>/hoja.md`) y el estilo del
   Portal: grabado sobre el mar, acento del proyecto, sin texto en la imagen. Hecho cuando cada petición nueva tiene su
   pedido en gimg.
4. **Cola.** Con `python3 -m gimg serve --status` el servicio vive; `python3 -m gimg doctor` dice si hay
   memoria (el vigilante mata el motor por debajo de 1500 MB libres: cierra Firefox y las sesiones que sobren antes de
   reanudar). El Portal va el primero: `gimg queue move <id> top`, del último al primero. Después `gimg queue resume`.
5. **Vigilar y puntuar.** Una espera en segundo plano (`until` sobre `gimg queue list`) despierta la sesión cuando la cola
   se vacía; no se termina el turno sin ella. Las imágenes se miran en una hoja (`gimg sheet … --out`), no una a una, y se
   puntúan con la rúbrica. Una entrada `failed` por `engine.watch_memory` se reencola con la misma spec (`queue.enqueue` y
   `move top`). Hecho cuando todo intento tiene nota apuntada en la tabla de la rúbrica.
6. **Decidir.** ≥ 9: `gimg choose <proyecto> <clave> <perfil> <n>` y entrega. Por debajo: una segunda ronda por pieza con
   otra semilla y el fallo nombrado en el prompt; tras dos rondas sin 9, hoja a la persona con las dos mejores y mi
   preferida. Hecho cuando cada pieza está elegida, en segunda ronda o presentada.
7. **Entregar** lo elegido en `piloto/portal-marca/portal-web-final/<slug>/` (PNG, `-mini` 720×405 con `ffmpeg` en las
   portadas y tarjetas, SVG en `svg/`) y su fila en el `LEEME.md` del proyecto, con intento, pedido y nota.
8. **Apuntar y subir.** Copia de la cola en `docs/records/cola-portal-<fecha>.md` (mismo formato que la del 2026-12-04),
   línea en `docs/records/pending.md`, commit con `Siguiente:` y `bash .claude/gw/scripts/push.sh <rama>`.
9. **Responder** con cuatro listas: encoladas, elegidas, por decidir (con la hoja) y por aplicar en el Portal.

## Límites

- Sin pedido nuevo en el Portal, se dice y se para en el paso 2.
- El Portal copia lo entregado a sus rutas; aquí no se escribe en él.
- Atlas abierto (Model Atlas) y reflejo bajo el motivo son fallos conocidos del motor: se nombran en el prompt y, si no salen
  en dos rondas, se propone cambiar el motivo (`troubleshooting-portal-marca.md`).
- Los gimg corren fuera del flatpak desde 2026-12-06; `gimg-sandbox-vscode` de la memoria está desfasada.
