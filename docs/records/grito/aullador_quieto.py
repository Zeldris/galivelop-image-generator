"""Maqueta del Aullador Rojo quieto, en la postura, el encuadre y la luz de su imagen del juego (banner de 1983x793).
blender -b -P aullador_quieto.py -- salida.png mascara.png puntos.json [muestras] [% de tamaño] [gris] [postura.json]
Todo se coloca con `at(x, y, fondo)`: píxel del banner y profundidad. 1 unidad = 100 píxeles del banner en el plano de la pata cercana.
Otra postura: un JSON con las claves de REPOSO que cambien. Orejas, ojos y dientes van en coordenadas de la cabeza y la siguen.
salto.json es la del salto hacia cámara; mide_salto.py comprueba que sigue siendo el mismo animal."""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
import openvdb
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MASK, PUNTOS = args[:3]
POSE_JSON = [a for a in args[3:] if a.endswith(".json")]
SAMPLES, PCT, GRIS = (int(args[3]) if len(args) > 3 else 24), (int(args[4]) if len(args) > 4 else 100), "gris" in args
FINE = PCT > 50
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
V = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x) - a) / (b - a), 0, 1))
mix = lambda a, b, t: a * (1 - t) + b * t

# ---------------------------------------------------------------- cámara del banner: horizonte en y=182, a 1700 px de la pata cercana
CX, CY, DIST = 991, 182, 1700
VISTA = (59, -88, 1930)                                      # igual que en parecido.py: izquierda, arriba y ancho del encuadre
CAM = V(0, -DIST / 100, 0)


def at(x, y, d):
    s = (DIST + d) / DIST / 100
    return V((x - CX) * s, d / 100, (CY - y) * s)


def px(P):
    P = np.atleast_2d(P)
    k = DIST / (P[:, 1] + DIST / 100)
    return np.c_[CX + P[:, 0] * k, CY - P[:, 2] * k]


# ---------------------------------------------------------------- postura: todo lo que cambia entre estar quieto y saltar, en píxeles del banner y fondo
# cabeza: centro (x, y, fondo) y grados de giro hacia la cámara, de hocico abajo y de ladeo. mandibula: grados de boca abierta
# espinazo: 19 puntos del eje, del cráneo al pincel. patas: j, articulaciones (x, y, fondo, radio), las dos primeras pegadas al cuerpo; gris, dónde empieza
# el pie entre las dos últimas; dedos: nacimiento, nudillo, yema, punta de la garra y radio
REPOSO = dict(
    cabeza=(232, 468, 75, 36, 31, 4), mandibula=0,
    espinazo=[(262, 455, 104), (300, 454, 99.4), (360, 448.5, 92.2), (450, 450, 85), (550, 451, 85), (650, 438, 85), (750, 425, 85), (850, 421.5, 85), (950, 427, 85),
              (1050, 440, 85), (1150, 452, 85), (1250, 456, 85), (1350, 482.5, 85), (1450, 513.5, 85), (1540, 536, 85), (1620, 544, 85), (1700, 542, 85), (1760, 533.5, 85), (1805, 521.5, 85)],
    patas=[dict(j=[(555, 488, 24, 50), (568, 512, 8, 43), (556, 559, 4, 30), (536, 588, 4, 19)], k=.08, gris=.50, dedos=[
               ((518, 582, 26), (492, 581, 22), (477, 584, 20), (442, 612, 15), 7.5), ((526, 589, 8), (500, 590, 4), (485, 597, 0), (460, 615, -2), 12.5),
               ((547, 592, -12), (530, 595, -16), (517, 601, -19), (492, 617, -20), 12)]),
           dict(j=[(520, 480, 145, 45), (490, 524, 170, 33), (473, 549, 180, 20), (448, 556, 182, 13)], k=.16, gris=.6, codo=[(572, 500, 150, 28), (607, 547, 165, 13)], dedos=[
               ((440, 548, 196), (408, 551, 200), (394, 554, 200), (366, 572, 195), 6.5), ((442, 555, 184), (411, 558, 182), (400, 561, 180), (377, 573, 178), 10),
               ((455, 562, 168), (434, 564, 166), (424, 567, 165), (402, 578, 162), 10)]),
           dict(j=[(1190, 485, 32, 62), (1188, 507, 18, 43), (1243, 533, 24, 20), (1214, 578, 30, 18)], k=.10, gris=.0, dedos=[
               ((1200, 578, 50), (1175, 579, 47), (1161, 583, 45), (1135, 602, 42), 6.5), ((1205, 584, 34), (1182, 586, 31), (1170, 592, 29), (1154, 608, 26), 11.5),
               ((1222, 586, 18), (1210, 590, 15), (1203, 595, 12), (1189, 606, 10), 11.5)]),
           dict(j=[(1095, 485, 130, 46), (1074, 517, 165, 31), (1046, 535, 190, 23), (1022, 548, 195, 15)], k=.14, gris=.6, dedos=[
               ((1020, 540, 210), (985, 546, 212), (966, 549, 210), (942, 566, 206), 6.5), ((1020, 550, 197), (988, 554, 195), (975, 557, 194), (953, 569, 192), 11),
               ((1032, 557, 182), (1011, 559, 179), (1001, 562, 178), (981, 576, 176), 10.5)])])
POSE = {**REPOSO, **(json.load(open(POSE_JSON[0])) if POSE_JSON else {})}        # otra postura: un JSON con las claves que cambien
OTRA = bool(POSE_JSON)
# claves que solo tienen otras posturas. vista: encuadre, como VISTA. luces: (sitio, potencia, color, tamaño, a dónde mira). ambiente: fuerza del cielo
# puas: alto de las púas, una por placa, salvo donde se taparían unas a otras. franja: en qué x empieza y acaba la franja clara del costado. orejas: la cercana y la lejana, en grados hacia atrás, hacia fuera y de giro al frente; azar: el del pelo tras las orejas
# y en cada pata, modelo (la de REPOSO de la que copia los largos) y dorso (hacia dónde mira el empeine: las garras se curvan al otro lado)
VISTA = POSE.get("vista", VISTA)


# ---------------------------------------------------------------- cabeza
C_ = unit(CAM - at(232, 468, 75))
R_ = unit(np.cross(V(0, 0, 1), C_))
U_ = np.cross(C_, R_)


def marco(x, y, d, giro, baja, ladeo):
    """Centro de la cabeza y sus ejes (filas: hocico, izquierda del animal, coronilla), con los ángulos en grados."""
    g, b, t = map(math.radians, (giro, baja, ladeo))
    f0, l0 = -math.cos(g) * R_ + math.sin(g) * C_, math.sin(g) * R_ + math.cos(g) * C_
    f = math.cos(b) * f0 - math.sin(b) * U_
    u = np.cross(f, l0)
    return at(x, y, d), np.stack([f, l0 * math.cos(t) - u * math.sin(t), u * math.cos(t) + l0 * math.sin(t)])


REST = marco(*REPOSO["cabeza"])
HO, HM = marco(*POSE["cabeza"])
HL, HU = HM[1:]
to_head = lambda P: (P - HO) @ HM.T
head = lambda q: HO + np.asarray(q, float) @ HM


def h(x, y, lat):
    """Punto de la cabeza que en el banner cae en (x, y), a `lat` píxeles de su plano medio."""
    r = at(x, y, 0) - CAM
    r = CAM + r * ((lat / 100 + (REST[0] - CAM) @ REST[1][1]) / (r @ REST[1][1]))
    return (r - REST[0]) @ REST[1].T


def face(Q):
    """De la cabeza al píxel del banner, llevando el lado de allá al de acá: así se pinta la cara una vez y sale simétrica."""
    return px(REST[0] + np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]] @ REST[1])


# ---------------------------------------------------------------- grosor del cuerpo: x, lomo y vientre en el banner, y borde bajo de las placas
GROSOR = np.array([(262, 404, 506, 428), (300, 394, 514, 419), (360, 383, 514, 411), (450, 376, 524, 401), (550, 368, 534, 390), (650, 354, 522, 374), (750, 347, 503, 363),
                     (850, 350, 493, 364), (950, 360, 494, 372), (1050, 372, 508, 384), (1150, 384, 520, 395), (1250, 401, 511, 410), (1350, 432, 533, 440), (1450, 469, 558, 482),
                     (1540, 497, 575, 509), (1620, 507, 581, 520), (1700, 507, 577, 520), (1760, 502, 565, 512), (1805, 498, 545, 507)], float)


def spline(C, n):
    """Curva suave por los puntos C, repartida por largo."""
    C = np.asarray(C, float)
    C = np.vstack([2 * C[0] - C[1], C, 2 * C[-1] - C[-2]])
    o = []
    for i in range(1, len(C) - 2):
        t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        a, b, c, d = C[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack([*o, C[-2][None]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o[:, :3], axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, o[:, i]) for i in range(o.shape[1])], 1), q


def espina(eje):
    k = [(DIST + d) / DIST / 100 for *_, d in REPOSO["espinazo"]]                 # el grosor no cambia con la postura
    return spline([[*at(*e), (b - a) / 2 * q - .03, (p - a) * q] for e, q, (_, a, b, p) in zip(eje, k, GROSOR)], 120)[0]


SP, SP0 = espina(POSE["espinazo"]), espina(REPOSO["espinazo"])
SC, SR, SH = SP[:, :3], SP[:, 3], SP[:, 4]
SX = px(SP0[:, :3])[:, 0]                                                        # en qué x del banner cae cada tramo, en reposo
ST = unit(np.gradient(SC, axis=0))                                               # hacia la cola
SU = unit(V(0, 0, 1) - ST * ST[:, 2:])

