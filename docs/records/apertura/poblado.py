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
PIGMENT = q.material("pigmento", (.100, .080, .062), (.27, .225, .18), .95, 9, .6)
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


def tusk(P, r0, m, shape=lambda u: 1 - u ** 2.2):
    """Colmillo por el camino P: grueso en el pie, punta fina, una sola pieza. `shape`, otro perfil de grosor."""
    P = np.asarray(P, float)
    n, w, s = 60, 20, np.linspace(0, 1, len(P))
    u = np.linspace(0, 1, n)
    P = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1)
    _, U, V = q.frame(P)
    a, R = np.arange(w) / w * 2 * np.pi, r0 * shape(u) * (1 + .05 * np.sin(u * 30 + r.uniform(0, 6))) + .006
    v = (P[:, None] + R[:, None, None] * (U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)
    f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(n - 1) for j in range(w)]
    return q.mesh("colmillo", v, f + [tuple(range(w))[::-1], tuple(range((n - 1) * w, n * w))], m)


def hide(S, box, m, k=0., rag=.07, curl=.03, sew=(), center=(0, 0, 1), flare=None, mark=None):
    """Trozo de cuero sobre la superficie S(u, v): borde roto, pliegues y esquinas levantadas. `k` lo separa hacia fuera; `mark(x, y)`, en metros
    desde el centro, dice dónde va teñido de ceniza."""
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
    if mark is None:
        q.grid(P, m, .03)
    else:                                                   # malla más fina, solo para que el dibujo tenga filo
        fine = lambda A, n: np.stack([np.interp(np.linspace(0, len(A) - 1, n), np.arange(len(A)), c) for c in A.reshape(len(A), -1).T], 1).reshape((n,) + A.shape[1:])
        hi = fine(fine(P, nz * 7).swapaxes(0, 1), na * 7).swapaxes(0, 1)
        o = q.grid(hi, m, .03)
        o.data.materials.append(PIGMENT)
        gx, gy = np.meshgrid((np.linspace(0, 1, na * 7) - .5) * wide, (np.linspace(0, 1, nz * 7) - .5) * tall)
        o.data.polygons.foreach_set("material_index", mark(gx, gy)[:-1, :-1].ravel().astype(np.int32))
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
    """Paño de cuero rojo del clan, colgado y deshilachado, con el emblema de Maktor: un colmillo mellado por un Canizor."""
    S = lambda u, v: np.stack([x + u * w / 2, y + .05 * np.sin(u * 5 + v * 3) * (1 - v), top - h * (1 - v)], -1)
    hide(S, (-1, 1, 0, 1), REDS[int(r.integers(3))], 0, .10, .02, ("top",), (x, y + 5, top), None, fang_mark(w, x) if glyph else None)
    if glyph:
        r.uniform(-.16, .16), r.random()                    # los dos sorteos del signo anterior: sin ellos cambiaría el resto de la maqueta


def fang_mark(w, seed):
    """Emblema del clan (clanes-orcos.md:252), pintado a dedo: colmillo curvo con dos mellas y tres zarpazos que lo cruzan."""
    rough = np.random.default_rng(int(abs(seed) * 1000))
    k = rough.uniform(0, 6, 2)

    t = np.linspace(0, 1, 70)
    knots = np.linspace(0, 1, 6)
    cx, cy = np.interp(t, knots, (-.20, .02, .14, .17, .09, -.10)), np.interp(t, knots, (-.50, -.38, -.18, .08, .34, .56))
    cx, cy = (np.convolve(np.pad(c, 8, "edge"), np.ones(17) / 17, "valid") for c in (cx, cy))
    half = .165 * (1 - t ** 1.5) ** .9

    def mark(gx, gy):
        X, Y = gx / w / 1.12, gy / w / 1.12
        X, Y = X + .009 * np.sin(Y * 27 + k[0]), Y + .009 * np.sin(X * 33 + k[1])
        fang = np.min([np.hypot(X - a, Y - b) - h for a, b, h in zip(cx, cy, half)], axis=0) < 0
        for x0, y0, size in ((.325, .05, .13), (.20, .36, .085)):      # mellas en el canto de fuera
            fang &= ~(np.abs(Y - y0 + .25 * (X - x0)) < size * np.clip((X - x0 + size * 1.5) / (size * 1.5), 0, 1.4) * .7)
        for j in range(3):                                  # zarpazos: cuero limpio, en diagonal
            s_, d = X * .87 - Y * .50, X * .50 + Y * .87 + .33 - .100 * j
            fang &= ~(np.abs(d + .25 * (s_ - .1) ** 2) < .019 - .012 * np.clip(s_ - .1, -.5, .5))
        return fang
    return mark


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


