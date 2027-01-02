# Questions

Questions for the user, one entry each; `python3 .claude/gw/scripts/questions.py` reads and rewrites this
file (format: header of scripts/questions.py). Answer by number: `questions.py answer "5. a, 6. ok"`.

## Q-1
- Refs: opt-ai-2026-11-30
- Status: answered
- Asked: 2026-11-30
- Question: gw-opt-ai 30-11 P1: ¿el trabajador espera y reintenta ante engine.low_memory al arrancar (y pausa la cola si no se libera) en vez de marcar el pedido como fallido?
- Recommendation: sí: es la que más pierde (35 pedidos fallados en 4 s el 28-11)
- Answer: ok
- Answered: 2026-11-30

## Q-2
- Refs: opt-ai-2026-11-30
- Status: answered
- Asked: 2026-11-30
- Question: gw-opt-ai 30-11 P2: ¿se añaden al registro la temperatura y el reloj de la GPU por llamada (inicio y máximo) para explicar la variación de s/paso?
- Recommendation: sí: coste bajo, campos opcionales, nada cambia en las imágenes
- Answer: ok
- Answered: 2026-11-30

## Q-3
- Refs: opt-ai-2026-11-30
- Status: answered
- Asked: 2026-11-30
- Question: gw-opt-ai 30-11 P3: ¿se repite el banco en frío (Z-Image 1024², s/paso 61,3 en la ronda, por encima de 58)?
- Recommendation: sí, al reanudar la cola y antes de Tarkor (3 imágenes, ~30 min)
- Answer: ok
- Answered: 2026-11-30

## Q-4
- Refs: opt-ai-2026-11-30
- Status: answered
- Asked: 2026-11-30
- Question: gw-opt-ai 30-11 P4: ¿el tope de FLUX pasa a expresarse por megapíxel y paso?
- Recommendation: sí: 50 s/(Mpx·paso), el equivalente de la regla aprobada a 6 pasos
- Answer: ok
- Answered: 2026-11-30

## Q-5
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: Cola del Portal, 60/61 (Voice): ya existen q909 y q1153; ¿se reutiliza o se regenera?
- Recommendation: entregar q1153 para la 61; para la 60, 2-3 candidatas nuevas en el grabado q1670 con q909 de referencia
- Answer: ok
- Answered: 2026-12-05

## Q-6
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: Cola del Portal, 38/39 (Model Atlas): vuelven a pedir el atlas, que falló cuatro rondas; ¿se insiste?
- Recommendation: un intento del atlas con las formas pintadas sobre q1670 (máximo 2-3); si no sale, proponer al Portal las boyas q1913/q1912
- Answer: ok
- Answered: 2026-12-05

## Q-7
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: Cola del Portal, 59/62 (monogramas GVT y GVA): ¿se dibujan por código?
- Recommendation: sí, SVG por código: el modelo no da letras fiables
- Answer: ok
- Answered: 2026-12-05

## Q-8
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: ¿Escribo ahora los pedidos de 57, 58, 60, 63 (y 38/39 según tu respuesta) y los encolo sin reanudar la cola?
- Recommendation: escribirlos ya y encolarlos detrás de lo que hay, con la cola en pausa
- Answer: ok
- Answered: 2026-12-05

## Q-9
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: ¿Apruebas los monogramas GVT (fila 59) y GVA (fila 62), nota 8,5, hoja en piloto/portal-marca/portal-web-final/59-62-monogramas-hoja.png?
- Recommendation: aprobarlos como están (puntas rectas) y copiarlos al Portal
- Answer: ok: GVT aprobado; GVA es el monograma de Artifacts (aprobado); el del ADE es GVADE
- Answered: 2026-12-05

## Q-10
- Refs: hojas-repos
- Status: answered
- Asked: 2026-12-05
- Question: ADE: ¿monograma GVADE en una línea (62b, 8,5) o en dos, GV sobre ADE (62c)? Hoja en piloto/portal-marca/portal-web-final/62b-gvade-hoja.png
- Recommendation: la de dos líneas (62c) como icono
- Answer: 62c
- Answered: 2026-12-05

## Q-11
- Refs: fix-0.8.1
- Status: answered
- Asked: 2026-12-05
- Question: Retro 2026-12-05: ¿aplico P1 (/code-review directo, sin gw-reviewer), P3 (filas fusionadas fuera de la tabla), P4 (leer-entero con fm.md y pending.md) y P5 (línea de worktrees)?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-05

## Q-12
- Refs: fix-0.8.1
- Status: answered
- Asked: 2026-12-05
- Question: P2: ¿aplico en 0.8.1 el repintado tras «Pasar a imagen libre» (await reload() en submit() de order-view.js)?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-05

## Q-13
- Refs: fix-0.8.1
- Status: answered
- Asked: 2026-12-05
- Question: P6: ¿traigo el soporte de Firefox por BiDi (0fc31f4) como tarea de 0.9.0?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-05

## Q-14
- Refs: fix-0.8.1
- Status: answered
- Asked: 2026-12-05
- Question: P7: ¿apunto para 0.10.0 un barrido de los dos leves de orders.py?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-05

## Q-15
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: «Descartar los N» propuestos: ¿con el total del pedido (como está) o por tanda (pide un filtro en el servidor)?
- Recommendation: dejarlo con el total del pedido
- Answer: ok
- Answered: 2026-12-05

## Q-16
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: ¿Vale el interruptor del descarte automático en Marca › Hoja › Aceptación?
- Recommendation: sí, ahí
- Answer: ok
- Answered: 2026-12-05

## Q-17
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: ¿El botón «Recalcular notas» entra en la 0.9.0?
- Recommendation: dejarlo para la versión siguiente; falta el backend
- Answer: ok
- Answered: 2026-12-05

## Q-18
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: El fallo por nota depende hoy del orden: la tanda [8, 3] suma un fallo y sale «fallida» aunque tenga un 8; la [3, 8] acaba a cero. ¿Cómo debe contar?
- Recommendation: que una tanda solo falle por nota si ninguno de sus intentos llega a 5 (un intento bueno posterior de la misma tanda quita el fallo)
- Answer: ok
- Answered: 2026-12-05

## Q-19
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: Sin calibrar, una nota menor de 5 ya suma fallos y puede bloquear un pedido (así lo dice el plan: «desde que exista la nota»). ¿Se mantiene?
- Recommendation: que la nota menor de 5 solo sume al contador con la nota calibrada (brand.gradeCalibrated); antes, informativa
- Answer: ok
- Answered: 2026-12-05

## Q-20
- Refs: nota-090
- Status: answered
- Asked: 2026-12-05
- Question: El plan pide nota informativa en lo libre de un proyecto con hoja y no está hecha. ¿Entra en la 0.9.0 o se aplaza?
- Recommendation: dejarla para la 0.10.0 y apuntarla en pendientes
- Answer: ok
- Answered: 2026-12-05

