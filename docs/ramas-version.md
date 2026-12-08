# Ramas de versión

**Regla de la persona (2026-12-06, confirmada el 2026-12-08 como forma de trabajo de aquí en adelante):** rama de trabajo → PR → `v/X.Y.Z` (creada desde `main`) → PR → `main`.

La fase 1 de «Antes de ir a `main`» (`AGENTS.md`) va en cada PR de trabajo a la rama de versión; las fases 2 y 3, la
etiqueta y el release, en el PR de la rama de versión a `main` (el gancho de PR solo vigila `main`).
