#!/usr/bin/env python3
"""Gancho PreToolUse de Agent/Task: rechaza un `gw-reviewer` salvo que su encargo empiece por «Sin /code-review».
La definición de `gw-reviewer` le manda correr `/code-review` aunque el encargo no lo nombre, y esa skill ya corre en un
fork limpio: envuelta, la revisión se paga dos veces (retro del 2026-12-24, Q-112; `.claude/gw/gw-orchestrate-dealer.md`,
«Las revisiones»). Se pide una marca fija al principio, y no se interpretan negaciones: una frase libre («no termines
sin /code-review») engañaría a cualquier patrón. Otra mención de la skill en el encargo también lo rechaza.

Lee el JSON del gancho en la entrada estándar; ante cualquier error deja pasar.
"""
import json
import re
import sys

MARCA = re.compile(r'\s*sin `?/code-review(?![\w-])`?', re.IGNORECASE)
MENCION = re.compile(r'(?<![\w/.-])/?code-review\b(?![/.]\w)', re.IGNORECASE)  # la skill, no una ruta que la contiene
MOTIVO = ('`/code-review` lo lanza la sesión principal, sin `gw-reviewer` alrededor: la skill ya corre en un fork limpio y '
          'así la revisión se paga dos veces. Para ganchos, guardas o concurrencia, el encargo del `gw-reviewer` empieza '
          'por «Sin /code-review: lee tú el diff.» y no vuelve a nombrar la skill '
          '(`.claude/gw/gw-orchestrate-dealer.md`, «Las revisiones»).')


def decision(datos):
    entrada = datos.get('tool_input') or {}
    encargo = entrada.get('prompt')
    if datos.get('tool_name') not in ('Agent', 'Task') or entrada.get('subagent_type') != 'gw-reviewer':
        return None
    if not isinstance(encargo, str):
        return None
    marca = MARCA.match(encargo)
    if marca and not MENCION.search(encargo, marca.end()):
        return None
    return {'hookSpecificOutput': {
        'hookEventName': 'PreToolUse',
        'permissionDecision': 'deny',
        'permissionDecisionReason': MOTIVO,
    }}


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