## Q-21
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: gw-opt-tokens P1 — La bitácora se sigue leyendo con cat/sed/head (28 lecturas en 4 sesiones de nota-090, ~660k arrastrados) aunque desde el 2026-11-29 se lee con recover.py --state. ¿Añado un gancho PreToolUse de Bash (en .claude/hooks/, del proyecto) que avise, sin bloquear, cuando un comando lea docs/handoff.md, y diga que el gancho de inicio ya da la bitácora? a) sí b) no
- Recommendation: a) sí: aviso sin bloquear, riesgo nulo
- Answer: a
- Answered: 2026-12-06

## Q-22
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: gw-opt-tokens P2 — docs/records/nota-marca-autoaprobacion.md (319 líneas) se leyó 13 veces en la sesión de notas del Portal (164k arrastrados). ¿Lo añado a GRANDES de leer-entero.py con la pista «sed -n 1,40p para la rúbrica; grep -n '<pedido>' para una nota»? a) sí b) no
- Recommendation: a) sí, en GRANDES de leer-entero.py y en un Bash que lo lea entero
- Answer: a
- Answered: 2026-12-06

## Q-23
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: gw-opt-tokens P3 — La principal va a 113-120k de media con techos de ~165k (ventana de compactación 200000). Bajarla a 160000 dejaría la media en ~95-100k (~15 % menos en la principal, ~7 M en estas 4 sesiones) a cambio de más compactaciones. a) bajar a 160000 b) dejarla
- Recommendation: b) no por ahora: los techos (~165k) ya están por debajo de 200k y bajarla traería más compactaciones con la tarea a medias; se vuelve a medir en la próxima versión
- Answer: b
- Answered: 2026-12-06

## Q-24
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: gw-opt-tokens P4 — ci-status.py --wait se lanzó 5 veces en primer plano (cada vuelta, ~113k de contexto) en vez de en segundo plano como dice AGENTS.md. ¿Lo apunto como coste conocido en gw-opt-tokens.md y en /gvig-portal? a) sí b) no
- Recommendation: a) sí: una línea en .claude/gw/gw-opt-tokens.md y en /gvig-portal
- Answer: a
- Answered: 2026-12-06

## Q-25
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: Rama de versión — ¿cómo se llama? a) version/X.Y.Z b) release/X.Y.Z c) otro
- Recommendation: a) version/<X.Y.Z>, por ejemplo version/0.9.0
- Answer: a
- Answered: 2026-12-06
- Changed: 2026-12-06, la persona prefiere `v/X.Y.Z` (más corto); `version/0.9.0` borrada y el PR #34 movido a `v/0.9.0`.

## Q-26
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: ¿Empieza ya con la 0.9.0? a) sí: version/0.9.0 desde main; nota-090 entra por PR y la 0.9.0 va a main por otro PR b) desde la siguiente versión
- Recommendation: a) sí: creo version/0.9.0 desde main, PR de nota-090 a ella y luego PR de version/0.9.0 a main
- Answer: a
- Answered: 2026-12-06

## Q-27
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: ¿Dónde va cada fase de «Antes de ir a main»? a) fase 1 en cada PR de trabajo → versión; fases 2-3, etiqueta y release en el PR versión → main b) las tres en cada PR
- Recommendation: a) fase 1 (revisión de código) en cada PR de trabajo a la rama de versión; fases 2 y 3, etiqueta y release en el PR de versión a main
- Answer: a
- Answered: 2026-12-06

## Q-28
- Refs: nota-090
- Status: answered
- Asked: 2026-12-06
- Question: Retro de nota-090 (docs/records/retro-2026-12-06-nota-090.md): R1 regla de ramas de versión en AGENTS.md y propuesta al flujo; R2 propuesta a gw-orchestrate-dealer; R3 apuntar el test intermitente cuando vuelva a salir; R4 barrido mock-nota de api-mock.js en la versión siguiente; R5 borrar el worktree fusionado. a) sí a todas b) di cuáles no
- Recommendation: a) sí a todas
- Answer: a
- Answered: 2026-12-06

## Q-29
- Refs: nota-090
- Status: answered
- Asked: 2026-12-07
- Question: ¿Se puntúan los borradores? Hoy puntúan, paran la tanda y se descartan.
- Recommendation: No: los borradores no se puntúan ni cuentan como fallo de tanda
- Answer: ok (recomendación)
- Answered: 2026-12-07

## Q-30
- Refs: nota-090
- Status: answered
- Asked: 2026-12-07
- Question: ¿Qué umbral usa la calibración de gimg grade? Hoy grade.PASS_SCORE; el descarte usa brand.discardBelow.
- Recommendation: Sí: con --project, discardBelow del proyecto; quitar orders.DISCARD_BELOW duplicado
- Answer: ok (recomendación)
- Answered: 2026-12-07

## Q-31
- Refs: gvsd
- Status: answered
- Asked: 2026-12-08
- Question: P-9b9n0p (galivelop-runtime): ¿aceptas integrar gimg con grun (candado de GPU, registro y grun doctor dentro de gimg doctor)?
- Recommendation: Aceptar. Es código de gimg, no imágenes: vendorizar grun, tomar 'gpu' antes de lanzar sd.cpp (punto 1), registrarse (2) y sumar grun.doctor a gimg doctor (3). El 4 (opcional) no. Cuesta una rama de versión propia, aprox. medio día de agente; la prueba en la Deck la hace la persona. Va después de cerrar el PR #39 (mock-nota).
- Answer: ok
- Answered: 2026-12-08

## Q-32
- Refs: gvsd
- Status: answered
- Asked: 2026-12-08
- Question: P-pjh5mp (galivelop-terminal): ¿aceptas hacer las 6 piezas del Instalador de GVTerm desde el monograma GVT aprobado (SVG, PNG, ICO, BMP de NSIS e imagen social)?
- Recommendation: Aceptar. Sale todo del monograma GVT ya aprobado (pieza 59): brand square, export a PNG/ICO, dos BMP de NSIS y una imagen social 1280×640 (la única que pide generar en gimg). Coste bajo: casi todo es exportar.
- Answer: ok
- Answered: 2026-12-08

## Q-33
- Refs: gvsd
- Status: answered
- Asked: 2026-12-08
- Question: P-q8wx2v (world-maker-fantasy): ¿aceptas generar las piezas E1, E2, E4 y E18 de Tarkor y pedir al Portal que E2 sea su portada?
- Recommendation: Aceptar. Cuatro piezas nuevas de Tarkor (avatar, cabecera 1500×500, cápsula, contactos) en gimg, revisadas con la nota de marca, más la petición al Portal con E2 como portada. Coste medio: generación en la cola de gimg, y van detrás de las piezas del Portal.
- Answer: ok
- Answered: 2026-12-08

