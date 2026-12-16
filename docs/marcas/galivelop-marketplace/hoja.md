# Hoja de estilo mínima: galivelop-marketplace

> **Producto de la familia Galivelop, sin marca propia.** El marketplace usa **tal cual** la marca del Portal
> ([`../portal/hoja.md`](../portal/hoja.md)): acento, papel, tinta, tipografías, logo y estilo de imagen son los del Portal.
> **No tiene acento propio ni monograma propio.** Donde esta hoja y la del Portal digan cosas distintas, **manda la del
> Portal**. Todo gráfico nace de `gimg`; nada se dibuja a mano.

**Hoja escrita el 2026-12-15.** Estados como en [`../README.md`](../README.md): **heredado** remite a la hoja del Portal;
**propio** solo vale para el marketplace y sale de su repo; **[P]** es propuesta pendiente de la persona; *(suposición)*
se comprueba en una ronda.

Commits de referencia, leídos con `git show`, **sin modificar nada**: galivelop-marketplace `efa703d` (2026-12-12),
`docs/marca.md`; el Portal que el marketplace copia, `42a415b` (`src/brand/portal-stamp.json`); el Portal que cita su hoja
en este repo, `7fc0357`; este repo `4a2f6335` (`claude/fm-i`).

**Lo primero que hay que saber:** `docs/marca.md` del marketplace (37 líneas) solo remite a la del Portal y lista cuatro
**copias byte a byte** (`base.css`, `tokens.json`, `gv-logo.svg`, `gv-logo-512.png`), con sello en
`src/brand/portal-stamp.json` y un test que falla si cambian. **Acento propio: no hay** (`src/styles/marketplace.css`
usa los tokens `--celeste-intenso` y `--celeste-hondo` del Portal; en claro los dos valen `#0072a8`, en oscuro `--celeste-intenso` es `#1aa6df`). **Monograma propio: no hay** (el logo es el `gv-logo` del
Portal). Imágenes de marca propias entregadas: ninguna que conste. La propia `marketplace.css` remite a la sección «Propio del marketplace» de `docs/marca.md`, que **sí existe** en
`efa703d` y trae solo dos añadidos de interfaz, sin color nuevo: el **distintivo «Beta»** en la cabecera (monoespaciada
en mayúsculas, tinte celeste y borde de 1 px del celeste hondo) y la **ficha de cada descarga** (tamaño, SHA-256 e
instrucciones, como lista de datos). Ninguno es una imagen.

---

## Identidad vigente: lo que gimg necesita

| Campo | Valor | Estado |
|---|---|---|
| Paleta | **Heredado entero** del Portal: cerúleo `#0072a8`, papel `#fbfcfd`, tinta `#13212b`, alga `#5d7a6a` («a touch of»); oscuro `#0d171e` / `#e6eef3`; `brand.palette` del Portal. Frase final: la del Portal, **sin acento de producto** | Portal «Paleta»; el marketplace no añade nada |
| Acento | **No hay propio.** Usa el celeste del Portal (vivo `#1aa6df`, hondo `#0072a8`) | heredado; `marketplace.css` (`--celeste-intenso`, `--celeste-hondo`) |
| Tipografía | **Heredado:** Big Shoulders Display, Literata, JetBrains Mono (paquetes `@fontsource-variable`, los mismos del Portal). Ninguna imagen lleva texto | `docs/marca.md` (`efa703d`), «Qué se copia»; Portal |
| Modelo y parámetros | **Heredado:** Z-Image `zimage-turbo-q6`, 8 pasos, cfg 1.0; FLUX para bocetos | Portal |
| Mar y tecnología | **Heredado.** Motivo propio: no hay | Portal; propio **[P]** |
| Dos registros, zonas limpias, recuentos, fondo y recorte, versión oscura, perfiles | **Heredado sin cambio** | Portal |
| Referencias aprobadas | Las del Portal. Propias: ninguna | — |

**Cómo se escribe el prompt:** heredado entero del Portal. **Propio:** nada.

---

