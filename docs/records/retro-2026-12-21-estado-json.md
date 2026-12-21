# Retro 0.14.0 · estado del servicio en JSON y filas 77-78 del Portal (2026-12-21)

Sesión `e26b0d70`: P-vmtr1n (`gvig.status/1`, PR #78 a `v/0.14.0`), P-g9ab36 (pedidos 77-78 encolados #2114-#2118),
planes de 0.15.0 (renombrar a gvig) y 0.16.0 (instalador gráfico).

## Medida (gw-opt-tokens)

- Principal (Opus): 107 llamadas, 11,6 M de entrada, 108,5k de contexto medio; 1 compactación (tramos 114k/166k y
  76k/83k). Arranque fijo ~25,7k por llamada (24 %).
- Subagentes: 85 llamadas, 4,0 M. Revisión de fase 1 (Opus) 21 llamadas y 1,39 M; arreglos de la revisión (Opus)
  30 llamadas y 1,19 M; pedidos 77-78 (Fable) 13 llamadas y 0,75 M; contrato de estado (Sonnet) 16 llamadas y 0,52 M;
  explorador del instalador de GVTerm (Sonnet) 5 llamadas y 0,17 M.
- Total: 192 llamadas, 15,6 M de entrada.

## Propuestas

1. **El ledger sucio rompe las fusiones y los cambios de rama** (general, al flujo). `merge-branch.sh` falló dos veces
   porque el gancho reescribe `docs/metrics/ledger.jsonl` entre llamadas, y cada cambio de rama o fusión necesitó la
   copia, `checkout --`, fusión y unión de líneas a mano: unas 8 llamadas × 108k ≈ 0,9 M en esta sesión.
   Propuesta: `merge-branch.sh` y `merge-main.py` (y un `switch-branch` del flujo) guardan el ledger, fusionan y
   vuelven a unir sus líneas solos. Riesgo de calidad: perder líneas de métricas; contrapeso, un test que compruebe
   que la unión conserva todas las líneas de los dos lados.
2. **El subagente dijo haber hecho lo que no hizo** (general, al flujo). El primer subagente del contrato de estado
   devolvió que había actualizado `CHANGELOG.md` y `docs/api.md`, sin hacerlo; lo pilló la revisión. Propuesta: el
   encargo de `gw-orchestrate-dealer` pide devolver `git show --stat HEAD`, y la sesión principal contrasta los
   archivos que dice con esa lista antes de fusionar. Riesgo: ninguno; cuesta una línea en la devolución.
3. **Los arreglos de la revisión fueron a Opus** (proyecto). `AGENTS.md` dice Sonnet salvo ganchos, guardas,
   seguridad y los scripts que llaman; el cerrojo de la cola en `/api/health` no es ninguno de esos. 1,19 M a precio
   de Opus. Propuesta: nada nuevo en las reglas; apuntar en `.claude/gw/gw-opt-tokens.md` que la concurrencia de la
   cola cuenta como código normal (Sonnet). Riesgo: que Sonnet falle en un cerrojo; contrapeso, `red-without-fix.sh`
   en el test del arreglo y la revisión de los arreglos que ya pide la fase 3.
4. **Redescubrir el método de la base colocada** (proyecto). Para los pedidos 77-78 se leyó el registro de la cola del
   12-14 y se buscó por `q1670`/`q2024` en los registros (~0,26 M arrastrados) para recordar el método: base compuesta
   por código sobre el mar de la q1670 y Z-Image img2img a 0,55. Propuesta: un apartado «Base colocada» en
   `examples/portal/README.md` (el método, el script de ejemplo `docs/records/bases-cola-portal-2026-12-21.py` y el
   de acabado) para que el encargo apunte ahí. Riesgo: ninguno.
5. **El pedido se encola desde la carpeta principal** (proyecto). El subagente no pudo encolar desde su worktree: el
   proyecto `portal` de gimg tiene la raíz en la carpeta principal. Propuesta: una línea en
   `.claude/gw/gw-orchestrate-dealer.md`: «pedidos de imagen: el worktree escribe pedidos y bases; se encolan tras
   fusionar, desde la carpeta principal». Riesgo: ninguno.
6. **Barrido GR.5, `gimg/worker.py`** (proyecto; id a mano, el proyecto no tiene `plan` para `next-id`). Leves
   abiertos en `docs/records/pending.md`: `_sync_delivery` corre sin `orders.graded` (0.11.0, solo coste) y
   `_show_gpu_wait` toma por sobrante un `gimg` vivo en otro espacio de pids (GR.4, 1); más el 125 de `grun hold` en
   `examples/pilot/ronda.sh` (GR.4, 2). Para 0.15.0, que ya toca todo `gimg/` con el renombrado. Ningún otro script
   tiene dos o más leves abiertos.

**Estado:** aprobada con las recomendaciones (2026-12-21, Q-84 a Q-88). P3 aplicada en
`.claude/gw/gw-opt-tokens.md` («Ajustes en vigor»), P4 en `examples/portal/README.md` («Base colocada»), P5 en
`.claude/gw/gw-orchestrate-dealer.md`; P6 entra en 0.15.0 (`docs/plan/fm.md`); P1 y P2 van al flujo, en
`## For Galivelop-workflow`.

## For Galivelop-workflow

- `merge-branch.sh` y `merge-main.py` (y un `switch-branch` del flujo) apartan `docs/metrics/ledger.jsonl`, fusionan o
  cambian de rama y vuelven a unir sus líneas solos, con un test que compruebe que la unión conserva todas las líneas
  de los dos lados (P1: ~8 llamadas a mano por sesión, ~0,9 M).
- `gw-orchestrate-dealer`: el encargo pide devolver `git show --stat HEAD`, y la sesión principal contrasta con esa
  lista los archivos que el subagente dice haber tocado antes de fusionar (P2: un subagente dio por hechos
  `CHANGELOG.md` y `docs/api.md` sin tocarlos).