## Q-34
- Refs: gvsd
- Status: answered
- Asked: 2026-12-08
- Question: P-efthe2 (galivelop-evaluator): ¿aceptas pasar a la hoja de marca del GVE las decisiones del 2026-12-01 (monograma «GVE» e icono el dial)?
- Recommendation: Aceptar. Es solo documentación: pasar a decididas las dudas 2-6 de docs/marcas/galivelop-evaluator/hoja.md en hojas-repos (monograma GVE, icono el dial 23b-icono-gve-a) y quitar los pendientes de R1 y R3. Coste muy bajo; lo primero que haría.
- Answer: ok
- Answered: 2026-12-08

## Q-35
- Refs: gvsd
- Status: answered
- Asked: 2026-12-08
- Question: P-f74xyc (galivelop-shared-dealer): ¿aceptas hacer el icono, los BMP del instalador y el arte de Steam de GVSDealer (R2-R5)?
- Recommendation: Aceptar, pero empezar cuando el Portal entregue P-2nwger (el monograma con #4391d7; hoy sigue abierta). R2, R4 y R5 son exportar desde el monograma; R3 (arte de Steam) se genera en gimg y va después.
- Answer: ok
- Answered: 2026-12-08

## Q-36
- Refs: P-f74xyc
- Status: answered
- Asked: 2026-12-08
- Question: Cabecera de Steam de GVSDealer: q2013 con las banderas recoloreadas a #4391d7 y sin marco (piloto/gvsdealer-final/pendiente/r3-cabecera-q2013-recolor.png). a) aprobarla; b) otro intento
- Recommendation: a: aprobarla; es la mejor de las seis (grabado y composición bien) y con las banderas ya en el acento queda en 8,5
- Answer: a
- Answered: 2026-12-08

## Q-37
- Refs: P-f74xyc
- Status: answered
- Asked: 2026-12-08
- Question: Fondo de biblioteca 1920×620: recorte de esa misma cabecera (r3-fondo-desde-q2013.png) en vez de q2014 (6,5) o q2018 (7). a) sí; b) otro intento generado
- Recommendation: a: sí; así fondo y cabecera son la misma escena, sin gastar GPU (la escala 1,45× apenas se nota en un fondo)
- Answer: a
- Answered: 2026-12-08

## Q-38
- Refs: P-f74xyc
- Status: answered
- Asked: 2026-12-08
- Question: Cápsula vertical 600×900: la mejor es q2012 recoloreada (r3-capsula-q2012-recolor.png, 7,5: agua clara y pintada, una bandera triangular). a) aceptarla así; b) img2img desde la cabecera; c) prompt nuevo desde cero
- Recommendation: b: un intento img2img (fuerza 0,45) desde la cabecera aprobada recompuesta en vertical, para que la cápsula case con las otras dos; unos 9 min de GPU
- Answer: b
- Answered: 2026-12-09

## Q-39
- Refs: P-f74xyc
- Status: answered
- Asked: 2026-12-08
- Question: Cápsula vertical 600×900 de GVSDealer: q2019 (piloto/gvsdealer-final/pendiente/r3-capsula-q2019-600x900.png), nota 8,5. a) aprobarla; b) otro intento con el mástil más bajo
- Recommendation: a: aprobarla; casa con la cabecera aprobada y el azul ya es el de la marca sin retoque; el único fallo es el mástil alto
- Answer: a
- Answered: 2026-12-08

## Q-40
- Refs: P-bktr0n
- Status: answered
- Asked: 2026-12-08
- Question: Petición nueva del Portal P-bktr0n: imágenes de Client Center, Client Catcher y Share Dealer (filas 65-72). a) aceptar y encolar (Tarkor sigue al final); b) rechazar
- Recommendation: a: aceptarla; son 8 piezas (2 portadas con 2-4 candidatas, 2 OG, 3 iconos SVG, 1 tarjeta), unas 12-16 imágenes, ~2 h de GPU; los 3 iconos salen de monogramas sin GPU
- Answer: a
- Answered: 2026-12-08

## Q-41
- Refs: P-gqhy1q
- Status: answered
- Asked: 2026-12-09
- Question: P-gqhy1q (Portal, filas 73-74): icono SVG de Tarkor y base del OG 1200×630, pasados del naranja #E0703A al oro #b8862b. a) aceptar: el icono se recolorea sin GPU (el SVG de q1417) y el OG se rehace con img2img desde q1438 con el acento en oro, después de P-bktr0n; b) aceptar solo el icono; c) rechazar
- Recommendation: a: el icono solo cambia de color y el OG parte de q1438, así que son unos minutos de GPU
- Answer: a
- Answered: 2026-12-09

## Q-42
- Refs: P-bktr0n
- Status: answered
- Asked: 2026-12-09
- Question: Catalejo de la 68/69: a) blanco roto grabado con anillas en tinta (como está la base); b) en color latón, con otra base y otro pedido
- Recommendation: a: el verde queda como único acento y es como está la base
- Answer: a
- Answered: 2026-12-10

## Q-43
- Refs: P-bktr0n
- Status: answered
- Asked: 2026-12-09
- Question: Icono 71 (GVSD): a) dejarlo como está, con las letras del monograma de GVSDealer (la línea SD sale más pequeña y la S algo cerrada); b) redibujarlo en la rejilla de 67/70 (GVADE 62c), sin GPU
- Recommendation: b: así los tres monogramas comparten la misma construcción
- Answer: b
- Answered: 2026-12-10

