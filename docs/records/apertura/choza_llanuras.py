"""Maqueta de la choza de las llanuras según su ficha (docs/metodo/fichas/choza-llanuras.json).
blender -b -P choza_llanuras.py -- salida.png [muestras] [% de tamaño: 50 para un borrador]
Adornos del juego: guirnalda de colmillos y vértebras, plumas con cuentas y la marca pintada en el hueso.
6 costillares en bruto y desiguales, cuerda de la cima, 2 anillos, cuerda del suelo, 5 pieles de abajo y 5 de arriba.
Cada piel son varios trozos con su borde: guían a la pintura mejor que las manchas de color (cho6)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maqueta as q  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
r = q.rng
CROSS, BEND = 4.85, 2.5                       # altura del cruce y panza de la cúpula
RING = (2.72, 3.98)                           # anillos: sobre la puerta y a media cúpula
APEX = np.array([.34, .10, 0])                # la cima no cae en el centro
# cada costillar es un hueso distinto: ángulo (grados), distancia del pie, grosor, punta, torcedura y cabeza
#          0 = cámara
SPEC = [(44, 3.80, .37, 1.75, .22, 1.25), (101, 4.15, .27, 1.20, -.20, 1.1), (158, 3.85, .31, 1.5, .12, 1.45),
        (216, 4.05, .26, 1.9, -.10, 1.1), (283, 4.25, .34, 1.05, .26, 1.3), (338, 3.70, .30, 2.1, -.24, 1.15)]


def tones(name, base, ks, low=None):
    """Cuero de tono limpio: cada trozo el suyo, con poca variación dentro."""
    return [q.material(f"{name}{i}", *(tuple(c * k * v for c in b) for v in (.62, 1.35)), .8, 2.6, .9, tuple(c * k for c in b), (1, 1, 1), low)
            for i, (k, b) in enumerate(zip(ks, base))]


BONE = [q.material(f"hueso{i}", (.050 * k, .032 * k, .020 * k), (.36 * k, .27 * k, .175 * k), .8, 3.4, 1., (.185 * k, .130 * k, .080 * k), (1, 1, .3), ((.060, .034, .022), 1.3))
        for i, k in enumerate((1., .80, .92, .85, 1.08, .88))]
CORD = q.material("tendon", (.012, .007, .005), (.050, .028, .016), .85, 14, .8)
UMBER, BLOOD, TAN, RUST, ASH = (.058, .034, .024), (.088, .034, .022), (.150, .098, .064), (.120, .056, .033), (.092, .072, .057)
MUD = ((.055, .034, .024), .8)
LOW = tones("abajo", (BLOOD, UMBER, BLOOD, UMBER, RUST, ASH), (1, 1.1, .75, .8, .8, .75), MUD)
HIGH = tones("arriba", (RUST, TAN, BLOOD, TAN, ASH, RUST), (1, .85, 1.1, .65, 1.05, .7))
EARTH = q.material("tierra", (.060, .034, .023), (.125, .072, .048), 1, 1.6, .7)
ROCK = q.material("piedra", (.075, .042, .032), (.21, .13, .10), .9, 2.5, .9)

out = lambda a: np.array([math.sin(a), -math.cos(a), 0])
side = lambda a: np.array([math.cos(a), math.sin(a), 0])
unit = lambda x: x / np.linalg.norm(x)

# 1 y 2: costillares clavados en tierra y cruzados arriba, cada uno pasa al lado del siguiente
ribs, FOOT, BONES = [], [], []
Z = np.linspace(-.9, CROSS, 70)
for i, (deg, dist, thick, tip_len, twist, head) in enumerate(SPEC):
    a = math.radians(deg)
    top, foot = APEX + out(a) * .34, out(a) * dist
    f1, f2 = r.uniform(0, 6), r.uniform(0, 6)
    P = []
    for h in Z:
        g = max(h, 0) / CROSS
        P.append(top + (foot - top) * (1 - g ** (BEND + twist * 2)) + side(a) * (twist * math.sin(g * math.pi) + .07 * math.sin(g * 9 + f1))
                 + out(a) * .06 * math.sin(g * 8 + f2) * math.sin(g * math.pi) + [0, 0, h])
    P = np.array(P)
    d, tip, p = unit(P[-1] - P[-3]), [], P[-1]
    for x in np.linspace(0, 1, 14):
        e = d * max(0, 1 - 4 * x) + np.array([0, 0, 1.]) + (side(a) * .55 + out(a) * .62) * min(1, 2 * x)
        p = p + unit(e) * tip_len / 14
        tip.append(p)
    P = np.vstack([P, tip])
    obj = q.bone(P, thick, thick * r.uniform(.40, .52), BONE[i], head, 1., 1., head < 1.3)
    ribs.append((P, thick))
    BONES.append(obj)
    FOOT.append(foot)
    size = thick * 3.4
    mound = [foot + out(a) * math.cos(b) * R + side(a) * math.sin(b) * R + [0, 0, (.42 + .1 * math.sin(3 * b + f1)) * (1 - (R / size) ** 1.4) - .03]
             for R in np.linspace(.04, size, 10) for b in np.linspace(0, 2 * np.pi, 28)]
    q.grid(np.array(mound).reshape(10, 28, 3), EARTH, 0)
    for k in range(int(r.integers(5, 9))):              # piedras que calzan el pie, cada una de su tamaño
        b, R, s = r.uniform(0, 2 * np.pi), thick + r.uniform(.12, .45), r.uniform(.08, .27)
        q.stone(foot + out(a) * math.cos(b) * R + side(a) * math.sin(b) * R + [0, 0, .22 - .25 * (R - thick) + s * .2], s, ROCK)


def at(i, z):
    """Punto, dirección y radio del costillar i a la altura z."""
    P, thick = ribs[i % 6]
    k = int(np.argmin(np.abs(P[:, 2] - z)))
    return P[k], P[min(k + 2, len(P) - 1)] - P[k - 2], thick * (1 - .46 * (k / len(P)) ** .8)


def tent(g, z, k=0.):
    """Punto de la piel. g = hueco: 2.5 es el medio entre los costillares 2 y 3. Tensa entre ambos y hundida en medio."""
    g, z = np.broadcast_arrays(np.asarray(g, float), np.asarray(z, float))
    i, u = np.floor(g).astype(int), g - np.floor(g)
    XY = np.array([[np.interp(z, Z, P[:70, c]) for c in (0, 1)] for P, _ in ribs])      # [costillar, xy, ...]
    pick = lambda j: np.stack([np.choose(j % 6, XY[:, c]) for c in (0, 1)], -1)
    p = pick(i) * (1 - u[..., None]) + pick(i + 1) * u[..., None]
    c = APEX[:2] * (np.clip(z, 0, CROSS) / CROSS)[..., None]
    n = p - c
    R = np.linalg.norm(n, axis=-1, keepdims=True)
    sag = .55 * (u * (1 - u)) * np.sin(math.pi * np.clip(z / CROSS, 0, 1))
    w = -.24 - sag + k + .20 * 4 * u * (1 - u) * (1 - np.clip(z / CROSS, 0, 1))         # algo de panza abajo
    return np.concatenate([p + n / np.maximum(R, .05) * w[..., None], z[..., None]], -1)


for k in range(4):
    q.lash(APEX + [r.normal() * .05, r.normal() * .05, CROSS - .12 + .10 * k], (r.normal() * .3, r.normal() * .3, 1), .52, 4, CORD, .034, k == 1)

# 3 y 6: anillos por fuera de las pieles, con nudo en cada hueso; la cuerda del suelo no cruza la puerta (hueco 5)
for z, thick in ((RING[0], .050), (RING[1], .044), (.42, .036)):
    dz = r.normal(size=6) * (.09 if z > 1 else .03)
    for i in range(6):
        c, t, rad = at(i, z + dz[i])
        q.lash(c, t, rad * 1.02, int(r.integers(6, 11)), CORD, .036)
        if z < 1 and i == 5:
            continue
        u = np.linspace(0, 1, 40)
        q.rope(tent(i + u * .9999, z + dz[i] + (dz[(i + 1) % 6] - dz[i]) * u - .06 * np.sin(u * math.pi), .17 + .20 * np.abs(2 * u - 1) ** 4), thick, CORD)

push = lambda p, e: p + p * [1, 1, 0] / np.linalg.norm(p[..., :2], axis=-1)[..., None] * e


def stitches(path, step=.10, w=.055):
    """Puntadas bastas, cada una distinta, a lo largo de una costura."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if d[-1] < step * 4:
        return
    s = np.cumsum(r.uniform(.6, 1.5, int(d[-1] / step)) * step)
    P = np.stack([np.interp(s[s < d[-1]], d, path[:, i]) for i in range(3)], 1)
    T = np.gradient(P, axis=0)
    lines = []
    for p, t in zip(P, T):
        n = unit(p * [1, 1, 0])
        c = unit(np.cross(t, n)) * w * r.uniform(.6, 1.4) + t * r.normal() * .25
        lines.append([p - c - n * .02, p + n * .03, p + c - n * .02])
    q.curve(lines, .014, CORD)


