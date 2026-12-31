"""Maqueta de la choza de las llanuras según su ficha (docs/metodo/fichas/choza-llanuras.json).
blender -b -P choza_llanuras.py -- salida.png [muestras] [% de tamaño: 50 para un borrador]
6 costillares, cuerda de la cima, 2 anillos, cuerda del suelo, 5 pieles de abajo y 5 de arriba. Nada más."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maqueta as q  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
r = q.rng
R0, CROSS, BEND = 3.95, 4.85, 2.5  # radio en tierra, altura del cruce y panza de la cúpula
RING = (2.75, 4.05)     # altura de los anillos: sobre la puerta y a media cúpula
TURN = .20              # la choza, un poco girada
RIBS = [TURN + math.radians(30 + 60 * k) for k in range(6)]  # la puerta queda entre el último y el primero

BONE = q.material("hueso", (.10, .052, .024), (.47, .32, .17), .68, 3.0, .75, (.29, .185, .092), (1, 1, .35), ((.10, .042, .024), .9))
CORD = q.material("tendon", (.020, .011, .007), (.075, .040, .022), .9, 14, .8)
LOW = [q.material(f"abajo{i}", *(tuple(c * k for c in z) for z in ((.040, .012, .007), (.20, .055, .029))), .75, 1.7, .85,
                  tuple(c * k for c in (.105, .031, .017)), (1, 1, 1), ((.070, .030, .019), .9)) for i, k in enumerate((.8, 1.15, .95, 1.3, .7))]
HIGH = [q.material(f"arriba{i}", *(tuple(c * k for c in z) for z in ((.085, .030, .016), (.34, .135, .068))), .75, 1.7, .8,
                   tuple(c * k for c in (.20, .070, .036))) for i, k in enumerate((1., .72, 1.2, .85, 1.05))]
EARTH = q.material("tierra", (.085, .034, .022), (.17, .074, .048), 1, 1.6, .7)
ROCK = q.material("piedra", (.075, .042, .032), (.21, .13, .10), .9, 2.5, .9)

out = lambda a: np.array([math.sin(a), -math.cos(a), 0])   # a = 0 mira a la cámara
side = lambda a: np.array([math.cos(a), math.sin(a), 0])
prof = lambda z: R0 * (1 - (max(z, 0) / (CROSS + .12)) ** BEND)  # contorno: casi recto abajo, curvado hacia la cima


def turn_to(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


def tent(a, z, k=0.):
    """Punto de la piel: tensa entre dos costillares, algo hundida en medio; k la separa hacia fuera. Admite rejillas."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    d = np.min([np.abs(turn_to(a, x)) for x in RIBS], axis=0)
    f = 1 - d / (math.pi / 6)                          # 1 en el hueso, 0 en medio del hueco
    flat = math.cos(math.pi / 6) / np.cos(math.pi / 6 - d)
    sag = .16 * (1 - f) ** 1.5 * np.sin(math.pi * np.clip(z / CROSS, 0, 1))
    R = R0 * (1 - (np.maximum(z, 0) / (CROSS + .12)) ** BEND) * (.35 + .65 * flat) - .27 - sag + k
    return np.stack([np.sin(a) * R, -np.cos(a) * R, z], -1)