## Q-44
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: Recursos del proyecto: ¿son una lista que gimg calcula (lo entregado: raíz y aprobadas/ de cada carpeta de entrega; lo guardado en el taller: logos, SVG, lockups; las referencias que ya tiene la hoja; y cualquier archivo dentro de la raíz del proyecto que la persona añada por ruta), sin un registro nuevo?
- Recommendation: Sí: vista derivada, sin registro nuevo ni subir archivos desde la interfaz
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-45
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: Un intento elegido pero sin entregar vive en la carpeta de datos de gimg, fuera de la raíz del proyecto, y las referencias tienen que estar dentro. ¿«Usar como referencia» lo entrega antes solo, o pide entregarlo?
- Recommendation: Solo lo de dentro de la raíz; un intento elegido sin entregar muestra «Entrégalo primero» con el botón de entregar al lado
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-46
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: ¿Dónde se ven los recursos y qué se puede hacer con cada uno?
- Recommendation: Subpestaña Recursos (?s=recursos) en Marca: miniatura, origen, nota, si ya es referencia; acciones «Usar como referencia», «Quitar de referencias» y «Usar como capa» (solo intentos, lo que ya hace guardar plantilla)
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-47
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: En un proyecto hijo, acceptance.references se hereda entera (las listas sustituyen, no suman) y sus rutas son de la raíz del padre. Si el hijo añade una referencia, ¿qué pasa con las del padre?
- Recommendation: La lista pasa a ser propia del hijo, solo con las suyas, avisando de que deja de usar las N del padre; «Volver a heredadas» borra la propia
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-48
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: ¿Cómo se edita la hoja en la interfaz?
- Recommendation: Edición por ficha (botón «Editar» en paleta, registros, cierre y frase, vetos, tipos de pieza, aceptación, palabras), con campos y validación en el servidor; sin editor de JSON crudo
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-49
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: En un hijo, ¿editar un campo heredado lo sobrescribe en el marca.json del hijo, con «Volver a heredado» para deshacerlo?
- Recommendation: Sí: editar crea la clave en el archivo del hijo (pasa a «propio»); «Volver a heredado» la borra. Las excepciones de vetos del padre siguen sin poder quitarse desde el hijo
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-50
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: Al guardar, gimg escribe marca.json y regenera el bloque de hoja.md, pero hoy ninguna clave dice dónde está hoja.md (solo se pasa a mano con gimg brand md --write). ¿Clave nueva en la configuración, o siempre hoja.md junto a marca.json?
- Recommendation: Clave nueva brand.markdown (ruta de hoja.md dentro de la raíz); sin ella no se regenera y la interfaz lo dice
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-51
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: ¿Guardar comprueba que nadie cambió marca.json a mano mientras tanto, y guarda copia de la versión anterior para deshacer?
- Recommendation: Sí: guardar manda la versión de partida y se rechaza si el archivo cambió en disco; antes de escribir se guarda la anterior en los datos de gimg (últimas 10) con «Deshacer el último guardado»
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-52
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: Al guardar la hoja de un padre (el Portal), ¿se avisa de los hijos afectados antes de guardar, sin recalcular sus notas automáticamente?
- Recommendation: Sí: el diálogo de guardar lista los proyectos registrados que heredan (directos e indirectos); cada uno ve después el aviso «La marca ha cambiado, ¿recalcular las notas?» del paso 4, sin recalcular nada solo
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-53
- Refs: 0.10.0-p6
- Status: answered
- Asked: 2026-12-11
- Question: ¿Qué queda fuera de la edición: nombre, versión del esquema y herencia; y «Pedir hoja inicial a la bandeja», que marca.md §2.10 ponía en la 0.10 pero la bandeja es de la 0.11.0?
- Recommendation: Fuera: name, schemaVersion y extends no se editan desde la interfaz; «Pedir hoja inicial a la bandeja» va con la bandeja en la 0.11.0
- Answer: ok (recomendación)
- Answered: 2026-12-11

## Q-54
- Refs:
- Status: answered
- Asked: 2026-12-13
- Question: Hallazgo 6 de la revisión: si la persona aplica la respuesta con los formularios de siempre y luego pulsa «Aplicar», la tarea ya ha caducado porque el pedido cambió. ¿Una tarea respondida debe caducar por cambio del pedido, o solo avisar?
- Recommendation: Que una tarea ya respondida no caduque por cambiar el pedido (solo avisa 'el pedido cambió'); caduca solo la pendiente. Sin ejecutar la respuesta en el servidor (eso queda para después).
- Answer: ok
- Answered: 2026-12-13

## Q-55
- Refs:
- Status: answered
- Asked: 2026-12-14
- Question: P-1ksw3b (icono y tarjeta de Galivelop Marketplace, filas 75-76) está solo «vista»: ¿la aceptas? Encolé las piezas esta noche por tu orden de «generar todo», pero no cambié su estado en gvsd.
- Recommendation: Aceptar: son piezas del Portal y de la web corporativa, ya encoladas; lo único que cuesta es GPU. Si rechazas, se cancelan sus entradas de la cola.
- Answer: a
- Answered: 2026-12-14

## Q-56
- Refs:
- Status: answered
- Asked: 2026-12-14
- Question: P-mvhw87 (OG y portada de Inicio de la web corporativa) está solo «vista»: ¿la aceptas? Ocurre lo mismo: encolada, sin cambiar su estado en gvsd.
- Recommendation: Aceptar, igual que la anterior.
- Answer: a
- Answered: 2026-12-14

## Q-57
- Refs:
- Status: answered
- Asked: 2026-12-14
- Question: P-b55kqz (hoja de marca a voice-generator) está entregada (commit 6fa2b94): ¿la compruebo y la cierro con gvsd close?
- Recommendation: Cerrar: la entrega es un commit en su repo; la compruebo en una línea con gh antes.
- Answer: a
- Answered: 2026-12-14

## Q-58
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P1: ¿pongo al día las filas viejas de la bitácora y archivo portal-marca?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-17

## Q-59
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P2: ¿el paso 0 de ramas-version.md pide crear la rama de versión en segundo plano al empezar, y se propone al flujo no repetir el check sobre main?
- Recommendation: sí, las dos partes
- Answer: sí
- Answered: 2026-12-17

## Q-60
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P3: ¿el test del servicio pasa a esperar un archivo en lugar de segundos?
- Recommendation: sí, como tarea de la versión siguiente, y --wait-load al flujo
- Answer: sí
- Answered: 2026-12-17

## Q-61
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P4: ¿lectura-bash.py avisa del listado entero de pending.md, y se propone al flujo cambiar la orden?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-17

## Q-62
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P5: ¿qué leves entran en el barrido FM.K de appinstall.py?
- Recommendation: a-f dentro, g cerrado, en la versión siguiente junto a otro trabajo
- Answer: a-f dentro y g cerrado
- Answered: 2026-12-17

## Q-63
- Refs: 0.12.2
- Status: answered
- Asked: 2026-12-17
- Question: Retro 0.12.2, P6: ¿borro los 7 worktrees ya fusionados (las ramas se quedan) y creo .claude/gw.local.json?
- Recommendation: sí, si no hay otra sesión usándolos
- Answer: sí
- Answered: 2026-12-17

## Q-64
- Refs: 0.13.0
- Status: answered
- Asked: 2026-12-18
- Question: Retro 0.13.0, P1: ¿cada paso de «X.Y.Z en pasos» acaba con commit, bitácora y /clear en el plan, y propongo al flujo que el presupuesto de compactaciones superado sea una parada?
- Recommendation: sí, las dos partes
- Answer: sí, las dos partes
- Answered: 2026-12-18

## Q-65
- Refs: 0.13.0
- Status: answered
- Asked: 2026-12-18
- Question: Retro 0.13.0, P2: ¿quito el gw-reviewer de cada trozo cuando la revisión de bloque viene después (salvo ganchos, guardas y concurrencia), y un rango se revisa una sola vez?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-18

