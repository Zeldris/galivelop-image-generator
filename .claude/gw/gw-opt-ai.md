<!-- galivelop-workflow v0.10.2 -->
# gw-opt-ai — notas del proyecto

Las lee primero la skill `gw-opt-ai`; aquí vive todo lo propio de los modelos de IA local de este proyecto. El flujo
las crea una vez; desde entonces son del proyecto.

## Motores y modelos

- Un solo motor: **stable-diffusion.cpp** (`sd-cli`, backend Vulkan), lanzado por `gvig/engine.py`. No hay
  texto ni RAG: cada llamada es `gen_ai.operation.name = image_generation` (operación propia de gvig, D26; el
  `log-format.md` del flujo aún no la lista).
- Los nombres de modelo (`flux2-klein-4b-q8`, `zimage-turbo-q6`, `qwen-image-…`) y sus archivos viven en el
  catálogo de gvig (`gvig/models.json`) y en los perfiles de cada proyecto (`examples/<proyecto>/galivelop-images.json`);
  no se copian aquí.
- Reparto acordado con la persona: FLUX solo bocetos; Z-Image-Turbo q6 a 8 pasos para calidad; Qwen-Image solo
  fotorrealismo o detalle muy concreto.
- **Comparte GPU con Ollama** (el narrador de Tarkor): el perfil de máquina lleva `ollama: abort` y nunca se usa
  `LIBERAR_OLLAMA=1`.

## Tareas

- `app.task` es el **perfil de imagen** del pedido (`og`, `cuadrado`, `portada`, `icono`, `texturamapa`…); el
  modelo va en `gen_ai.request.model`, el borrador en `app.image.draft`.
- No hay llamadas de calentamiento. Las filas sin modelo (`og/-`, `unknown/og/-`) son del motor falso de los
  tests y de rondas antiguas sin perfil: se excluyen al medir (`--exclude-task` no basta; filtrar por
  `gen_ai.request.model` presente al montar el registro de la ronda).
- Tiempos útiles además de `app.duration_ms`: `app.load_ms`, `app.image.sample_ms`, `app.image.decode_ms`,
  `app.image.min_free_mb`, y `app.image.width/height/steps` para comparar a igual tamaño.

## Perfiles de máquina

> Las rutas `~/.config/gvig` y `~/.local/share/gvig` existen tras el primer `gvig serve` o `gvig ui` del equipo; antes, los datos siguen en las carpetas `gimg`.

- `steam-deck-libre` (**el mínimo** y el de uso real): Steam Deck, Vulkan, `maxVram vulkan0=7`, 7000 MB libres
  mínimos, 1 Mpx máximo. Archivo: `~/.config/gvig/steam-deck-libre.json`.
- `steam-deck`: el preset por defecto de gvig (rondas r1-r8 del 2026-11-04 al 10).
- Se fija con `machineProfile` en `~/.config/gvig/config.json` o `GVIG_MACHINE_PROFILE`. El registro está siempre
  activo: gvig escribe una línea por generación en `~/.local/share/gvig/projects/<proyecto>/log.jsonl`.

## Ajustes

Los lee `scripts/measure.py` de la skill; las rutas relativas se resuelven desde la raíz del repo. El registro de
la ronda se monta antes de medir (queda en `piloto/`, fuera de git, porque lleva los prompts):

```sh
mkdir -p piloto/opt-ai
# DESDE = primer `ts` de la ronda (prefijo ISO; vacío = todo el registro)
DESDE=2026-11-11T22
cat ~/.local/share/gvig/projects/*/log.jsonl \
  | DESDE="$DESDE" python3 -c "import json,os,sys; d=os.environ['DESDE']
for l in sys.stdin:
    r=json.loads(l)
    if r.get('gen_ai.request.model') and str(r.get('ts',''))>=d: print(l, end='')" \
  > piloto/opt-ai/ronda-$(date +%F).jsonl
```

Filtra por modelo presente y por `ts` desde `DESDE`; sin `DESDE`, la ronda arrastra rondas anteriores.

```gw-opt-ai
log: piloto/opt-ai/ronda-2026-11-30.jsonl
previous: piloto/opt-ai/ronda-2026-11-17.jsonl
exclude_tasks: warmup
cold_ms: 100
```