PATAS = [dict(L, p=[(at(*a[:3]), a[3] / 100) for a in L["j"]], c=[(at(*a[:3]), a[3] / 100) for a in L.get("codo", [])]) for L in POSE["patas"]]
for L in PATAS:
    L["t"] = [([at(*a) for a in t[:4]], t[4] / 100) for t in L["dedos"]]
    L["n"] = unit(L.get("dorso", (0, 0, 1)))


# ---------------------------------------------------------------- distancias
def cone(P, a, b, ra, rb):
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)


def redondo(P, a, b, ra, rb):
    """El cono, sin el escalón que `cone` deja donde el grosor cambia deprisa: en el salto, el muslo y el cuello se ven por ahí."""
    ab, pa, rr = b - a, P - a, ra - rb
    l2, y = ab @ ab, pa @ ab
    if rr * rr >= l2:
        return np.linalg.norm(P - (a if rr > 0 else b), axis=1) - max(ra, rb)
    x2, z, a2 = ((pa * l2 - ab * y[:, None]) ** 2).sum(1), y - l2, l2 - rr * rr
    k = np.sign(rr) * rr * rr * x2
    return np.where(np.sign(z) * a2 * z * z * l2 > k, np.sqrt(x2 + z * z * l2) / l2 - rb,
                    np.where(np.sign(y) * a2 * y * y * l2 < k, np.sqrt(x2 + y * y * l2) / l2 - ra, (np.sqrt(x2 * a2 / l2) + y * rr) / l2 - ra))


def ell(P, c, r, M=None):
    Q = P - c
    if M is not None:
        Q = Q @ np.asarray(M).T
    k0, k1 = np.linalg.norm(Q / r, axis=1), np.linalg.norm(Q / np.square(r), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def smin(a, b, k):
    g = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - g * g * k * .25


def melt(ds, k):
    d = ds[0]
    for e in ds[1:]:
        d = smin(d, e, k)
    return d


def linea(F, pts):
    """Distancia en píxeles del banner a una línea quebrada pintada en la cara."""
    d = np.full(len(F), 1e3)
    for a, b in zip(np.array(pts, float), np.array(pts[1:], float)):
        t = np.clip(((F - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.linalg.norm(F - a - t[:, None] * (b - a), axis=1))
    return d


BOCA = [(138, 546), (160, 546), (178, 541), (191, 533), (201, 527), (208, 526)]
LABIO = [*BOCA, (214, 523)]
PARPADO = [(172, 497), (181, 490), (190, 484.5), (202, 481), (213, 479)]
NARIZ = [(h(122, 528, 0), V(.10, .088, .085)), (h(116, 525, 0), V(.06, .075, .06))]
#       puntos de la cabeza (x, y, lateral, radio) en píxeles: pares que forman conos
CRANEO = [((236, 462, 0, 46), (205, 458, 0, 37)), ((205, 460, 0, 35), (170, 489, 0, 22)), ((170, 494, 0, 21), (128, 527, 0, 11.5)), ((178, 466, 0, 15), (122, 521, 0, 5))]
CARA = [((256, 492, 24, 31), (215, 502, 23, 23)), ((215, 503, 22, 21), (176, 520, 14, 15)), ((184, 475, 23 if OTRA else 27, 8), (222, 466, 32, 11)),     # carrillo, pómulo, ceja
        ((178, 524, 16, 15), (140, 535, 10, 10))]                                                                                       # belfos
QUIJADA = [((262, 503, 12, 26), (205, 524, 8, 13)), ((205, 525, 7, 12), (172, 536, 4, 7))]
BISAGRA, ABRE = h(246, 500, 0), math.radians(POSE["mandibula"])
QUIJADA += [((172, 536, 4, 7), (156, 538, 3, 5.5))] if ABRE else []               # la punta que, cerrada, tapan los belfos


def conos(S, L):
    return melt([cone(S, h(*a[:3]), h(*b[:3]), a[3] / 100, b[3] / 100) for a, b in L], .08)


def cierra(Q):
    """Lleva la quijada abierta a su sitio con la boca cerrada: se modela y se pinta cerrada."""
    x, z = Q[:, 0] - BISAGRA[0], Q[:, 2] - BISAGRA[2]
    return np.c_[BISAGRA[0] + x * math.cos(ABRE) - z * math.sin(ABRE), Q[:, 1], BISAGRA[2] + x * math.sin(ABRE) + z * math.cos(ABRE)]


RAYA = math.radians(14)                                                          # inclinación de la raya de la boca desde la bisagra
ANCHO = lambda x, baja: np.where(baja, np.interp(x, [.3, .58, .93, 1.1], [.13, .115, .060, .035]), np.interp(x, [.3, .6, .9, 1.22, 1.29], [.14, .17, .15, .085, .03]))


def en_boca(Q):
    """Coordenadas de la boca: a lo largo de la raya y por encima de ella."""
    x, z = Q[:, 0] - BISAGRA[0], Q[:, 2] - BISAGRA[2]
    return x * math.cos(RAYA) + z * math.sin(RAYA), z * math.cos(RAYA) - x * math.sin(RAYA)


def de_boca(x, y, z, baja):
    """Lo contrario: de la boca a la cabeza; `baja`, en la mandíbula de abajo, que gira con ella."""
    g = RAYA - ABRE * baja
    return V(BISAGRA[0] + x * math.cos(g) - z * math.sin(g), y, BISAGRA[2] + x * math.sin(g) + z * math.cos(g))


def hueco(Q):
    """Interior de la boca abierta: entre el paladar y el suelo de la mandíbula, con las mejillas a los lados."""
    (xu, zu), (xl, zl) = en_boca(Q), en_boca(cierra(Q))
    y, t = np.abs(Q[:, 1]), np.clip(np.arctan2(-zu, xu) / ABRE, 0, 1)
    w = mix(ANCHO(xu, False), ANCHO(xl, True), t)
    return np.max([zu - mix(.085, -.005, step(xu, .95, 1.15)) + .05 * (y / .15) ** 2, -.045 * step(xl, 1.10, .75) - .01 + .045 * (y / .10) ** 2 - zl, y - w, .26 - np.hypot(xu, zu)], 0)


def d_cara(Q):
    lado = lambda Q: np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]]
    S, baja = lado(Q), conos(lado(cierra(Q)), QUIJADA)
    d = smin(conos(S, CRANEO), conos(S, CARA), .10)
    F = face(Q)
    if ABRE:
        (xu, zu), (xl, zl) = en_boca(Q), en_boca(cierra(Q))
        t = np.clip(np.arctan2(-zu, xu) / ABRE, 0, 1)
        baja = -smin(-baja, mix(.3, .02, step(xl, .45, .62)) - zl, .03)            # la mandíbula acaba por arriba en la encía
        piel = np.max([zu - .02, -zl - .02, np.hypot(xu, zu) - .50 - .13 * (2 * t - 1) ** 2, S[:, 1] - mix(.25, .20, t)], 0)     # la mejilla, tirante entre las dos
        d = -smin(-melt([d, baja, piel], .06), hueco(Q), .015)
    else:
        d = smin(d, baja, .10)
        d = d + .016 * np.exp(-(linea(F, BOCA) / 1.3) ** 2)                        # la boca cerrada: una raya fina
    d = d + .05 * np.exp(-(linea(F, [(176, 503), (158, 516)]) / 7) ** 2)          # delante del lagrimal, hundido
    d = d + .030 * np.exp(-(linea(F, [(205, 513), (232, 500)]) / 6) ** 2)         # bajo el pómulo
    d = smin(d, np.minimum(ell(S, *NARIZ[0]), ell(S, *NARIZ[1])), .02)
    return -smin(-d, ell(S, NARIZ[1][0] + V(.045, .040, -.01), V(.030, .020, .016)), .01)


def surf(fn, x, y):
    """Dónde toca fn = 0 el rayo de la cámara que pasa por ese píxel del banner."""
    r = unit(at(x, y, 0) - CAM)
    t = DIST / 100 * .9
    for _ in range(90):
        t += float(fn((CAM + r * t)[None].repeat(2, 0))[0]) * .7
    return CAM + r * t


EYE_R = .12
en_reposo = lambda P: d_cara((P - REST[0]) @ REST[1].T)
EYE = surf(en_reposo, 195, 486)
EYE = (EYE + unit(EYE - CAM) * (EYE_R + .020) - REST[0]) @ REST[1].T


def d_head(P):
    """La cara con la cuenca del ojo, rasgada, abierta entre los dos párpados."""
    Q = to_head(P)
    d = d_cara(Q)
    S, u = np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]], (face(Q) - (194, 485.5)) @ np.array([[.96, .28], [-.28, .96]])
    return -smin(-d, np.max([(np.hypot(u[:, 0] / 14.5, u[:, 1] / 6.6) - 1) * .06, (-2.9 - u[:, 1]) / 100, np.linalg.norm(S - EYE, axis=1) - .22], 0), .010)


def reach(P):
    c = (P.min(0) + P.max(0)) / 2
    return c, np.linalg.norm(P.max(0) - c) + .32


trozo = redondo if OTRA else cone