## Q-66
- Refs: 0.13.0
- Status: answered
- Asked: 2026-12-18
- Question: Retro 0.13.0, P3: ¿propongo al flujo que merge-branch.sh haga commit del ledger de métricas o lo ignore al exigir árbol limpio?
- Recommendation: sí, al flujo
- Answer: sí, al flujo
- Answered: 2026-12-18

## Q-67
- Refs: 0.13.0
- Status: answered
- Asked: 2026-12-18
- Question: Retro 0.13.0, P4: ¿creo GR.4, barrido de los 7 leves de la espera de la GPU (worker, engine_sdcpp, cli, service, ronda.sh, README), para la versión siguiente? ¿Cuáles entran?
- Recommendation: sí, los 7 en la versión siguiente
- Answer: sí, los 7 en la versión siguiente
- Answered: 2026-12-18

## Q-68
- Refs: 0.13.0
- Status: answered
- Asked: 2026-12-18
- Question: Retro 0.13.0, P5: ¿el selector recomienda sonnet medium para la sesión que reparte una versión por pasos, salvo diseño o causa no evidente?
- Recommendation: sí
- Answer: sí
- Answered: 2026-12-18

## Q-69
- Refs:
- Status: answered
- Asked: 2026-12-18
- Question: ¿Qué versión sigue? a) 0.13.1 con el barrido GR.4 (docs/plan/fm.md); b) 0.14.0 con el punto 4 de P-9b9n0p (base del servidor y lanzador de grun); c) otra cosa.
- Recommendation: a) GR.4 como 0.13.1: son siete leves de la espera de la GPU ya aprobados (Q-67), y los parches sobre la versión publicada van antes que lo nuevo
- Answer: a
- Answered: 2026-12-18

## Q-70
- Refs:
- Status: answered
- Asked: 2026-12-18
- Question: ¿Anuncio 0.13.0 a los demás repos con `gvsd announce 0.13.0`?
- Recommendation: Sí, ahora: la entrega de P-9b9n0p ya está en main y el aviso no cuesta nada
- Answer: ok
- Answered: 2026-12-18

## Q-71
- Refs: gvsd
- Status: answered
- Asked: 2026-12-21
- Question: P-vmtr1n (galivelop-terminal): gimg --json serve --status con schema, engine, worker, paused, model (y memoria) y job en curso. ¿a) aceptar, b) rechazar?
- Recommendation: a) aceptar: es pequeña (status() + health del servicio + docs/api.md + tests), cabe en una 0.13.2 por el flujo de ramas de versión; model/VRAM con null cuando el motor no lo diga
- Answer: a
- Answered: 2026-12-21

## Q-72
- Refs: gvsd
- Status: answered
- Asked: 2026-12-21
- Question: P-g9ab36 (Portal): portada 1600×900 (+ mini) y OG 1200×630 de Galivelop Share Dealer, filas 77-78, grabado sobre el mar q1670, acento #4391d7. ¿a) aceptar, b) rechazar?
- Recommendation: a) aceptar y encolar las dos piezas primeras (Portal primero en la cola), 3 candidatas de portada; generar cuando la GPU de la Deck esté libre
- Answer: a
- Answered: 2026-12-21

## Q-73
- Refs: gvsd
- Status: answered
- Asked: 2026-12-21
- Question: Orden si aceptas las dos: a) imágenes a la cola y P-vmtr1n en paralelo, b) solo P-vmtr1n, c) solo las imágenes
- Recommendation: a) imágenes encoladas primero (corren solas en la GPU) y la 0.13.2 de P-vmtr1n mientras tanto
- Answer: a
- Answered: 2026-12-21

## Q-74
- Refs: 0.15.0
- Status: answered
- Asked: 2026-12-21
- Question: 0.15.0, idiomas del instalador: a) es/en/gl, b) es/en como GVTerm
- Recommendation: a) es, en y gl, como la app (GVTerm solo tiene es y en); el idioma sale del sistema
- Answer: a (es y en: la app no tiene gl)
- Answered: 2026-12-21

## Q-75
- Refs: 0.15.0
- Status: answered
- Asked: 2026-12-21
- Question: 0.15.0, versión y release: a) misma versión y release que gimg, b) versión propia en installer/Cargo.toml y release aparte como GVTerm
- Recommendation: a) la misma versión y la misma release que gimg: un trabajo más en release.yml (o paquetes.yml al etiquetar) que añade el AppImage y el .deb al SHA256SUMS de la release
- Answer: a
- Answered: 2026-12-21

## Q-76
- Refs: 0.15.0
- Status: answered
- Asked: 2026-12-21
- Question: 0.15.0, formatos: a) AppImage y .deb, b) también el .exe de Windows ya
- Recommendation: a) solo Linux (AppImage y .deb); Windows y macOS siguen en F7
- Answer: a
- Answered: 2026-12-21

## Q-77
- Refs: 0.15.0
- Status: answered
- Asked: 2026-12-21
- Question: 0.15.0, pantallas: a) un panel único como GVTerm, b) asistente paso a paso
- Recommendation: a) un solo panel como GVTerm: estado (instalada y publicada), Instalar/Actualizar, Desinstalar con «conservar datos» marcado, progreso y Ayuda; sin asistente de varias pantallas
- Answer: a
- Answered: 2026-12-21

## Q-78
- Refs: 0.15.0
- Status: answered
- Asked: 2026-12-21
- Question: 0.15.0, compilar en la Deck: a) reutilizar la distrobox gvterm-dev, b) crear una gimg-dev propia, c) solo en el CI
- Recommendation: a) compilar y probar en local con installer/cargo.sh y la distrobox gvterm-dev que ya existe; el AppImage, solo del CI
- Answer: a
- Answered: 2026-12-21

## Q-79
- Refs: gvig-rename
- Status: answered
- Asked: 2026-12-21
- Question: Renombrar gimg → gvig (pending.md, 2026-12-09): ¿cuándo? a) antes del instalador gráfico, b) después
- Recommendation: a) antes del instalador: 0.15.0 = renombrar, 0.16.0 = instalador gráfico; así el instalador nace con gvig (orden, lanzador, carpetas, nombre del AppImage) y no hay que migrarlo después
- Answer: a
- Answered: 2026-12-21

## Q-80
- Refs: gvig-rename
- Status: answered
- Asked: 2026-12-21
- Question: Renombrar, alcance: a) completo, b) solo el nombre visible (textos y README)
- Recommendation: a) completo: orden gvig, paquete gvig/, python3 -m gvig, variables GVIG_*, ~/.config/gvig y ~/.local/share/gvig; el repo conserva su nombre (D38)
- Answer: a
- Answered: 2026-12-21