`cold_ms: 100` marca como frío el 100 % de las llamadas: `sd-cli` carga el modelo en cada imagen (no hay servidor
residente). Es el comportamiento esperado, no un hallazgo, mientras gvig no tenga motor residente.

## Banco de pruebas

Lanzado el 2026-11-11 (P2), con la GPU libre: un pedido fijo, `examples/portal/orders/marca/14-icono-implantacion.json`
(claves `opt-ai/14-*` del proyecto `portal`), semillas 1-3, a 1024×1024 en **`steam-deck-libre`**: FLUX definitivo, FLUX
borrador y Z-Image. Registro en `piloto/opt-ai/base-2026-11-11.jsonl` (es el `previous`), hoja en
`piloto/opt-ai/base-2026-11-11.png`. Para repetirlo: `order submit --model <id> [--draft|--no-draft]` con una copia
del pedido (`key` `opt-ai/…`, `count` 3). Una pasada con otro perfil de máquina: `gvig serve --stop`, encolar con
`GVIG_AUTOSTART=0` y `GVIG_MACHINE_PROFILE=<json> gvig work` (si no, el trabajador del servicio la corre con el perfil
normal).

Resultado (desglose, n=3 cada uno): FLUX definitivo 1024² 278 s (carga 6, muestreo 231, VAE 44; 28,8 s/paso);
FLUX borrador 512² 48 s; Z-Image 1024² 537 s (carga 8, muestreo 461, VAE 71; 57,7 s/paso). Calidad en el icono de
prueba: Z-Image da el trazo más limpio; FLUX definitivo deja fondo moteado gris y sale peor que su borrador.

**P1 descartada (2026-11-11):** Z-Image con `--vae-tile-size 512 --vae-tile-overlap 0.25` (9 trozos en vez de 49 de
256) da el mismo VAE (70,3 s frente a 70,5), la misma memoria libre (5367 frente a 5359 MB) y la misma imagen sin
costuras: no se aplica. Registro en `piloto/opt-ai/vae512-2026-11-11.jsonl`.

Desglose por tamaño, pasos y fase (carga, muestreo, VAE), que `measure.py` no da:
`python3 .claude/gw/gw-opt-ai-desglose.py <registro> [--profile P]`.

## Casos de calidad

No hay RAG. La calidad de imagen la juzgan la persona y los equipos de cada marca; los veredictos y descartes de
cada ronda quedan en `docs/handoff.md` (sección «Pendiente») y en `piloto/portal-marca/portal-web-final/`
(`descartes/` dentro de cada proyecto).

## Tiempos aceptables

Fijados con el banco del 2026-11-11 (P3), en `steam-deck-libre`: Z-Image 1024² p95 ≤ 9,5 min (medido 537 s);
FLUX borrador ≤ 1,2 min (medido 48 s); FLUX definitivo 1024² ≤ 4,5 min (medido 278 s, 8 s por encima: sin decidir si se
sube a 5 min; FLUX solo hace bocetos y su borrador sale mejor). FLUX con imagen de referencia 1344×768: 551 s (81 s/paso, n=2, ronda del 11-11).
Medida del 12-11 (`ronda-2026-11-12`): Z-Image 1024² n=43, p50 551 s, p95 615 s, **sobre el tope de 9,5 min (570 s)**. Las 13
de más de 570 s tuvieron memoria libre mínima < 4,2 GB; con 4,9-5,6 GB libres, 535-549 s: el exceso es de memoria.

**Regla por megapíxel (P3 del 17-11, aprobada):** las tareas sin tope propio se miden por megapíxel generado
(ancho×alto/10⁶), en `steam-deck-libre`: Z-Image p95 ≤ 610 s/Mpx y FLUX p95 ≤ 300 s/Mpx (medido en la ronda del
17-11: Z-Image p50 545, p95 600, n=308; FLUX p50 215, p95 297, n=33). Las portadas 1344×768 de Z-Image, p95 ≤ 630 s
(P2 del 14-11; medido el 17-11 p95 560 s, n=15). La regla vale desde 0,5 Mpx; los iconos de 512² tienen tope propio, p95 ≤ 200 s (P1 del 17-11 tarde: medido p50 177 s, p95 183 s, n=10; la carga y el coste fijo por paso los ponen en 675 s/Mpx). **FLUX por megapíxel y paso (P4 del 30-11, aprobada):** el tope de FLUX es p95 ≤ 50 s/(Mpx·paso), el equivalente de los 300 s/Mpx medidos a 6 pasos (a 8 pasos, 1344×704, la ronda del 30-11 dio 40,9 frente a 37,1 el 17-11). La regla no tapa una regresión: si la s/paso a 1024² pasa de 58 s en el
banco en frío, se investiga aparte (P4 del 17-11).