## 0. Ficha

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nombre de marca | Obl. | «galivelop-marketplace»; cómo se escribe en público: no hay norma (el README dice «galivelop-marketplace») | `README.md` (`efa703d`); mayúsculas **[P]** |
| Nombre en código | Obl. | `galivelop-marketplace` | nombre del repo |
| Fuente de verdad | Rec. | `galivelop-marketplace` `efa703d`, `docs/marca.md` | sección 13 |
| Quién decide | Obl. | La persona | regla del flujo |
| Fecha de la hoja | Rec. | 2026-12-15 | — |
| Familia visual | Rec. | `Galivelop` | `docs/marca.md` |
| Hereda de | Opc. | Portal Galivelop, por su hoja (`../portal/hoja.md`, `7fc0357`; el repo copia el Portal `42a415b`) | heredado |

## 1. Identidad

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Propósito | Obl. | Un único sitio para descargar todos los productos Galivelop: reúne los instaladores de los proyectos Galivelop que publican uno, cada descarga desde las releases de GitHub del propio producto | `README.md` l.3-8 (`efa703d`) |
| Lema | Rec. | No hay | — |
| Tono | Rec. | El del Portal (técnico, sereno, atlántico, artesano, abierto) | heredado *(suposición: el repo solo remite al Portal)* |
| Idiomas | Opc. | El repo publica en inglés (`README.md`); los de la web, los del Portal | `README.md`; resto *(suposición)* |
| Campo semántico | Opc. | Dentro: producto, catálogo, manifiesto, release, descarga. Fuera: no hay lista | `README.md`; fuera, **[P]** |

## 2. Ética en imagen

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Nunca se muestra | Obl. | Lo de toda la familia (Portal); propio: no hay nada especial | heredado |
| Personas y rostros | Rec. | Nunca | heredado |
| Promesas | Rec. | No prometer productos que no publiquen release: «a product appears once it publishes a manifest and a release» | `README.md` l.5-7 |

## 3. Paleta

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Fondo | Rec. | `#fbfcfd` (claro) y `#0d171e` (oscuro) | heredado |
| Texto | Rec. | `#13212b` / `#e6eef3` | heredado |
| Acento | Obl. | **No hay propio:** celeste del Portal, vivo `#1aa6df` y hondo `#0072a8` | heredado |
| Acentos en imagen | Rec. | No hay: cerúleo, papel, tinta y el alga del Portal | heredado |
| Resto de la paleta | Rec. | La del Portal entera, en `src/styles/portal/tokens.json` (copia byte a byte, sello `42a415b`) | `portal-stamp.json` |
| Combinaciones | Rec. | Las del Portal | heredado |
| Prohibidos | Rec. | Los del Portal; las reglas mecánicas se aplican a todo `.css` de `src/` con `brand-rules.test.ts` (`/* marca: permitido, <motivo> */` para una excepción) | `docs/marca.md` |
| Degradados | Opc. | Ninguno (Portal) | heredado |

## 4. Logo

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Símbolo SVG | Obl. | **No hay propio.** Usa el `gv-logo.svg` del Portal (copia byte a byte en `public/brand/gv-logo.svg` y PNG 512) | `docs/marca.md`, «Qué se copia» |
| Lockup | Rec. | El común de la familia; ninguno propio | heredado |
| Variante clara y oscura | Rec. | Las del Portal | heredado |
| Tamaño mínimo y margen | Rec. | Los del Portal | heredado |
| Usos prohibidos | Opc. | Los del Portal; el logo **no se edita a mano** (un test falla si cambia la copia) | `docs/marca.md` |
| Logo fuera de la paleta | Opc. | Los del Portal | heredado |

## 5. Tipografía

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Familia de titular | Rec. | Big Shoulders Display (reserva `sans-serif`) | heredado |
| Familia de texto | Rec. | Literata; datos, JetBrains Mono | heredado |
| Licencia y archivo | Rec. | OFL, paquetes `@fontsource-variable` | `docs/marca.md` |
| Tracking y mayúsculas | Opc. | Los del Portal | heredado |