## Q-81
- Refs: gvig-rename
- Status: answered
- Asked: 2026-12-21
- Question: Renombrar, compatibilidad: a) alias gimg hasta la 1.0.0, b) corte limpio sin alias
- Recommendation: a) alias gimg hasta la 1.0.0: el lanzador gimg llama a gvig con un aviso y las GIMG_* se leen si no hay GVIG_*; aviso gvsd a Portal, GVTerm y grun con la fecha de retirada
- Answer: a
- Answered: 2026-12-21

## Q-82
- Refs: gvig-rename
- Status: answered
- Asked: 2026-12-21
- Question: Renombrar, datos (cola, intentos, registro de proyectos): a) mover al primer arranque y dejar enlace, b) copiar y dejar la vieja, c) a mano con una orden gvig migrate
- Recommendation: a) mover las carpetas al primer arranque de gvig si la nueva no existe y dejar un enlace en la vieja, solo con la cola parada (si hay trabajo en curso, no migra y lo dice)
- Answer: a
- Answered: 2026-12-21

## Q-83
- Refs: gvig-rename
- Status: answered
- Asked: 2026-12-21
- Question: Contrato de P-vmtr1n: a) schema gvig.status/1 ya, b) dejarlo en gimg.status/1
- Recommendation: a) llamarlo ya gvig.status/1 en la 0.14.0, que aún no se ha publicado: el Mod de GVTerm nace leyendo el nombre definitivo
- Answer: a
- Answered: 2026-12-21

## Q-84
- Refs: P-vmtr1n
- Status: answered
- Asked: 2026-12-21
- Question: Retro 0.14.0, P1 (al flujo): ¿merge-branch.sh y merge-main.py guardan y vuelven a unir solos el ledger de métricas (con test de que no pierde líneas)? a) sí, al flujo b) no
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-85
- Refs: P-vmtr1n
- Status: answered
- Asked: 2026-12-21
- Question: Retro 0.14.0, P2 (al flujo): ¿el encargo de gw-orchestrate-dealer pide devolver git show --stat HEAD y la principal lo contrasta? a) sí, al flujo b) no
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-86
- Refs: P-vmtr1n
- Status: answered
- Asked: 2026-12-21
- Question: Retro 0.14.0, P3: ¿se apunta en gw-opt-tokens.md que los arreglos de concurrencia de la cola van a Sonnet (con red-without-fix y revisión de los arreglos)? a) sí b) no, que sigan en Opus
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-87
- Refs: P-vmtr1n
- Status: answered
- Asked: 2026-12-21
- Question: Retro 0.14.0, P4 y P5: ¿apartado «Base colocada» en examples/portal/README.md y línea de «encolar desde la carpeta principal» en .claude/gw/gw-orchestrate-dealer.md? a) sí, las dos b) solo P4 c) ninguna
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-88
- Refs: P-vmtr1n
- Status: answered
- Asked: 2026-12-21
- Question: Retro 0.14.0, P6: ¿barrido GR.5 (2 leves de gimg/worker.py y el 125 de ronda.sh) dentro de 0.15.0? a) sí, en 0.15.0 b) versión propia después c) no
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-89
- Refs: P-q86f7j
- Status: answered
- Asked: 2026-12-21
- Question: Petición P-q86f7j (de galivelop-social-manage): ¿el instalador de 0.16.0 entrega un AppImage con ventana propia de Freya (freya-webview, WebKitGTK) que muestra la interfaz web actual? Se planea ya en docs/plan/fm.md y se construye solo si su prueba SM-97 sale bien (WebKitGTK no está en la Steam Deck: iría dentro del AppImage). a) aceptar así b) rechazar c) aceptar pero sin planear hasta que salga SM-97
- Recommendation: a
- Answer: a
- Answered: 2026-12-21

## Q-90
- Refs: P-agx27b
- Status: answered
- Asked: 2026-12-21
- Question: Petición P-agx27b de galivelop-social-manage: los AppImage de todas las apps viven en ~/Desktop/galivelop-apps/ (el instalador lo deja ahí; menú, icono y actualización apuntan a esa ruta). a) aceptar, b) rechazar
- Recommendation: a) aceptar: hoy no hay AppImage, así que basta apuntarlo como regla de 0.16.0 (el AppImage de gvig vive en ~/Desktop/galivelop-apps/; menú, icono y actualización apuntan ahí); cuesta una línea del plan ahora y se cumple al construir el instalador
- Answer: a
- Answered: 2026-12-21

## Q-91
- Refs: FM
- Status: answered
- Asked: 2026-12-21
- Question: Actualizar de 0.14.0 a 0.15.0 con 'gimg app update': la 0.14.0 exige gimg/__main__.py en el tarball y su lanzador corre 'python3 -m gimg'. a) paquete gimg/ de paso que reexporta gvig, b) publicar antes una 0.14.1 puente que acepte los dos, c) no se puede actualizar desde la app: reinstalar con install.sh
- Recommendation: a) un paquete gimg/ de paso en el árbol (gimg/__main__.py avisa por stderr de la retirada en 1.0.0 y corre gvig): la 0.14.0 acepta el tarball y su lanzador viejo (-m gimg) sigue funcionando hasta que el primer arranque de la 0.15.0 lo reescribe; se borra en la 1.0.0 con el alias. Sin publicar una 0.14.1 que nadie instalaría antes
- Answer: a
- Answered: 2026-12-21

## Q-92
- Refs: FM
- Status: answered
- Asked: 2026-12-21
- Question: Cuándo migra ~/.config/gimg y ~/.local/share/gimg a gvig (mover + enlace en la vieja, sin cola en curso): a) al arrancar la app o el servicio, b) en cualquier orden de gvig, c) solo con una orden explícita 'gvig app migrate'
- Recommendation: a) migra solo el arranque de la app y del servicio (gvig ui, gvig serve, gvig queue …) con un lock, y 'gvig doctor' dice si falta migrar y por qué; las órdenes de solo lectura no migran
- Answer: a
- Answered: 2026-12-21

## Q-93
- Refs: FM
- Status: answered
- Asked: 2026-12-21
- Question: Petición P-d4wrx4 de galivelop-models (usar gmod como fuente de los modelos y la máquina de gimg), en estado 'seen': a) aceptar para 0.15.0, b) rechazar, c) dejarla vista y decidir tras 0.15.0
- Recommendation: c) se mira tras cerrar 0.15.0: P-d4wrx4 (gmod como fuente de modelos y máquina) toca las mismas rutas que el paso 3 mueve; aceptarla ahora mezclaría dos cambios de carpetas en una versión
- Answer: c
- Answered: 2026-12-21

