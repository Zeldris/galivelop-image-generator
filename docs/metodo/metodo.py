#!/usr/bin/env python3
"""El ciclo de generación de imágenes, comprobado por un script (ver docs/metodo/README.md).

  metodo.py new CLAVE --category C --type T   crea la ficha, con su punto de partida ya puesto
  metodo.py ready CLAVE                       ¿se puede pintar? Sale con 3 y dice qué falta
  metodo.py show CLAVE INTENTO                ¿se puede enseñar? Con nota, comparada y diciendo qué es
  metodo.py close CLAVE                       cierra la ficha y, si ganó, la hace punto de partida
  metodo.py rules --category C --type T       las reglas que tocan
  metodo.py retro                             cómo vamos: notas, reglas repetidas, fichas sin cerrar
  metodo.py check                             valida reglas, bases y fichas
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coherencia  # noqa: E402

HERE = Path(__file__).resolve().parent
GOOD = 8.5  # nota de la persona desde la que un tipo tiene camino probado
CATEGORIES = ("marca", "fantasia", "redes", "fotorrealismo")
WHENS = ("entender", "disenar", "generar", "comprobar", "ensenar", "cerrar")
SCOPES = ("general", "categoria", "tipo", "pieza")
SCENES = ("fondo", "serie")  # tipos con varias cosas puestas en un sitio: su maqueta pasa por coherencia.py
KINDS = ("prueba", "maqueta sin pintar", "resultado")
CHECKS = ("script", "agente", "persona")


def load(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sheets(root):
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "fichas").glob("*.json"))}


def find(root, key):
    """La ficha con esa clave, o la que nombra ese pedido en `orders`."""
    everything = sheets(root)
    if key in everything:
        return key, everything[key]
    for name, sheet in everything.items():
        if key in sheet.get("orders", []):
            return name, sheet
    raise SystemExit(f"{key}: no tiene ficha. Créala con: metodo.py new {key} --category … --type …")


def base_of(root, category, kind):
    return next((b for b in load(root, "bases.json") if (b["category"], b["type"]) == (category, kind)), None)


def rules_for(root, category, kind, when=None):
    return [r for r in load(root, "reglas.json")
            if r["category"] in ("todas", category) and r["type"] in ("todos", kind) and when in (None, r["when"])]


def missing(root, key, sheet, files=True):
    """Lo que falta para poder pintar, en frases; lista vacía si está claro."""
    out = []
    for field, why in (("request", "qué se pide"), ("use", "para qué se usa"), ("approves", "quién lo aprueba"),
                       ("improve", "qué mejora a propósito respecto a su punto de partida"),
                       ("path", "por qué camino se hace")):
        if not str(sheet.get(field) or "").strip():
            out.append(f"falta «{field}»: {why}")
    refs = sheet.get("references") or []
    if not refs:
        out.append("falta una referencia: su imagen en el proyecto o «persona: <lo que dijo>»")
    for ref in refs:
        if files and not ref.startswith("persona: ") and not Path(ref).expanduser().is_file():
            out.append(f"la referencia no existe: {ref}")
    out += [f"duda sin contestar, se pregunta antes de empezar: {d['q']}"
            for d in sheet.get("doubts", []) if not d.get("a")]
    design = sheet.get("design") or {}
    if not design.get("parts"):
        out.append("sin diseño: la lista de partes está vacía")
    for part in design.get("parts", []):
        lacks = [f for f in ("count", "purpose", "material") if not part.get(f)]
        if lacks:
            out.append(f"la parte «{part.get('name', '?')}» no dice {', '.join(lacks)}: sin función no entra")
    out += [f"el diseño no dice «{f}»" for f in ("build", "light", "detail", "calm", "avoid") if not design.get(f)]
    base = base_of(root, sheet["category"], sheet["type"])
    if (base or {}).get("piece") != sheet.get("base"):
        out.append(f"el punto de partida de hoy es «{(base or {}).get('piece')}», no «{sheet.get('base')}»")
    if ((base or {}).get("score") or 0) < GOOD and not sheet.get("design_ok"):
        out.append(f"este tipo aún no tiene camino probado (nota {GOOD} o más): la persona aprueba el diseño antes")
    out += incoherent(root, sheet, files=files)
    tries = sheet.get("attempts", [])
    out += [f"el intento {t['id']} falló y no dice la causa" for t in tries if t.get("failed") and not t.get("cause")]
    if len([t for t in tries if t.get("failed") and t.get("path") == sheet.get("path")]) >= 2:
        out.append("dos fallos por el mismo camino: se cambia el camino, no la semilla")
    for other, body in sheets(root).items():
        same = (body["category"], body["type"]) == (sheet["category"], sheet["type"])
        judged = any(t.get("person") is not None and not t.get("failed") for t in body.get("attempts", []))
        if other != key and same and judged and not body.get("closed"):
            out.append(f"«{other}» ya tiene nota y sigue sin cerrar: primero se apunta qué enseñó")
    return out


def incoherent(root, sheet, picture=None, files=True):
    """Lo que flota, se cruza, tapa o está cortado, medido por coherencia.py. Lo aceptado dice su motivo en la ficha."""
    if sheet["type"] not in SCENES:
        return []
    scene, accepted = sheet.get("scene"), sheet.get("coherence_ok") or {}
    if not scene:
        if str(sheet.get("no_scene") or "").strip():
            found = []
        else:
            return ["falta «scene»: la escena de la maqueta para coherencia.py, o «no_scene» con el motivo"]
    elif not (root / scene).is_file():
        return [f"la escena no existe: {scene}"] if files else []
    else:
        found = coherencia.scene(json.loads((root / scene).read_text(encoding="utf-8")))
    if picture and files:
        found = found + coherencia.image(Path(picture).expanduser())
    return [f"incoherencia: {x}" for x in coherencia.pending(found, accepted)]


def unshowable(sheet, attempt, files=True):
    """Lo que falta para enseñar un intento a la persona."""
    found = next((t for t in sheet.get("attempts", []) if t["id"] == attempt), None)
    if not found:
        return [f"el intento {attempt} no está en la ficha"]
    out = []
    if found.get("is") not in KINDS:
        out.append(f"«is»: qué es ({', '.join(KINDS)})")
    if not found.get("file") or (files and not Path(found["file"]).expanduser().is_file()):
        out.append("«file»: la ruta exacta donde verlo")
    if found.get("is") != "maqueta sin pintar":
        if found.get("own") is None:
            out.append("«own»: mi nota, antes de enseñarlo")
        out += [f"«{f}»: {why}" for f, why in (("compared", "con qué pieza aprobada se comparó a tamaño real"),
                                               ("loses", "dónde pierde los puntos")) if not found.get(f)]
    return out


def unclosed(root, sheet):
    """Lo que falta para cerrar la ficha."""
    result = sheet.get("result") or {}
    out = []
    if result.get("status") not in ("aprobada", "rechazada"):
        out.append("result.status: aprobada o rechazada")
    if not result.get("learned"):
        out.append("result.learned: qué se aprendió")
    known = {r["id"] for r in load(root, "reglas.json")}
    for comment in result.get("comments", []):
        if comment.get("scope") not in SCOPES:
            out.append(f"el comentario «{comment.get('text')}» no dice si es {', '.join(SCOPES)}")
        elif comment["scope"] != "pieza" and comment.get("rule") not in known:
            out.append(f"el comentario «{comment.get('text')}» no tiene su regla en reglas.json")
    return out


def close(root, key):
    key, sheet = find(root, key)
    lacks = unclosed(root, sheet)
    if lacks:
        return lacks
    # aprobada sin número ("aprobado, sin nota"): cierra, pero no compite con la nota del punto de partida
    scored = [t for t in sheet.get("attempts", []) if isinstance(t.get("person"), (int, float))]
    best = max(scored, key=lambda t: t["person"], default=None)
    bases = load(root, "bases.json")
    base = next((b for b in bases if (b["category"], b["type"]) == (sheet["category"], sheet["type"])), None)
    won = sheet["result"]["status"] == "aprobada" and best and best["person"] > ((base or {}).get("score") or 0)
    if won:
        new = {"category": sheet["category"], "type": sheet["type"], "piece": key, "score": best["person"],
               "scoredBy": "persona", "recipe": best["path"], "why": sheet["result"]["learned"],
               "next": sheet["result"].get("next", ""), "history": []}
        if base:
            new["history"] = base["history"] + [{"piece": base["piece"], "score": base["score"]}]
            bases[bases.index(base)] = new
        else:
            bases.append(new)
        save(root / "bases.json", bases)
    sheet["closed"] = True
    save(root / "fichas" / f"{key}.json", sheet)
    print(f"{key}: cerrada" + (f"; nuevo punto de partida de {sheet['category']}/{sheet['type']}" if won else ""))
    return []


def new(root, key, category, kind):
    path = root / "fichas" / f"{key}.json"
    if path.exists():
        raise SystemExit(f"{key}: ya tiene ficha")
    base = base_of(root, category, kind) or {}
    save(path, {"category": category, "type": kind, "orders": [], "request": "", "use": "", "approves": "",
                "references": [], "base": base.get("piece"), "improve": "", "path": base.get("recipe", ""),
                "doubts": [], "design": {"parts": [], "build": "", "light": "", "detail": "", "calm": "", "avoid": []},
                "design_ok": "", "attempts": [], "result": {}, "closed": False})
    print(path)


def check(root):
    out, seen = [], set()
    for rule in load(root, "reglas.json"):
        name = rule.get("id", "?")
        if name in seen:
            out.append(f"regla {name}: repetida")
        seen.add(name)
        out += [f"regla {name}: falta {f}" for f in ("text", "why", "dates") if not rule.get(f)]
        if rule.get("category") not in ("todas",) + CATEGORIES:
            out.append(f"regla {name}: categoría desconocida")
        if rule.get("when") not in WHENS or rule.get("check") not in CHECKS:
            out.append(f"regla {name}: «when» o «check» desconocido")
    pairs = [(b["category"], b["type"]) for b in load(root, "bases.json")]
    out += [f"base {c}/{t}: repetida" for c, t in set(pairs) if pairs.count((c, t)) > 1]
    for key, sheet in sheets(root).items():
        if sheet["category"] not in CATEGORIES:
            out.append(f"ficha {key}: categoría desconocida")
        if sheet.get("closed"):
            out += [f"ficha {key}: cerrada sin {x}" for x in unclosed(root, sheet)]
    return out


def retro(root):
    print("Punto de partida de cada tipo")
    for b in load(root, "bases.json"):
        line = " → ".join(str(h["score"] or "s/n") for h in b["history"] + [b])
        print(f"  {b['category']}/{b['type']}: {b['piece']} ({line}). Lo siguiente: {b['next']}")
    print("Reglas que la persona ha tenido que repetir y ningún script vigila")
    for r in sorted(load(root, "reglas.json"), key=lambda r: -len(r["dates"])):
        if len(r["dates"]) > 1 and r["check"] != "script":
            print(f"  {len(r['dates'])} veces · {r['id']}: {r['text']}")
    print("Notas (cumplimiento de lo pedido · lo que busca la persona; no se comparan entre sí)")
    for key, sheet in sheets(root).items():
        for t in sheet.get("attempts", []):
            if t.get("own") is not None and t.get("person") is not None:
                print(f"  {key} {t['id']}: {t['own']} · {t['person']}")
    print("Fichas abiertas: " + (", ".join(k for k, s in sheets(root).items() if not s.get("closed")) or "ninguna"))


def main(argv=None, root=HERE):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("new", "ready", "close"):
        sub.add_parser(name).add_argument("key")
    for command in (sub.choices["new"], sub.add_parser("rules")):
        command.add_argument("--category", required=True, choices=CATEGORIES)
        command.add_argument("--type", required=True)
    command = sub.add_parser("show")
    command.add_argument("key")
    command.add_argument("attempt")
    sub.add_parser("retro")
    sub.add_parser("check")
    args = parser.parse_args(argv)
    lacks = []
    if args.command == "new":
        new(root, args.key, args.category, args.type)
    elif args.command == "ready":
        key, sheet = find(root, args.key)
        for rule in rules_for(root, sheet["category"], sheet["type"]):
            print(f"[{rule['when']}] {rule['text']}")
        lacks = missing(root, key, sheet)
        print(f"\n{key}: " + ("claro, se puede pintar" if not lacks else "todavía no"))
    elif args.command == "show":
        key, sheet = find(root, args.key)
        found = next((t for t in sheet["attempts"] if t["id"] == args.attempt), {})
        lacks = unshowable(sheet, args.attempt)
        lacks += incoherent(root, sheet, None if lacks else found["file"])
        print(f"{key} {args.attempt}: " + ("todavía no se enseña" if lacks else
              f"{found['is']} en {found['file']}, mi nota {found.get('own', 'ninguna')}; pierde en {found.get('loses', '—')}"))
    elif args.command == "close":
        lacks = close(root, args.key)
    elif args.command == "rules":
        for rule in rules_for(root, args.category, args.type):
            print(f"[{rule['when']}] {rule['id']}: {rule['text']} — {rule['why']}")
    elif args.command == "retro":
        retro(root)
    else:
        lacks = check(root)
    for line in lacks:
        print(f"  - {line}")
    return 3 if lacks else 0


if __name__ == "__main__":
    sys.exit(main())