## 6. Escenas y motivos

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Motivos Sí | Obl. | Los del Portal (mar grabado, isobatas, papel, cerúleo). **Propios: no hay** | heredado; propio **[P]** |
| Motivos No | Obl. | Los del Portal | heredado |
| Palabras vetadas | Obl. | Las del Portal (`transparent`, `exactly`, `sky blue`, personas, manos, rostros…) | heredado |
| Estilo de imagen | Rec. | [MAR], [PAPEL] y [LÍNEA] del Portal | heredado |
| Lenguaje de forma | Opc. | Los del Portal (chaflán, radios 0, retícula de 24 px) | heredado |

## 7. Luz y atmósfera

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Dirección de la luz | Rec. | No hay: grabado plano | heredado |
| Momento y clima | Rec. | Mar en calma; sin cielo ni horizonte | heredado |
| YAVG / SATAVG | Rec. | Los del Portal | heredado |

## 8. Referencias de marca

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Imágenes de marca | Rec. | Propias: no hay. Las del Portal; el repo no guarda imágenes más que `gv-logo` | `public/brand/` (`efa703d`) |

## 9. Formatos y piezas

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Perfiles | Obl. | Los del Portal. Piezas pedidas: **no hay** | heredado |
| Zona reservada | Obl. | La del Portal por perfil | heredado |
| Composición por perfil | Rec. | No hay `compose` | heredado |
| Piezas solo de logo | Rec. | Las del Portal; ninguna propia | heredado |
| Borrador | Opc. | `draft {scale 0.5, steps 4}` | heredado |
| Velo, logo en la pieza, palancas extra | Rec. / Opc. | No hay | — |
| Prioridad | Rec. | Ninguna pendiente. **[P]** Si la persona quiere identidad propia: acento, monograma y `og` | — |

## 10. Textos de composición

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Titular del primer perfil compuesto | Obl. | No hay pieza compuesta: ninguna imagen lleva texto | heredado |
| Subtítulo | Rec. | «One place to download every Galivelop product.» (frase del README, en inglés) | `README.md` l.3 |
| Variaciones | Rec. | No hay | — |

## 11. Entrega

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Carpeta de entrega | Obl. | `entregas/galivelop-marketplace/` en este repo *(suposición: sin pedidos aún)*; lo aprobado va a `piloto/` | regla de la persona |
| Nombre del archivo | Rec. | `{key}-{profile}.png` | heredado |
| Dónde se publica | Rec. | `public/brand/` del repo: solo las dos copias del Portal | `docs/marca.md` |
| Otras piezas que hace otro sistema | Rec. | `npm run brand:sync` trae las copias del Portal; nada lo hace `gimg` | `docs/marca.md` |
| Conversión final | Opc. | No hay | — |

## 12. Aceptación

| Campo | Nivel | Valor | Estado |
|---|---|---|---|
| Veredicto | Obl. | La persona | regla de la persona |
| Contraste del texto | Rec. | Los del Portal | heredado |
| Umbrales de medida | Rec. | Los del Portal | heredado |
| Cuándo se da por bueno | Opc. | No hay pieza propia que dar por buena | — |

## 13. Fuentes de verdad

- galivelop-marketplace `efa703d`: `docs/marca.md` (37 líneas; copias y sincronía), `README.md`,
  `src/brand/portal-stamp.json` (Portal `42a415b`), `src/styles/marketplace.css`, `public/brand/`.
- Portal, por su hoja en este repo `4a2f6335`: `docs/marcas/portal/hoja.md`.

**Lo que la configuración no refleja aún:** no hay `examples/galivelop-marketplace/` ni pedidos.

---

## Dudas abiertas

1. El marketplace no tiene acento ni monograma propios: ¿se queda así (heredado puro) o la persona quiere identidad propia?
2. (Resuelta al revisar: la sección «Propio del marketplace» existe en `docs/marca.md` de `efa703d`.)
3. Mayúsculas del nombre en público («Galivelop Marketplace» o `galivelop-marketplace`): no hay norma.
