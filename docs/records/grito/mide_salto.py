"""Comprueba que el Aullador de salto.json es el mismo animal que el de REPOSO (aullador_quieto.py) y que su postura es posible.
python mide_salto.py [salto.json] [mascara.png]   Sale con 1 si algo falla. Necesita numpy, y Pillow para la máscara.
Largos, en 3D y segmento a segmento. La postura: articulaciones, columna sin quiebros y patas que salen del cuerpo sin atravesar nada.
La máscara (la que escribe aullador_quieto.py): animal entero, con margen, y de una sola pieza."""
import ast
import json
import math
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
FUENTE = AQUI / "aullador_quieto.py"
CX, CY, DIST = 991, 182, 1700                                    # la cámara de aullador_quieto.py
LARGO = .04                                                      # lo que puede apartarse un segmento de su largo en reposo
MARGEN, SUELTO = 60, 40                                          # píxeles a 2688x1536: borde libre, y mancha suelta más grande que se perdona (puntas de pelo)
BOCA, CUELLO, CURVA = (35, 45), 75, 1.7                          # grados de boca; giro máximo de la cabeza sobre el cuello; radio mínimo de la curva, en gruesos del cuerpo
#        ángulo por dentro de cada articulación, en grados (180 = estirada)
ANGULOS = {"delante": ((90, 178), (110, 180)), "detrás": ((70, 178), (90, 178))}
DEDO, ABIERTOS = (110, 180), 60                                  # el ángulo de un dedo, y lo más que se abren dos vecinos
DESLIZA = .45                                                    # lo que avanza o baja el hombro sobre el costado al estirarse, en unidades de 100 px


def constante(nombre):
    """El valor de una constante de aullador_quieto.py, sin ejecutarlo: dentro de Blender es donde corre."""
    for n in ast.parse(FUENTE.read_text()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == nombre:
            return eval(compile(ast.Expression(n.value), nombre, "eval"), {"np": np, "dict": dict, "float": float})


def at(p):
    s = (DIST + p[2]) / DIST / 100
    return np.array([(p[0] - CX) * s, p[2] / 100, (CY - p[1]) * s])


puntos = lambda L: np.array([at(p) for p in L])
largos = lambda P: np.linalg.norm(np.diff(P, axis=0), axis=1)


def cabeza(postura):
    """Cráneo, ojo, mandíbula y sables de una postura, en 3D, con las mismas funciones que los modelan; cadenas de (puntos, radios)."""
    usa = {"CX", "CAM", "V", "unit", "at", "C_", "R_", "U_", "marco", "REST", "HO", "h", "head", "CRANEO", "QUIJADA", "BISAGRA", "SABLE"}
    g = {"np": np, "math": math, "REPOSO": constante("REPOSO"), "POSE": postura, "OTRA": True}
    for n in ast.parse(FUENTE.read_text()).body:
        t = n.targets[0] if isinstance(n, ast.Assign) else n
        if getattr(t.elts[0] if isinstance(t, ast.Tuple) else t, "id", getattr(t, "name", "")) in usa:
            exec(compile(ast.Module([n], []), "aullador_quieto.py", "exec"), g)
    h, head, (bx, _, bz), a = g["h"], g["head"], g["BISAGRA"], g["ABRE"]
    abre = lambda q: np.array([bx + (q[0] - bx) * math.cos(a) + (q[2] - bz) * math.sin(a), q[1], bz - (q[0] - bx) * math.sin(a) + (q[2] - bz) * math.cos(a)])
    (p, q), (q2, m) = g["QUIJADA"]
    sable, radio = g["SABLE"]
    lado = lambda s: np.array([head(h(x, y, 20 * s)) for x, y in sable])
    return {"cráneo y hocico": (np.array([head(h(*c[:3])) for c in (*g["CRANEO"][0], g["CRANEO"][2][1])]), [.46, .37, .115]),
            "mandíbula": (np.array([head(abre(h(*c[:3]))) for c in (p, q, m)]), [c[3] / 100 for c in (p, q, m)]),
            "ojo": (np.array([head(h(190, 490, 27)), head(h(128, 527, 0))]), None),
            "sable cercano": (lado(1), [radio / 100] * 3 + [.01]), "sable lejano": (lado(-1), [radio / 100] * 3 + [.01])}


def angulo(u, v):
    return np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))