def piece(g0, g1, z0, z1, k, m, rag, flare=0., sew=("left", "right"), curl=.03):
    """Un trozo de cuero: borde irregular en los cuatro lados, pliegues marcados y esquinas algo levantadas."""
    na, nz = max(30, int((g1 - g0) * 110)), max(24, int((z1 - z0) * 42))
    u, v = np.linspace(0, 1, na)[None], np.linspace(0, 1, nz)[:, None]
    e = [q.field(max(2, n // 14), 1, n, 2)[0] * rag + q.field(max(2, n // 4), 1, n, 2)[0] * rag * .4 for n in (na, na, nz, nz)]
    left, right = (g0 + e[2] / 3.6)[:, None], (g1 + e[3] / 3.6)[:, None]
    crease = -np.abs(q.field(max(3, na // 9), 3, na, nz)) * .035 + q.field(max(2, na // 26), 2, na, nz) * .045
    rim = np.minimum(np.minimum(u, 1 - u) * (g1 - g0) * 3.6, np.minimum(v, 1 - v) * (z1 - z0))
    k = k + crease + curl * np.exp(-rim / .07) * (.6 + q.field(6, 6, na, nz) * .6)
    z = (z0 + e[0]) * (1 - v) + (z1 + e[1]) * v
    if flare:
        k = k + flare * np.clip((2.62 - z) / .42, 0, 1) * (1 - np.abs(2 * u - 1) ** 3)
    V = tent(left + (right - left) * u, z, k)
    q.grid(V, m, .030)
    iu, iv = max(1, int(.10 / ((g1 - g0) * 3.6) * na)), max(1, int(.10 / (z1 - z0) * nz))
    for name, line in (("left", V[:, iu]), ("right", V[:, -1 - iu]), ("top", V[-1 - iv]), ("bottom", V[iv])):
        if name in sew:
            stitches(push(line, .02))
    return V


# 4: cinco pieles de abajo, una por hueco; la puerta es el hueco 5 (entre los costillares 5 y 0)
for i in range(5):
    a, b = i - (.24 if i == 0 else .03), i + 1 + (.20 if i == 4 else .03)
    cut = a + (b - a) * r.uniform(.38, .62)
    mid = r.uniform(1.1, 1.7)
    m = [LOW[j] for j in r.permutation(6)[:5]]
    piece(a, b, -.14, RING[0] + .22, 0, m[0], .05, sew=("left",) if i == 0 else ("right",) if i == 4 else ())
    piece(a + (.05 if i else .12), cut + .04, mid, RING[0] + .15, .030, m[1], .07, sew=("right", "bottom"))
    piece(cut - .05, b - (.05 if i < 4 else .12), .10, mid + r.uniform(.1, .5), .045, m[2], .08, sew=("left", "top"))
    if i in (1, 3, 4):                                    # remiendo donde rozó el hueso
        c = r.uniform(.25, .7)
        piece(a + c * .8, a + c * .8 + r.uniform(.16, .24), .45, .45 + r.uniform(.5, .8), .15, m[3], .03, sew=("left", "right", "top", "bottom"))
    for z in (r.uniform(.9, 1.2), r.uniform(1.7, 2.1)):
        c, t, rad = at(i, z)
        q.lash(c, t, rad, r.uniform(1.5, 3.5), CORD, .022)

# 5: cinco pieles de arriba montadas como tejas, de anchos y largos distintos; la de la puerta hace de visera
for i, (g0, g1, z0) in enumerate(((4.83, 6.20, 2.28), (.10, 1.32, 2.10), (1.20, 2.55, 2.32), (2.45, 3.80, 2.15), (3.68, 4.96, 1.95))):
    flare, k = (.42, .085) if i == 0 else (0, .065 + .02 * (i % 2))
    cut, mid, m = g0 + (g1 - g0) * r.uniform(.35, .65), r.uniform(3.1, 3.5), [HIGH[j] for j in r.permutation(6)[:3]]
    piece(g0, g1, z0, CROSS - .42, k, m[0], .10, flare, ("left",))
    piece(cut, g1 - .06, mid, CROSS - .55, k + .04, m[1], .08, 0, ("left", "bottom"))
    piece(g0 + .08, cut + .06, z0 + .10, mid + r.uniform(.0, .3), k + .035, m[2], .10, flare, ("right", "top"))
for i in range(6):
    c, t, rad = at(i, r.uniform(3.2, 3.6))
    q.lash(c, t, rad, r.uniform(1.5, 3.5), CORD, .022)

# 7: adornos, solo los que el juego da a los orcos: colmillos y vértebras en cuero, plumas grises con cuentas azules y la marca de la choza
FANG = q.material("colmillo", (.16, .095, .04), (.62, .50, .32), .45, 5, .5, (.42, .31, .17))
BEAD = q.material("cuenta", (.09, .25, .33), (.22, .48, .58), .35, 6, .3)
PLUME = q.material("pluma", (.035, .042, .050), (.20, .225, .25), .7, 9, .9, (.10, .115, .13), (1, 1, .15))
SOOT = q.material("tizne", (.006, .005, .004), (.022, .014, .010), .95, 9, .6)
THONG = q.material("tira", (.05, .014, .009), (.15, .045, .024), .8, 8, .7)


def fang(p, size, bend):
    """Colmillo curvo colgado de su raíz: grueso arriba, punta abajo."""
    u = np.linspace(0, 1, 14)
    yaw = r.uniform(-.6, .6)
    C = p + np.stack([math.cos(yaw) * bend * size * u ** 2, math.sin(yaw) * bend * size * u ** 2 - .02 * u, -size * u], 1)
    a = np.arange(12) / 12 * 2 * np.pi
    rad = size * .17 * (1 - u ** 1.7) + .004
    v = (C[:, None] + rad[:, None, None] * np.stack([np.cos(a), np.sin(a), 0 * a], 1)[None]).reshape(-1, 3)
    f = [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(13) for j in range(12)]
    q.mesh("colmillo", v, f + [tuple(range(12)), tuple(range(156, 168))[::-1]], FANG)
    q.lash(p - [0, 0, size * .06], (0, 0, 1), size * .16, 2.5, THONG, .012, False)


def strand(p, n, last):
    """Ristra de vértebras en una tira de cuero, rematada en colmillo."""
    p, top = np.array(p, float), np.array(p, float)
    sway = r.normal(size=2) * .05
    for _ in range(n):
        p = p + [sway[0] * .5, sway[1] * .3, -r.uniform(.13, .21)]
        s = r.uniform(.065, .10)
        q.stone(p, s, FANG)
        for e in (-1, 1):                                # apófisis de la vértebra
            w = np.array([e * s * r.uniform(1.3, 1.9), -.02, s * r.uniform(-.5, .3)])
            q.curve([[p, p + w]], s * .33, FANG)
    q.curve([[top, p - [0, 0, .12]]], .015, THONG)
    fang(p - [0, 0, .10], last, r.uniform(-.5, .5))


def feather(p, size, lean):
    """Pluma larga colgada del cañón, con las barbas abiertas y algo rota."""
    n, w = 40, 9
    u, x = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, w)[None]
    half = size * .13 * np.sin(np.clip(u * 1.02, 0, 1) ** .55 * math.pi) ** .7 * np.where(u < .12, .15, 1) * (1 + .25 * q.field(9, 1, n, 1).reshape(n, 1))
    C = np.stack([lean * size * u ** 1.6, -.05 * np.sin(u * math.pi), -size * u], 2)
    V = p + C + np.stack([half * x, -.35 * half * np.abs(x), -.6 * half * np.abs(x)], 2)
    q.grid(V, PLUME, .004)
    q.curve([(p + C[:, 0]) + [0, -.012, 0]], .009, FANG)


# guirnalda de colmillos sobre la puerta: cuelga de los dos huesos y pasa por delante de la visera
A, B = at(5, 2.62)[0] + [.10, -.42, 0], at(0, 2.42)[0] + [-.25, -.42, 0]
u = np.linspace(0, 1, 60)
line = A + (B - A) * u[:, None] + np.stack([0 * u, -.16 * np.sin(u * math.pi), -.34 * np.sin(u * math.pi) ** 1.0 * (1 + .25 * u)], 1)
q.rope(line, .026, THONG)
for x, size in zip((.13, .22, .33, .41, .53, .60, .71, .86), (.24, .33, .20, .42, .28, .19, .36, .23)):
    fang(line[int(x * 59)] - [0, .01, .02], size, r.uniform(-.55, .55))
strand(line[4], 3, .22)
strand(line[56], 5, .30)
strand(line[int(.79 * 59)], 2, .16)
# plumas y cuentas en el nudo del hueso delantero, y otras dos a media altura del de la derecha
for i, z, sizes in ((5, RING[1] - .05, (.95, 1.25, .80, 1.05)), (0, RING[1] - .10, (.62, .85))):
    c, _, rad = at(i, z)
    for j, size in enumerate(sizes):
        e = (j - (len(sizes) - 1) / 2) / 2
        p = c + [e * .40, -rad - .42, -.16 - .12 * r.random()]
        q.curve([[c + [e * .2, -rad - .05, .12], p]], .012, THONG)
        for k in range(int(r.integers(1, 4))):
            q.stone(p + [0, 0, .06 * k], .045, BEAD)
        feather(p - [0, 0, .03], size, e * .35 + r.normal() * .08)
# marca de la choza: el glifo que el juego pinta en el hueso de la derecha de la puerta
q.bpy.context.view_layer.update()


def onbone(x, z):
    ok, p, n, _ = BONES[0].ray_cast((at(0, z)[0][0] + x, -12, z), (0, 1, 0))
    return np.array(p) + np.array(n) * .004 if ok else None


for (x0, z0), (x1, z1) in [((0, .98), (.01, 2.12))] + [((0, z + .20), (e * w, z)) for z, w in ((1.90, .19), (1.62, .21), (1.33, .20)) for e in (-1, 1)] \
        + [((e * .17, 1.20), (-e * .13, .98)) for e in (-1, 1)]:
    P = [onbone(x0 + (x1 - x0) * t + r.normal() * .006, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 26)]
    q.curve([[p for p in P if p is not None]], .026, SOOT)

q.ground(EARTH)
# luz de Gorhorn sentado: contraluz bajo y cálido que recorta, frente en sombra y poco relleno
q.light((-10.5, 5.5, 3.6), 5200, (1., .56, .28), 1.4)
q.light((-9.5, -8.5, 1.8), 1050, (1., .50, .24), 1.6)
q.light((8.5, 5, 6.5), 1500, (.55, .70, .95), 2.5)
q.light((3, -15, 6), 330, (.70, .76, .95), 6)
q.render(args[0], int(args[1]) if len(args) > 1 else 48, (0, -17.6, 1.25), 36 * 11.9 / 11.2 * 1.18, .165, (.085, .115, .14), .5, int(args[2]) if len(args) > 2 else 100)
