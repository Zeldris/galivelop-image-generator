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
