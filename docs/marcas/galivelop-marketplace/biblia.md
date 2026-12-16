# Biblia de estilo: galivelop-marketplace

Todo lo que hace falta para crear una pieza del marketplace sin volver a leer su repo. **Escrita el 2026-12-15.** El
marketplace **no tiene marca propia**: usa la del Portal tal cual (copias byte a byte). El detalle está en
[`hoja.md`](hoja.md); ante cualquier diferencia manda [`../portal/hoja.md`](../portal/hoja.md). Estados como en
[`../README.md`](../README.md): sin marca sale del repo (`galivelop-marketplace` `efa703d`, `docs/marca.md`); **[P]** es
propuesta; *(suposición)* se comprueba en una ronda.

## 1. Esencia

- **Qué es:** un único sitio para descargar todos los productos Galivelop; reúne los instaladores de los proyectos que
  publican uno, cada descarga desde las releases del propio producto (`README.md`).
- **Carácter y voz:** los del Portal. Lema: no hay.
- **Nunca se muestra:** lo de la familia; no hay nada propio.

## 2. Paleta

Heredada entera del Portal: cerúleo `#0072a8`, papel `#fbfcfd` (oscuro `#0d171e`), tinta `#13212b` (oscuro `#e6eef3`),
alga `#5d7a6a` como toque. **Acento propio: no hay**; la web usa el celeste del Portal (vivo `#1aa6df`, hondo `#0072a8`).
En imagen generada, la frase de paleta del Portal sin acento de producto.

## 3. Tipografía

Heredada: Big Shoulders Display, Literata, JetBrains Mono (`@fontsource-variable`, los mismos del Portal). Ninguna
imagen lleva texto.

## 4. Logo

- **Símbolo propio: no hay.** Se usa `gv-logo.svg` y `gv-logo-512.png` del Portal, copias byte a byte en `public/brand/`
  que no se editan a mano (un test falla si cambian).
- **Monograma propio: no hay.** Lockup: el común de la familia.

## 5. Forma e iconografía

Las del Portal (chaflán, radios 0, retícula de 24 px). Reglas mecánicas en `src/styles/brand-rules.test.ts`.

## 6. Voz y frases

Las del Portal. Frase propia: no hay. Del README: «One place to download every Galivelop product.»

## 7. Estilo de imagen (para gimg)

El del Portal entero: grabado de carta náutica a dos tintas y línea simple; Z-Image `zimage-turbo-q6`, 8 pasos, cfg 1.0;
FLUX para bocetos; palabras vetadas del Portal. Motivo propio: no hay **[P]**.

## 8. Prompts

Ninguno propio. Los del Portal.

## 9. Formatos y piezas

Perfiles del Portal. Piezas pedidas: ninguna. **[P]** si la persona quiere identidad propia (acento, monograma, `og`), se
decide antes de encolar nada.

## 10. Fuentes

- galivelop-marketplace `efa703d`: `docs/marca.md`, `README.md`, `src/brand/portal-stamp.json` (Portal `42a415b`),
  `src/styles/marketplace.css`.
- Portal, por su hoja: `docs/marcas/portal/hoja.md` (este repo `4a2f6335`).
