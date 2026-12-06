#!/usr/bin/env python3
"""Gancho PreToolUse de Bash: avisa, sin bloquear, cuando un comando lee con cat/head/sed/less/nl/tac/more la bitácora
o la rúbrica de nota, y dice cómo leer menos. `whole-read.py` del flujo no los avisa (la bitácora pesa menos de
`wholeReadWarnBytes` y los rangos de la rúbrica no cuentan); en `nota-090` fueron 28 lecturas de la bitácora (~660k
arrastrados) y 13 de la rúbrica (164k): `.claude/gw/gw-opt-tokens.md`, Q-21 y Q-22.

Lee el JSON del gancho en la entrada estándar; ante cualquier error deja pasar (un gancho no rompe la sesión).
"""
import json
import re
import sys

VIGILADOS = {
    'docs/handoff.md': 'la bitácora ya la da el gancho de inicio; si hace falta otra vez, '
                       '`python3 .claude/gw/scripts/recover.py --state` (o `grep -n` de la fila que busques)',
    'docs/records/nota-marca-autoaprobacion.md': 'la rúbrica son las líneas 1-23 (`sed -n 1,23p`, una vez por sesión); '
                                                 'una nota, `grep -n \'<pedido o q>\'` del archivo',
}
LECTORES = r'\b(?:cat|head|sed|less|more|nl|tac|bat)\b'


def decision(datos):
    if datos.get('tool_name') != 'Bash':
        return None
    orden = (datos.get('tool_input') or {}).get('command')
    if not isinstance(orden, str):
        return None
    orden = re.sub(r"<<-?\s*\\?(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?:\n|$)", '\n', orden, flags=re.S)
    avisos = {}
    for trozo in re.split(r'[;&|\n]', orden):
        if not re.search(LECTORES, trozo) or re.search(r'\bsed\s+-i', trozo):
            continue
        for ruta, pista in VIGILADOS.items():
            if ruta in trozo:
                avisos[ruta] = f'{ruta}: {pista}.'
    if not avisos:
        return None
    return {'hookSpecificOutput': {'hookEventName': 'PreToolUse',
                                   'additionalContext': 'Lectura que se arrastra en cada llamada. ' + ' '.join(avisos.values())}}


def main():
    try:
        datos = json.loads(sys.stdin.read() or '{}')
        salida = decision(datos) if isinstance(datos, dict) else None
    except Exception:  # noqa: BLE001 — falla abierto
        return 0
    if salida:
        print(json.dumps(salida, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
