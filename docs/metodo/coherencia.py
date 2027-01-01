#!/usr/bin/env python3
"""Busca incoherencias antes de que nadie mire la imagen: cosas que flotan, se cruzan, tapan una puerta o dejan un corte.

  coherencia.py escena ESCENA.json [--ok ACEPTADAS.json]   la maqueta: geometría en metros, antes de pintar
  coherencia.py imagen MONTAJE.png [--ok ACEPTADAS.json]   lo montado: cortes rectos de parches y costuras

Sale con 3 si encuentra algo. Es determinista y solo usa la biblioteca estándar. No sustituye mirar la imagen: quita lo
que se puede medir, para que la mirada se quede con lo demás.

La escena la escribe la propia maqueta, en metros, con z hacia arriba:
  {"pieces": [{"name": "lanza 1", "points": [[x, distancia, z, suelo], …], "line": [[px, py], [px, py]],
               "box": [x0, y0, x1, y1], "on": ["pieza en la que se apoya"], "feet": [[x, distancia, z, suelo], …]}],
   "doors": [{"name": "choza 3", "box": [x0, y0, x1, y1], "distance": 130}]}
`points` son puntos de su superficie con la altura del suelo debajo de cada uno; `line`, sus dos puntas en la imagen;
`feet`, si los tiene, los puntos que tienen que pisar todos (las esquinas de un edificio, las patas de una torre).
"""
import argparse
import json
import math
import sys
from pathlib import Path

AIR = .08        # metros: más hueco que este se ve como aire
STEEP = 30       # grados desde la vertical: más inclinada que esto, una pieza clavada se cae
BURIED = .15     # metros que tiene que entrar en el suelo una pieza clavada
LONG = .6        # metros: por debajo, una pieza no tiene «puntas» que mirar
SEAM = 14        # píxeles de la imagen: borde recto y exacto desde el que se avisa
JUMP = 5         # salto de luz (0-255) mínimo de un corte
CORNER = 4       # píxeles: un corte horizontal solo cuenta si toca así de cerca la punta de uno vertical


def ends(piece):
    """Las dos puntas de la pieza: los puntos más separados entre sí, a dos pasadas."""
    points = piece["points"]
    first = max(points, key=lambda p: math.dist(p[:3], points[0][:3]))
    second = max(points, key=lambda p: math.dist(p[:3], first[:3]))
    return sorted((first, second), key=lambda p: p[2] - p[3])


def crossed(a, b):
    """¿Se cortan dos segmentos de la imagen?"""
    (p, q), (r, s) = a, b
    side = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return side(p, q, r) * side(p, q, s) < 0 and side(r, s, p) * side(r, s, q) < 0


def overlap(a, b):
    """Parte de la caja `b` que tapa la caja `a`."""
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return max(w, 0) * max(h, 0) / max((b[2] - b[0]) * (b[3] - b[1]), 1e-6)


def resting(piece):
    """Por qué no se sostiene una pieza, o None."""
    gap = min(p[2] - p[3] for p in piece["points"])
    if gap > AIR:
        return "flota", f"flota a {gap * 100:.0f} cm del suelo, sin nada debajo"
    low, high = ends(piece)
    length = math.dist(low[:3], high[:3])
    if length < LONG or high[2] - high[3] <= AIR + .25 * min(length, 1):
        return None
    lean = math.degrees(math.acos(min(1, abs(high[2] - low[2]) / length)))
    if lean > STEEP:
        return "al-aire", f"una punta a {(high[2] - high[3]) * 100:.0f} cm del suelo, inclinada {lean:.0f}° y sin apoyo"
    if low[2] - low[3] > -BURIED:
        return "suelta", f"de pie y clavada solo {max(low[3] - low[2], 0) * 100:.0f} cm"
    return None