## Q-94
- Refs: P-q86f7j
- Status: answered
- Asked: 2026-12-23
- Question: Ventana propia de la app con Freya estable (0.5.4), ya sin freya-webview (retirado); la persona dice que JavaScript no tiene que ser el límite (2026-12-23): a) interfaz nativa en Freya sobre la API HTTP actual, en una versión propia y por partes; la 0.16.0 trae el instalador y la app sigue abriendo el navegador, b) conservar la interfaz web en una ventana aparte con wry (WebKitGTK), ya en la 0.16.0, c) seguir en el navegador, sin ventana propia
- Recommendation: a) sin WebKitGTK en el AppImage y en la línea de GVTerm; la API ya separa la interfaz del servidor. Coste: rehacer unas 7.500 líneas de JS y CSS (los editores de recorte, composición y retoque son lo difícil) y mantener las dos interfaces mientras dure; por eso no cabe en la 0.16.0. Orden: cola y galería, pedidos y puntuación, editores al final. Cambia lo acordado en P-q86f7j (no rehacer la interfaz): hay que contarlo en su hilo
- Answer: a
- Answered: 2026-12-23

## Q-95
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P1: al cerrar un paso, la petición de /clear dice el modelo del paso siguiente (docs/ramas-version.md)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-96
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P2: en un renombrado mecánico, el revisor lee solo lo que queda tras aplicar la misma sustitución al árbol de antes (REVIEW.md)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-97
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P3: el cuerpo del PR se escribe en una llamada y la orden que lo crea va sola, con ruta literal, en la siguiente (.claude/gw/pr.md)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-98
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P4: ninguna imagen se entrega a otro repo sin su nota escrita (AGENTS.md, Reglas del proyecto)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-99
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P5: si la sesión corre en la Deck, el agente ensaya con copia y pide permiso para la prueba real (AGENTS.md, Reglas del proyecto)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-100
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P6: barrido GR.6 de gvig/appinstall.py (cinco leves) dentro de la 0.16.0
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-101
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Retro 0.15.0 P7: actualizar el flujo a la 0.11.0 con /gw-update, como tarea aparte antes de la 0.16.0
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-102
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Con la retro decidida: PR de v/0.15.0 a main, fusionarlo con el CI en verde y publicar la release v0.15.0
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-103
- Refs: P-kv6m4d
- Status: answered
- Asked: 2026-12-23
- Question: P-kv6m4d (GVV-9): aceptar y dibujar las tres tomas en esta Deck; no se suben a un repo público
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-104
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Turno de CPU de gvrun (checkWrapper, A-04ck1j) en .claude/gw.json tras publicar la 0.15.0, con el /gw-update a la 0.11.0
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-105
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Apartar ~/.local/state/galivelop/resources.json (gvrun.resources/0), que impide generar a gvig: renombrado a resources.json.apartado
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-106
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Publicar la 0.15.0 como está, con el fallo de resources.json dicho en las notas, y arreglarlo en la 0.15.1 con la copia nueva de gvrun
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-107
- Refs: FM
- Status: answered
- Asked: 2026-12-23
- Question: Petición a galivelop-runtime: aceptar los dos nombres de formato y etiquetar una versión (P-91a8zn)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-23

## Q-108
- Refs: P-wf1y7h
- Status: answered
- Asked: 2026-12-23
- Question: P-wf1y7h (GVV-9): aceptar las 8 ilustraciones y 2 capturas de la presentación del canal, antes del /gw-update
- Recommendation: a: aceptar y hacer solo consola y cierre, y parar hasta que contesten
- Answer: a
- Answered: 2026-12-23

## Q-109
- Refs: P-wf1y7h
- Status: answered
- Asked: 2026-12-23
- Question: P-wf1y7h: consola (9) y cierre (8,5), retocadas: entregar las dos (a), o hacer un tercer intento de cierre antes de entregar (b)
- Recommendation: a: entregar las dos y parar hasta que contesten
- Answer: a
- Answered: 2026-12-23

## Q-110
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-23
- Question: gw-update 0.10.2 a 0.11.0: aplicar (120 archivos del flujo, incluidos .githooks y .claude/gw/scripts), reponer a mano el cambio propio de commit-message.py (Next:), poner checkWrapper de gvrun y core.hooksPath relativo (a), o aplicar sin checkWrapper (b)
- Recommendation: a: aplicar todo
- Answer: a
- Answered: 2026-12-23

## Q-111
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P1: Petición a galivelop-workflow por el push que sube un commit sin comprobar, y regla provisional en AGENTS.md (a), o solo la Petición (b)
- Recommendation: a: las dos cosas
- Answer: a
- Answered: 2026-12-24

## Q-112
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P2: gancho del proyecto que rechaza un gw-reviewer que lance /code-review (toca .claude/settings.json)
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-24

## Q-113
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P3: pedidos de más de dos imágenes a subagentes, y /clear entre tareas cuando un pedido queda esperando
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-24

## Q-114
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P4: el aviso de imágenes sueltas cubre también piloto/
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-24

## Q-115
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P5: enviar al flujo el cambio propio de commit-message.py en la misma Petición
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-24

## Q-116
- Refs: gw-0.11.0
- Status: answered
- Asked: 2026-12-24
- Question: Retro 0.11.0, P6: no barrer score-chip.js y pasar sus cinco leves a los requisitos de la interfaz en Freya
- Recommendation: ok
- Answer: ok
- Answered: 2026-12-24

## Q-117
- Refs: P-tkp2qw
- Status: answered
- Asked: 2026-12-25
- Question: ¿Entrenamos el LoRA de Tarkor con las imágenes de ChatGPT? Las condiciones de OpenAI prohíben usarlas para modelos que compitan con OpenAI y no aclaran si un LoRA privado de estilo cuenta. a) solo para el LoRA de prueba, privado, y el que se use en el juego con imágenes propias aprobadas; b) también para el del juego, asumiendo la duda; c) no, solo como referencia visual.
- Recommendation: a
- Answer: a
- Answered: 2026-12-28

## Q-118
- Refs: P-vshj44
- Status: answered
- Asked: 2026-12-27
- Question: ¿Se acepta P-vshj44 (vídeo de la voz: mar en horizontal y vertical, boya y campana, con el grabado de la portada)?
- Recommendation: aceptarla, detrás de lo ya aceptado; no trae fecha; cuatro piezas, primero solo el mar
- Answer: sí, aceptarla
- Answered: 2026-12-27

## Q-119
- Refs: P-fnrhza
- Status: answered
- Asked: 2026-12-27
- Question: ¿Se acepta P-fnrhza (vídeo del organillo: máquina, marco, cartón y dos manos)?
- Recommendation: aceptarla, detrás de P-9nygag; organillo antes del 12-01 y lo demás antes del 20-01
- Answer: sí, aceptarla
- Answered: 2026-12-27