def dentro(P):
    """Ángulo de cada articulación intermedia, medido por dentro."""
    return [angulo(a - b, c - b) for a, b, c in zip(P, P[1:], P[2:])]


def bolas(P, r, n=12):
    """Una cadena de segmentos, rellena de bolas: centros y radios."""
    t = np.linspace(0, 1, n, endpoint=False)
    c = [a + (b - a) * u for a, b in zip(P, P[1:]) for u in t] + [P[-1]]
    return np.array(c), np.array([p + (q - p) * u for p, q in zip(r, r[1:]) for u in t] + [r[-1]])


def holgura(a, b):
    """Hueco más pequeño entre dos cadenas de bolas; negativo si se atraviesan."""
    return (np.linalg.norm(a[0][:, None] - b[0][None], axis=2) - a[1][:, None] - b[1][None]).min()


def mide(salto, reposo, grosor):
    """Filas (qué, valor, límite, si pasa)."""
    filas = []
    ver = lambda que, valor, limite, ok: filas.append((que, valor, limite, bool(ok)))

    def compara(que, a, b):
        d = np.abs(a / b - 1)
        ver(f"largo de {que}", f"{100 * d.max():.2f} % el peor de {len(d)}", f"{100 * LARGO:.0f} %", d.max() <= LARGO)

    E, E0 = puntos(salto["espinazo"]), puntos(reposo["espinazo"])
    compara("la columna, por tramos", largos(E), largos(E0))
    compara("la columna entera", largos(E).sum(keepdims=True), largos(E0).sum(keepdims=True))
    R = np.array([(b - a) / 200 * (1 + p[2] / DIST) for (_, a, b, _), p in zip(grosor, reposo["espinazo"])])
    cuerpo = bolas(E, R)
    t = np.diff(E, axis=0)
    curva = np.array([(np.linalg.norm(u) + np.linalg.norm(v)) / 2 / max(np.radians(angulo(u, v)), 1e-6) for u, v in zip(t, t[1:])]) / R[1:-1]
    ver("curva más cerrada de la columna", f"{curva.min():.1f} gruesos, en el punto {curva.argmin() + 1}", f">= {CURVA}", curva.min() >= CURVA)
    ver("boca abierta", f"{salto['mandibula']}°", "{}-{}°".format(*BOCA), BOCA[0] <= salto["mandibula"] <= BOCA[1])

    C, C0 = cabeza(salto), cabeza(reposo)
    for n in C:
        compara("la cabeza al ojo" if n == "ojo" else n, largos(C[n][0]), largos(C0[n][0]))
    boca = [bolas(*C[n]) for n in ("mandíbula", "sable cercano", "sable lejano")]

    cadenas, x0 = [], [p[0] for p in reposo["espinazo"]]
    for i, L in enumerate(salto["patas"]):
        M = reposo["patas"][L["modelo"]]
        cual = "delante" if L["modelo"] < 2 else "detrás"
        n = f"pata de {cual} {'cercana' if i % 2 == 0 else 'lejana'}"
        J, D = puntos(L["j"]), [puntos(d[:4]) for d in L["dedos"]]
        compara(n, largos(J), largos(puntos(M["j"])))
        compara(f"{n}, dedos y garras", np.concatenate([largos(d) for d in D]), np.concatenate([largos(puntos(d[:4])) for d in M["dedos"]]))
        ver(f"grosor de {n}", "", "el mismo", [p[3] for p in L["j"]] == [p[3] for p in M["j"]] and [d[4] for d in L["dedos"]] == [d[4] for d in M["dedos"]])
        for que, a, (lo, hi) in zip(("codo", "muñeca") if cual == "delante" else ("rodilla", "corvejón"), dentro(J), ANGULOS[cual]):
            ver(f"{que}, {n}", f"{a:.0f}°", f"{lo}-{hi}°", lo <= a <= hi)
        a = [e for d in D for e in dentro(d)]
        ver(f"dedos, {n}", f"{min(a):.0f}-{max(a):.0f}°", "{}-{}°".format(*DEDO), DEDO[0] <= min(a) and max(a) <= DEDO[1])
        a = [angulo(p[1] - p[0], q[1] - q[0]) for p, q in zip(D, D[1:])]
        ver(f"dedos abiertos, {n}", f"{max(a):.0f}°", f"<= {ABIERTOS}°", max(a) <= ABIERTOS)
        # el hombro o la cadera: en su sitio del cuerpo y pegado a él
        s = np.interp(M["j"][0][0], x0, np.arange(len(E)))
        eje = E[int(s)] + (E[int(s) + 1] - E[int(s)]) * (s % 1)
        r, r0 = np.linalg.norm(J[0] - eje), np.linalg.norm(at(M["j"][0]) - (E0[int(s)] + (E0[int(s) + 1] - E0[int(s)]) * (s % 1)))
        ver(f"raíz de {n}", f"{100 * abs(r - r0):.0f} px de su sitio", f"<= {100 * DESLIZA:.0f} px", abs(r - r0) <= DESLIZA)
        ver(f"raíz de {n}, dentro del cuerpo", f"{100 * holgura((J[:1], np.zeros(1)), cuerpo):.0f} px", "< 0", holgura((J[:1], np.zeros(1)), cuerpo) < 0)
        pie = [bolas(J[2:], [p[3] / 100 for p in L["j"][2:]])] + [bolas(d, [L["dedos"][k][4] / 100] * 3 + [.01]) for k, d in enumerate(D)]
        cadenas.append((n, bolas(J, [p[3] / 100 for p in L["j"]]), tuple(np.concatenate(c) for c in zip(*pie))))
    for n, _, pie in cadenas:
        ver(f"pie y caña de {n}, fuera del cuerpo", f"{100 * holgura(pie, cuerpo):.0f} px", ">= 0", holgura(pie, cuerpo) >= 0)
        d = min(holgura(pie, b) for b in boca)
        ver(f"pie y caña de {n}, lejos de la boca", f"{100 * d:.0f} px", ">= 0", d >= 0)
    for i, (n, pata, pie) in enumerate(cadenas):
        for m, otra, otro in cadenas[i + 1:]:
            d = min(holgura(pata, otro), holgura(pie, otra), holgura(pie, otro))
            ver(f"{n} y {m}", f"{100 * d:.0f} px", ">= 0", d >= 0)
    return filas


