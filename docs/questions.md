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
