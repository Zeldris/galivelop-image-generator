"""Lo común de los edificios orcos: colores de Gorhorn sentado, adornos que el juego da a los orcos (colmillos,
vértebras, plumas con cuentas), costuras y su luz. Lo usan choza_llanuras.py y poblado.py."""
import math

import numpy as np

import maqueta as q

r = q.rng
unit = lambda x: x / np.linalg.norm(x)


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
push = lambda p, e: p + p * [1, 1, 0] / np.linalg.norm(p[..., :2], axis=-1)[..., None] * e


def stitches(path, step=.10, w=.055, normal=None):
    """Puntadas bastas, cada una distinta, a lo largo de una costura."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if d[-1] < step * 4:
        return
    s = np.cumsum(r.uniform(.6, 1.5, int(d[-1] / step)) * step)
    P = np.stack([np.interp(s[s < d[-1]], d, path[:, i]) for i in range(3)], 1)
    T = np.gradient(P, axis=0)
    N = P * [1, 1, 0] if normal is None else np.stack([np.interp(s[s < d[-1]], d, normal[:, i]) for i in range(3)], 1)
    lines = []
    for p, t, n in zip(P, T, N):
        n = unit(n)
        c = unit(np.cross(t, n)) * w * r.uniform(.6, 1.4) + t * r.normal() * .25
        lines.append([p - c - n * .02, p + n * .03, p + c - n * .02])
    q.curve(lines, .014, CORD)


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


def backlight(k=1., cold=1.):
    """Luz de Gorhorn sentado: contraluz bajo y cálido que recorta, frente en sombra y poco relleno. `k` la agranda; `cold`, el relleno frío de la derecha."""
    for p, e, color, size in (((-10.5, 6.5, 4.6), 21000, (1., .62, .34), 1.2), ((-10.5, -7, 1.8), 1800, (1., .50, .24), 1.6),
                              ((8.5, 6, 6.5), 3200 * cold, (.55, .70, .95), 2.5), ((3, -15, 6), 330, (.70, .76, .95), 6)):
        q.light([c * k for c in p], e * k * k, color, size * k, (0, 0, 2.2 * k))