def d_body(P):
    d, (c, far) = np.full(len(P), 9.), reach(P)
    for i in range(0, len(SC) - 2, 2):
        if far < 1 and np.linalg.norm(SC[i] - c) - SR[i] - .2 > far:
            continue
        d = np.minimum(d, trozo(P, SC[i], SC[i + 2], SR[i], SR[i + 2]))
    return d


def d_leg(P, L):
    d = melt([trozo(P, a, b, r, q) for (a, r), (b, q) in [*zip(L["p"], L["p"][1:]), *zip(L["c"], L["c"][1:])]], .09)
    t = [np.minimum(smin(cone(P, a, b, r * .80, r * .96), cone(P, b, c, r * .90, r), .010), 9) for (a, b, c, _), r in L["t"]]
    return smin(d, melt(t, .012), .07)


def whole(P):
    c, far = reach(P)
    d = d_body(P)
    if np.linalg.norm(HO - c) < far + 1.4:
        d = smin(d, d_head(P), .10)
    for L in PATAS:
        if far < 1 and min(np.linalg.norm(p - c) for p in [q[0] for q in L["p"] + L["c"]] + [t[0][2] for t in L["t"]]) > far + .6:
            continue
        d = smin(d, d_leg(P, L), L["k"])
    return d


def polygonize(fn, lo, hi, vox, B=24):
    """Malla de fn = 0: solo calcula los bloques por los que pasa la superficie."""
    G, n = openvdb.FloatGrid(4 * vox), np.ceil((hi - lo) / vox / B).astype(int)
    I = np.stack(np.meshgrid(*map(np.arange, n), indexing="ij"), -1).reshape(-1, 3) * B
    near = np.concatenate([np.abs(fn(lo + (q + B / 2) * vox)) for q in np.array_split(I, 20)]) < B * vox * 1.35
    loc = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(lambda i: np.clip(fn(lo + (i + loc) * vox), -4 * vox, 4 * vox).astype(np.float32), I[near]))
    for i, D in zip(I[near], out):
        G.copyFromArray(D.reshape(B, B, B), ijk=tuple(map(int, i)))
    p, t, q = G.convertToPolygons(isovalue=0.)
    return p * vox + lo, [tuple(map(int, f)) for f in t] + [tuple(map(int, f)) for f in q]