def carve(rows, sculpt, mats, power=.84, n=(300, 360)):
    """Cabeza de una pieza: `rows` = (frente, altura, medio ancho, arriba, abajo) a lo largo de su eje. `sculpt(s, f, X, v, th, P)` da el
    relieve y el material de cada punto. Devuelve pin(s, grados) -> punto y normal, para clavar cosas encima."""
    rows, k = np.array(rows, float), np.linspace(0, 1, n[0])
    f, z, w, top, low = (np.interp(k, np.linspace(0, 1, len(rows)), c) for c in rows.T)
    f, z, w, top, low = (np.convolve(np.pad(c, 12, "reflect", reflect_type="odd"), np.hanning(25) / np.hanning(25).sum(), "valid") for c in (f, z, w, top, low))
    T = np.stack([-np.gradient(f), np.gradient(z)], 1)
    T /= np.linalg.norm(T, axis=1)[:, None]
    th = np.linspace(-np.pi / 2, 1.5 * np.pi, n[1])          # la costura, abajo
    sq = lambda c: np.sign(c) * np.abs(c) ** power
    v = ((top + low) / 2)[:, None] + ((top - low) / 2)[:, None] * sq(np.sin(th))[None]
    x = np.maximum(w, .004)[:, None] * sq(np.cos(th))[None]
    P = np.stack([x, -f[:, None] + v * T[:, 1:], z[:, None] - v * T[:, :1]], 2)          # la sección gira con el eje
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    mid = np.stack([0 * f, -f, z], 1)[:, None]
    N *= np.sign((N * (P - mid)).sum(2, keepdims=True).mean())
    S, TH = np.meshgrid(k, th, indexing="ij")
    d, idx = sculpt(S, np.broadcast_to(f[:, None], S.shape), np.abs(x), v, TH, P)
    P = P + N * d[..., None]
    o = q.grid(P, mats[0], 0)
    for m in mats[1:]:
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", idx[:-1, :-1].ravel().astype(np.int32))

    def pin(s, deg):
        i, j = int(round(s * (n[0] - 1))), int(round(((deg + 90) % 360) / 360 * (n[1] - 1)))
        return P[i, j], N[i, j]

    def at(e, f0, v0):                                       # el punto de la piel con ese frente y esa altura, a un lado o al otro
        i = np.argmin(np.abs(f - f0) + (np.arange(n[0]) > .8 * n[0]))
        j = np.argmin(np.abs(v[i] - v0) + 9 * (x[i] * e < 0))
        return P[i, j], N[i, j]
    pin.at = at
    return pin


bump = lambda g, w: np.exp(-(g / w) ** 2)


def ball(c, rad, m):
    q.bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=rad, location=tuple(map(float, c)))
    q.bpy.context.object.data.materials.append(m)
    q.bpy.ops.object.shade_smooth()


def scute(c, n, rad, m, spike=.16):
    """Placa de la coraza de la gargantúa: escudo irregular de borde roto, picado, con una púa y el canto de abajo levantado."""
    n = unit(n)
    u_ = unit(np.cross(V3(0, 0, 1), n))
    v_ = np.cross(n, u_)
    rr, ph = np.meshgrid(np.linspace(0, 1, 22), np.linspace(0, 2 * np.pi, 66), indexing="ij")
    k = r.uniform(0, 6, 4)
    edge = 1 + .15 * np.sin(3 * ph + k[0]) + .20 * np.abs(np.sin(4.5 * ph + k[1])) + .05 * np.sin(13 * ph + k[2])
    edge[:, -1] = edge[:, 0]
    X, Y = rr * edge * np.cos(ph) * rad, rr * edge * np.sin(ph) * rad * 1.12
    h = .08 * (1 - rr ** 2) + spike * np.exp(-np.hypot(X, Y - .10 * rad) / (.24 * rad)) - .09 * np.sin(ph) * rr
    h += (q.field(16, 5, 66, 22) * .020 + q.field(34, 9, 66, 22) * .012) * np.clip(rr * 4, 0, 1)
    q.grid(V3(*c) + X[..., None] * u_ + Y[..., None] * v_ + h[..., None] * n, m, .045)