def scene(data):
    """Incoherencias de la maqueta: lista de (clave, frase). La clave es estable, para poder aceptar una a sabiendas."""
    out, pieces = [], data.get("pieces", [])
    names = {p["name"] for p in pieces}
    for piece in pieces:
        name, held = piece["name"], piece.get("on", [])
        out += [(f"apoyo:{name}", f"{name}: dice apoyarse en «{o}», que no existe") for o in held if o not in names]
        fault = None if held or piece.get("feet") else resting(piece)
        if fault:
            out.append((f"{fault[0]}:{name}", f"{name}: {fault[1]}"))
        gaps = [f[2] - f[3] for f in piece.get("feet", [])]
        if gaps and max(gaps) > AIR:
            out.append((f"pies:{name}", f"{name}: un pie queda a {max(gaps) * 100:.0f} cm del suelo"))
        for door in data.get("doors", []):
            near = min(p[1] for p in piece["points"]) < door["distance"]
            if near and piece.get("box") and door["name"] != name and overlap(piece["box"], door["box"]) > .08:
                out.append((f"puerta:{name}", f"{name}: delante de la puerta de {door['name']}"))
    lined = [p for p in pieces if p.get("line")]
    for i, a in enumerate(lined):
        for b in lined[i + 1:]:
            if b["name"] in a.get("on", []) or a["name"] in b.get("on", []):
                continue
            if crossed(a["line"], b["line"]):
                out.append((f"cruza:{a['name']}+{b['name']}", f"{a['name']} y {b['name']} se cruzan en la imagen"))
    return out


def runs(lines, width, least):
    """Bordes rectos en una lista de filas de luz: (columna, primera fila, última fila)."""
    flags = [bytearray() for _ in range(width)]
    for row in lines:
        for x in range(2, width - 2):
            jump = row[x] - row[x - 1]
            size = abs(jump)
            calm = abs(row[x - 1] - row[x - 2]) + abs(row[x + 1] - row[x])
            flags[x].append(0 if size < JUMP or size < calm else 1 if jump > 0 else 2)
    out = []
    for x in range(2, width - 2):
        column = flags[x]
        for sign in (1, 2):
            start, last, hits = None, 0, 0
            for y in range(len(column) + 1):
                if y < len(column) and column[y] == sign:
                    if start is None:
                        start, hits = y, 0
                    last, hits = y, hits + 1
                elif start is not None and (y == len(column) or y - last > 2):
                    if last - start + 1 >= least and hits >= .8 * (last - start + 1):
                        out.append((x, start, last))
                    start = None
    return out


def seams(width, height, light):
    """Cortes rectos: [(clave, frase)]. `light` es una lista de filas de luz (0-255).

    Un horizonte, una loma o un estrato son horizontales de por sí: uno horizontal solo cuenta si hace esquina con uno
    vertical, que es como acaba un parche."""
    upright = runs(light, width, SEAM)
    out = [(f"corte:v{x},{a}", f"corte vertical recto en x = {x}, de y = {a} a {b}") for x, a, b in upright]
    for y, a, b in runs([list(c) for c in zip(*light)], height, SEAM):
        if any(min(abs(x - a), abs(x - b)) <= CORNER and min(abs(y - c), abs(y - d)) <= CORNER for x, c, d in upright):
            out.append((f"corte:h{a},{y}", f"corte horizontal recto en y = {y}, de x = {a} a {b}"))
    return out


def image(path):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from gvig import png
    width, height, data = png.read_rgba(path)
    light = []
    for y in range(height):
        row = data[y * width * 4:(y + 1) * width * 4]
        light.append([(3 * r + 6 * g + b) / 10 for r, g, b in zip(row[::4], row[1::4], row[2::4])])
    return seams(width, height, light)


def pending(found, accepted):
    """Lo encontrado que nadie ha aceptado con un motivo."""
    return [f"{text} [{key}]" for key, text in found if not str(accepted.get(key) or "").strip()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("escena", "imagen"))
    parser.add_argument("file")
    parser.add_argument("--ok", help="JSON {clave: motivo} con lo que se acepta a sabiendas")
    args = parser.parse_args(argv)
    accepted = json.loads(Path(args.ok).read_text(encoding="utf-8")) if args.ok else {}
    found = scene(json.loads(Path(args.file).read_text(encoding="utf-8"))) if args.what == "escena" else image(args.file)
    lines = pending(found, accepted)
    print("\n".join(f"  - {x}" for x in lines) or "sin incoherencias medibles; falta mirarla")
    return 3 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