## Q-120
- Refs: P-0v0ge9
- Status: answered
- Asked: 2026-12-27
- Question: ¿Se acepta P-0v0ge9 (quinta figura del taller, quien lleva la fragua, para el 20-01)?
- Recommendation: aceptarla, detrás de las cinco de Gorhorn; el método y las bases del taller ya están
- Answer: sí, aceptarla, detrás de las cinco de Gorhorn
- Answered: 2026-12-27

## Q-121
- Refs: P-3t08pr
- Status: answered
- Asked: 2026-12-30
- Question: ¿Acepto P-3t08pr, de galivelop-anime-generator: cuatro fijas de la Zense Ceniza en vuelo (alas arriba, medias, abajo y planeo), con fondo transparente?
- Recommendation: Sí, detrás de las poses del niño de P-hrfeqw, con el 3 de enero como objetivo sin garantía
- Answer: sí, en cola después de acabar lo demás
- Answered: 2026-12-30

## Q-122
- Refs: P-hrfeqw
- Status: answered
- Asked: 2026-12-30
- Question: Fondo de la apertura (fondo-7, 8/10, agotadas las 6 pruebas): a) rehacer solo la franja del poblado (más chozas, fuera la casa grande con ventanas y la llama suelta) y subir a 2688; b) darlo por bueno como está y solo subirlo a 2688; c) replantear el fondo
- Recommendation: a) Rehacer de cerca la franja del poblado sobre fondo-7 y subir a 2688
- Answer: c: rehacerlo entendiendo cómo se llega a la calidad de la referencia (Gorhorn sentado), no repitiendo en la misma línea; y sacar reglas de nota en un método reutilizable
- Answered: 2026-12-30

## Q-123
- Refs: P-hrfeqw
- Status: answered
- Asked: 2026-12-31
- Question: ¿Vale fondo-10 como fondo de la apertura de Tarkor? a) sí, se avisa a anime y sigo con las poses; b) sí, pero deshaciendo antes la fila de chozas de delante; c) no, di qué falla y qué nota le das
- Recommendation: a
- Answer: a: aprobado tal como está, con un 6/10; faltan las huellas detrás de Gorhorn; no dedicarle más tiempo ahora, se mejorará al hacer las imágenes para el juego
- Answered: 2026-12-31

## Q-124
- Refs:
- Status: answered
- Asked: 2026-12-31
- Question: Categorías por tipo de contenido en gvig: ¿a) en la 0.17.0, antes de la interfaz nativa en Freya, o b) después de ella?
- Recommendation: a: antes; es la base de GVIG-Fantasy y así la interfaz nueva nace ya con las categorías
- Answer: a
- Answered: 2026-12-31

## Q-125
- Refs: P-71kwem
- Status: answered
- Asked: 2026-12-31
- Question: P-71kwem: dos bocetos rápidos (mano-intro y corte-mar) para elegir la miniatura del vídeo de GVTerm, antes del 5-01. ¿Aceptar?
- Recommendation: sí, intercalados cuando no haya nada de la apertura pintándose
- Answer: sí
- Answered: 2026-12-31

## Q-126
- Refs: P-ehs9ay
- Status: answered
- Asked: 2026-12-31
- Question: P-ehs9ay: 14 fijas para el vídeo «Grito mi nombre» (14-01), del Aullador Rojo y de Gorhorn. ¿Aceptar?
- Recommendation: sí, por partes y detrás de P-hrfeqw: muestra de aullador-salto-2 y tormenta-roja con objetivo 4-01 sin garantía; del resto, fecha después de verla
- Answer: sí
- Answered: 2026-12-31

## Q-127
- Refs: P-d9wve2
- Status: answered
- Asked: 2027-01-01
- Question: P-d9wve2 (Grito mi nombre, escena 9; unas 20 imágenes, quieren la prueba el 4-01 y el resto el 9-01; el vídeo sale el 14-01): ¿a) aceptar por partes, b) aceptar entera o c) rechazar?
- Recommendation: a) aceptar por partes: primero la prueba de la luz de noche y 2-3 diseños del enemigo, sin fecha asegurada; el resto, tras verlos
- Answer: a
- Answered: 2027-01-01

## Q-128
- Refs: P-hrfeqw
- Status: answered
- Asked: 2027-01-02
- Question: ¿Vale el poblado montado (pendiente/apertura/poblado-nuevo-con-el-nino.png) como fondo definitivo de la apertura?
- Recommendation: sí: 8, cumple el pedido; los senderos se marcan si los quiere
- Answer: sí
- Answered: 2027-01-02

## Q-129
- Refs: P-ehs9ay
- Status: answered
- Asked: 2027-01-02
- Question: ¿Se corrige la postura del salto (pendiente/grito/aullador-salto-SIN-PINTAR.png) antes de pintarlo?
- Recommendation: sí: girarlo más hacia cámara, patas delanteras estiradas y abiertas, orejas atrás; luego enseñarlo otra vez sin pintar
- Answer: sí
- Answered: 2027-01-02

## Q-130
- Refs: P-hrfeqw
- Status: answered
- Asked: 2027-01-02
- Question: ¿Apruebas la pose alzando (tercera de pendiente/apertura/secuencia-cuatro-poses-fondo-nuevo.png) para entregarla a galivelop-anime-generator?
- Recommendation: sí: 8 de cumplimiento; túnica, cinturón, mancha, cuentas y pies iguales que en las vecinas
- Answer: sí
- Answered: 2027-01-02

## Q-131
- Refs: P-ehs9ay
- Status: answered
- Asked: 2027-01-02
- Question: ¿Apruebas la postura del salto (pendiente/grito/aullador-salto-2-SIN-PINTAR.png) para pintarla, corrigiendo antes la oreja cercana?
- Recommendation: sí: la postura vale; estrechar y echar atrás la oreja cercana antes de pintar
- Answer: sí
- Answered: 2027-01-02

## Q-132
- Refs: P-ehs9ay
- Status: answered
- Asked: 2027-01-02
- Question: ¿Apruebas el salto pintado (pendiente/grito/aullador-salto-PINTADO-1.png), oscureciéndolo hacia rojo y a contraluz al recortarlo?
- Recommendation: sí, oscureciendo al recortar hacia rojo oscuro y a contraluz, sin repintar
- Answer: sí
- Answered: 2027-01-02

## Q-133
- Refs: P-ehs9ay
- Status: answered
- Asked: 2027-01-02
- Question: ¿Entrego el salto recortado y la tormenta roja al vídeo?
- Recommendation: sí: el recorte cumple el pedido y la tormenta casa con él
- Answer: sí, aunque no estoy muy contento; se irá mejorando en el futuro, pero entrégalo
- Answered: 2027-01-02