def totem():
    """8 m: un tronco de ciénaga con tres animales del bestiario, uno por piso y por peso: gargantúa de ceniza, corredor de cauce
    y cruzavientos. Es la insignia del clan, más bandera que ídolo."""
    high, na, nz = 6.75, 380, 900
    a, z = np.meshgrid(np.linspace(-np.pi, np.pi, na, endpoint=False), np.linspace(-.5, high, nz))
    x = a * .68                                             # metros sobre la corteza; 0 mira al frente
    D, paint = np.zeros_like(a), np.zeros(a.shape, np.int32)   # relieve y pigmento: 0 madera, 1 tizne, 2 barro rojo, 3 ceniza

    def cut(pts, w, d, c=None):                             # golpe de azuela por una línea; con d negativo, cordón saliente
        nonlocal D
        g = np.zeros_like(a)
        for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
            L = (x1 - x0) ** 2 + (z1 - z0) ** 2
            t = np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / L, 0, 1)
            e = np.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0))
            g = np.maximum(g, np.clip(1.25 - e / w, 0, 1) ** .6)
        D = D - d * g
        if c is not None:
            paint[g > .45] = c

    def dot(cx, cz, rx, rz, d, c=None):
        nonlocal D
        g = np.clip(1.15 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2, 0, 1) ** .5
        D = D + d * g
        if c is not None:
            paint[g > .5] = c

    def plate(cx, cz, rx, rz, d, c=3):                      # placa en punta que monta sobre la siguiente; rz negativo, punta abajo
        nonlocal D
        u, v = np.abs(x - cx) / rx, (z - cz) / rz
        on = (v > -1) & (v < 1) & (u < np.where(v > 0, 1 - v ** 1.5, 1 - .25 * v ** 2))
        g = d * (.35 + .65 * (v + 1) / 2) * (1 - .45 * u)
        D = np.where(on, np.maximum(D, 0) * .35 + g, D)
        paint[on] = c
        paint[on & (u > np.where(v > 0, 1 - v ** 1.5, 1 - .25 * v ** 2) - .10)] = 1

    # 1. Gargantúa de ceniza: pliegues del cuello; la cabeza y la coraza son piezas aparte
    for k in range(-9, 10):
        cut([(k * .20, 2.70), (k * .21 + .03, 1.7), (k * .20, .70)], .045, -.045)
    # 2. Corredor de cauce (el del banner, no el de la miniatura): rojo, placas del lomo y sus seis patas abrazadas al tronco
    paint[(z > 2.95) & (z < 4.68)] = 2
    dot(0, 3.90, .62, .62, .12, 2)
    for e in (-1, 1):
        for k in range(3):
            c = .44 + .52 * k
            cut([(e * (c + .10), 3.72 + .2 * min(k, 1)), (e * (c + .24), 3.46), (e * c, 3.22)], .075, -.17, 2)
            cut([(e * (c + .36), 3.90), (e * (c + .38), 3.20)], .035, .07, 1)
            for t in (-.07, 0, .07):
                cut([(e * c + t, 3.20), (e * c + t * 1.6, 3.08)], .026, -.19, 1)
        for k in range(4):
            cut([(e * (.95 + .22 * k), 4.52), (e * (1.02 + .22 * k), 4.18)], .035, .05, 1)
    for k, cz in enumerate((4.50, 4.34, 4.18)):
        plate(0, cz, .21 - .03 * k, .19, .17 - .02 * k, 2)
    # 3. Cruzavientos: cuello y pecho de escamas claras en punta hacia abajo, ceño de rapaz
    for j, cz in enumerate(np.arange(5.02, 5.72, .17)):
        n = 9 + j % 2
        for i in range(n):
            plate((i - (n - 1) / 2) * .27 + r.normal() * .012, cz, .165, -.17, .11)
    R = .74 - .020 * z + .035 * np.cos(2 * a + 1) + .03 * np.sin(z * 1.3)
    grain = -np.abs(q.field(46, 5, na, nz)) * .012 - np.clip(np.abs(q.field(17, 3, na, nz)) * -1 + .10, 0, .1) * .8
    chips = q.field(60, 110, na, nz) * .007 + q.field(22, 34, na, nz) * .010
    R = R + D + grain * .6 + chips * .8
    paint[(paint > 1) & (q.field(40, 30, na, nz) > .62)] = 0    # pigmento saltado: se ve la madera
    V = np.stack([np.sin(a) * R, -np.cos(a) * R, z], 2)
    f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nz - 1) for i in range(na)]
    wood = lambda n, lo, hi: q.material(n, lo, hi, .84, 4, 1., tuple(c * .45 for c in hi), (1, 1, .12), ((.050, .029, .020), 1.1))
    trunk = q.mesh("tronco", V.reshape(-1, 3), f + [tuple(range((nz - 1) * na, nz * na))], wood("cienaga", (.016, .011, .008), (.120, .078, .052)))
    clay, ash = wood("barro", (.060, .017, .011), (.185, .048, .030)), wood("ceniza", (.085, .070, .055), (.34, .295, .24))
    dark = wood("ala", (.006, .0055, .0055), (.026, .022, .021))
    for m in (SOOT, clay, ash):
        trunk.data.materials.append(m)
    trunk.data.polygons.foreach_set("material_index", np.r_[paint[:-1].ravel(), 0].astype(np.int32))

    wrap = lambda rad: lambda u, v: np.stack([np.sin(u) * rad, -np.cos(u) * rad, v], -1)
    for zc, w, rad in ((.42, .34, .82), (2.90, .26, .80), (4.74, .28, .76)):    # aros rojos con tachones de hueso: separan los pisos
        hide(wrap(rad), (-3.3, 3.2, zc - w / 2, zc + w / 2), REDS[0], .0, .025, .012, ("top", "bottom"), (0, 0, zc))
        for b in np.arange(-2.9, 3.1, .42):
            q.stone((math.sin(b) * (rad + .035), -math.cos(b) * (rad + .035), zc + r.normal() * .02), .050, FANG)
    t = np.linspace(0, 1, 18)[:, None]
    path = lambda x, y, z: np.hstack([x + 0 * t, y + 0 * t, z + 0 * t])
    # gargantúa: casco de hueso picado sobre una cara oscura y arrugada, coraza de placas con púa, cuatro colmillos y el cuerno
    amber = q.material("ambar", (.42, .11, .010), (.80, .30, .035), .22, 3, .1)
    bare = q.material("piel-ceniza", (.010, .0075, .006), (.046, .034, .026), .66, 5, .35)
    for zc, step, rad, skip in ((.92, .62, .36, .9), (1.36, .66, .40, 1.05), (1.84, .66, .42, 1.0), (2.28, .60, .40, .75), (2.62, .56, .34, 0)):
        for b in np.arange(-3.0 + .3 * r.random(), 3.1, step):
            if abs(b) >= skip:
                R_ = .80 + .05 * r.random()
                scute((math.sin(b) * R_, -math.cos(b) * R_, zc + r.normal() * .04), (math.sin(b), -math.cos(b), .25), rad * r.uniform(.88, 1.12), ash, r.uniform(.20, .34))
    down = .44                                               # la cabeza cuelga: por cada metro al frente baja .44
    tilt = unit(V3(0, -1, -down))
    loc = lambda x, f, v: V3(0, 0, 2.20) + np.hstack([x + 0 * t, -f + v * tilt[2] + 0 * t, -down * f - v * tilt[1] + 0 * t])

    def face(s, f, X, v, th, P):
        helm_v = np.interp(f, (.3, .75, .96, 1.10, 1.25, 1.45, 1.58, 1.64), (-.20, .02, .27, .27, .04, .00, .10, .5)) + .06 * np.abs(np.sin(f * 19)) + .025 * np.sin(f * 43)
        helm = v > helm_v
        big, fine = q.field(22, 16, *f.shape[::-1]), q.field(60, 50, *f.shape[::-1])
        d = np.where(helm, .10 + .024 * big + .016 * fine - .05 * (big < -.55) + .03 * bump(v - helm_v, .03), 0)
        re = np.sqrt((f - 1.08) ** 2 + (v - .07) ** 2)
        zm = -.38 + .10 * np.clip((1.25 - f) / .3, 0, 1)
        mouth = np.clip(1.2 - np.abs(v - zm) / (.100 * np.clip((f - .98) / .35, 0, 1) + .001), 0, 1) * (f > 1.0)
        rn = np.hypot((X - .17) / 1.25, v + .13 - .4 * (X - .17)) + np.clip(1.50 - f, 0, 9) * 3
        skin = .024 * np.sin(f * 50 + 2.2 * np.sin(v * 9)) * np.clip((1.0 - f) / .15, 0, 1) + .018 * np.sin(re * 66) * bump(re, .30) + .012 * fine
        skin += .018 * np.sin(v * 52 + 3 * np.sin(f * 7) + big) * (f > 1.1) * bump(v + .22, .14)
        d += np.where(helm, 0, skin + .030 * bump(re - .105, .026) - .05 * bump(re, .065) + .13 * bump(v - .155 - .45 * (1.08 - f), .040) * bump(f - 1.08, .16))
        d += .08 * bump(np.hypot(f - .88, v + .34), .16) + .05 * bump(v - zm - .12, .05) * (f > 1.15) + .08 * bump(v - zm + .13, .06) * (f > 1.10)
        d += (.055 * bump(rn - .09, .03) - .10 * bump(rn, .055)) * ~helm
        d -= .17 * mouth
        return d, np.where((mouth > .35) | ((rn < .055) & ~helm), 2, np.where(helm, 1, 0))
    shape = ((.25, .66, .56, -.60), (.60, .78, .66, -.68), (.90, .74, .60, -.72), (1.15, .60, .47, -.70), (1.38, .50, .35, -.66), (1.56, .45, .25, -.60), (1.68, .37, .16, -.52), (1.74, .20, .05, -.36), (1.75, 0, -.08, -.20))
    pin = carve([(f_, 2.20 - down * f_, *o_) for f_, *o_ in shape], face, (bare, ash, SOOT))
    for s_, a_, k in ((.12, 90, .34), (.15, 62, .28), (.15, 120, .30), (.24, 78, .30), (.25, 104, .26), (.22, 40, .30), (.22, 140, .32), (.33, 58, .22), (.33, 124, .24), (.36, 90, .24), (.44, 72, .17), (.45, 110, .18), (.52, 92, .15)):
        c, n = pin(s_, a_)
        tusk(c - n * .06 + n * (k * t) + V3(0, .25 * k, .15 * k) * t ** 2, .10, ash, lambda u: 1 - u ** .9)
    for e in (-1, 1):
        c, n = pin.at(e, 1.08, .07)
        ball(c - n * .020, .064, amber)
        ball(c + n * .030 + V3(0, 0, -.004), .021, SOOT)
        for j in range(8):                                  # nudo de hueso del carrillo, de donde cuelga el colmillo de fuera
            c, n = pin.at(e, .90 + .06 * r.normal(), -.14 - .05 * j)
            q.stone(c + n * .03, r.uniform(.085, .14), ash)
    tusk(loc(.02 * t, 1.44 + .42 * np.sin(t * 1.9), .20 + .80 * t ** 1.15), .185, BONE[0], lambda u: 1 - u ** 1.7)
    for e, k in ((-1, 1.), (1, .86)):
        tusk(loc(e * (.38 + .26 * np.sin(t * 2.3)), 1.30 + .34 * np.sin(t * 1.9), -.44 - .10 * np.sin(t * 3) + .78 * k * t ** 1.5), .115, BONE[2 if e < 0 else 4])
        tusk(loc(e * (.74 + .18 * np.sin(t * 2.4)), .90 + .30 * t, -.48 - .62 * k * t), .135, BONE[3 if e < 0 else 1], lambda u: 1 - u ** 1.8)
        for x_, k_ in ((.08, .10), (.19, .13), (.30, .16)):
            tusk(loc(e * x_, 1.66 - .30 * x_, -.50 + k_ * t), .034, FANG)
    # corredor: cabeza de otra pieza, ancha y roma, con la boca cerrada; f es lo que sale hacia el frente y 4.02 su altura
    f, th = np.meshgrid(np.r_[np.linspace(.30, 1.28, 150), 1.28 + .18 * np.sin(np.linspace(0, np.pi / 2, 70)[1:])], np.linspace(0, 2 * np.pi, 360), indexing="ij")
    prof = lambda *v: np.interp(f, (.30, .55, .80, 1.00, 1.20, 1.36, 1.46), v)
    cap = np.clip(1 - np.clip((f - 1.28) / .18, 0, 1) ** 2.6, 0, 1) ** (1 / 2.6)
    wide, top, low = prof(.62, .66, .61, .47, .37, .345, .335), prof(.36, .42, .41, .33, .24, .19, .17), prof(-.40, -.45, -.43, -.37, -.32, -.29, -.27)
    sq = lambda c: np.sign(c) * np.abs(c) ** .80
    mid, half = (top + low) / 2, (top - low) / 2
    P = np.stack([wide * cap * sq(np.cos(th)), -f, 4.02 + mid + half * cap * sq(np.sin(th))], 2)
    X, Z = np.abs(P[..., 0]), P[..., 2] - 4.02
    N = np.stack([P[..., 0] / wide ** 2, -3 * np.clip((f - 1.20) / .2, 0, 1) - .12, (Z - mid) / half ** 2], 2)
    N /= np.linalg.norm(N, axis=2, keepdims=True)           # punto a punto: unit() normaliza el conjunto entero
    side = (f > .6) & (X > .25)
    eye_at = int(np.argmin(np.where(P[..., 0] > 0, np.hypot(f - .96, Z - .15) + (X < .3) * 9, 9)))
    ec = P.reshape(-1, 3)[eye_at]
    re = np.linalg.norm(np.stack([X, P[..., 1], P[..., 2]], 2) - ec, axis=2)
    rn = np.sqrt(((X - .17) / 1.1) ** 2 + (f - 1.44) ** 2 * .5 + (Z + .00 - 1.1 * (X - .17) - .02) ** 2)
    zm = -.120 - .045 * np.clip(X / .33, 0, 1) ** 2 - .05 * np.clip((1.02 - f) / .2, 0, 1)      # boca cerrada, recta y seria
    mouth = bump(Z - zm, .018) * np.clip((f - .80) / .06, 0, 1)
    d = .060 * bump(re - .145, .030) + .034 * bump(re - .225, .020) + .020 * bump(re - .290, .018) - .06 * bump(re, .085)          # párpados y pliegues
    d += .09 * bump(np.hypot((f - .98) / 1.8, Z - .315), .070) * side                                        # ceja
    d += .08 * bump(np.hypot(f - .68, Z + .16), .17) * (X > .3)                                    # carrillo
    d += .030 * bump(rn - .085, .028) - .075 * bump(rn, .052)                                      # orificios de la nariz
    d += .045 * np.clip((f - 1.34) / .04, 0, 1) * np.clip((Z + .045) / .03, 0, 1) * np.clip((.29 - X) / .04, 0, 1)   # trufa
    d -= .060 * mouth + .025 * bump(X, .016) * (f > 1.3) * (Z > -.15) * (Z < .04)
    d += .022 * bump(Z - zm - .060, .035) * (f > .9) + .020 * bump(Z - zm + .055, .035) * (f > .9)   # labios
    scale = np.maximum(np.cos(f * 44) * np.cos(th * 20), 0) ** .5 * .024 * np.clip((1.25 - f) / .3, 0, 1) * (re > .25)
    fa, fb = q.field(60, 12, *f.shape[::-1]) * .007, -np.clip(.07 - np.abs(q.field(9, 20, *f.shape[::-1])), 0, .07) * .22
    P = P + N * (d + scale + fa + fb)[..., None]
    o = q.grid(P, clay, 0)
    o.data.materials.append(SOOT)
    o.data.polygons.foreach_set("material_index", ((mouth > .5) | (rn < .050))[:-1, :-1].ravel().astype(np.int32))
    eye = q.material("ojo", (.004, .003, .003), (.014, .009, .006), .25, 2, .1)
    for e in (-1, 1):
        q.bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=.112, location=(float(e * (ec[0] - .055)), float(ec[1] + .01), float(ec[2])))
        q.bpy.context.object.data.materials.append(eye)
        q.bpy.ops.object.shade_smooth()
        n = unit(V3(e * .80, -.60, .10))                    # oreja: copa pequeña y redonda, detrás del ojo
        u_ = unit(np.cross(n, V3(0, 0, 1)))
        v_ = np.cross(u_, n)
        rr, ph = np.meshgrid(np.linspace(.02, 1, 14), np.linspace(0, 2 * np.pi, 40), indexing="ij")
        q.grid(V3(e * .70, -.50, 4.24) + n * (.11 * rr ** 2)[..., None] + .115 * rr[..., None] * (np.cos(ph)[..., None] * u_ + 1.12 * np.sin(ph)[..., None] * v_), clay, .035)
        tusk(path(e * (.22 + .34 * t), -.80 + .02 * t, 4.38 + .26 * t - .07 * t ** 3), .042, clay)     # cuernecillo hacia atrás
        for k in range(5):                                  # bigotes: tendón fino, caídos
            c = V3(e * (.34 - .006 * k), -1.22 - .045 * k, 3.99 - .035 * (k % 3))
            q.curve([c + np.hstack([e * (.20 + .05 * (k % 3)) * np.sin(t * 1.7), -.10 * t, -(.26 + .07 * (k % 2)) * t ** 2])], .0055, SOOT)
    # cruzavientos: cráneo y pico, una sola cuña clara; ceño afilado, ojo ámbar hundido, mandíbula oscura y cresta de lanzas
    def bird(s, f, X, v, th, P):
        head_ = np.clip((.60 - s) / .12, 0, 1)
        side_ = np.abs(np.cos(th))
        w_ = np.abs(2 * ((th * 3.2) % 1) - 1)
        row = (s * 15 + .45 * w_) % 1
        d = (.045 * (1 - row) - .020) * head_ + q.field(60, 8, *s.shape[::-1]) * .007 - np.clip(.06 - np.abs(q.field(26, 4, *s.shape[::-1])), 0, .06) * .25
        brow = v - np.interp(f, (.35, .70, 1.02, 1.16), (.42, .25, .105, .05))
        d += .13 * bump(brow, .050) * (f > .4) * (f < 1.2) * side_ ** .5                         # ceño: baja hacia el pico
        re = np.hypot(f - .90, v - .055)
        d -= .085 * bump(re, .085) * (X > .1)
        d += .045 * bump(X, .045) * (v > 0) * np.clip((s - .3) / .2, 0, 1)                        # lomo del pico
        rn = np.hypot((f - 1.19) * .7, v - .05)
        d -= .05 * bump(rn, .030) * (X > .05)
        gape = bump(v + .165 - .10 * np.clip((1.0 - f) / .4, 0, 1), .018) * (f > .62) * (s < .74)
        d -= .05 * gape
        return d, np.where((gape > .5) | ((rn < .022) & (X > .05)) | ((row > .93) & (head_ > .5)) | ((re < .075) & (X > .1)), 1, 0)
    pin = carve(((.20, 6.10, .60, .46, -.44), (.50, 6.12, .62, .50, -.44), (.78, 6.10, .52, .42, -.36), (1.02, 6.06, .37, .31, -.27), (1.22, 5.99, .27, .24, -.22), (1.42, 5.84, .195, .19, -.18),
                 (1.55, 5.62, .135, .145, -.13), (1.57, 5.38, .070, .085, -.07), (1.51, 5.20, .0, .01, -.01)), bird, (ash, SOOT))
    tusk(path(0 * t, -.55 - .84 * t, 5.80 - .30 * t ** 1.3), .20, BONE[3], lambda u: 1 - u ** 1.5)
    for e in (-1, 1):
        ball((e * .415, -.915, 6.155), .060, amber)
    for s_, n, size, lean in ((.34, 7, .50, .55), (.24, 9, .85, .75), (.12, 10, 1.20, .95)):       # lanzas hacia atrás: las del cráneo, más cortas
        for i in range(n):
            a_ = -8 + 196 * i / (n - 1)
            c, nn = pin(s_, a_)
            k = size * r.uniform(.86, 1.12) * (.62 + .38 * math.sin(math.radians(max(a_, 0))))
            go = unit(nn * .75 + V3(0, lean, .42))
            tusk(c - go * .08 + go * (k * t) + V3(0, 0, .10 * k) * t ** 2, .072, ash, lambda u: (.75 + .9 * u) * np.clip(1 - u, 0, 1) ** .8)
    for j, (n, back, size) in enumerate(((5, -.34, .62), (6, -.02, .92), (5, .32, 1.10))):
        for i in range(n):
            e = (i - (n - 1) / 2) / ((n - 1) / 2)
            k = size * (1 - .32 * abs(e)) * r.uniform(.88, 1.1)
            tusk(path(e * .56 + e * .40 * k * t, back + (.16 + .28 * j) * k * t ** 1.4, 6.52 - .12 * abs(e) + k * t), .105, BONE[int(r.integers(6))])
    for e in (-1, 1):
        for k in range(3):
            tusk(path(e * .34 + (k - 1) * (.11 + .05 * t), -.78 - .20 * np.sin(t * 2.6), 5.00 - .36 * t), .055, SOOT)

    def blade(root, d, size, w):                            # pluma tallada en tabla: nervio, canto mellado y punta teñida
        d, n, nw = unit(d), 46, 9
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, nw), indexing="ij")
        side = unit(np.cross(d, V3(0, 1, 0)))
        half = w * np.minimum(1, .45 + u * 2.2) * np.clip(1 - u ** 5, 0, 1) ** .7 * (1 + .09 * q.field(9, 1, n, 2)[0][:, None] * np.abs(v))
        P = V3(*root) + d * (u * size)[..., None] + side * (half * v)[..., None] + V3(0, 1, 0) * (.05 * np.abs(v) + .10 * u ** 2)[..., None]
        o = q.grid(P, dark, .035)
        o.data.materials.append(clay)
        o.data.polygons.foreach_set("material_index", (.5 * (u[:-1, :-1] + u[1:, 1:]) > r.uniform(.74, .82)).ravel().astype(np.int32))
    for e, k in ((-1, 1.), (1, .95)):
        A, W, T = V3(e * .30, .30, 5.40), V3(e * 1.55, .34, 7.55 * (.5 + .5 * k)), V3(e * 2.12, .36, 6.95 * (.5 + .5 * k))
        bend = A * (1 - t) ** 2 + 2 * (V3(e * 1.25, .34, 6.1)) * t * (1 - t) + W * t ** 2
        q.bone(bend, .17, .12, dark, 1., 1., .5, False)        # brazo del ala: un palo curvo metido en el tronco
        q.bone(line(W, T, .02), .12, .07, dark, 1., 1., .5, False)
        tie((0, 0, 0), W - A, (W * .96 + A * .04) * [1, 1, 1], .16, 6)
        tie((0, 0, 0), bend[5] - bend[3], bend[5], .19, 7)
        tusk(W + np.hstack([e * (.34 * np.sin(t * 2.6)), -.05 * t, .48 * np.sin(t * 1.9)]), .085, BONE[1])
        for j in range(3, 17):
            c = bend[j] + (bend[min(j + 1, 17)] - bend[j]) * r.random()
            tusk(c + np.hstack([e * (.10 + .20 * t), -.10 - .05 * t, .06 + .20 * t]) * r.uniform(.8, 1.3), .050, ash, lambda u: 1 - u ** 1.2)
        for i in range(8):
            g = i / 7
            blade(bend[int(5 + g * 11)] + [0, -.13 - .03 * (i % 2), .02], V3(e * (.14 + .30 * g), 0, -1), (.55 + .35 * g) * r.uniform(.9, 1.1), .12)
        for i in range(11):
            g = i / 10
            root = bend[int(5 + g * 1.55 * 12)] if g < .645 else W + (T - W) * (g - .645) / .355
            d = V3(e * (.10 + .42 * g ** 1.5), 0, -1)
            blade(root + [0, -.02 - .035 * (i % 2), .03], d, (.95 + 1.55 * math.sin(.35 + g * 1.75)) * k * r.uniform(.93, 1.05), .155)
    for e, sizes in ((-1, (.85, 1.05)), (1, (.95, .70, .8))):
        plumes((e * .84, -.16, 2.80), sizes, .14)
    mound((0, 0), 1.7, .42)
    wedge((0, 0), .85, 22, (.16, .42), REDROCK)
    for b in np.linspace(0, 2 * np.pi, 19)[:-1]:               # círculo de la plaza, como el que queda en las ruinas
        q.stone((2.15 * math.cos(b), 2.15 * math.sin(b), .08), r.uniform(.16, .30), REDROCK)
    turn(-25)
    return 8.2, 5.7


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
size = {"atalaya": (704, 1344), "totem": (1046, 1344)}.get(args[0], (1344, 768))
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