# 1 y 2: costillares clavados y cruzados, cada uno pasa al lado del siguiente
ribs = []
for i, a in enumerate(RIBS):
    lean, thick, z = r.normal() * .11, r.uniform(.27, .33), np.linspace(-.9, CROSS, 70)
    P = np.array([out(a) * math.hypot(prof(h), .33) + side(a) * (lean * math.sin(max(h, 0) * .9)) + [0, 0, h] for h in z])
    d = P[-1] - P[-3]
    d, tip, p, size = d / np.linalg.norm(d), [], P[-1], r.uniform(.075, .10)
    for x in np.linspace(0, 1, 14):                     # tras la atadura, cada punta sube y pasa por delante de la siguiente
        e = d * max(0, 1 - 4 * x) + np.array([0, 0, 1.]) + (side(a) * .75 + out(a) * .30) * min(1, 2 * x)
        p = p + e / np.linalg.norm(e) * size
        tip.append(p)
    P = np.vstack([P, tip])
    P[:, 2] += (i % 3) * .05 * np.clip(P[:, 2] / CROSS, 0, 1)
    q.bone(P, thick, thick * .52, BONE, 1.75, 1.2)
    ribs.append((P, thick))
    mound = [out(a) * (prof(0) + math.cos(b) * R) + side(a) * math.sin(b) * R + [0, 0, .20 * (1 - (R / .85) ** 2) - .02]
             for R in np.linspace(.05, .85, 8) for b in np.linspace(0, 2 * np.pi, 24)]
    q.grid(np.array(mound).reshape(8, 24, 3), EARTH, 0)
    for k in range(9):                                  # piedras que calzan el pie
        b, R = k / 9 * 2 * np.pi + r.normal() * .15, thick + r.uniform(.14, .30)
        s = r.uniform(.11, .20)
        q.stone(out(a) * (prof(0) + math.cos(b) * R) + side(a) * math.sin(b) * R + [0, 0, .10 + s * .3], s, ROCK)


def at(i, z):
    """Punto, dirección y radio del costillar i a la altura z."""
    P, thick = ribs[i]
    k = int(np.argmin(np.abs(P[:, 2] - z)))
    return P[k], P[min(k + 2, len(P) - 1)] - P[k - 2], thick * (1 - .46 * (k / len(P)) ** .8)


for k in range(4):
    q.lash((r.normal() * .05, r.normal() * .05, CROSS - .12 + .09 * k), (r.normal() * .22, r.normal() * .22, 1), .50, 4, CORD, .036, k == 1)

# 3: anillos, una vuelta y un nudo en cada costillar; 6: cuerda del suelo, de pie a pie salvo en la puerta
for z, thick in ((RING[0], .042), (RING[1], .038), (.22, .034)):
    for i in range(6):
        c, t, rad = at(i, z)
        q.lash(c, t, rad, 7 if z > 1 else 5, CORD, .030)
        if z < 1 and i == 5:
            continue
        a, b = RIBS[i], RIBS[i] + math.pi / 3
        path = [tent(a + (b - a) * u, z - (.05 if z > 1 else 0) * math.sin(u * math.pi), .10 + .09 * abs(2 * u - 1) ** 3) for u in np.linspace(0, 1, 40)]
        q.rope(path, thick, CORD)


