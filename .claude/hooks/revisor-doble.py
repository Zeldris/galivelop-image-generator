#!/usr/bin/env python3
"""Gancho PreToolUse de Agent/Task: rechaza un `gw-reviewer` cuyo encargo pide `/code-review`. Esa skill ya corre en un
fork limpio y la lanza la sesión principal; envuelta en un `gw-reviewer`, la revisión se paga dos veces (retro del
2026-12-24, Q-112; `.claude/gw/gw-orchestrate-dealer.md`, «Las revisiones»). Un `gw-reviewer` que lee el diff él mismo
(ganchos, guardas, concurrencia) pasa, también si el encargo dice «sin /code-review».

Lee el JSON del gancho en la entrada estándar; ante cualquier error deja pasar.
"""
import json
import re
import sys

PIDE = re.compile(r'(?<![\w/.-])/code-review\b')
NIEGA = re.compile(r'\b(?:sin|without|no (?:lances|uses|corras|ejecutes)|(?:do not|don\'t|never) (?:run|use|launch))'
                   r'\s+[`«"\']?/code-review\b', re.IGNORECASE)
MOTIVO = ('`/code-review` lo lanza la sesión principal, sin `gw-reviewer` alrededor: la skill ya corre en un fork limpio y '
          'así la revisión se paga dos veces. Para ganchos, guardas o concurrencia, un `gw-reviewer` que lea el diff él '
          'mismo: su encargo dice «sin /code-review» (`.claude/gw/gw-orchestrate-dealer.md`, «Las revisiones»).')


def decision(datos):
    entrada = datos.get('tool_input') or {}
    encargo = entrada.get('prompt')
    if datos.get('tool_name') not in ('Agent', 'Task') or entrada.get('subagent_type') != 'gw-reviewer':
        return None
    if not isinstance(encargo, str) or not PIDE.search(NIEGA.sub('', encargo)):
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