## Script de parada

`gvig serve --stop` (con `GVIG_CONFIG_HOME` y `GVIG_DATA_HOME` fijados desde el sandbox): para el servicio y su
trabajador; la cola se queda como esté (en pausa o no). Comprobar después con `gvig serve --status` y que no queda
ningún `sd-cli` (`pgrep -a sd-cli`).

## Ya en marcha

- Perfil `steam-deck-libre` a 7 GB de VRAM (2026-11-10).
- FLUX solo para bocetos; calidad con Z-Image a 8 pasos (2026-11-10).
- Desglose por tamaño y fase, `.claude/gw/gw-opt-ai-desglose.py` (P5, 2026-11-11).
- Banco de pruebas (P2) y tiempos aceptables (P3), 2026-11-11. VAE en trozos de 512 (P1) medido y descartado: no
  gana nada.
- **A2** (2026-11-12): antes de una tanda larga, cerrar lo que come memoria compartida (navegador con la interfaz,
  sesiones paralelas).
- **A1, aprobada a prueba** (2026-11-12): iconos a 768² (295 s frente a 551 s). Se aplica solo si, en la prueba con 25a,
  25c y 26a, la persona no ve diferencia, también en el SVG a 24 px. **Prueba lanzada el 2026-11-13** (perfil
  `prueba768` de `examples/portal/`, pedidos en `piloto/opt-ai/a1/`, misma semilla que q799, q803 y q839: q872-874). **Resultado:** 302-306 s frente a 548-567 s (−45 %); a 24 px en SVG (`trace --ink-only`) se leen igual. **Aplicada (2026-11-13), por marca:** el perfil `cuadrado` del Portal genera a 768² y entrega a 1024; las demás marcas siguen con sus medidas hasta probarlo; `prueba768` retirado.
- **Ronda del 13-11, aprobadas por la persona (2026-11-13):** figuras geométricas por código (`gvig brand rose`, para
  la 04b) y `gvig brand fit` para encajar el motivo de una banda en su zona; las dos, fusionadas en `hojas-repos` el 2026-11-13.
- **Ronda del 14-11 (`ronda-2026-11-14`), aprobadas por la persona el 2026-11-14, sin aplicar todavía:**
  - **P1:** el perfil `icono` del Portal genera a 768² y entrega a 1024, como A1 (550 s frente a 291 s, −47 %). Antes,
    prueba: `23b-icono-voz` con la misma semilla a 768² frente a su intento a 1024², en hoja y en SVG a 24 px (que no
    se pierdan trazos finos ni las esquinas rectas); después, `/code-review low` del cambio y `measure.py`.
  - **P2:** tiempo aceptable de las portadas 1344×768 en `steam-deck-libre`: p95 ≤ 10,5 min (630 s; medido p50 566 s,
    p95 600 s, n=42). Se pasa a «Tiempos aceptables» al aplicarla.
  - Memoria libre mínima de 2,7-2,8 GB en la ronda (+19 s de mediana en portadas con < 4,2 GB): lo cubre A2.
- No se propone: bajar Z-Image a menos de 8 pasos ni `--taesd` en la imagen final (calidad).
- `flux3-klein-q8` sigue con ajustes en `steam-deck-libre.json` sin estar instalado (1 llamada fallida el 2026-11-10);
  se deja: es una configuración puesta a propósito y no estorba.
