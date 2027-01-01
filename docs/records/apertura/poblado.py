"""Maquetas de los otros edificios del poblado Maktor (docs/records/apertura/poblado.md), a escala con la choza.
blender -b -P poblado.py -- tienda|atalaya|totem|salon salida.png [muestras] [% de tamaño]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maqueta as q  # noqa: E402
from orcos import *  # noqa: E402,F403

args = sys.argv[sys.argv.index("--") + 1:]
V3 = lambda *p: np.array(p, float)
WOODS = {ax: [q.material(f"madera{ax}{i}", (.020 * k, .013 * k, .009 * k), (.135 * k, .088 * k, .058 * k), .85, 5, 1., (.062 * k, .040 * k, .027 * k),
                         [.12 if c == ax else 1 for c in "xyz"], ((.050, .029, .020), .9)) for i, k in enumerate((1., .8, 1.2))] for ax in "xyz"}
REDS = tones("rojo", ((.135, .030, .020),) * 3, (1, .8, 1.15))
REDROCK = q.material("piedraroja", (.070, .030, .021), (.20, .095, .066), .92, 2.2, 1.)
DARK = q.material("dentro", (.010, .007, .005), (.022, .014, .010), 1, 3, .3)


def line(a, b, bow=0., n=24):
    """Camino de a hasta b algo torcido: ningún palo ni hueso es recto."""
    u = np.linspace(0, 1, n)[:, None]
    w = r.normal(size=3) * bow
    return V3(*a) * (1 - u) + V3(*b) * u + w * np.sin(u * math.pi) + r.normal(size=3) * bow * .4 * np.sin(u * 2 * math.pi)


def log(a, b, r0, r1=None, bow=.05, broken=True):
    d = np.abs(V3(*b) - V3(*a))
    return q.bone(line(a, b, bow), r0, r1 or r0 * .8, WOODS["xyz"[int(np.argmax(d))]][int(r.integers(3))], 1., 1., .55, broken)


def tie(a, b, at, rad, turns=6, thick=.030):
    """Atadura de tendón donde se cruzan dos palos."""
    q.lash(at, V3(*b) - V3(*a), rad, turns, CORD, thick)


def tusk(P, r0, m):
    """Colmillo por el camino P: grueso en el pie, punta fina, una sola pieza."""
    P = np.asarray(P, float)
    n, w, s = 60, 20, np.linspace(0, 1, len(P))
    u = np.linspace(0, 1, n)
    P = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1)
    _, U, V = q.frame(P)
    a, R = np.arange(w) / w * 2 * np.pi, r0 * (1 - u ** 2.2) * (1 + .05 * np.sin(u * 30 + r.uniform(0, 6))) + .006
    v = (P[:, None] + R[:, None, None] * (U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)
    f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(n - 1) for j in range(w)]
    return q.mesh("colmillo", v, f + [tuple(range(w))[::-1], tuple(range((n - 1) * w, n * w))], m)


def hide(S, box, m, k=0., rag=.07, curl=.03, sew=(), center=(0, 0, 1), flare=None):
    """Trozo de cuero sobre la superficie S(u, v): borde roto, pliegues y esquinas levantadas. `k` lo separa hacia fuera."""
    u0, u1, v0, v1 = box
    t = np.linspace(0, 1, 20)
    size = lambda P: np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    wide, tall = size(S(u0 + (u1 - u0) * t, 0 * t + (v0 + v1) / 2)), size(S(0 * t + (u0 + u1) / 2, v0 + (v1 - v0) * t))
    na, nz = (int(np.clip(x * 30, 26, 190)) for x in (wide, tall))
    u, v = np.meshgrid(np.linspace(0, 1, na), np.linspace(0, 1, nz))
    e = [q.field(max(2, n // 14), 1, n, 2)[0] * rag + q.field(max(2, n // 4), 1, n, 2)[0] * rag * .4 for n in (na, na, nz, nz)]
    left, right = (u0 + e[2] * (u1 - u0) / wide)[:, None], (u1 + e[3] * (u1 - u0) / wide)[:, None]
    low, high = (v0 + e[0] * (v1 - v0) / tall)[None], (v1 + e[1] * (v1 - v0) / tall)[None]
    P = S(left + (right - left) * u, low + (high - low) * v)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    if (N * (P - V3(*center))).sum() < 0:
        N = -N
    crease = -np.abs(q.field(max(3, na // 9), 3, na, nz)) * .035 + q.field(max(2, na // 26), 2, na, nz) * .045
    rim = np.minimum(np.minimum(u, 1 - u) * wide, np.minimum(v, 1 - v) * tall)
    off = k + crease + curl * np.exp(-rim / .07) * (.6 + q.field(6, 6, na, nz) * .6)
    if flare:
        off = off + flare * (1 - v) ** 2
    P = P + N * off[..., None]
    q.grid(P, m, .03)
    iu, iv = max(1, int(.10 / wide * na)), max(1, int(.10 / tall * nz))
    for name, L, n in (("left", P[:, iu], N[:, iu]), ("right", P[:, -1 - iu], N[:, -1 - iu]), ("top", P[-1 - iv], N[-1 - iv]), ("bottom", P[iv], N[iv])):
        if name in sew:
            stitches(L + n * .02, normal=n)
    return P


def quilt(S, box, ms, cols, rows, k=0., center=(0, 0, 1), flip=False):
    """Pared de varias pieles desiguales: las de arriba montan sobre las de abajo."""
    u0, u1, v0, v1 = box
    for j in range(rows):
        cuts = np.cumsum(np.r_[0, r.uniform(.7, 1.4, cols)])
        cuts = u0 + (u1 - u0) * cuts / cuts[-1]
        for i in range(cols):
            a, b = v0 + (v1 - v0) * (j - (.16 if j else 0)) / rows, v0 + (v1 - v0) * (j + 1) / rows
            pad = (u1 - u0) * .02
            hide(S, (cuts[i] - pad, cuts[i + 1] + pad, a, b), ms[int(r.integers(len(ms)))], k + .035 * j + .018 * (i % 2), .07, .03,
                 (("left",) if i else ()) + (("bottom",) if j and r.random() < .6 else ()), center)


def mound(c, size, high, m=EARTH):
    a = np.linspace(0, 2 * np.pi, 30)
    R = np.linspace(.03, size, 12)[:, None]
    h = (high * (1 + .2 * np.sin(3 * a + r.uniform(0, 6)))) * (1 - (R / size) ** 1.5) - .04
    q.grid(np.stack([c[0] + R * np.cos(a), c[1] + R * np.sin(a), h], 2), m, 0)


def wedge(c, rad, n, s=(.08, .27), m=None):
    for _ in range(n):
        b, R = r.uniform(0, 2 * np.pi), rad + r.uniform(.05, .35)
        k = r.uniform(*s)
        q.stone((c[0] + R * math.cos(b), c[1] + R * math.sin(b), k * .35), k, m or ROCK)


def banner(x, y, top, w, h, glyph=True):
    """Paño de cuero rojo del clan, colgado y deshilachado, con una marca de tizne sin significado."""
    S = lambda u, v: np.stack([x + u * w / 2, y + .05 * np.sin(u * 5 + v * 3) * (1 - v), top - h * (1 - v)], -1)
    hide(S, (-1, 1, 0, 1), REDS[int(r.integers(3))], 0, .10, .02, ("top",), (x, y + 5, top))
    if glyph:
        bend = r.uniform(-.16, .16)
        for A, B in (((bend, .22), (.03, .82)), ((-.5, .70), (.5, .74)), ((-.42, .70), (-.34, .46)), ((.45, .74), (.30, .40)), ((bend - .22, .30), (bend + .24, .26))) if r.random() < .5 else (((0, .22), (.03, .82)), ((-.55, .68), (0, .50)), ((.55, .72), (.02, .50)), ((-.38, .28), (0, .40)), ((.42, .30), (.02, .40))):
            t = np.linspace(0, 1, 14)[:, None]
            g = np.array(A) * (1 - t) + np.array(B) * t
            q.curve([S(g[:, 0], g[:, 1]) + [0, -.075, 0]], .030 * w, SOOT)


def plumes(c, sizes, spread=.18):
    for j, size in enumerate(sizes):
        e = j - (len(sizes) - 1) / 2
        p = V3(*c) + [e * spread, -.04 * (j % 2), -.14 - .12 * r.random()]
        q.curve([[V3(*c), p]], .012, THONG)
        for k in range(int(r.integers(1, 4))):
            q.stone(p + [0, 0, .06 * k], .045, BEAD)
        feather(p - [0, 0, .03], size, e * .12 + r.normal() * .06)


def turn(deg):
    """Gira lo construido para que la cámara lo vea de tres cuartos."""
    q.bpy.context.view_layer.update()
    for o in list(q.scene.objects):
        o.matrix_world = q.Matrix.Rotation(math.radians(deg), 4, "Z") @ o.matrix_world


def tienda():
    """3 × 4 m: dos pares de palos cruzados, una cumbrera, pieles tensas a los lados y piedras rojas pisando el borde."""
    top, half, deep = 2.55, 2.0, 1.85
    for y in (-deep, deep):
        for e in (-1, 1):
            a, b = V3(e * (half + .1), y + e * .06, -.3), V3(-e * r.uniform(.28, .42), y + e * .10, top + r.uniform(.40, .62))
            log(a, b, .095, .060, .05)
        tie((0, 0, 0), (.25, 0, 1), (0, y, top), .15, 9)
    log((.03, -deep - .55, top + .10), (-.04, deep + .45, top + .04), .085, .07, .03)
    for e in (-1, 1):                                       # palo de apoyo a media agua, para que la piel no se hunda
        log((e * 1.15, -deep + .15, 1.12), (e * 1.12, deep, 1.08), .05, .045, .03)

    def side_of(e):
        def S(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
            sag = .13 * np.sin(v * math.pi) ** 2 * (.5 + .5 * np.abs(np.sin(u * 3.1)))
            return np.stack([e * ((half + .05) * (1 - v) + .07 - sag), u, top * v + .03 - sag * .4], -1)
        return S
    for e in (-1, 1):
        quilt(side_of(e), (-deep - .12, deep + .1, 0, 1.0), LOW[:3] + HIGH[:3], 3, 2, .06)
        hide(side_of(e), (-.7 + .3 * e, .15 + .3 * e, .30, .58), HIGH[3], .17, .03, .03, ("left", "right", "top", "bottom"))
    ridge = lambda u, v: np.stack([(v - .5) * .62, u, top + .20 - 1.15 * np.abs(v - .5) * .62 * 1.25], -1)
    hide(ridge, (-deep - .18, deep + .1, 0, 1), HIGH[5], .03, .07, .02, ("top", "bottom"))   # caballete: una piel a horcajadas
    back = lambda u, v: np.stack([(u - .5) * 2 * half * (1 - v), 0 * u + deep - .05, top * v], -1)
    hide(back, (-.03, 1.03, -.06, 1.0), DARK, 0, .01, 0)
    for e, open_ in ((-1, .46), (1, .62)):                     # dos faldones en la boca, recogidos a distinta altura
        S = lambda u, v, e=e, o=open_: np.stack([e * (half * (1 - v) - .10 - u * (1 - v) * (half - o) * (1 - .55 * v)), -deep - .06 - .12 * u * np.sin(v * 9), top * v + .02], -1)
        hide(S, (0, 1, .02, .86), LOW[3 if e < 0 else 4], 0, .05, .05, ("left",), (0, 4, 1))
    for y, e in ((-deep, -1), (-deep, 1), (deep, -1), (deep, 1)):  # vientos atados a estacas de hueso
        p = V3(e * (half + 1.0), y * 1.25, 0)
        q.rope(line((e * .35, y * 1.02, top * .86), p + [0, 0, .22], .02), .020, CORD)
        q.bone(line(p - [e * .05, 0, .2], p + [e * .10, 0, .42], .01), .055, .045, BONE[int(r.integers(6))], 1.3, 1., .8)
    for e in (-1, 1):
        for y in np.arange(-deep - .2, deep + .3, .36):
            q.stone((e * (half + .16 + r.normal() * .05), y + r.normal() * .06, .10), r.uniform(.13, .26), REDROCK)
    for a in np.linspace(.15, 2.99, 15):                       # cerco de la hoguera delante
        q.stone((1.9 + .55 * math.cos(2 * a), -deep - 1.75 + .55 * math.sin(2 * a), .07), r.uniform(.11, .19), REDROCK)
    for a in (.3, 1.4, 2.5):
        log((1.9 - .4 * math.cos(a), -deep - 1.75 - .4 * math.sin(a), .10), (1.9 + .4 * math.cos(a), -deep - 1.75 + .4 * math.sin(a), .16), .055, .045, .02)
    u = np.linspace(0, 1, 40)
    L = V3(-.62, -deep - .30, 1.95) * (1 - u)[:, None] + V3(.62, -deep - .30, 1.90) * u[:, None] - np.stack([0 * u, 0 * u, .16 * np.sin(u * math.pi)], 1)
    q.rope(L, .020, THONG)
    for x, s in ((.2, .17), (.37, .24), (.55, .30), (.72, .20)):
        fang(L[int(x * 39)] - [0, .01, .02], s, r.uniform(-.5, .5))
    plumes((-.10, -deep - .38, top + .05), (.55, .72, .48), .10)
    turn(-24)
    return 3.35, 6.6


def atalaya():
    """10 × 4 m: cuatro troncos que suben hasta el techo, aspas que impiden que se abra, suelo de palos y pretil de pieles."""
    foot, high, top = 1.95, 1.25, 8.55
    at = lambda z: foot + (high - foot) * z / top
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        t = top + r.uniform(.0, .35)
        log((sx * at(-.9), sy * at(-.9), -.9), (sx * at(t), sy * at(t), t), .23, .14, .07)
        mound((sx * foot, sy * foot), .75, .36)
        wedge((sx * foot, sy * foot), .22, 6, (.10, .28), REDROCK)
    faces = [(corners[i], corners[(i + 1) % 4]) for i in range(4)]
    P = lambda c, z, o=.0: V3(c[0] * (at(z) + o), c[1] * (at(z) + o), z)
    for a, b in faces:
        for z0, z1 in ((.75, 3.35), (3.7, 6.1)):               # un aspa por cara y por piso
            log(P(a, z0, .14), P(b, z1, .14), .085, .07, .05)
            log(P(b, z0 + .1, .22), P(a, z1 - .1, .22), .085, .07, .05)
            tie(P(a, z0), P(b, z1), (P(a, z0, .18) + P(b, z1, .18)) / 2, .13, 4)
        z = 3.52 + r.uniform(-.08, .08)
        log(P(a, z, .1) * [1.14, 1.14, 1], P(b, z, .1) * [1.14, 1.14, 1], .11, .09, .04)
        z = 6.42
        log(P(a, z, .1) * [1.28, 1.28, 1], P(b, z, .1) * [1.28, 1.28, 1], .13, .11, .03)
        z = 7.78
        log(P(a, z, .1) * [1.2, 1.2, 1], P(b, z + .06, .1) * [1.2, 1.2, 1], .075, .065, .04)
    for c in corners:
        for z, n in ((.85, 5), (3.5, 8), (6.35, 9), (7.75, 5), (8.35, 7)):
            q.lash(P(c, z), P(c, z + 1) - P(c, z), .24 - .010 * z, n, CORD, .032, r.random() < .4)
    for x in np.arange(-1.72, 1.75, .235):                     # suelo: palos sueltos, cada uno de su largo
        log((x, -1.85 - r.uniform(0, .25), 6.62), (x + r.normal() * .03, 1.85 + r.uniform(0, .25), 6.62), .105, .095, .02)

    def rail(i, o=.24):
        a, b = faces[i]
        def S(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
            z = 6.66 + 1.16 * v
            w = at(7.2) + o
            sag = .05 * np.sin(u * 9) * (1 - v)
            return np.stack([(a[0] * (1 - u) + b[0] * u) * (w + sag), (a[1] * (1 - u) + b[1] * u) * (w + sag), z + .06 * np.sin(u * 7) * v], -1)
        return S
    for i in range(4):
        quilt(rail(i), (0.02, .98, 0, 1), LOW + HIGH[:2], 2, 1, .02, (0, 0, 7.2))
        for u in np.linspace(.06, .94, 9):                     # cada piel, atada al palo del pretil
            p = rail(i, .28)(u, .95)
            q.lash(p + [0, 0, .10], V3(*faces[i][1], 0) - V3(*faces[i][0], 0), .10, 1.6, CORD, .020, False)
    apex = V3(.10, .05, 9.62)
    roof = 1.72
    for c in corners:                                       # cabios: se cruzan en la punta y sobresalen
        e = V3(c[0] * roof * 1.06, c[1] * roof * 1.06, 8.48)
        log(e, apex + (apex - e) * .26 + [c[1] * .07, -c[0] * .07, 0], .085, .06, .03)
    for i, (a, b) in enumerate(faces):
        def S(u, v, a=a, b=b):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
            x, y = a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u
            w = roof * 1.10 * (1 - v)
            return np.stack([x * w + apex[0] * v, y * w + apex[1] * v, 8.34 + (apex[2] - 8.34) * v + .10 * np.sin(v * 3.1) + .05 * np.sin(u * 11) * (1 - v)], -1)
        quilt(S, (-.01, 1.01, -.02, .95), HIGH + REDS[:1], 3, 2, .05, (0, 0, 7.5))
        log(V3(a[0] * 1.55, a[1] * 1.55, 8.36), V3(b[0] * 1.55, b[1] * 1.55, 8.36), .08, .07, .03)
    q.lash(apex + [0, 0, .02], (0, .1, 1), .17, 9, CORD, .034)
    for e in (-.27, .27):                                      # escala por delante hasta el suelo de arriba
        log((-.62 + e * 1.1, -3.05, -.2), (-.62 + e, -1.72, 7.35), .075, .06, .05)
    for k, z in enumerate(np.arange(.45, 6.9, .46)):
        y = -3.05 + 1.33 * (z + .2) / 7.55
        log((-1.03 + r.normal() * .03, y - .07, z + r.normal() * .03), (-.21 + r.normal() * .03, y - .07, z + r.normal() * .03), .042, .038, .01)
        for e in (-.28, .27):
            q.lash((-.62 + e, y, z), (0, .17, 1), .078, 2.2, CORD, .020, False)
    banner(.66, -2.16, 7.66, .86, 1.75)
    plumes((1.50, -1.66, 7.70), (.75, .95, .62), .13)
    turn(-22)
    return 10.1, 4.9


def totem():
    """8 m: un tronco de ciénaga tallado a golpes, con tres aros de cuero rojo; es la insignia del clan, más bandera que ídolo."""
    high, na, nz = 6.9, 420, 1100
    a, z = np.meshgrid(np.linspace(-np.pi, np.pi, na, endpoint=False), np.linspace(-.5, high, nz))
    R = .74 - .020 * z + .035 * np.cos(2 * a + 1) + .03 * np.sin(z * 1.3)
    x = a * .68                                             # metros sobre la corteza; 0 mira a la cámara
    D = np.zeros_like(a)

    def cut(pts, w, d):                                     # golpe de azuela a lo largo de una línea; con d negativo, cordón saliente
        nonlocal D
        g = np.zeros_like(a)
        for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
            L = (x1 - x0) ** 2 + (z1 - z0) ** 2
            t = np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / L, 0, 1)
            e = np.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0))
            g = np.maximum(g, np.clip(1.25 - e / w, 0, 1) ** .6)
        D = D - d * g                                       # se suma: un golpe no borra los anteriores

    def dot(cx, cz, rx, rz, d):
        nonlocal D
        D = D + d * np.clip(1.15 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2, 0, 1) ** .5
    # cara del orco, arriba: ceño, cuencas, nariz ancha y boca; rasgos grandes, que se lean desde la plaza
    for e in (-1, 1):
        dot(e * .31, 5.24, .23, .17, -.13)
        dot(e * .29, 5.22, .085, .075, .09)
        cut([(e * .05, 5.42), (e * .36, 5.60), (e * .66, 5.66)], .10, -.12)
        cut([(e * .62, 5.02), (e * .58, 4.60), (e * .36, 4.24)], .05, .06)
        cut([(e * .16, 5.88), (e * .30, 6.02)], .04, .06)
        dot(e * .09, 4.90, .055, .06, -.10)
    dot(0, 5.04, .19, .27, .13)
    dot(0, 4.50, .44, .13, -.13)
    dot(0, 4.28, .42, .08, .07)
    cut([(0, 5.72), (0, 6.02)], .045, .06)
    # fiera de las llanuras, en medio: ojos rasgados, hocico y fauces
    for e in (-1, 1):
        cut([(e * .16, 3.14), (e * .48, 3.34)], .075, .12)
        cut([(e * .08, 3.34), (e * .58, 3.58)], .075, -.10)
        dot(e * .14, 2.84, .07, .07, -.13)
        cut([(e * .66, 3.2), (e * .62, 2.7), (e * .48, 2.36)], .05, .06)
    dot(0, 2.84, .30, .24, .13)
    dot(0, 2.44, .44, .12, -.13)
    # marcas del clan, abajo y alrededor
    for c in np.arange(-2.0, 2.1, .50):
        cut([(c - .19, 1.15), (c, 1.55), (c + .19, 1.15)], .045, .08)
        cut([(c - .19, .80), (c, 1.20), (c + .19, .80)], .045, .08)
    for e in (-1, 1):
        for z0 in np.arange(2.3, 6.2, .42):
            if not 3.9 < z0 < 4.2:
                cut([(e * 1.15, z0), (e * 1.55, z0 + .22), (e * 1.95, z0)], .04, .07)
    grain = -np.abs(q.field(46, 5, na, nz)) * .012 - np.clip(np.abs(q.field(17, 3, na, nz)) * -1 + .10, 0, .1) * .8
    chips = q.field(60, 110, na, nz) * .007 + q.field(22, 34, na, nz) * .010
    edge = -np.clip((z - high + .10) / .10, 0, 1) * (.05 + .05 * np.abs(q.field(14, 1, na, 2)[0]))[None]
    R = R + D + grain * .6 + chips * .8 + edge
    V = np.stack([np.sin(a) * R, -np.cos(a) * R, z], 2)
    f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nz - 1) for i in range(na)]
    trunk = q.mesh("tronco", V.reshape(-1, 3), f + [tuple(range((nz - 1) * na, nz * na))], q.material("cienaga", (.016, .011, .008), (.120, .078, .052), .82, 4, 1., (.055, .036, .025), (1, 1, .12), ((.050, .029, .020), 1.1)))
    trunk.data.materials.append(SOOT)                       # el fondo de los cortes, tiznado, y lo saliente con barro rojo
    trunk.data.materials.append(REDS[1])
    part = np.where(D < -.055, 1, np.where((D > .085) & (z > 5.3), 2, 0))[:-1].ravel()
    trunk.data.polygons.foreach_set("material_index", np.r_[part, 0].astype(np.int32))
    wrap = lambda rad: lambda u, v: np.stack([np.sin(u) * rad, -np.cos(u) * rad, v], -1)
    for zc, w, rad in ((.45, .36, .80), (2.02, .30, .775), (3.98, .34, .745)):   # aros de cuero rojo claveteados con hueso
        hide(wrap(rad), (-3.3, 3.2, zc - w / 2, zc + w / 2), REDS[0], .0, .025, .012, ("top", "bottom"), (0, 0, zc))
        for b in np.arange(-2.9, 3.1, .42):
            q.stone((math.sin(b) * (rad + .035), -math.cos(b) * (rad + .035), zc + r.normal() * .02), .050, FANG)
    for e in (-1, 1):                                       # colmillos de la boca: hacen de la cara un orco
        t = np.linspace(0, 1, 12)[:, None]
        p = V3(e * .33, -.72, 4.36)
        tusk(p + np.hstack([e * .10 * np.sin(t * 2.6), -.10 * np.sin(t * 2.2), .62 * t]), .085, FANG)
        p = V3(e * .30, -.74, 2.40)
        tusk(p + np.hstack([e * .30 * np.sin(t * 2.2), -.22 * np.sin(t * 2.6), .55 * t]), .075, FANG)
        c = V3(e * .50, .06, 6.25)                             # corona: dos colmillos de gargantúa atados a la cima
        tusk(c + np.hstack([e * (.95 * np.sin(t * 2.45)), 0 * t, 1.85 * t - .25]), .17, BONE[0 if e < 0 else 4])
    for k in range(3):
        q.lash((0, 0, 6.12 + .11 * k), (r.normal() * .05, 0, 1), .76, 3, CORD, .036, k == 1)
    q.rope(np.stack([.80 * np.sin(np.linspace(-1.5, 1.5, 50)), -.80 * np.cos(np.linspace(-1.5, 1.5, 50)) - .03, 3.72 - .10 * np.cos(np.linspace(-1.5, 1.5, 50))], 1), .028, THONG)
    for e, sizes in ((-1, (.95, 1.25, .80)), (1, (1.10, .85))):
        plumes((e * .84, -.20, 3.80), sizes, .14)
        strand((e * .80, -.34, 3.66), 4, .24)
    mound((0, 0), 1.7, .42)
    wedge((0, 0), .85, 22, (.16, .42), REDROCK)
    for b in np.linspace(0, 2 * np.pi, 19)[:-1]:               # círculo de la plaza, como el que queda en las ruinas
        q.stone((2.15 * math.cos(b), 2.15 * math.sin(b), .08), r.uniform(.16, .30), REDROCK)
    turn(-12)
    return 8.2, 4.6


def salon():
    """11 × 15 m: ocho costillares sobre un zócalo de piedra roja, puerta entre dos colmillos y corona de colmillos en la cima."""
    cross, apex, n = 9.0, V3(.45, .2, 0), 8
    spec = [(19, 7.2, .58), (62, 7.5, .48), (107, 7.1, .54), (153, 7.6, .46), (199, 7.2, .55), (248, 7.4, .50), (297, 7.6, .52), (341, 7.1, .60)]
    out = lambda a: V3(math.sin(a), -math.cos(a), 0)
    side = lambda a: V3(math.cos(a), math.sin(a), 0)
    Z, ribs = np.linspace(-.9, cross, 80), []
    for i, (deg, dist, thick) in enumerate(spec):
        a = math.radians(deg)
        top, foot, tw, f1 = apex + out(a) * .50, out(a) * dist, r.uniform(-.35, .35), r.uniform(0, 6)
        g = np.clip(Z, 0, None) / cross
        P = top + (foot - top) * (1 - g ** (2.25 + tw * .6))[:, None] + side(a) * (tw * np.sin(g * math.pi) + .10 * np.sin(g * 8 + f1))[:, None] + np.stack([0 * Z, 0 * Z, Z], 1)
        d, tip, p = unit(P[-1] - P[-3]), [], P[-1]
        for x in np.linspace(0, 1, 12):
            p = p + unit(d * max(0, 1 - 4 * x) + V3(0, 0, 1) + (side(a) * .5 + out(a) * .75) * min(1, 2 * x)) * r.uniform(1.0, 1.7) / 12
            tip.append(p)
        q.bone(np.vstack([P, tip]), thick, thick * .46, BONE[i % 6], 1.15, 1., .9, i % 3 == 0)
        ribs.append((P, thick))
        mound(foot, 1.5, .55)
        wedge(foot, thick + .1, 7, (.16, .42), REDROCK)

    def at(i, z):
        P, thick = ribs[i % n]
        k = int(np.argmin(np.abs(P[:, 2] - z)))
        return P[k], P[min(k + 2, len(P) - 1)] - P[max(k - 2, 0)], thick * (1 - .50 * (k / len(P)) ** .8)

    def S(g, z):
        g, z = np.broadcast_arrays(np.asarray(g, float), np.asarray(z, float))
        i, u = np.floor(g).astype(int), (g - np.floor(g))[..., None]
        XY = np.array([[np.interp(z, Z, P[:, c]) for c in (0, 1)] for P, _ in ribs])
        pick = lambda j: np.stack([np.choose(j % n, XY[:, c]) for c in (0, 1)], -1)
        p, c = pick(i) * (1 - u) + pick(i + 1) * u, apex[:2] * (np.clip(z, 0, cross) / cross)[..., None]
        v = p - c
        w = -.34 - .9 * u * (1 - u) * np.sin(math.pi * np.clip(z / cross, 0, 1))[..., None] + .9 * u * (1 - u) * np.clip(1 - z / 5, 0, 1)[..., None]
        return np.concatenate([p + v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), .05) * w, z[..., None]], -1)

    mid = (0, 0, 3)
    hide(S, (-.0, 6.999, -.1, 1.3), DARK, -.05, .0, 0, (), mid)          # fondo de la base: que no entre luz entre las piedras
    for i in range(n - 1):
        quilt(S, (i - .02, i + 1.02, .7, 4.15), LOW, 3, 2, 0, mid)
        quilt(S, (i - .02, i + 1.02, 3.9, 6.6), HIGH, 2, 1, .10, mid)
    for i in range(n):
        quilt(S, (i - .02, i + 1.02, 6.3, cross - .45), HIGH[:3] + LOW[:2], 2, 1, .17, mid)
    for g0, g1 in ((7 - .02, 7.22), (7.78, 8.02)):             # a los lados de la puerta
        quilt(S, (g0, g1, .7, 4.3), LOW, 1, 2, .02, mid)
    hide(S, (6.97, 7.52, 4.0, 6.6), HIGH[0], .14, .12, .03, ("left", "right"), mid, .75)   # visera en dos pieles
    hide(S, (7.47, 8.03, 3.8, 6.6), HIGH[4], .18, .12, .03, ("left",), mid, .85)
    for i in range(n - 1):                                     # zócalo de piedra roja en seco, en tres hiladas desiguales
        for row in range(3):
            for g in np.arange(i + .06, i + .97, .115):
                p = S(g + r.normal() * .012 + .05 * (row % 2), .0) * [1.045, 1.045, 0]
                q.stone(p + [0, 0, .16 + row * .36 + r.normal() * .03], r.uniform(.25, .40) * (1.1 - .08 * row), REDROCK)
    for z, thick in ((4.15, .075), (6.55, .065)):              # dos anillos de tendón; pocas vueltas y finas en cada hueso
        for i in range(n):
            c, t, rad = at(i, z)
            q.lash(c, t, rad * 1.02, 5, CORD, .034, i % 3 == 0)
            if i < n - 1 or z > 5:
                u = np.linspace(0, .9999, 50)
                P = S(i + u, 0 * u + z - .10 * np.sin(u * math.pi))
                q.rope(P + unit_rows(P - V3(*mid)) * (.30 + .24 * np.abs(2 * u - 1) ** 4)[:, None], thick, CORD)
    for k in range(6):
        q.lash(apex + [r.normal() * .05, r.normal() * .05, cross - .25 + .13 * k], (r.normal() * .2, r.normal() * .2, 1), .86, 3, CORD, .045, k == 2)
    t = np.linspace(0, 1, 16)[:, None]
    for e in (-1, 1):                                       # jambas: dos colmillos enteros que se buscan arriba
        long, lean, rad = (5.9, 1.75, .44) if e < 0 else (4.75, 1.25, .35)
        tusk(V3(e * 2.05, -7.55, -.5) + np.hstack([-e * (lean * t ** 2.2) + e * .40 * np.sin(t * math.pi), .25 * t, long * t]), rad, BONE[1 if e < 0 else 2])
        mound((e * 2.05, -7.55), 1.1, .45)
        wedge((e * 2.05, -7.55), .42, 7, (.14, .34), REDROCK)
    for b, size in ((.5, 1.9), (2.3, 2.3), (3.9, 1.7), (5.4, 2.2)):   # corona de colmillos de gargantúa
        c = apex + out(b) * .55 + [0, 0, cross - .1]
        tusk(c + out(b) * (1.25 * np.sin(t * 2.5)) + np.hstack([0 * t, 0 * t, size * t]), .24, BONE[int(r.integers(6))])
    for x, w, h, up in ((-3.5, 1.30, 3.0, .25), (3.75, .95, 2.1, -.25)):                 # paños del clan a los lados de la puerta, en su palo
        log((x - w * .7, -7.55, 4.42 + up), (x + w * .7, -7.50, 4.50 + up), .07, .06, .02)
        banner(x, -7.60, 4.40 + up, w, h)
    u = np.linspace(0, 1, 70)
    L = V3(-1.35, -7.95, 4.00) * (1 - u)[:, None] + V3(1.35, -7.95, 3.9) * u[:, None] - np.stack([0 * u, 0 * u, .42 * np.sin(u * math.pi)], 1)
    q.rope(L, .034, THONG)
    for x, s in zip((.10, .20, .31, .42, .52, .63, .74, .86), (.34, .50, .30, .62, .44, .56, .32, .46)):
        fang(L[int(x * 69)] - [0, .01, .02], s, r.uniform(-.5, .5))
    for i, sizes in ((0, (1.2, 1.5, 1.0)), (7, (1.4, 1.1))):
        c, _, rad = at(i, 4.15)
        plumes(c + unit(c * [1, 1, 0]) * (rad + .15), sizes, .22)
    return 11.2, 16.2


unit_rows = lambda P: P / np.linalg.norm(P, axis=1)[:, None]
HIGHT = args[0] in ("atalaya", "totem")
size = (768, 1344) if HIGHT else (1344, 768)
H, W = {"tienda": tienda, "atalaya": atalaya, "totem": totem, "salon": salon}[args[0]]()
k = max(H, W * .62) / 5.75
q.ground(EARTH, max(1, k))
backlight(k, .35 if args[0] in ("tienda", "atalaya") else 1)
D, big = max(3.05 * max(H, W * .55), 9), max(size)
z0, z1 = -(.34 if args[0] == "tienda" else .07) * H, 1.07 * H
fov = max((z1 - z0) / size[1], 1.12 * W / size[0]) * big        # lo que tiene que caber en el lado largo
mid_z = z0 + fov * size[1] / big / 2
q.render(args[1], int(args[2]) if len(args) > 2 else 48, (0, -D, 1.25), 36 * D / fov, (mid_z - 1.25) / fov, (.085, .115, .14), .5,
         int(args[3]) if len(args) > 3 else 100, size)