def stitches(path, m=CORD, step=.085, w=.055):
    """Puntadas atravesadas a lo largo de una costura."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    P = np.stack([np.interp(np.arange(0, d[-1], step), d, path[:, i]) for i in range(3)], 1)
    if len(P) < 3:
        return
    T = np.gradient(P, axis=0)
    N = P * [1, 1, 0] / np.linalg.norm(P[:, :2], axis=1)[:, None]
    lines = []
    for p, t, n in zip(P, T, N):
        c = np.cross(t, n)
        c = c / np.linalg.norm(c) * w * r.uniform(.7, 1.25) + t * r.normal() * .15
        lines.append([p - c - n * .02, p + n * .035, p + c - n * .02])
    q.curve(lines, .013, m)


def hide(a0, a1, z0, z1, k, m, hem, patches, flare=0.):
    """Una piel: de a0 a a1 y de z0 a z1, con el borde de abajo irregular y sus remiendos cosidos."""
    na, nz = 150, 110
    fold = q.field(26, 5, na, nz) * .022 + q.field(9, 4, na, nz) * .035
    edge = q.field(9, 1, na, 2)[0] * hem + q.field(30, 1, na, 2)[0] * hem * .45
    top = q.field(12, 1, na, 2)[0] * .05
    wl, wr = q.field(1, 14, 2, nz)[:, 0] * .018, q.field(1, 14, 2, nz)[:, 0] * .018
    u, v = np.linspace(0, 1, na)[None], np.linspace(0, 1, nz)[:, None]
    left, right = (a0 + wl)[:, None], (a1 + wr)[:, None]
    V = tent(left + (right - left) * u, (z0 + edge) * (1 - v) + (z1 + top) * v, k + fold + flare * np.sin(math.pi * u) * (1 - v) ** 2.2)
    q.grid(V, m, .032)
    at_ = lambda u, v: V[int(np.clip(v, 0, 1) * (nz - 1)), int(np.clip(u, 0, 1) * (na - 1))]
    push = lambda p, e: p + p * [1, 1, 0] / np.linalg.norm(p[:2]) * e
    for (u0, v0), (u1, v1) in patches:                  # costuras entre las pieles que la forman
        s = np.linspace(0, 1, 40)
        w = .025 * np.sin(s * 9 + r.uniform(0, 6))
        P = np.array([push(at_(u0 + (u1 - u0) * x + y, v0 + (v1 - v0) * x + y), .022) for x, y in zip(s, w)])
        stitches(P)
    return at_, push


# 4: cinco pieles de abajo, una por hueco menos la puerta; las dos de la puerta doblan sobre su hueso y se atan recogidas
seams = [[((.33, 0), (.38, 1)), ((.38, .55), (1, .48)), ((.70, 0), (.66, .5))], [((.55, 0), (.48, 1)), ((0, .42), (.5, .5))],
         [((.30, 0), (.35, 1)), ((.68, .1), (.72, 1))], [((.45, 0), (.52, 1)), ((.52, .60), (1, .52))],
         [((.62, 0), (.60, 1)), ((0, .52), (.6, .46)), ((.30, 0), (.33, .5))]]
for i in range(5):
    a, b = RIBS[i], RIBS[i + 1]
    a -= .27 if i == 0 else .05
    b += .27 if i == 4 else .05
    get, push = hide(a, b, -.02, RING[0] + .12, .0 + .012 * (i % 2), LOW[i], .035, seams[i])
    for z in (.95 + r.normal() * .12, 1.85 + r.normal() * .12):          # cosida a su hueso cada dos palmos
        c, t, rad = at(i, z)
        q.lash(c, t, rad, 2.6, CORD, .020)
    if i in (0, 4):                                       # vuelta de la solapa de la puerta
        u = 0 if i == 0 else 1
        stitches(np.array([push(get(u + (.035 if u == 0 else -.035), v), .02) for v in np.linspace(.03, .97, 50)]), step=.11, w=.045)
for z in (.95 + r.normal() * .12, 1.85 + r.normal() * .12):
    c, t, rad = at(5, z)
    q.lash(c, t, rad, 2.6, CORD, .020)

# 5: cinco pieles de arriba, como tejas sobre las de abajo; la primera, centrada en la puerta, hace de visera
step = 2 * math.pi / 5
top_seams = [[((.5, .12), (.52, 1)), ((.5, .55), (1, .62))], [((.4, 0), (.5, 1))], [((.55, 0), (.5, 1)), ((0, .5), (.52, .55))],
             [((.42, 0), (.5, 1))], [((.6, 0), (.5, 1)), ((.0, .48), (.55, .52))]]
for i in range(5):
    c = TURN + i * step
    z0, flare = (2.42, .55) if i == 0 else (2.18 + .12 * (i % 2), .05)
    get, push = hide(c - step / 2 - .07, c + step / 2 + .07, z0, CROSS - .38, .055 + .022 * (i % 2) + (.03 if i == 0 else 0), HIGH[i], .075, top_seams[i], flare)
    stitches(np.array([push(get(.03, v), .02) for v in np.linspace(.05, .97, 40)]), step=.12)
    for i2 in range(6):
        if abs(turn_to(RIBS[i2], c)) < step / 2:
            for z in (3.38 + r.normal() * .08,):
                p, t, rad = at(i2, z)
                q.lash(p, t, rad, 2.6, CORD, .020)

q.ground(EARTH)
q.light((-9.5, -7.5, 2.0), 2300, (1., .47, .17), 1.6)
q.light((7, 6, 7.5), 2600, (.45, .68, 1.), 3)
q.light((3, -15, 6), 620, (.5, .68, 1.), 6)
q.render(args[0], int(args[1]) if len(args) > 1 else 48, (0, -17.6, 1.25), 36 * 11.9 / 11.2 * 1.2, .165, (.055, .115, .165), .55, int(args[2]) if len(args) > 2 else 100)