- **Ronda del 17-11 (`ronda-2026-11-17`), aprobadas por la persona el 2026-11-17:** A2 confirmada (memoria libre
  mínima ≥ 4,6 GB salvo una llamada; portadas −77 s de mediana). **P1:** aplicar la P1 del 14-11 (iconos del Portal a
  768², entrega a 512; 21 iconos a 1024² en la ronda, p50 563 s frente a 302 s). **P2:** probar los iconos del Portal a
  512² (150 s), con la misma semilla que a 768², en hoja y en SVG a 24 px; solo si no se ve diferencia. **P3:** regla
  por megapíxel (en «Tiempos aceptables»). **P4:** repetir el banco en frío (Z-Image 1024², s/paso 60,7 frente a 57,7).
  Pruebas encoladas: banco `opt-ai/p4-14-banco` (#1352-1354), iconos `prueba/p1-*-768|512` (#1355-1360), perfiles
  temporales `prueba768i` y `prueba512i` (se retiran al decidir); pedidos en `piloto/opt-ai/p1/` y `p4/`.
  **Resultado (2026-11-17):** con la misma semilla, 1024² 556 s, 768² 326 s, 512² 168 s (n=3 cada uno, memoria libre
  3,3-4,6 GB); trazo y lectura a 24 px iguales en los tres tamaños, y en cada tamaño un intento se aparta del pedido
  (varía con la semilla, no con el tamaño); hojas en `piloto/opt-ai/p1/`. **Aplicada: perfil `icono` del Portal a
  512²** (elegido por el agente, delegado; la persona puede volver a 768²); perfiles `prueba*i` retirados. P4: el
  banco de la mañana coincidió con tests en la CPU (descartado). **Banco en frío (#1364-1366):** 58,1 s/paso y
  541 s de media frente a 57,7 y 537 del banco base: sin regresión del motor ni de la máquina; los 60,7 s/paso de la
  ronda son de la carga continua (calor) y de la memoria; lo cubre la regla por megapíxel (P3). Registro en
  `~/.local/share/gvig/projects/portal/log.jsonl` (claves `opt-ai/p4-14-banco-frio`).
- **Ronda del 17-11 tarde (`ronda-2026-11-17b`, q1412-1424 y q1367-1370), aprobadas por la persona el 2026-11-17:**
  17 llamadas Z-Image sin errores; iconos 512² p50 177 s (la P2 de la mañana confirmada), portadas p95 585 s, social
  589 s/Mpx, memoria libre mínima ≥ 4,1 GB. **P1:** tope propio de iconos 512² y regla por megapíxel desde 0,5 Mpx
  (en «Tiempos aceptables»). **P2:** al juzgar 31f, desglose de la composición FLUX (q1425-1428) y del img2img de
  Z-Image, y su cifra a «Tiempos aceptables». Cierre de la ronda: el servicio corre en el equipo y el sandbox no lo para
  (`flatpak-spawn --host` denegado); lo para la persona con `gvig serve --stop` desde su terminal.
- **Ronda del 30-11 (`ronda-2026-11-30`, 452 llamadas, 17-11 → 30-11), aprobadas por la persona el 2026-11-30 (Q-1 a Q-4):**
  hallazgos: 35 pedidos fallados en 4 s por `engine.low_memory` al arrancar (28-11 21:52, 4,6 GB libres); `social`
  Z-Image p95 816 s por 23 llamadas con < 4,2 GB libres (sin ellas, p95 551 s: A2 no se cumplió esos días);
  s/paso de 36 a 63 en la misma tarea con memoria de sobra, e icono 512² de 16,4 a 20,1 s/paso sin cambio de motor.
  **P1:** ante `engine.low_memory` al arrancar, el trabajador espera y reintenta y, al agotar el tope, pausa la cola
  (claves `lowMemoryRetryS`, 60 s, y `lowMemoryWaitS`, 1800 s, del perfil de máquina; **fusionada** el 30-11). **P2:** temperatura máxima, MHz mínimo y medio y límite de potencia de la GPU en el
  registro (`app.image.gpu_*`), y en el desglose (**fusionada** el 30-11). **P3:** banco en frío encolado en cabeza (`portal`,
  `opt-ai/p3-30-banco-frio`, perfil `fondo` 1024², #1984-1986; pedido en `piloto/opt-ai/p3-30/`); se compara con
  `measure.py` contra `base-2026-11-11.jsonl`. **P4:** tope FLUX por megapíxel y paso (en «Tiempos aceptables»).
  Cierre: el servicio del equipo se deja vivo con la cola en pausa (el siguiente paso es reanudarla con él).