# ---------------------------------------------------------------- materiales y mallas
def material(name, color=None, rough=.6, bump=0., scale=30., stretch=(1, 1, 1), glow=0., coat=0., vary=.3, sss=0., spec=.5):
    """Sin color, lo toma del atributo `tinte` (piel y pelo)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    if GRIS:
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.4, .4, .4, 1), .8
        return m
    for k, v in {"Roughness": rough, "Coat Weight": coat, "Subsurface Weight": sss, "Specular IOR Level": spec, "Subsurface Radius": (1, .3, .2), "Subsurface Scale": .03}.items():
        b.inputs[k].default_value = v
    n, co, mp = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, mp.inputs["Scale"].default_value = scale, 8, stretch
    L.new(co.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], n.inputs["Vector"])
    if color is None:
        a = N.new("ShaderNodeAttribute")
        a.attribute_name = "tinte"
        L.new(a.outputs["Color"], b.inputs["Base Color"])
    else:
        r = N.new("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        e[0].position, e[1].position = .35, .65
        e[0].color, e[1].color = (*(V(*color) * (1 - vary)), 1), (*(V(*color) * (1 + vary)), 1)
        L.new(n.outputs["Fac"], r.inputs["Fac"])
        L.new(r.outputs["Color"], b.inputs["Base Color"])
    if glow:
        L.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    if bump:
        u = N.new("ShaderNodeBump")
        u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .01
        L.new(n.outputs["Fac"], u.inputs["Height"])
        L.new(u.outputs["Normal"], b.inputs["Normal"])
    return m


MUCOSA = material("mucosa", None, .30, .35, 40, coat=.5, sss=.15)
SKIN = material("piel", None, .6, .4, 60, spec=.3)
HORN = material("cuerno", None, .8, .6, 14, (1, 4, 4), spec=0)
SPIKE = material("pua", None, .6, .2, 20, glow=.10, sss=.2, spec=.05)
IVORY = material("marfil", (.40, .33, .26), .62, .45, 18, (4, 4, .5), vary=.25, spec=.2)
CLAW = material("garra", (.012, .010, .010), .65, .3, 30, spec=.12)
HAIR = material("pelo", None, .55, spec=.14)
EYES = material("ojo", None, .08, coat=1., glow=.30)


def mesh(name, v, f, m, tint=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v, float).tolist(), [], f)
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if tint is not None:
        a = me.attributes.new("tinte", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[np.clip(tint, 0, 1), np.ones(len(tint))].astype(np.float32).ravel())
    me.update()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def horn(P, r0, m, shape, flat, side, n=26, w=14, tint=None):
    """Colmillo, garra o púa por el camino P: grueso en la raíz, punta fina. `flat` lo aplana a lo largo de `side`."""
    P, _ = spline(P, n)
    T = unit(np.gradient(P, axis=0))
    s = unit(np.cross(T, side))
    t = np.cross(T, s)
    a, R = np.arange(w) / w * 2 * np.pi, r0 * shape(np.linspace(0, 1, n)) + .0015
    v = (P[:, None] + R[:, None, None] * (s[:, None] * np.cos(a)[None, :, None] + t[:, None] * (flat * np.sin(a))[None, :, None])).reshape(-1, 3)
    f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(n - 1) for j in range(w)]
    return mesh("cuerno", v, f + [tuple(range(w))[::-1], tuple(range((n - 1) * w, n * w))], m, None if tint is None else np.repeat(mix(*tint, np.linspace(0, 1, n)[:, None] ** 1.5), w, 0))


def lamina(name, top, low, m, tint=None):
    """Cierra dos superficies paralelas (arriba y abajo) en una pieza con grosor."""
    nv, nw = top.shape[:2]
    idx = lambda i, j, k: k * nv * nw + i * nw + j
    f = [(idx(i, j, k), idx(i, j + 1, k), idx(i + 1, j + 1, k), idx(i + 1, j, k)) for k in (0, 1) for i in range(nv - 1) for j in range(nw - 1)]
    rim = [(0, j) for j in range(nw)] + [(i, nw - 1) for i in range(1, nv)] + [(nv - 1, j) for j in range(nw - 2, -1, -1)] + [(i, 0) for i in range(nv - 2, 0, -1)]
    f += [(idx(*a, 0), idx(*a, 1), idx(*b, 1), idx(*b, 0)) for a, b in zip(rim, rim[1:] + rim[:1])]
    return mesh(name, np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]), f, m, tint)


# ---------------------------------------------------------------- color, largo y dirección del pelo por zonas
RUST, DEEP, CREAM, GREY, BLACK = V(.34, .100, .030), V(.17, .038, .010), V(.78, .44, .24), V(.150, .118, .095), V(.011, .010, .011)
# cara: (línea en píxeles, grosor, color, fuerza)
TRAZOS = [([(128, 516), (158, 497), (178, 478)], 12, V(.085, .036, .018), .75),                         # dorso del hocico, pardo
          ([(146, 538), (172, 530), (196, 520), (215, 514)], 8.5, CREAM * 1.1, .95), ([(215, 524), (250, 519), (275, 515)], 6, CREAM, .45),
          ([(218, 505), (245, 501), (272, 499)], 10, CREAM * 1.65, .95), ([(255, 490), (280, 490), (305, 496)], 5.5, CREAM * 1.65, .95), ([(278, 474), (302, 481)], 3.5, CREAM * 1.3, .9),
          ([(198, 498), (210, 494), (217, 487)], 3, CREAM, .75), ([(193, 469), (203, 468), (212, 474)], 4, CREAM, .6),
          ([(181, 477), (184, 466), (187, 458)], 1.6, BLACK, .9), ([(122, 517), (142, 499), (153, 485), (160, 467), (172, 450), (190, 435)], 1.8, BLACK, .8),
          ([(226, 513), (238, 512)], 1.3, BLACK, .8), ([(238, 403), (214, 418), (190, 435)], 8, BLACK * 1.5, 1), ([(190, 435), (170, 462), (150, 488)], 2.2, BLACK, .8),
          (PARPADO, 4.2, BLACK, 1), ([(178, 496), (166, 502), (154, 510)], 1.8, BLACK, .75), ([(186, 495), (196, 497), (206, 491), (209, 481)], 2.2, BLACK, 1),
          (LABIO, 2.4, BLACK, 1)]
BIGOTES = np.array([(148, 526), (153, 523), (158, 521), (163, 520), (144, 532), (150, 530), (156, 528), (162, 526), (168, 525), (147, 538), (153, 536), (159, 534), (165, 532), (170, 530)], float)

MEJILLA = np.array([(224, 501), (236, 505), (233, 496), (247, 499), (246, 506), (258, 490), (258, 503), (270, 489), (270, 497), (281, 491), (280, 473), (288, 478), (272, 507)], float)
ROSADO = V(.90, .54, .38)


def tramo(P):
    """Del punto al espinazo: su tramo, altura (1 en el lomo, -1 en el vientre), x del banner y vetas del pelo."""
    i = np.concatenate([np.argmin(((p[:, None] - SC[None]) ** 2).sum(2), 1) for p in np.array_split(P, 60)])
    up, x = ((P - SC[i]) * SU[i]).sum(1) / SR[i], SX[i]
    return i, up, x, np.sin(x * .13 + up * 6 + 2 * np.sin(x * .037) + 1.5 * np.sin(up * 7 + x * .05)) * mix(.55, 1, np.sin(x * .029 + up * 3) ** 2)


FRANJA = POSE.get("franja", (660, 730, 1000, 1060))
banda = lambda x, up, borde, lleno: step(np.abs(up), borde, lleno) * step(x, *FRANJA[:2]) * step(x, *FRANJA[:1:-1])      # la franja clara del costado


def alto(P, L):
    """Altura a la que quedaría cada punto de la pata con el animal quieto: la que usa su color."""
    if "modelo" not in L:
        return P[:, 2]
    z, c = [at(*a[:3])[2] for a in REPOSO["patas"][L["modelo"]]["j"]], [q for q, _ in L["p"]]
    t = np.array([np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1) for a, b in zip(c, c[1:])])
    i = np.argmin([np.linalg.norm(P - a - u[:, None] * (b - a), axis=1) for a, b, u in zip(c, c[1:], t)], 0)
    return mix(np.take(z, i), np.take(z, i + 1), t[i, np.arange(len(P))])


def zones(P):
    n = len(P)
    Q = to_head(P)
    dentro = hueco(Q) if ABRE else np.full(n, 9.)
    if ABRE:
        Q = np.where((conos(cierra(Q), QUIJADA) < conos(Q, CRANEO + CARA))[:, None], cierra(Q), Q)
    F = face(Q)
    wh = step(d_body(P) - d_head(P), -.06, .06)                                  # 1 en la cabeza
    if OTRA:                                                                     # lejos del cuerpo su distancia se satura, y los pies pasarían por cabeza
        wh = wh * step(d_head(P), .6, .4)
    i, up, x, veta = tramo(P)
    wob = .10 * np.sin(x * .11 + P[:, 2] * 3) + .07 * np.sin(x * .31 + P[:, 2] * 7)
    c = mix(DEEP, RUST, step(up + wob, .95, .45)[:, None])
    c = c * (np.interp(x, [300, 430, 560, 1300], [.50, .55, .72, .82]) * np.exp(.50 * veta))[:, None]       # mechones oscuros y claros, tumbados hacia atrás
    c = mix(c, RUST * V(1.15, .62, .30), step(up, -.40, -.8)[:, None])
    alta, (borde, lleno) = (0, (.50, .22)) if "franja" in POSE else (.17, (.30, .08))                         # la franja pedida, más ancha y por encima del pelo que cae
    flank = banda(x, up + alta + wob, borde, lleno) * (1 if "franja" in POSE else step(np.sin(x * .085 + up * 2), -.9, .3))
    if OTRA:                                                                     # de frente se ven la garganta y el pecho, que son claros
        c = mix(c, CREAM * .55, (step(up + wob, -.35, -.85) * step(x, 1300, 1000) * (.50 + .25 * veta).clip(0, 1))[:, None])
    neck = step(np.abs(up + .22 - (x - 300) * .0011 + wob), .26, .06) * step(x, 290, 305) * step(x, 420, 350)
    c = mix(c, CREAM * (2.1 if "franja" in POSE else 1.45), (np.maximum(flank * .9, neck) * (.72 + .28 * veta))[:, None])
    s = POSE.get("sombra", 1)
    c = c * mix(1, .45, s * step(up, -.15, -.5) * step(x, 560, 420))[:, None] * mix(1, .28, s * step(x, 322, 304) * step(up, .45, .1))[:, None]   # sombra del cuello y de la quijada
    # cola: cada vez más parda y gris, con anillos claros y oscuros
    t = step(x, 1290, 1500)
    ring = .5 + .5 * np.sin((x - 1500 - up * 16 + 5 * np.sin(x * .05) + veta * 7) * 2 * np.pi / 60)
    c = mix(c, mix(V(.110, .052, .032), V(1.55, .90, .56), ((-.10 + 1.0 * ring + wob * 1.5) * step(up, .6, -.1)).clip(0, 1)[:, None]), (t * .88)[:, None])
    c = mix(c, BLACK * 1.5, (t * step(up, .25, .62) * .9)[:, None])
    c = mix(c, V(.34, .030, .012), (t * step(up, -.72, -.95) * .8)[:, None])
    c = mix(c, BLACK, (step(x, 1755, 1800) * step(up, -.7, .0))[:, None])
    ln = mix(mix(.24, .42, step(x, 380, 640)), .30, step(x, 1200, 1350))
    ln = ln * mix(1, mix(mix(.80, .28, step(x, 620, 800)) if OTRA else .28, .85, step(x, 1400, 1600)), step(up, -.15, -.55))                                  # corto en el vientre: no cuelga del contorno
    down = np.interp(x, [300, 450, 620, 760, 1000, 1180, 1400], [.15, .22, .55, .75, .62, .30, .16])
    go = ST[i] - SU[i] * (down * (.35 if OTRA else 1) * step(up, -.6, -.1))[:, None]      # en el salto el pelo va con el viento, a lo largo del cuerpo
    bare = (np.arccos(np.clip(((P - SC[i]) * SU[i]).sum(1) / np.linalg.norm(P - SC[i], axis=1), -1, 1)) < PHI[i] * .88)
    c[bare], ln[bare] = BLACK, 0                                                 # bajo las placas no hay pelo
    # cabeza
    hc = mix(np.tile(RUST, (n, 1)), DEEP * 1.3, (step(F[:, 1], 470, 440) * .35)[:, None])
    hc = mix(hc, RUST * 1.15 + .03, (step(F[:, 1], 512, 524) * step(F[:, 0], 190, 230) * .6)[:, None])
    for pts, w, col, k in TRAZOS:
        hc = mix(hc, col, (step(linea(F, pts) + (wob * 8 if w > 3 else 0), w * 1.25, w * .45) * k)[:, None])
    hc = mix(hc, BLACK, .95 * step(np.min(np.linalg.norm(F[:, None] - BIGOTES[None], axis=2), 1), 1.9, .9)[:, None])
    nose = np.minimum(ell(Q, *NARIZ[0]), ell(Q, *NARIZ[1])) < .012
    ojo = np.linalg.norm(Q * V(1, 0, 1) + np.abs(Q) * V(0, 1, 0) - EYE, axis=1) < (.20 if OTRA else 9)
    ojo &= (Q[:, 2] - EYE[2] < .09) | (not OTRA)                                 # lo que se ve desde arriba de la ceja no es párpado, aunque caiga en su píxel
    hl = np.interp(F[:, 0], [125, 170, 215, 250, 290], [.026, .055, .09, .17, .30]) * mix(1, .35, ojo * step(np.linalg.norm(F - (194, 486), axis=1), 24, 12))
    hl[nose | (linea(F, LABIO) < 3.4) | ((linea(F, PARPADO) < 3.2) & ojo) | (dentro < .05)] = 0
    crown = (np.abs(Q[:, 1]) < .085) & (F[:, 0] > 186) & (Q[:, 2] > .1)
    hc[crown], hl[crown] = BLACK, 0
    labio, fondo = dentro < .040, dentro < .012                                  # borde negro del labio, y encías más oscuras hacia la garganta
    hc[labio] = BLACK
    hc[fondo] = (V(.36, .070, .050) * step(np.hypot(Q[:, 0] - BISAGRA[0], Q[:, 2] - BISAGRA[2]), .22, .85).clip(.06)[:, None])[fondo]
    hd = unit(V(-1, 0, 0) + V(0, .25, 0) * np.sign(Q[:, 1:2]) + V(0, 0, .22) * step(F[:, 1], 500, 460)[:, None]) @ HM
    hd = unit(mix(hd, V(1, -.1, -.08), (step(F[:, 0], 215, 245) * step(F[:, 1], 462, 486) * .85)[:, None]))         # la quijada, peinada hacia el cuello
    c, ln, go = mix(c, hc, wh[:, None]), mix(ln, hl, wh), mix(go, hd, wh[:, None])
    # patas
    rest = np.minimum(d_body(P), d_head(P))
    pata, dl = np.zeros(n), [d_leg(P, L) for L in PATAS] if OTRA else None
    for L in PATAS:
        (a, ra), (b, _), (k, _), (g, _) = L["p"]
        w = step(rest - d_leg(P, L), -.03, .10)
        pata = np.maximum(pata, w)
        foot = np.min([cone(P, *t[:2], r, r) for t, r in L["t"]] + [cone(P, *t[1:3], r, r) for t, r in L["t"]], 0)
        bare = np.maximum(step(foot, .11, .02), step(cone(P, mix(k, g, L["gris"]), g, .1, .1), .30, .02) * .9)
        z, (z0, *_, z1) = alto(P, L), [alto(np.stack([q]), L)[0] for q in (a, b, k, g)]
        lc = mix(mix(RUST, V(.36, .17, .085), step(wob, -.1, .12)[:, None] * .6) * mix(.6, 1, step(z, z1 + .3, z0))[:, None], GREY if "modelo" in L or L["j"][0][2] < 100 else V(.11, .055, .028), bare[:, None])
        down = unit(mix(np.tile(unit(b - a), (n, 1)), np.tile(unit(g - k), (n, 1)), step(cone(P, b, k, .2, .2), .25, .0)[:, None]) + ST[i] * .35)
        down = unit(mix(down, ST[i] * .85 - (SU[i] if OTRA else V(0, 0, 1)) * .5, step(np.linalg.norm(P - a, axis=1), ra * 1.3, ra * .8)[:, None]))   # el muslo, peinado hacia atrás
        c = c * (1 - .80 * np.exp(-((w - .30) / .24) ** 2) * step(z, z0 + .4, z0))[:, None]   # pliegue entre la pata y el cuerpo
        if OTRA:                                                                 # cada pie, con el pelo de su pata y no con el de la siguiente de la lista
            w = w * step(d_leg(P, L) - np.min(dl, 0), .12, .0)
        c, ln, go = mix(c, lc, w[:, None]), mix(ln, mix(.24, .085, bare) * mix(.55, 1, step(foot, .0, .05)), w), mix(go, down, w[:, None])
    return c, ln, unit(go), x, up, F, wh, pata


# ángulo que cubren las placas desde la cima del lomo, para que su borde bajo caiga donde en el banner
ELEV = np.arctan2(-SP0[:, 2], SP0[:, 1] + DIST / 100)
PHI = np.arccos(np.clip(1 - SH / SR, -1, 1)) + ELEV * .5

# la cabeza se malla más fina que el resto
VOX = (.008, .016) if FINE else (.013, .026)
skins = []
if OTRA:                                                                         # la cabeza, dentro de una bola; el resto, fuera
    BOLA, RB = HO + V(.35, 0, -.1) @ HM, 1.35
    bola = lambda P: np.linalg.norm(P - BOLA, axis=1) - RB
    todo = np.vstack([SC - SR[:, None], SC + SR[:, None], *[np.array(t[0]) + e for L in PATAS for t in L["t"] for e in (-.5, .5)]])
    cajas = ((BOLA - RB - .1, BOLA + RB + .1, VOX[0], lambda P: np.maximum(whole(P), bola(P))), (todo.min(0) - .2, todo.max(0) + .2, VOX[1] * .8, lambda P: np.maximum(whole(P), -bola(P))))
else:
    cajas = ((at(95, 560, 0) * V(1, 0, 1) + V(0, -.4, 0), at(308, 385, 0) * V(1, 0, 1) + V(0, 1.9, 0), VOX[0], whole),
             (at(300, 625, 0) * V(1, 0, 1) + V(0, -.6, 0), at(1840, 330, 0) * V(1, 0, 1) + V(0, 2.9, 0), VOX[1], whole))
for lo, hi, vox, fn in cajas:
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    v, f = polygonize(fn, lo, hi, vox)
    o = mesh("piel", v, f, SKIN)
    i, up, x, veta = tramo(v)
    suelto = step(d_head(v), .05, .25) * step(np.arccos(np.clip(((v - SC[i]) * SU[i]).sum(1) / np.linalg.norm(v - SC[i], axis=1), -1, 1)) - PHI[i], .0, .25) * step(d_body(v), .12, .02)
    for _ in range(2):                                                           # los mechones gordos hacen bulto
        N = np.empty(len(v) * 3)
        o.data.vertices.foreach_get("normal", N)
        N = N.reshape(-1, 3)
        N = -N if (whole(v[:3000] + N[:3000] * .01) - whole(v[:3000])).mean() < 0 else N
        v, suelto = v + N * (.030 * suelto * veta * step(up, -.5, -.1))[:, None], suelto * 0
        o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        o.data.update()
    corte = np.abs(bola(v)) < 2 * vox if OTRA else (v[:, 0] > hi[0] - 3 * vox) | (v[:, 0] < lo[0] + 3 * vox)           # las tapas del corte entre mallas no llevan pelo
    skins.append((v, N, vox, o, corte))
print("MALLA", [len(s[0]) for s in skins], flush=True)


# ---------------------------------------------------------------- pelo
def fur(P, N, D, LN, C, lift=.22, thick=.006, clump=18, pts=6, stray=.09, all_sides=False, cae=.06, ton=.42):
    """Hebras desde los puntos P: salen según la normal, se tumban en la dirección D y se juntan por la punta en mechones."""
    keep = (((N * unit(CAM - P)).sum(1) > -.35) | all_sides) & (LN > .008)
    P, N, D, LN, C = P[keep], N[keep], D[keep], LN[keep], C[keep]
    n = len(P)
    if GRIS or not n:
        return
    D = unit(D - N * (D * N).sum(1)[:, None])
    D = unit(D + np.cross(N, D) * rng.normal(size=(n, 1)) * stray)
    L = LN * rng.uniform(.6, 1.2, n)
    seeds = rng.choice(n, max(n // clump, 1), replace=False)
    kd = KDTree(len(seeds))
    for k, s in enumerate(seeds):
        kd.insert(Vector(P[s]), k)
    kd.balance()
    own = np.array([kd.find(Vector(p))[1] for p in P])
    sway = rng.normal(size=len(seeds))[own] * .16                                # cada mechón tira un poco a su lado
    D = unit(D + np.cross(N, D) * sway[:, None])
    u = np.linspace(0, 1, pts)[None, :, None]
    lf = (lift * rng.uniform(.5, 1.4, n))[:, None, None]
    way = lambda p, nn, d, l: p[:, None] + l[:, None, None] * (d[:, None] * u * (.9 + .1 * u) + nn[:, None] * lf * (u - .6 * u * u))
    s_ = seeds[own]
    X = mix(way(P, N, D, L), way(P[s_], N[s_], D[s_], LN[s_] * 1.05), .70 * u ** 1.5) + V(0, 0, -1) * (u * u) * (L * cae)[:, None, None]
    o = bpy.data.hair_curves.new("pelo")
    o.add_curves([pts] * n)
    o.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel())
    r = o.attributes.get("radius") or o.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", np.tile(thick * np.linspace(1, .2, pts), n).astype(np.float32))
    t = o.attributes.new("tinte", "FLOAT_COLOR", "POINT")
    shade = np.exp(rng.normal(size=(n, 1)) * .38) * np.exp(rng.normal(size=len(seeds)) * ton)[own][:, None]
    t.data.foreach_set("color", np.dstack([np.clip((C * shade)[:, None] * np.linspace(.22, 1.7, pts)[None, :, None], 0, 1), np.ones((n, pts))]).astype(np.float32).ravel())   # raíz oscura
    o.materials.append(HAIR)
    scene.collection.objects.link(bpy.data.objects.new("pelo", o))


THICK = .0042 if FINE else .010
RAIZ = V(-.10, .35, .26)                                                         # dónde nacen las orejas en la cabeza, cuando no se colocan por el banner
for (v, N, vox, o, corte), count, th in zip(skins, (150000, 620000) if FINE else (40000, 130000), (.5, 1)):
    if GRIS:
        break
    tint, flen, fdir, x, up, F, wh, pata = zones(v)
    a_ = o.data.attributes.new("tinte", "FLOAT_COLOR", "POINT")
    a_.data.foreach_set("color", np.c_[tint * step(flen, .09, .0).clip(.45)[:, None], np.ones(len(v))].astype(np.float32).ravel())
    w_ = np.where((flen > .008) & ~corte, np.clip(.10 / np.maximum(flen, .02), .8, 2.6), 0) * ((N * unit(CAM - v)).sum(1) > -.35)
    pick = rng.choice(len(v), count, p=w_ / w_.sum())
    jit = rng.normal(size=(len(pick), 3)) * vox * .6
    jit -= N[pick] * ((jit * N[pick]).sum(1)[:, None] + .004)
    fur(v[pick] + jit, N[pick], fdir[pick], flen[pick], tint[pick], thick=THICK * th)

    def mechones(peso, n, largo, color, dire, lift, clump, ton):
        """Mechones largos sueltos donde `peso`; de `color`, o del de la piel aclarado por un número."""
        p = np.where(w_ > 0, peso, 0)
        if p.sum() > 20:
            k = rng.choice(len(v), n if FINE else n // 3, p=p / p.sum())
            fur(v[k] + rng.normal(size=(len(k), 3)) * vox * .5, N[k], unit(dire[k] if dire.ndim > 1 else np.tile(dire, (len(k), 1))), np.resize(largo, len(k)),
                tint[k] * color if np.ndim(color) == 0 else np.tile(color, (len(k), 1)), lift, THICK * th * 1.1, clump if FINE else clump // 3, 8, .05, ton=ton)

    atras, gira = -HM[0], lambda q: V(*q) @ REST[1].T @ HM                       # gira: del animal quieto a esta postura de la cabeza
    suelta = MEJILLA[MEJILLA[:, 0] < (252 if OTRA else 999)]                     # vistos de frente, los de detrás de la quijada se levantan como escobas
    for pts, n, largo in ((suelta[::2], 500, (.06, .10, .14, .18)), (suelta[1::2], 260, (.08, .13, .18, .24))):      # mejilla: mechones separados, tumbados de la quijada al cuello
        mechones(wh * (np.linalg.norm(F[:, None] - pts, axis=2).min(1) < 2.4), n, np.multiply(largo, .4 if OTRA else 1), ROSADO, gira((1, -.12, .04)), .06 if OTRA else .16, 5, .6)
    mechones(wh * (linea(F, [(236, 440), (246, 458), (268, 468), (294, 462)]) < 6), 7000, .20, RUST * .8, atras + HM[2] * .9, .35, 50, .5)          # tapa la raíz de la oreja
    if OTRA:
        mechones(wh * (np.linalg.norm(np.abs(to_head(v) - RAIZ * V(1, 0, 1)) - RAIZ * V(0, 1, 0), axis=1) < .26), 5000, .17, RUST * .8, atras + HM[2] * .6, .35, 40, .5)
    fuera = 1 - wh
    if OTRA:
        mechones(fuera * step(x, 305, 335) * step(x, 430, 350) * step(np.abs(up + .15), .55, .15), 7000, .36, CREAM * .55, fdir, .14, 24, .5)
        k = rng.choice(len(v), 90000 if FINE else 20000, p=(lambda q: q / q.sum())((w_ > 0) * (wh > .5) * (F[:, 0] < 225) + 1e-12))                  # el pelo corto del hocico y la ceja, más tupido
        fur(v[k] + rng.normal(size=(len(k), 3)) * vox * .5, N[k], fdir[k], flen[k] * 1.25, tint[k], .16, THICK * th * .8, 8, ton=.2)
    else:
        mechones(fuera * (x > 312) * (x < 355) * (np.abs(up + .15 + .06 * np.sin(x * .5)) < .24), 4500, .40, CREAM * .75, fdir, .18, 32, .8)
    mechones(fuera * (flen > .1) * (x < 1300) * (up > -.15) * (flen > .2), 70000, .42, .95, fdir, .13, 26, .55)
    if OTRA:
        mechones(fuera * (banda(x, up + .06 * np.sin(x * .05), .42, .18) ** 2) * (1 - pata), 34000, .38, CREAM * 1.5, fdir, .17, 20, .22)                     # la franja, por encima del pelo que le cae del lomo
        mechones(fuera * (x > 300) * (x < 760) * (up < -.1) * (pata < .1), 40000, .30, 1., fdir, .16, 26, .55)                             # garganta y pecho
    mechones(fuera * (x > (640 if OTRA else 300)) * (x < 1300) * (up < -.78) * (pata < .1), 9000, .06, RUST * V(.9, .40, .2), fdir + V(0, 0, -.2), .12, 24, .5)                   # flecos del vientre
    mechones(fuera * (x > 1290) * (x < 1800) * (up < .3) * (up > -.3), 16000, .17, 1.35, fdir, .15, 24, .4)


# ---------------------------------------------------------------- orejas: borde izquierdo y derecho medidos en el banner; la cercana abierta hacia aquí
def ear(izq, der, raiz, lat, bowl, abierta, lado=0):
    """Con `lado` (1 la de este lado, -1 su reflejo) se planta en RAIZ, con los giros de la postura; si no, donde la deja el banner."""
    nv, nw = 60, 41
    A, B = (spline([[*p, 0] for p in e], nv)[0][:, :2] for e in (izq, der))
    v, w = np.linspace(0, 1, nv)[:, None], np.linspace(-1, 1, nw)[None]
    X = np.array([[h(*mix(A[i], B[i], .5 + .5 * math.sin(s * math.pi / 2 * .98)), mix(raiz, lat, min(i / nv * 2, 1))) for s in w[0]] for i in range(nv)])
    wide = np.linalg.norm(A - B, axis=1)[:, None] / 100
    C, R, pie, giro = REST[1] @ C_, REST[1] @ R_, h(*mix(A[0], B[0], .5), raiz), HM
    X = X - C * (bowl * step(v, -.15, .35) * (1 - w ** 2) * wide)[..., None]
    nrm = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)))
    nrm *= np.sign((nrm * C).sum(2).mean())
    ax = h(*A[-1], lat) - pie
    if lado:
        a, f, g = np.radians(POSE["orejas"][lado < 0])
        giro = np.array(Matrix.Rotation(-g, 3, "Z") @ Matrix.Rotation(-a, 3, "Y") @ Matrix.Rotation(-f, 3, "X")).T @ (V(1, lado, 1)[:, None] * HM)
        X = HO + RAIZ * V(1, lado, 1) @ HM + (X - pie) @ giro
    else:
        X = head(X)
    nrm, ax, R = nrm @ giro, ax @ giro, R @ giro
    low = X - nrm * .018
    vv, ww = np.broadcast_to(v, (nv, nw)).ravel(), np.broadcast_to(w, (nv, nw)).ravel()
    if abierta:
        c = mix(V(.022, .008, .005), V(.20, .050, .018), step(vv, .15, .7)[:, None])
        c = mix(c, BLACK, (step(np.abs(ww), .93, .99) * step(vv, .5, .75) + step(vv, .70, .86)).clip(0, 1)[:, None])
        ln = mix(.20, .05, step(vv, .45, .8)) * step(np.abs(ww), .35, .70) + .012
        go = unit(ax) + R * (step(ww, .1, -.3) * 1.3 - step(ww, .2, .5) * .5)[:, None]
        pie = step(vv, .22, .08)[:, None]                                         # la raíz se pierde en el pelo de la cabeza
        c, ln, go = mix(c, DEEP, pie), np.maximum(ln, pie[:, 0] * .12), go
    else:
        c = mix(V(.20, .050, .017), V(.030, .014, .011), step(vv, .35, .95)[:, None])
        ln, go = mix(.14, .035, step(vv, 0, .7)), np.tile(unit(ax), (nv * nw, 1))
    lamina("oreja", X, low, SKIN, np.vstack([c * .7, c * .6]))
    if lado:                                                                     # de frente se ve el fondo de la oreja: con pelo corto, no moteado
        ln, tupe = np.maximum(ln, .07), 3
    else:
        tupe = 1
    k = rng.integers(0, nv * nw, (26000 if FINE else 9000) * tupe)
    fur(X.reshape(-1, 3)[k] + rng.normal(size=(len(k), 3)) * .005, nrm.reshape(-1, 3)[k], go[k], ln[k], c[k], .25, THICK * .4, 30)
    if lado:                                                                     # el dorso, que en la lejana queda a la vista: pelo rojizo y punta negra
        fur(low.reshape(-1, 3)[k] + rng.normal(size=(len(k), 3)) * .005, -nrm.reshape(-1, 3)[k], np.tile(unit(ax), (len(k), 1)), mix(.17, .07, step(vv, 0, .8))[k],
            mix(RUST * .8, BLACK, step(vv, .56, .76)[:, None])[k], .07, THICK * .36, 4, stray=.05, ton=.12)
    if abierta:                                                                  # pelo fino pardo claro: el de este borde, hacia dentro; el del otro, hacia arriba
        for w0, ancho, v1, d, n in ((1, 12, .55 if lado else .80, R * .8 + unit(ax) * .8, 5200), (39, -9, .45, unit(ax) - R * .5, 2200)):
            k = rng.integers(int(nv * .06), int(nv * v1), n), (w0 + ancho * rng.random(n) ** 1.6).astype(int)
            fur(X[k], nrm[k], np.tile(d, (n, 1)), np.full(n, .21), np.tile(V(.80, .42, .24), (n, 1)) * (1.1 - .6 * k[0] / nv)[:, None], .24, THICK * .42, 12, 8, .12, True, .15, .6)
    # flecos claros del borde, que a contraluz se encienden
    k = rng.integers(0, int(nv * (.6 if lado else .8)), 1500)                    # en el salto, la punta se queda negra
    fur(X[k, 0], np.tile(-R, (1500, 1)), np.tile(unit(ax), (1500, 1)), np.full(1500, .04), np.tile(RUST, (1500, 1)), .4, THICK * .4, 20)


CERCA = ([(262, 466), (240, 449), (233, 424), (243, 397), (259, 368), (279, 344)], [(280, 468), (299, 452), (303, 424), (298, 395), (289, 365), (281, 343)], 104, 84, .34, True)
if OTRA:
    ear(*CERCA, 1)
    ear(*CERCA, -1)
    if FINE and "azar" in POSE:                                                  # así las placas y las púas no cambian al girar las orejas
        rng.bit_generator.state = {"bit_generator": "PCG64", "state": {k: int(v) for k, v in zip(("state", "inc"), POSE["azar"])}, "has_uint32": POSE["azar"][2], "uinteger": POSE["azar"][3]}
else:
    ear(*CERCA)
    ear([(178, 430), (182, 402), (186, 372), (185, 345), (181, 312)], [(236, 415), (231, 390), (219, 364), (203, 340), (182, 312)], -30, -42, -.22, False)


# ---------------------------------------------------------------- ojos, sables y garras
def eyeball(s):
    c, n = head(EYE * V(1, s, 1)), 420 if OTRA else 90                           # de cerca, la pupila se pinta vértice a vértice: con 90 sale dentada
    g = unit(unit(CAM - c) + (V(.35, 0, 0) @ HM)) if s > 0 else unit(V(.6, -1, 0) @ HM)
    if OTRA:                                                                     # casi a la cámara: de frente, la mitad de dentro la tapa el párpado
        g = unit(unit(CAM - c) + V(-.2, s * .9, 0) @ HM)
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, n), indexing="ij")
    D = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    u = unit(HU - g * (HU @ g))
    q, lx, ly = np.degrees(np.arccos(np.clip(D @ g, -1, 1))), D @ np.cross(g, u), D @ u
    col = mix(V(1., .16, .008), V(.50, .050, .003), step(q, 12, 38)[:, None])
    col = mix(col, V(.012, .006, .004), step(q, 38, 44)[:, None])
    col = mix(col, V(.002, .002, .002), ((lx / .15) ** 2 + (ly / .36) ** 2 < 1)[:, None] * 1.)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    mesh("ojo", c + D * EYE_R, f, EYES, col)


trufa = lambda P: np.maximum(d_cara(to_head(P)), np.minimum(*(ell(to_head(P), *n) for n in NARIZ)) - .010) - .004
p_ = head(NARIZ[0][0])
mesh("nariz", *polygonize(trufa, p_ - .2, p_ + .2, .007, 12), material("nariz", (.016, .013, .013), .42, .6, 90, coat=.25))


def piel(x, y, s):
    """Punto de la cara en ese píxel, o algo más arriba si ahí el rayo no la toca; s = -1, el del otro lado."""
    while abs(en_reposo(surf(en_reposo, x, y)[None])[0]) > .02:
        y -= 2
    return head(((surf(en_reposo, x, y) - REST[0]) @ REST[1].T) * V(1, s, 1))


if ABRE:                                                                         # boca abierta: lengua y dientes; la raya del labio la pinta el borde del hueco
    def lengua(P):
        x, z = en_boca(cierra(to_head(P)))
        q = np.c_[x, to_head(P)[:, 1] / 1.9, z]
        d = melt([cone(q, V(*a[:3]), V(*b[:3]), a[3], b[3]) for a, b in zip(LENGUA, LENGUA[1:])], .05)
        return (d + .014 * np.exp(-(q[:, 1] / .010) ** 2) * step(x, 1.0, .9)) * .6

    LENGUA = [(.25, 0, -.04, .06), (.50, 0, .015, .062), (.74, 0, .030, .050), (.93, 0, .012, .036), (1.03, 0, .020, .024)]
    m_ = np.array([de_boca(x, y, z, 1) for x in (.15, 1.15) for y in (-.25, .25) for z in (-.15, .15)]) @ HM + HO
    v, f = polygonize(lengua, m_.min(0), m_.max(0), .009 if FINE else .014, 12)
    hondo = np.linalg.norm((to_head(v) - BISAGRA) * V(1, 0, 1), axis=1)
    mesh("lengua", v, f, MUCOSA, V(.46, .105, .085) * step(hondo, .22, .85).clip(.06)[:, None])

    def diente(x, y, z0, alto_, r, baja, cae=0.):
        """De la encía al filo; `cae`, cuánto se vence hacia atrás."""
        P = [de_boca(x - cae * u * u, y * (1 + .12 * u), z0 + alto_ * u, baja) for u in (0, .4, .75, 1)]
        horn([head(p) for p in P], r, IVORY, lambda u: (1 - u ** 1.6) ** .8, .75, HL, 14, 10)

    for s in (1, -1):
        for x, y, a, r in ((1.285, .020, .07, .018), (1.275, .055, .075, .018), (1.25, .085, .085, .019)):                  # incisivos de arriba
            diente(x, s * y, .085, -a, r, 0)
        for x, a, r in ((.965, .085, .024), (.89, .095, .028), (.81, .11, .032), (.72, .12, .036), (.63, .10, .034)):        # muelas de arriba
            diente(x, s * (float(ANCHO(x, False)) - .012), .03, -a, r, 0, .015)
        for x, y, a, r in ((1.115, .012, .055, .012), (1.105, .034, .06, .012), (1.065, .050, .155, .024)):                   # incisivos y colmillo de abajo
            diente(x, s * y, -.03, a, r, 1, .03 * (a > .1))
        for x, a, r in ((.96, .065, .018), (.89, .075, .021), (.81, .085, .025), (.72, .095, .028), (.63, .085, .027)):
            diente(x, s * (float(ANCHO(x, True)) + .004), -.03, a, r, 1, .012)

for s in (1, -1):                                                                # raya del labio y puntos de los bigotes, por encima del pelo corto
    if not ABRE:
        horn([piel(x, y, s) + HL * s * .014 for x, y in LABIO[2:]], .018, CLAW, lambda u: np.sin(np.pi * (.12 + .80 * u)), .6, HL)
    for x, y in BIGOTES:
        p = piel(x, y, s)
        horn([p - HL * s * .01, p + HL * s * .018, p + HL * s * .030], .012, CLAW, lambda u: 1 - .5 * u, 1., HU, 6, 8)
fang = lambda u: (1 - u ** 1.7) ** .9
SABLE = [(166, 532), (170, 556), (175, 580), (180, 604)], 8.4
for s, pts, r in ((1, *SABLE), (-1, *(SABLE if OTRA else ([(140, 538), (144, 556), (149, 575), (153, 592)], 5.6)))):
    eyeball(s)
    horn([head(h(x, y, 20 * s)) for x, y in pts], r / 100, IVORY, fang, .8, HL, 40, 20)
for L in PATAS:
    for (a, b, c, tip), r in L["t"]:
        d = unit(c - b)
        root, n = c - d * r * .1 + L["n"] * r * .25, L["n"]
        horn([root, mix(root, tip, .40) + n * r * .62, mix(root, tip, .78) + n * r * .45, tip], r * .66, CLAW, lambda u: (1 - u ** 1.6) ** .9, .8, unit(np.cross(d, n)))

# ---------------------------------------------------------------- cresta: de la frente al pincel de la cola
HC = np.array([head(h(x, y, 0)) for x, y in ((190, 446), (214, 430), (240, 416))])
CC, CS = spline(np.vstack([HC, SC[6::4], SC[-1:]]), 1400)
CT = unit(np.gradient(CC, axis=0))
j_ = np.argmin(((CC[:, None] - SC[None]) ** 2).sum(2), 1)
k_ = np.hanning(61) / np.hanning(61).sum()
suave = lambda A: np.stack([np.convolve(np.pad(a, 30, "edge"), k_, "valid") for a in A.T], 1)
CU = suave(np.where((CS < .5)[:, None], HU, SU[j_]))
CU = unit(CU - CT * (CU * CT).sum(1)[:, None])
CL = np.cross(CU, -CT)
CP = suave(np.where(CS < .5, .50, PHI[j_])[:, None])[:, 0]
CX_ = suave(np.interp(CS, [0, .3, .5, CS[-1]], [190, 222, 240, 0])[:, None])[:, 0]
CX_ = np.where(CS < .5, CX_, SX[j_])


def skin(c, d):
    """Distancia del eje a la piel en la dirección d (una fila por rayo)."""
    t = np.full(len(d), .85)
    for _ in range(40):
        p = c + d * t[:, None]
        t = t - np.clip(np.minimum(d_head(p), d_body(p)), -.05, .1) * .85
    return np.clip(t, .02, .95)


along = lambda x, A: np.stack([np.interp(x, CS, a) for a in A.T], -1)
s, filo, ultima = .02, [], None
while s < CS[-1] - .12:
    x0 = np.interp(s, CS, CX_)
    paso = np.interp(x0, [185, 260, 320, 600, 900, 1200, 1500, 1800], [.14, .24, .38, .46, .42, .36, .30, .22]) * rng.uniform(.78, 1.22)
    ancho, sesgo, mella = rng.uniform(.93, 1.05), rng.uniform(.12, .30), rng.normal(size=5) * .025
    nu, nw = 14, 25
    w = np.linspace(-1, 1, nw)
    rows = []
    for u in np.linspace(0, 1, nu):
        q = np.minimum(s + paso * ((1.28 + np.interp(w, np.linspace(-1, 1, 5), mella)) * u + sesgo * np.abs(w) ** 2 * u), CS[-1])   # la esquina de abajo, echada atrás
        c, U, L_ = along(q, CC), unit(along(q, CU)), unit(along(q, CL))
        ph = (w * np.interp(q, CS, CP) * (.86 + .18 * u) * ancho + .38 * (not OTRA) * step(x0, 300, 235))[:, None]   # en la cabeza, vencida hacia el lado de la cámara
        ray = U * np.cos(ph) + L_ * np.sin(ph)
        gr = np.interp(x0, [185, 300, 1400, 1800], [.8, 1, .8, .5])
        high = gr * (.018 + .045 * u + .016 * np.clip(1 - np.abs(w) * 5, 0, 1) + .026 * step(np.abs(w), .56, .50)) + rng.normal(size=nw) * .0008
        rows.append(c + ray * (skin(c, ray) + high)[:, None])
    top = np.array(rows)
    nr = unit(np.cross(np.gradient(top, axis=0), np.gradient(top, axis=1)))
    nr *= np.sign((nr * along(np.array([s]), CU)).sum(2).mean())
    u, ww = np.linspace(0, 1, nu)[:, None], np.abs(w)[None]
    canto = (np.maximum(step(u, .95, 1), step(ww, .94, 1) * .7) * rng.uniform(.2, 1, (nu, nw)))[..., None]
    raya = (1 - .75 * np.exp(-((ww - .55) / .05) ** 2))[..., None] * np.exp(rng.normal(size=(1, nw, 1)) * .22)      # junta entre las dos hileras y roce a lo largo
    c = mix(V(.020, .022, .027) * rng.uniform(.6, 1.35), V(.14, .095, .070), canto) * raya * np.exp(rng.normal(size=(nu, nw, 1)) * .18)
    lamina("placa", top, top - nr * .030 * gr, HORN, np.tile(c.reshape(-1, 3), (2, 1)))
    filo.append((x0, px(top[6, [0, -1]])[np.argmin(top[6, [0, -1], 1])].tolist()))
    # púas de la quilla, vencidas hacia la cola y montadas unas sobre otras, con vello rojo al pie
    if "puas" in POSE and x0 > 198:                                              # una por placa: triángulo ancho y plano, curvado hacia la cola
        N0, T0, L0 = (along(np.array([s + paso * .5]), A)[0] for A in (CU, CT, CL))
        T0, root = unit(T0), top[nu // 2 - 1, nw // 2]
        N0 = unit(N0 - T0 * (N0 @ T0))
        hgt = POSE["puas"] * rng.uniform(.88, 1.12) * np.interp(x0, [198, 240, 330, 600, 900, 1200, 1500, 1800], [.07, .13, .24, .30, .30, .24, .19, .11])
        pa, pb = (along(np.array([q]), CC)[0] + along(np.array([q]), CU)[0] * (hgt + .5) for q in (s, s + paso))
        hondo = min(1, np.linalg.norm(pb - pa) / paso)                           # donde el lomo se hunde las púas se juntan: más estrechas
        a_, b_ = px(np.stack([root, root + N0 * hgt]))
        if ultima is not None and np.linalg.norm(a_ - ultima) < .75 * np.linalg.norm(b_ - a_):      # donde el lomo viene de frente, las púas se taparían: se salta una placa
            s += paso
            continue
        ultima = a_
        horn([root - N0 * .06, root + N0 * hgt * .40 + T0 * hgt * .22, root + N0 * hgt * .76 + T0 * hgt * .62, root + N0 * hgt + T0 * hgt * 1.15], min(.36 * paso * hondo, .68 * hgt), SPIKE, lambda u: 1 - u, .16,
             L0, 24, 16, (V(.20, .008, .004), V(.62, .030, .008)))
    for du in () if x0 < 198 or GRIS or "puas" in POSE else range(rng.integers(0, 2), nu - 3, 3 if x0 < 1500 else 4):
        hgt = rng.uniform(.32, 1.02) * np.interp(x0, [198, 240, 330, 600, 720, 900, 1100, 1300, 1500, 1800], [.05, .09, .18, .21, .21, .18, .15, .13, .11, .09])
        lar, N0, T0 = hgt * rng.uniform(1.4, 2.6), nr[du, nw // 2], along(np.array([s + paso * du / nu]), CT)[0]
        root = top[du, nw // 2] - N0 * .02
        horn([root, root + N0 * hgt * .42 + T0 * lar * .25, root + N0 * hgt * .80 + T0 * lar * .60, root + N0 * hgt + T0 * lar], .12 * hgt + .010, SPIKE, lambda u: (1 - u) ** 1.2, .35,
             along(np.array([s]), CL)[0], 22, 12, (V(.20, .008, .004), V(.62, .030, .008)))
        fur(root + T0 * rng.uniform(0, .16, (70, 1)) + along(np.array([s]), CL)[0] * rng.normal(size=(70, 1)) * .018, np.tile(N0, (70, 1)), np.tile(T0 + N0 * .2, (70, 1)), np.full(70, .3 * hgt + .04),
            np.tile(V(.42, .022, .008), (70, 1)), .35, THICK * .7, 9, 6, .15, True, .0)
    s += paso
print("PLACAS", len(filo), flush=True)
# vello rojo entre las púas
k = rng.integers(np.searchsorted(CS, .5), len(CS) - 120, 2600 if FINE else 1000)
k = k[(CX_[k] < 1250) | (rng.random(len(k)) < .2)]
U = unit(CU[k] + CL[k] * rng.normal(size=(len(k), 1)) * .12)
hondo = .03 - .15 * (OTRA & (CX_[k] < 900))                                       # en la nuca, de frente, se ven sueltos: bajo la piel
fur(CC[k] + U * (skin(CC[k], U) + hondo)[:, None], U, CT[k], rng.uniform(.06, .18, len(k)) * np.where(hondo < 0, .2, 1), np.tile(V(.42, .020, .007), (len(k), 1)), .9, .0040, 12, all_sides=True)
# pincel negro erizado de la cola, con el vientre rojo
rng = np.random.default_rng(7)                               # semilla propia: la punta de la cola no cambia al tocar lo demás
n = 30000 if FINE else 9000
k = rng.integers(len(SC) - 11, len(SC), n)
D = unit(rng.normal(size=(n, 3)))
D = unit(D - ST[k] * (D * ST[k]).sum(1)[:, None])
e = (D * SU[k]).sum(1)
f_ = (k - len(SC) + 11) / 10
fur(SC[k] + D * SR[k][:, None] * .9, D, ST[k] + SU[k] * (.14 + .05 * e[:, None]), mix(.35, 1.45, f_ ** 1.5) * rng.uniform(.45, 1, n) * np.where(e < -.6, .6, 1),
    np.where((e < -.7)[:, None], V(.30, .022, .008), mix(BLACK * 1.8, V(.22, .185, .17), (rng.random((n, 1)) < .15) * 1.)), .07, .0110 if OTRA else .0085, 60, 8, .08, True, .22)

# ---------------------------------------------------------------- puntos para medir el parecido
F_ = np.array([f[1] for f in filo])
nuca = lambda x: (x, np.interp(x, F_[:, 0], F_[:, 1]))
P_ = {"ojo": px(head(EYE))[0], "comisura": px(surf(whole, *BOCA[-1]))[0], "raíz del sable": px(head(h(168, 543, 20)))[0], "codo": px(PATAS[0]["p"][1][0] + V(PATAS[0]["p"][1][1], 0, 0))[0],
      "rodilla": px(PATAS[2]["p"][0][0] - V(PATAS[2]["p"][0][1], 0, 0))[0], "corvejón": px(PATAS[2]["p"][2][0] + V(PATAS[2]["p"][2][1], 0, 0))[0],
      "borde de placas en la nuca": nuca(360), "borde de placas en el lomo": nuca(800), "borde de placas en la cola": nuca(1600)}
if OTRA:                                                                         # aquí, en píxeles de la imagen entera: sirven para elegir las ventanas al pintar
    P_ = {"nariz": head(NARIZ[1][0]), "ojo cercano": head(EYE), "ojo lejano": head(EYE * V(1, -1, 1)), "garganta": head(de_boca(.4, 0, -.12, .5)), "punta de la mandíbula": head(de_boca(1.1, 0, 0, 1)),
          "punta sable cercano": head(h(180, 604, 20)), "punta sable lejano": head(h(180, 604, 20) * V(1, -1, 1)), "cruz": SC[np.argmin(abs(SX - 555))], "cadera": SC[np.argmin(abs(SX - 1190))],
          "punta de la cola": SC[-1], **{f"pata {i}": L["p"][-1][0] for i, L in enumerate(PATAS)}}
    P_ = {k: (px(p)[0] - VISTA[:2]) * 2688 / VISTA[2] for k, p in P_.items()}
json.dump({k: [round(float(a), 1) for a in v] for k, v in P_.items()}, open(PUNTOS, "w"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- luz del atardecer, cámara y acabado
def light(p, energy, color, size, to):
    li = bpy.data.lights.new("l", "AREA")
    li.energy, li.color, li.size = energy, color, size
    o = bpy.data.objects.new("l", li)
    o.location, o.rotation_euler = p, (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    scene.collection.objects.link(o)


for li in POSE.get("luces", [
        ((-17, 13, -.5), 15000, (1., .46, .13), 2.5, (-6, 1, -3)),               # el sol, bajo, detrás y a la izquierda
        ((2, 14, .5), 5200, (1., .26, .06), 9., (1, 1, -3)),                     # cielo rojo: filo del lomo y púas
        ((0, 7, -6.5), 6000, (1., .22, .035), 9., (0, .8, -3.2)),                # suelo encendido por detrás: vientre y cola
        ((-7, -12, 7), 1300, (1., .53, .34), 7., (0, 0, -3))]):                  # cielo de este lado: el costado se lee
    light(*li)
ca = bpy.data.cameras.new("c")
cam = bpy.data.objects.new("c", ca)
scene.collection.objects.link(cam)
scene.camera, cam.location, cam.rotation_euler = cam, CAM, (math.radians(90), 0, 0)
ca.sensor_width, ca.lens = 36, 36 * DIST / VISTA[2]
ca.shift_x, ca.shift_y = (VISTA[0] + VISTA[2] / 2 - CX) / VISTA[2], -(VISTA[1] + VISTA[2] * 1536 / 2688 / 2 - CY) / VISTA[2]
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (.42, .14, .06, 1), POSE.get("ambiente", .16)
r = scene.render
r.engine, scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CYCLES", "CPU", SAMPLES, True
scene.cycles.max_bounces, scene.cycles.sample_clamp_indirect = 5, 4
r.resolution_x, r.resolution_y, r.resolution_percentage, r.threads_mode, r.threads = 2688, 1536, PCT, "FIXED", 6
scene.view_settings.view_transform = "Standard"
r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode, r.filepath = True, "PNG", "RGBA", MASK
bpy.ops.render.render(write_still=True)


def save(path, A):
    h_, w_ = A.shape[:2]
    im = bpy.data.images.new("s", w_, h_, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([A, np.ones((h_, w_))]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()


im = bpy.data.images.load(MASK)
im.colorspace_settings.name, im.alpha_mode = "Non-Color", "CHANNEL_PACKED"
w, hh = im.size
A = np.empty(w * hh * 4, np.float32)
im.pixels.foreach_get(A)
A = A.reshape(hh, w, 4)
y, x = np.mgrid[0:hh, 0:w] / V(hh, w)[:, None, None]                             # fondo liso oscuro, algo más claro al centro
glow = np.exp(-(((x - .45) / .5) ** 2 + ((y - .5) / .45) ** 2))[..., None]
fondo = mix(V(.085, .030, .022), V(.20, .070, .045), glow) + rng.normal(size=(hh, w, 1)) * .004
a = A[..., 3:]
save(OUT, np.clip(A[..., :3] * a + fondo * (1 - a), 0, 1))
save(MASK, np.repeat(a, 3, 2))
print("HECHO", OUT)
