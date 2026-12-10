# Cola del pedido del Portal del 2026-12-08 (P-bktr0n, filas 65-72)

Fuente: petición `P-bktr0n` del buzón (`gvsd show P-bktr0n`), del Portal (`Zeldris/Portal-Galivelop`, rama
`claude/productos-clientes`, `docs/records/pedido-generador-2026-12-08.md`; solo lectura). Client Center (GVCE) y Client
Catcher (GVCC) pasan a productos; Share Dealer (GVSDealer) entra en «Próximamente».

Estilo común, el de `cola-portal-2026-12-04.md`: grabado rico sobre el mar q1670, como q1779; el motivo, un objeto físico
dentro del agua; el acento del producto en el sitio del verde alga; **sin texto, números, papeles legibles ni cifras**;
sin degradados, desenfoques ni esquinas redondeadas. Portadas y tarjeta: perfil `portada` (1344×768 → 1600×900), tercio
inferior e izquierdo de agua tranquila, más `-mini` 720×405. OG: perfil `social` (1200×630), tercio izquierdo tranquilo.
Un intento por pedido (semillas 6501, 6601, 6801, 6901, 7201), img2img a 0,55 sobre formas pintadas
(`bases-cola-portal-2026-12-08.py`, bases en `examples/portal/referencias/`). Al encolar no había nada generado; el pedido está **cerrado** (ver «Cierre»).

## Cierre (2026-12-10)

`P-bktr0n` entregada (`a00ca52`) y cerrada por el Portal; los iconos 67, 70 y 71 se entregaron con `P-v6t8a8`
(`34aba16`), el 71 redibujado en la rejilla de 67 y 70 (Q-43 b). Archivos e intentos en
`entregas/portal-productos/LEEME.md`. Lo de abajo es el registro de cómo se encoló.

## Cola, por orden

| # | Fila | Pieza | Acento | Motivo | Destino en el Portal | Estado |
|---|---|---|---|---|---|---|
| 1 | 65 | Client Center, portada + `-mini` | `#56708C` | cuaderno de bitácora cerrado, con su cinta, sobre una balsa de troncos; mástil con banderín; aros en el agua | `src/img/galivelop-client-center/65-portada-client-center.png` | entregada: q2030 (65-c) |
| 2 | 66 | Client Center, OG | `#56708C` | el cuaderno sobre su balsa, a la derecha | `tools/og/fuentes/galivelop-client-center/og-base.png` | entregada: q2021 |
| 3 | 67 | Client Center, icono SVG | `#56708C` | monograma **GVCE** en dos líneas (GV sobre CE), trazo 12/128, una tinta, sin fondo | `public/productos/galivelop-client-center/icono.svg` | entregada (SVG por código, P-v6t8a8) |
| 4 | 68 | Client Catcher, portada + `-mini` | `#159A5C` | catalejo apoyado en una boya de bola, apuntando a tres islotes en la parte alta; el del medio, con banderín | `src/img/galivelop-client-catcher/68-portada-client-catcher.png` | entregada: q2050 (68-c) |
| 5 | 69 | Client Catcher, OG | `#159A5C` | el catalejo sobre su boya, a la derecha, apuntando al islote del banderín | `tools/og/fuentes/galivelop-client-catcher/og-base.png` | entregada: q2052 (69-c) |
| 6 | 70 | Client Catcher, icono SVG | `#159A5C` | monograma **GVCC** en dos líneas (GV sobre CC), como el 67 | `public/productos/galivelop-client-catcher/icono.svg` | entregada (SVG por código, P-v6t8a8) |
| 7 | 71 | Share Dealer, icono SVG | `#4391d7` | monograma **GVSD**: las letras del monograma entregado a GVSDealer (P-f74xyc), sin su cuadrado de fondo y en una tinta | `public/proyectos/galivelop-shared-dealer/icono.svg` | entregada (SVG por código, P-v6t8a8) |
| 8 | 72 | Share Dealer, tarjeta (1600×900 → 720×405) | `#4391d7` | faro de práctico en un muelle, a la derecha; dos boyas unidas por un cabo y una botella con mensaje entre las dos; banderín y banda del faro en el acento | `src/img/galivelop-shared-dealer/72-tarjeta-shared-dealer.png` | entregada: q2024 |

## Encolado el 2026-12-09 (sin generar)

- **Cola:** en pausa y sin servicio; solo estas cinco entradas esperan, en este orden (por `position` de
  `queue list --json`, 2020-2024): #2020, #2021, #2022, #2023, #2024; unos 34 min (estimado del motor: 394-417 s por intento). Se
  encoló con `GIMG_AUTOSTART=0` para no arrancar el servicio desde el sandbox, y la cola se dejó en pausa (no lo estaba).
  `gimg queue resume` solo con el servicio del equipo vivo: lo hace la persona.
- **Horizonte de la 68/69:** el mar q1670 está visto desde arriba y no tiene horizonte ni cielo. Las «tres islas en el
  horizonte» son tres islotes pequeños de roca en la franja alta de la imagen, dentro del mismo mar grabado, con el
  catalejo apuntando hacia arriba a la izquierda, al del medio. El prompt pide que el mar siga detrás de los islotes hasta
  el borde: ni línea de horizonte ni cielo.
- **Latón de la 68/69:** el catalejo va en blanco roto grabado con anillas en tinta, no en color latón, para que el
  verde del banderín sea el único acento, como en el resto de la serie. Si la persona quiere latón, es otro pedido.
- **Acento de la 65/66:** el pizarra `#56708C` queda cerca de los azules del mar; va en el banderín y en la cinta del
  cuaderno para que se vea. Mirar al revisar si se distingue.
- **Acento de la 72:** el azul `#4391d7` sobre el mar cerúleo apenas contrasta en un banderín: va también en una banda
  plana del faro, sobre blanco roto.
- **Iconos 67, 70 y 71:** en `piloto/portal-marca/portal-web-final/`, sin GPU:
  `galivelop-client-center/svg/67-icono-client-center-gvce.svg`,
  `galivelop-client-catcher/svg/70-icono-client-catcher-gvcc.svg` y
  `galivelop-shared-dealer/svg/71-icono-shared-dealer-gvsd.svg`. 67 y 70 usan la rejilla y las letras de GVADE (62c): GV
  arriba, dos letras abajo al mismo ancho, `viewBox` recortado al dibujo (104×128). El 71 reúsa las letras de
  `entregas/gvsdealer/monograma-gvsd.svg`, con remates rectos e ingletes en vez de redondos y trazo 8/84 (≈ 12/128); su
  segunda línea es más pequeña que la primera y la S queda más cerrada que las letras de 67 y 70. Los tres se leen a
  32 px (comprobado con `rsvg-convert`). No han pasado por `brand trace`: son vectores escritos a mano, como 59 y 62c.
- **Mirar al revisar:** que la tapa y el canto del cuaderno no traigan letras; que el catalejo no salga como un cañón;
  que los islotes no se conviertan en barcos ni velas; que la botella de la 72 se lea a 720×405.

Al acabar cada pieza: apuntar su intento (`q…`) en la columna «Estado» y devolverlo en la Entrega de `P-bktr0n`.