def mide_mascara(path):
    from PIL import Image, ImageDraw
    im = Image.open(path).convert("L")
    k = 2688 / im.width
    m = np.array(im) > 127
    y, x = np.nonzero(m)
    libre = min(x.min(), y.min(), m.shape[1] - 1 - x.max(), m.shape[0] - 1 - y.max()) * k
    filas = [("margen libre alrededor del animal", f"{libre:.0f} px", f">= {MARGEN} px", libre >= MARGEN)]
    im, trozos = Image.fromarray(m.astype(np.uint8) * 255).copy(), []      # la copia, para poder escribir en ella
    while True:                                                  # se borra pieza a pieza
        a = np.array(im)
        q = np.nonzero(a)
        if not len(q[0]):
            break
        i = len(q[0]) // 2 if not trozos else 0                  # la primera, desde el centro del animal
        ImageDraw.floodfill(im, (int(q[1][i]), int(q[0][i])), 0)
        trozos.append(int((a != np.array(im)).sum() * k * k))
    trozos.sort(reverse=True)
    filas.append(("piezas sueltas en la máscara", f"{sum(t > SUELTO for t in trozos[1:])} (la mayor, {max(trozos[1:], default=0)} px)", f"0 de más de {SUELTO} px", max(trozos[1:], default=0) <= SUELTO))
    return filas


if __name__ == "__main__":
    jsons, png = [a for a in sys.argv[1:] if a.endswith(".json")], [a for a in sys.argv[1:] if a.endswith(".png")]
    filas = mide(json.loads(Path(jsons[0] if jsons else AQUI / "salto.json").read_text()), constante("REPOSO"), constante("GROSOR"))
    for p in png:
        filas += mide_mascara(p)
    for que, valor, limite, ok in filas:
        print(f"{'bien ' if ok else 'FALLA'}  {que:58}{valor:>30}   {limite}")
    mal = sum(not f[3] for f in filas)
    print(f"{len(filas)} comprobaciones, {mal} fallan")
    sys.exit(bool(mal))
