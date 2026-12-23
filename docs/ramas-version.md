# Ramas de versión

**Regla de la persona (2026-12-06, confirmada el 2026-12-08 como forma de trabajo de aquí en adelante):** rama de trabajo → PR → `v/X.Y.Z` (creada desde `main`) → PR → `main`.

La fase 1 de «Antes de ir a `main`» (`AGENTS.md`) va en cada PR de trabajo a la rama de versión; las fases 2 y 3, la
etiqueta y el release, en el PR de la rama de versión a `main` (el gancho de PR solo vigila `main`).

**Paso 0 de cada versión (retro 0.12.0, 2026-12-15):** al empezar el plan «X.Y.Z en pasos», crear `v/X.Y.Z` desde `origin/main` y subirla **en segundo plano, como primera orden de la versión** (el `pre-push` corre ahí el check completo, unos 30 min; retro 0.12.2), y apuntar en la fila de la rama de la bitácora a qué rama de versión va su PR.

**Cada paso de «X.Y.Z en pasos» se cierra con commit, bitácora y `/clear` (retro 0.13.0, Q-64):** la sesión no encadena
dos pasos. 0.13.0 se hizo en una sola sesión: 162 llamadas a 122k de media y 5 compactaciones con presupuesto de 1.
Si `recover.py --state` avisa de presupuesto superado, se para y se pide `/clear`. Sin ella, el diff de la fase 1 contra `origin/main` mezcla todo lo de la rama de trabajo.

**Al fusionar un PR de trabajo a `v/X.Y.Z` (retro 0.13.1):** el último commit de la rama de trabajo deja el «Siguiente paso» de la bitácora en «fusionado, falta …», para que la sesión siguiente no tenga que comprobar si el PR sigue abierto.

**La petición de `/clear` nombra el modelo del paso siguiente (retro 0.15.0, Q-95):** «`/clear` y `/model sonnet`» si el
paso reparte o es mecánico; «`/clear` y `/model opus`», con el motivo en la misma línea, si es diseño, migración de datos
o una causa que no se ve. El «Siguiente paso» de la bitácora lleva el mismo modelo. Las ocho sesiones de la 0.15.0
fueron en Opus.
