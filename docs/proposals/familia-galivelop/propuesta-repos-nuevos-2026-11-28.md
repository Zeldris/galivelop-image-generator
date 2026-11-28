# Familia Galivelop: acento y motivo de los siete repos nuevos (2026-11-28)

**Estado:** acentos y motivos elegidos por el agente (delegado) y **aprobados por la persona el 2026-11-28**. Encolados: iconos 23 y og etapa 1 (24j) en la cola de gimg, entradas 1520-1568; la etapa 2 (24k) espera a elegir la mejor de cada 24j.

Los siete repos no tienen hoja ni piezas. Como el resto de `galivelop-*`, heredan la hoja del Portal
(`examples/portal/marca.json`): mar cerúleo `#0072a8`, papel `#fbfcfd`, tinta `#13212b`; solo cambia el acento, que
ocupa el sitio del alga en «a touch of …». El motivo es un objeto pequeño sobre el agua, en el tercio derecho, con el
acento en una sola parte.

Acentos ya usados en la familia: Portal alga `#5d7a6a`, developer `#0e9a93`, image-generator `#7c5cd6`,
voice-generator `#d9467a`, workflow `#3d6fd9`, evaluator `#b4c424`. Fuera de la familia: Tarkor oro `#b8862b`,
toVeriAI musgo `#2d6a4f`.

## Tabla

| Repo | Qué es | Acento | Motivo icono | Motivo og | Por qué |
|---|---|---|---|---|---|
| galivelop-artifacts | `gart`: artefactos JSON que declaran su tipo y se validan contra un esquema; el contrato entre herramientas | cobre `#b0683a` | hoja con la esquina doblada y un sello redondo en la esquina inferior | botella de vidrio tumbada con una hoja enrollada dentro; el tapón, en cobre | lo que viaja entre herramientas cerrado y sellado; el cobre es el lacre |
| galivelop-client-catcher | inteligencia comercial B2B: oferta e ICP, evidencias con procedencia, puntuación determinista y explicable | esmeralda `#159a5c` | flotador redondo de pesca con su varilla y dos ondas | flotador redondo; la mitad superior, en esmeralda | la señal que avisa de que hay algo, sin red: el producto no atrapa contactos |
| galivelop-forge | `gforge`: fábrica de datos y ajuste fino, la «escalera de mejora» (prompt, Modelfile, LoRA, DPO) | bermellón `#dc4a2c` | yunque de perfil, un solo contorno | escalera de madera flotando; el peldaño de arriba, en bermellón | el yunque nombra la forja; la escalera es la del producto, y el bermellón, el hierro al rojo |
| galivelop-models | `gmod`: Model Atlas, catálogo versionado y verificable de modelos locales y máquinas | orquídea `#b455c8` | libro abierto con cinta marcapáginas | libro abierto flotando; la cinta, en orquídea | el atlas es un libro; la cinta marca la versión por la que se va |
| galivelop-runtime | `grun`: cola, trabajador, candado compartido de la máquina y turno de Ollama | ámbar `#e3a008` | salvavidas de aro con cuatro bandas | salvavidas de aro; las cuatro bandas, en ámbar | un aro que solo sostiene a uno cada vez, como el candado; ámbar de «espera tu turno» |
| galivelop-watch | `gvwatch`: informes de solo lectura de los registros de `gvc watch` (duración, temperaturas, memoria, pausas) | naranja `#e8801a` | catalejo de tres tramos en diagonal | catalejo flotando; la banda del extremo ancho, en naranja | mirar sin tocar; el naranja es el de la temperatura |
| galivelop-worlds | `gworld`: kit para mundos de ficción vivos (motor por turnos, mapa por semilla, lore, verificador de canon) | verde hoja `#5aa832` | isla en curvas de nivel con un punto en el centro | islote visto desde arriba con curvas de nivel; la mancha central, en verde | un mundo es un sitio con relieve; el Portal ya usa el mapa plegado (`07e-icono-mundos`) |

Tonos que calcula `gimg.brandsheet.accent_tones` (texto sobre papel claro / sobre oscuro): cobre `#a96234` /
`#b76e40`; esmeralda `#03864e`; bermellón `#d14021`; orquídea `#aa4bbe`; ámbar `#9b6c0a`; naranja `#b25f03`; verde
hoja `#3a8501`.

## Lo que conviene mirar antes de aprobar

- **El lado cálido va cargado:** cobre, bermellón, naranja y ámbar son cuatro de siete. El cobre es el más flojo y el
  primero que cambiaría (alternativa: un pizarra azulado o un rosa palo).
- **Naranja de watch** queda cerca de la arcilla antigua de Tarkor (`#e0703a`) y **ámbar de runtime** comparte tono con
  el oro de Tarkor (`#b8862b`). No son de la familia, pero conviven en el Portal.
- **Dos verdes nuevos** (esmeralda y hoja) más el chartreuse de evaluator y el alga del Portal: se distinguen en la
  ficha, menos en un icono de 24 px.
- **Palabras que se evitan** por los vetos náuticos del Portal: el flotador nunca es «buoy» y el salvavidas es
  «life ring». «Fishing float» y «life ring» no están vetados hoy; si las imágenes salen como boyas, se cambia el
  motivo.
- **forge** usa dos motivos (yunque en el icono, escalera en el og): el yunque no flota y la escalera no se lee a 24 px.

## Pedidos escritos (sin encolar)

En `examples/portal/orders/marca/`, con la receta de dos etapas de developer (`24f` y `24g`) y la de iconos (`23`):

- `23-icono-<repo>.json`: perfil `icono`, count 3, un solo color sobre croma `#00ff00`.
- `24j-og-<repo>-flux.json`: etapa 1, FLUX, perfil `social`, count 4.
- `24k-og-<repo>-img2img-50.json` y `-60.json`: etapa 2, plantilla con
  `initImage: "referencias/24j-og-<repo>-qPENDIENTE.png"` y `strength` 0.5 y 0.6, count 2. Antes de encolar se pone el
  número de cola del boceto elegido.

`<repo>` es `artifacts`, `client-catcher`, `forge`, `models`, `runtime`, `watch` y `worlds`. Semillas: 5311-5371
(iconos), 5411-5471 (etapa 1) y 5511-5576 (etapa 2).

## Falta

- La decisión de la persona sobre acento y motivo de cada repo.
- Con eso, `examples/<repo>/` con `galivelop-images.json` y `marca.json` (`extends: "portal"`), como
  `examples/galivelop-evaluator/`.
