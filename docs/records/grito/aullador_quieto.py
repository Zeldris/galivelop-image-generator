"""Maqueta del Aullador Rojo quieto, en la postura, el encuadre y la luz de su imagen del juego (banner de 1983x793).
blender -b -P aullador_quieto.py -- salida.png mascara.png puntos.json [muestras] [% de tamaño] [gris]
Todo se coloca con `at(x, y, fondo)`: píxel del banner y profundidad. 1 unidad = 100 píxeles del banner en el plano de la pata cercana.
Para otra postura se cambian ESPINAZO, PATAS y el marco de la cabeza (HO, HM): cabeza, orejas y dientes viven en coordenadas de la cabeza."""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
import openvdb
from mathutils import Vector
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MASK, PUNTOS = args[:3]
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


# ---------------------------------------------------------------- cabeza: 36 grados girada hacia la cámara
HO = at(232, 468, 75)
C_ = unit(CAM - HO)
R_ = unit(np.cross(V(0, 0, 1), C_))
U_ = np.cross(C_, R_)
GIRO, BAJA, LADEO = map(math.radians, (36, 31, 4))
f0, l0 = -math.cos(GIRO) * R_ + math.sin(GIRO) * C_, math.sin(GIRO) * R_ + math.cos(GIRO) * C_
HF = math.cos(BAJA) * f0 - math.sin(BAJA) * U_
HU = np.cross(HF, l0)
HL, HU = l0 * math.cos(LADEO) - HU * math.sin(LADEO), HU * math.cos(LADEO) + l0 * math.sin(LADEO)
HM = np.stack([HF, HL, HU])                                  # filas: hocico, izquierda del animal, coronilla
REST = HO.copy(), HM.copy()
to_head = lambda P: (P - HO) @ HM.T
head = lambda q: HO + np.asarray(q, float) @ HM


def h(x, y, lat):
    """Punto de la cabeza que en el banner cae en (x, y), a `lat` píxeles de su plano medio."""
    r = at(x, y, 0) - CAM
    r = CAM + r * ((lat / 100 + (HO - CAM) @ HL) / (r @ HL))
    return to_head(r)


def face(Q):
    """De la cabeza al píxel del banner, llevando el lado de allá al de acá: así se pinta la cara una vez y sale simétrica."""
    return px(REST[0] + np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]] @ REST[1])


# ---------------------------------------------------------------- espinazo: x, lomo y vientre en el banner, y borde bajo de las placas
ESPINAZO = np.array([(262, 404, 506, 428), (300, 394, 514, 419), (360, 383, 514, 411), (450, 376, 524, 401), (550, 368, 534, 390), (650, 354, 522, 374), (750, 347, 503, 363),
                     (850, 350, 493, 364), (950, 360, 494, 372), (1050, 372, 508, 384), (1150, 384, 520, 395), (1250, 401, 511, 410), (1350, 432, 533, 440), (1450, 469, 558, 482),
                     (1540, 497, 575, 509), (1620, 507, 581, 520), (1700, 507, 577, 520), (1760, 502, 565, 512), (1805, 498, 545, 507)], float)
EJE = lambda x: np.interp(x, [262, 420], [104, 85])                              # el cuello sale de detrás de la oreja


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


K = lambda x: (DIST + EJE(x)) / DIST / 100
SP, SS = spline([[*at(x, (a + b) / 2, EJE(x)), (b - a) / 2 * K(x) - .03, (e - a) * K(x)] for x, a, b, e in ESPINAZO], 120)
SC, SR, SH = SP[:, :3], SP[:, 3], SP[:, 4]
ST = unit(np.gradient(SC, axis=0))                                               # hacia la cola
SU = unit(V(0, 0, 1) - ST * ST[:, 2:])
SL = np.cross(SU, -ST)                                                           # izquierda del animal
SX = px(SC)[:, 0]                                                                # en qué x del banner cae cada tramo, en reposo

# (x, y, fondo, radio): las dos primeras, pegadas al cuerpo; dedos: nacimiento, nudillo, yema y punta de la garra, de detrás adelante
PATAS = [dict(j=[(555, 488, 24, 50), (568, 512, 8, 43), (556, 561, 4, 31), (534, 593, 4, 18)], k=.08, dedos=[
              ((520, 585, 26), (482, 585, 22), (463, 591, 18), (442, 613, 15), 8), ((528, 592, 8), (494, 592, 4), (473, 598, 0), (460, 615, -2), 11.5), ((540, 597, -10), (517, 597, -15), (504, 603, -18), (492, 617, -20), 11)]),
         dict(j=[(520, 480, 145, 45), (490, 524, 170, 33), (473, 549, 180, 20), (448, 560, 182, 12)], k=.16, dedos=[
              ((440, 551, 196), (408, 552, 200), (392, 556, 200), (366, 572, 195), 7), ((442, 558, 184), (415, 558, 182), (398, 563, 180), (377, 573, 178), 8.5), ((452, 563, 168), (427, 563, 166), (413, 567, 165), (402, 578, 162), 8)]),
         dict(j=[(1190, 485, 32, 62), (1188, 509, 18, 46), (1238, 531, 26, 22), (1212, 578, 30, 19)], k=.10, dedos=[
              ((1200, 580, 52), (1170, 580, 48), (1155, 585, 46), (1135, 602, 42), 7.5), ((1208, 585, 34), (1184, 585, 30), (1166, 591, 28), (1154, 607, 26), 10.5), ((1225, 589, 18), (1208, 589, 14), (1197, 594, 12), (1189, 605, 10), 10)]),
         dict(j=[(1095, 485, 130, 46), (1074, 517, 165, 31), (1046, 535, 190, 23), (1022, 552, 195, 14)], k=.14, dedos=[
              ((1020, 544, 210), (985, 546, 212), (966, 550, 210), (942, 566, 206), 7), ((1020, 551, 197), (990, 551, 195), (971, 557, 194), (953, 569, 192), 8.5), ((1030, 558, 182), (1006, 556, 179), (994, 561, 178), (981, 576, 176), 8)])]
for L in PATAS:
    L["p"] = [(at(*a[:3]), a[3] / 100) for a in L["j"]]
    L["t"] = [([at(*a) for a in t[:4]], t[4] / 100) for t in L["dedos"]]


# ---------------------------------------------------------------- distancias
def cone(P, a, b, ra, rb):
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)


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


BOCA = [(138, 545), (160, 544), (178, 540), (191, 533), (201, 527), (208, 526)]
PARPADO = [(173, 496), (182, 491), (187, 483), (194, 479), (203, 480), (209, 480)]
NARIZ = [(h(122, 528, 0), V(.10, .088, .085)), (h(116, 525, 0), V(.06, .075, .06))]
#       puntos de la cabeza (x, y, lateral, radio) en píxeles: pares que forman conos
CRANEO = [((236, 462, 0, 46), (205, 458, 0, 37)), ((205, 460, 0, 35), (170, 489, 0, 22)), ((170, 494, 0, 21), (128, 527, 0, 11.5)), ((178, 466, 0, 15), (122, 521, 0, 5))]
CARA = [((256, 492, 24, 31), (215, 502, 23, 23)), ((215, 503, 22, 21), (176, 520, 14, 15)), ((186, 472, 27, 7), (222, 468, 32, 11)),     # carrillo, pómulo, ceja
        ((178, 524, 16, 15), (140, 535, 10, 10)), ((262, 503, 12, 26), (205, 524, 8, 13)), ((205, 525, 7, 12), (172, 536, 4, 7))]         # belfos y quijada


def d_cara(P):
    Q = to_head(P)
    S = np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]]
    d = melt([cone(S, h(*a[:3]), h(*b[:3]), a[3] / 100, b[3] / 100) for a, b in CRANEO], .14)
    d = smin(d, melt([cone(S, h(*a[:3]), h(*b[:3]), a[3] / 100, b[3] / 100) for a, b in CARA], .08), .10)
    F = face(Q)
    d = d + .035 * np.exp(-(linea(F, BOCA) / 2.0) ** 2)                            # la boca cerrada: un surco
    d = d + .05 * np.exp(-(linea(F, [(176, 503), (158, 516)]) / 7) ** 2)          # delante del lagrimal, hundido
    n = np.minimum(ell(S, *NARIZ[0]), ell(S, *NARIZ[1]))
    d = smin(d, n, .02)
    d = -smin(-d, ell(S, NARIZ[1][0] + V(.045, .040, -.01), V(.030, .020, .016)), .01)
    return d


def surf(fn, x, y):
    """Dónde toca fn = 0 el rayo de la cámara que pasa por ese píxel del banner."""
    r = unit(at(x, y, 0) - CAM)
    t = DIST / 100 * .9
    for _ in range(90):
        t += float(fn((CAM + r * t)[None].repeat(2, 0))[0]) * .7
    return CAM + r * t


EYE_R = .12
EYE = surf(d_cara, 195, 486)
EYE = to_head(EYE + unit(EYE - CAM) * (EYE_R + .022))


def d_head(P):
    """La cara con la cuenca del ojo, rasgada, abierta entre los dos párpados."""
    d, Q = d_cara(P), to_head(P)
    S, u = np.c_[Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]], (face(Q) - (194, 485.5)) @ np.array([[.985, .17], [-.17, .985]])
    return -smin(-d, np.max([(np.hypot(u[:, 0] / 14.5, u[:, 1] / 6.6) - 1) * .06, (-4.4 - u[:, 1]) / 100, np.linalg.norm(S - EYE, axis=1) - .22], 0), .010)


def reach(P):
    c = (P.min(0) + P.max(0)) / 2
    return c, np.linalg.norm(P.max(0) - c) + .32


def d_body(P):
    d, (c, far) = np.full(len(P), 9.), reach(P)
    for i in range(0, len(SC) - 2, 2):
        if far < 1 and np.linalg.norm(SC[i] - c) - SR[i] - .2 > far:
            continue
        d = np.minimum(d, cone(P, SC[i], SC[i + 2], SR[i], SR[i + 2]))
    return d


def d_leg(P, L):
    d = melt([cone(P, a, b, r, q) for (a, r), (b, q) in zip(L["p"], L["p"][1:])], .09)
    t = [np.minimum(smin(cone(P, a, b, r * .95, r), cone(P, b, c, r, r * .92), .010), 9) for (a, b, c, _), r in L["t"]]
    return smin(d, melt(t, .012), .07)


def whole(P):
    c, far = reach(P)
    d = d_body(P)
    if np.linalg.norm(HO - c) < far + 1.4:
        d = smin(d, d_head(P), .10)
    for L in PATAS:
        if far < 1 and min(np.linalg.norm(p - c) for p in [q[0] for q in L["p"]] + [t[0][2] for t in L["t"]]) > far + .6:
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
            L.new(r.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = glow
    if bump:
        u = N.new("ShaderNodeBump")
        u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .01
        L.new(n.outputs["Fac"], u.inputs["Height"])
        L.new(u.outputs["Normal"], b.inputs["Normal"])
    return m


SKIN = material("piel", None, .6, .4, 60, spec=.3)
HORN = material("cuerno", None, .55, .6, 14, (1, 4, 4), spec=.16)
SPIKE = material("pua", (.50, .012, .005), .6, .2, 20, glow=.07, sss=.2, spec=.05)
IVORY = material("marfil", (.42, .36, .29), .38, .35, 18, (4, 4, .5), coat=.15, vary=.2)
CLAW = material("garra", (.012, .010, .010), .28, .3, 30, coat=.4)
HAIR = material("pelo", None, .55, spec=.14)
EYES = material("ojo", None, .08, coat=1.)
if not GRIS:
    nt = EYES.node_tree
    nt.links.new(nt.nodes["Attribute"].outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12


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


def horn(P, r0, m, shape=lambda u: (1 - u) ** .8, flat=1., side=None, n=26, w=14):
    """Colmillo, garra o púa por el camino P: grueso en la raíz, punta fina. `flat` lo aplana a lo largo de `side`."""
    P, _ = spline(P, n)
    T = unit(np.gradient(P, axis=0))
    s = unit(np.cross(T, side if side is not None else V(.3, .2, .93)))
    t = np.cross(T, s)
    a, R = np.arange(w) / w * 2 * np.pi, r0 * shape(np.linspace(0, 1, n)) + .0015
    v = (P[:, None] + R[:, None, None] * (s[:, None] * np.cos(a)[None, :, None] + t[:, None] * (flat * np.sin(a))[None, :, None])).reshape(-1, 3)
    f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(n - 1) for j in range(w)]
    return mesh("cuerno", v, f + [tuple(range(w))[::-1], tuple(range((n - 1) * w, n * w))], m)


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
          ([(222, 505), (250, 501), (292, 500)], 12, CREAM * 1.7, 1), ([(255, 490), (280, 492), (305, 497)], 7, CREAM * 1.7, 1), ([(278, 474), (302, 481)], 3.5, CREAM * 1.3, .9),
          ([(198, 498), (210, 494), (217, 487)], 3, CREAM, .75), ([(193, 469), (203, 468), (212, 474)], 4, CREAM, .6),
          ([(181, 477), (184, 466), (187, 458)], 1.6, BLACK, .9), ([(122, 517), (142, 499), (153, 485), (160, 467), (172, 450), (190, 435)], 1.8, BLACK, .8),
          ([(226, 513), (238, 512)], 1.3, BLACK, .7), ([(262, 434), (266, 455)], 5, BLACK, .6),
          (PARPADO, 3.0, BLACK, 1), ([(186, 495), (196, 497), (206, 491), (209, 481)], 2.0, BLACK, .9), (BOCA, 1.7, BLACK, 1)]
BIGOTES = np.array([(147, 528), (153, 525), (158, 523), (146, 534), (152, 532), (158, 530), (164, 528), (150, 538), (156, 537), (163, 535), (169, 532)], float)


def zones(P, N):
    n = len(P)
    Q = to_head(P)
    F = face(Q)
    wh = step(d_body(P) - d_head(P), -.06, .06)                                  # 1 en la cabeza
    i = np.concatenate([np.argmin(((p[:, None] - SC[None]) ** 2).sum(2), 1) for p in np.array_split(P, 60)])
    up, x = ((P - SC[i]) * SU[i]).sum(1) / SR[i], SX[i]                          # 1 en el lomo, -1 en el vientre
    wob = .10 * np.sin(x * .11 + P[:, 2] * 3) + .07 * np.sin(x * .31 + P[:, 2] * 7)
    c = mix(DEEP, RUST, step(up + wob, .95, .45)[:, None])
    veta = np.sin(x * .16 + up * 7 + 2 * np.sin(x * .037) + 1.5 * np.sin(up * 9 + x * .05))
    c = c * (mix(1, .85, step(up, -.1, .3)) * np.exp(.34 * veta))[:, None]       # mechones oscuros y claros, tumbados hacia atrás
    c = mix(c, RUST * V(1.15, .62, .30), step(up, -.40, -.8)[:, None])
    flank = step(np.abs(up + .17 + wob), .30, .08) * step(x, 660, 730) * step(x, 1060, 1000) * step(np.sin(x * .085 + up * 2), -.9, .3)
    neck = step(np.abs(up + .22 - (x - 300) * .0011 + wob), .26, .06) * step(x, 290, 305) * step(x, 420, 350)
    c = mix(c, CREAM * 1.45, np.maximum(flank * .85, neck * .95)[:, None] * (.75 + .25 * veta[:, None]))
    c = c * mix(1, .45, step(up, -.15, -.5) * step(x, 560, 420))[:, None] * mix(1, .55, step(x, 318, 296) * step(up, -.6, -.3))[:, None]   # sombra del cuello y de la quijada
    # cola: cada vez más parda y gris, con anillos claros y oscuros
    t = step(x, 1290, 1500)
    ring = .5 + .5 * np.sin((x - 1500 - up * 16) * 2 * np.pi / 62)
    c = mix(c, mix(V(.130, .062, .036), V(1.3, .74, .45), ((-.10 + 1.0 * ring + wob * 1.5) * step(up, .6, -.1)).clip(0, 1)[:, None]), (t * .88)[:, None])
    c = mix(c, BLACK * 1.5, (t * step(up, .25, .62) * .9)[:, None])
    c = mix(c, V(.34, .030, .012), (t * step(up, -.72, -.95) * .8)[:, None])
    c = mix(c, BLACK, (step(x, 1755, 1800) * step(up, -.7, .0))[:, None])
    ln = mix(mix(.24, .42, step(x, 380, 640)), .30, step(x, 1200, 1350))
    down = np.interp(x, [300, 450, 620, 760, 1000, 1180, 1400], [.15, .22, .55, .75, .62, .30, .16])
    go = ST[i] - SU[i] * down[:, None]
    bare = (np.arccos(np.clip(((P - SC[i]) * SU[i]).sum(1) / np.linalg.norm(P - SC[i], axis=1), -1, 1)) < PHI[i] * .88)
    c[bare], ln[bare] = BLACK, 0                                                 # bajo las placas no hay pelo
    # cabeza
    hc = mix(np.tile(RUST, (n, 1)), DEEP * 1.3, (step(F[:, 1], 470, 440) * .35)[:, None])
    hc = mix(hc, RUST * 1.15 + .03, (step(F[:, 1], 512, 524) * step(F[:, 0], 190, 230) * .6)[:, None])
    for pts, w, col, k in TRAZOS:
        hc = mix(hc, col, (step(linea(F, pts) + (wob * 8 if w > 3 else 0), w * 1.25, w * .45) * k)[:, None])
    hc = mix(hc, BLACK, step(np.min(np.linalg.norm(F[:, None] - BIGOTES[None], axis=2), 1), 1.7, .8)[:, None])
    nose = np.minimum(ell(Q, *NARIZ[0]), ell(Q, *NARIZ[1])) < .012
    hl = np.interp(F[:, 0], [125, 170, 215, 250, 290], [.020, .042, .085, .17, .38]) * mix(1, .35, step(np.linalg.norm(F - (194, 486), axis=1), 24, 12))
    hl[nose | (linea(F, BOCA) < 1.5) | (linea(F, PARPADO) < 3.2)] = 0
    crown = (np.abs(Q[:, 1]) < .085) & (F[:, 0] > 186) & (Q[:, 2] > .1)
    hc[crown], hl[crown] = BLACK, 0
    hd = unit(V(-1, 0, 0) + V(0, .25, 0) * np.sign(Q[:, 1:2]) + V(0, 0, .22) * step(F[:, 1], 500, 460)[:, None]) @ HM
    c, ln, go = mix(c, hc, wh[:, None]), mix(ln, hl, wh), mix(go, hd, wh[:, None])
    # patas
    rest = np.minimum(d_body(P), d_head(P))
    for L in PATAS:
        (a, ra), (b, _), (k, _), (g, _) = L["p"]
        w = step(rest - d_leg(P, L), -.03, .10)
        foot = np.min([cone(P, *t[:2], r, r) for t, r in L["t"]] + [cone(P, *t[1:3], r, r) for t, r in L["t"]], 0)
        bare = np.maximum(step(foot, .11, .02), step(cone(P, mix(k, g, .25), g, .1, .1), .16, .02) * .9)
        lc = mix(mix(RUST, V(.36, .17, .085), step(wob, -.1, .12)[:, None] * .6) * mix(.6, 1, step(P[:, 2], g[2] + .3, a[2]))[:, None], GREY, bare[:, None])
        down = unit(mix(np.tile(unit(b - a), (n, 1)), np.tile(unit(g - k), (n, 1)), step(cone(P, b, k, .2, .2), .25, .0)[:, None]) + ST[i] * .35)
        down = unit(mix(down, ST[i] * .85 + V(0, 0, -.5), step(np.linalg.norm(P - a, axis=1), ra * 1.3, ra * .8)[:, None]))   # el muslo, peinado hacia atrás
        c = c * (1 - .55 * np.exp(-((w - .30) / .22) ** 2) * step(P[:, 2], a[2] + .4, a[2]))[:, None]   # pliegue entre la pata y el cuerpo
        c, ln, go = mix(c, lc, w[:, None]), mix(ln, mix(.17, .095, bare) * mix(.5, 1, step(foot, .0, .05)), w), mix(go, down, w[:, None])
    return c, ln, unit(go)


# ángulo que cubren las placas desde la cima del lomo, para que su borde bajo caiga donde en el banner
ELEV = np.arctan2(-SC[:, 2], SC[:, 1] + DIST / 100)
PHI = np.arccos(np.clip(1 - SH / SR, -1, 1)) + ELEV * .5

# la cabeza se malla más fina que el resto
VOX = (.008, .016) if FINE else (.013, .026)
skins = []
for lo, hi, vox in ((at(95, 560, 0) * V(1, 0, 1) + V(0, -.4, 0), at(308, 385, 0) * V(1, 0, 1) + V(0, 1.9, 0), VOX[0]), (at(300, 625, 0) * V(1, 0, 1) + V(0, -.6, 0), at(1840, 330, 0) * V(1, 0, 1) + V(0, 2.9, 0), VOX[1])):
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    v, f = polygonize(whole, lo, hi, vox)
    o = mesh("piel", v, f, SKIN)
    N = np.empty(len(v) * 3)
    o.data.vertices.foreach_get("normal", N)
    N = N.reshape(-1, 3)
    if (whole(v[:3000] + N[:3000] * .01) - whole(v[:3000])).mean() < 0:
        o.data.flip_normals()
        N = -N
    corte = (v[:, 0] > hi[0] - 3 * vox) | (v[:, 0] < lo[0] + 3 * vox)           # las tapas del corte entre mallas no llevan pelo
    skins.append((v, N, vox, o, corte))
print("MALLA", [len(s[0]) for s in skins], flush=True)


# ---------------------------------------------------------------- pelo
def fur(P, N, D, LN, C, lift=.22, thick=.006, clump=18, pts=6, stray=.09, all_sides=False, cae=.06):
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
    shade = np.exp(rng.normal(size=(n, 1)) * .38) * np.exp(rng.normal(size=len(seeds)) * .42)[own][:, None]
    t.data.foreach_set("color", np.dstack([np.clip((C * shade)[:, None] * np.linspace(.22, 1.7, pts)[None, :, None], 0, 1), np.ones((n, pts))]).astype(np.float32).ravel())   # raíz oscura
    o.materials.append(HAIR)
    scene.collection.objects.link(bpy.data.objects.new("pelo", o))
    print("PELO", n, flush=True)


THICK = .0042 if FINE else .010
for (v, N, vox, o, corte), count, th in zip(skins, (150000, 620000) if FINE else (40000, 130000), (.5, 1)):
    if GRIS:
        break
    tint, flen, fdir = zones(v, N)
    a_ = o.data.attributes.new("tinte", "FLOAT_COLOR", "POINT")
    a_.data.foreach_set("color", np.c_[tint * step(flen, .09, .0).clip(.45)[:, None], np.ones(len(v))].astype(np.float32).ravel())
    w_ = np.where((flen > .008) & ~corte, np.clip(.10 / np.maximum(flen, .02), .8, 2.6), 0) * ((N * unit(CAM - v)).sum(1) > -.35)
    pick = rng.choice(len(v), count, p=w_ / w_.sum())
    jit = rng.normal(size=(len(pick), 3)) * vox * .6
    jit -= N[pick] * ((jit * N[pick]).sum(1)[:, None] + .004)
    fur(v[pick] + jit, N[pick], fdir[pick], flen[pick], tint[pick], thick=THICK * th)


# ---------------------------------------------------------------- orejas: borde izquierdo y derecho medidos en el banner; la cercana abierta hacia aquí
def ear(izq, der, raiz, lat, bowl, abierta):
    nv, nw = 60, 41
    A, B = (spline([[*p, 0] for p in e], nv)[0][:, :2] for e in (izq, der))
    v, w = np.linspace(0, 1, nv)[:, None], np.linspace(-1, 1, nw)[None]
    X = np.array([[head(h(*mix(A[i], B[i], .5 + .5 * math.sin(s * math.pi / 2 * .98)), mix(raiz, lat, min(i / nv * 2, 1)))) for s in w[0]] for i in range(nv)])
    wide = np.linalg.norm(A - B, axis=1)[:, None] / 100
    X = X - C_ * (bowl * step(v, -.15, .35) * (1 - w ** 2) * wide)[..., None]
    nrm = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)))
    nrm *= np.sign((nrm * C_).sum(2).mean())
    low = X - nrm * .018
    ax = head(h(*A[-1], lat)) - head(h(*mix(A[0], B[0], .5), raiz))
    vv, ww = np.broadcast_to(v, (nv, nw)).ravel(), np.broadcast_to(w, (nv, nw)).ravel()
    if abierta:
        c = mix(V(.022, .008, .005), V(.20, .050, .018), step(vv, .15, .7)[:, None])
        c = mix(c, CREAM * .95, (step(np.abs(ww + .52), .34, .10) * step(vv, .70, .45) * .8)[:, None])
        c = mix(c, CREAM * .45, (step(np.abs(ww - .55), .30, .08) * step(vv, .45, .2) * .7)[:, None])
        c = mix(c, BLACK, (step(np.abs(ww), .93, .99) * step(vv, .5, .75) + step(vv, .84, .93)).clip(0, 1)[:, None])
        ln = mix(.20, .05, step(vv, .45, .8)) * step(np.abs(ww), .20, .45) + .012
        go = unit(ax) + R_ * (step(ww, .1, -.3) * 1.3 - step(ww, .2, .5) * .5)[:, None]
        pie = step(vv, .22, .08)[:, None]                                         # la raíz se pierde en el pelo de la cabeza
        c, ln, go = mix(c, DEEP, pie), np.maximum(ln, pie[:, 0] * .12), go
    else:
        c = mix(V(.20, .050, .017), V(.030, .014, .011), step(vv, .35, .95)[:, None])
        ln, go = mix(.075, .022, step(vv, 0, .4)), np.tile(unit(ax), (nv * nw, 1))
    lamina("oreja", X, low, SKIN, np.vstack([c * .7, c * .6]))
    k = rng.integers(0, nv * nw, 26000 if FINE else 9000)
    fur(X.reshape(-1, 3)[k] + rng.normal(size=(len(k), 3)) * .005, nrm.reshape(-1, 3)[k], go[k], ln[k], c[k], .25, THICK * .4, 30)
    # flecos claros del borde, que a contraluz se encienden
    k = rng.integers(0, int(nv * .8), 1500)
    fur(X[k, 0], np.tile(-R_, (1500, 1)), np.tile(unit(ax), (1500, 1)), np.full(1500, .05), np.tile(CREAM, (1500, 1)), .4, THICK * .4, 20)


ear([(246, 456), (236, 438), (235, 417), (246, 394), (260, 368), (279, 344)], [(294, 458), (301, 440), (299, 419), (295, 395), (287, 365), (281, 343)], 104, 84, .30, True)
ear([(178, 430), (182, 402), (186, 372), (185, 345), (181, 312)], [(236, 415), (231, 390), (219, 364), (203, 340), (182, 312)], -30, -42, -.22, False)


# ---------------------------------------------------------------- ojos, sables y garras
def eyeball(s):
    c, n = head(EYE * V(1, s, 1)), 90
    g = unit(unit(CAM - c) + (V(.35, 0, 0) @ HM)) if s > 0 else unit(V(.6, -1, 0) @ HM)
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, n), indexing="ij")
    D = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    u = unit(HU - g * (HU @ g))
    q, lx, ly = np.degrees(np.arccos(np.clip(D @ g, -1, 1))), D @ np.cross(g, u), D @ u
    col = mix(V(.85, .16, .010), V(.36, .04, .003), step(q, 14, 36)[:, None])
    col = mix(col, V(.012, .006, .004), step(q, 36, 42)[:, None])
    col = mix(col, V(.002, .002, .002), ((lx / .15) ** 2 + (ly / .36) ** 2 < 1)[:, None] * 1.)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    mesh("ojo", c + D * EYE_R, f, EYES, col)


trufa = lambda P: np.maximum(d_cara(P), np.minimum(*(ell(to_head(P), *n) for n in NARIZ)) - .010) - .004
p_ = head(NARIZ[0][0])
mesh("nariz", *polygonize(trufa, p_ - .2, p_ + .2, .007, 12), material("nariz", (.016, .013, .013), .42, .6, 90, coat=.25))
fang = lambda u: (1 - u ** 1.7) ** .9
for s, pts, r in ((1, [(165, 534), (170, 557), (175, 580), (179, 603)], 7.6), (-1, [(140, 538), (144, 556), (149, 575), (153, 592)], 5.6)):
    eyeball(s)
    horn([head(h(x, y, 20 * s)) for x, y in pts], r / 100, IVORY, fang, .8, HL, 40, 20)
for L in PATAS:
    for (a, b, c, tip), r in L["t"]:
        d = unit(c - b)
        root = c - d * r * .1 + V(0, 0, r * .25)
        horn([root, mix(root, tip, .40) + V(0, 0, r * .62), mix(root, tip, .78) + V(0, 0, r * .45), tip], r * .74, CLAW, lambda u: (1 - u ** 1.6) ** .9, .8, unit(np.cross(d, V(0, 0, 1))))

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
CP = suave(np.where(CS < .5, .42, PHI[j_])[:, None])[:, 0]
CX_ = px(CC)[:, 0]


def skin(c, d):
    """Distancia del eje a la piel en la dirección d (una fila por rayo)."""
    t = np.full(len(d), .85)
    for _ in range(40):
        p = c + d * t[:, None]
        t = t - np.clip(np.minimum(d_head(p), d_body(p)), -.05, .1) * .85
    return np.clip(t, .02, .95)


along = lambda x, A: np.stack([np.interp(x, CS, a) for a in A.T], -1)
s, filo = .02, []
while s < CS[-1] - .12:
    x0 = np.interp(s, CS, CX_)
    paso = np.interp(x0, [185, 260, 320, 600, 900, 1200, 1500, 1800], [.16, .30, .44, .50, .46, .40, .36, .22])
    nu, nw = 14, 25
    w = np.linspace(-1, 1, nw)
    rows = []
    for u in np.linspace(0, 1, nu):
        q = np.minimum(s + paso * (1.28 * u + .20 * np.abs(w) ** 2 * u), CS[-1])   # la esquina de abajo, echada atrás
        c, U, L_ = along(q, CC), unit(along(q, CU)), unit(along(q, CL))
        ph = (w * np.interp(q, CS, CP) * (.84 + .22 * u))[:, None]
        ray = U * np.cos(ph) + L_ * np.sin(ph)
        gr = np.interp(x0, [185, 300, 1400, 1800], [.5, 1, .8, .5])
        high = gr * (.018 + .045 * u + .018 * np.clip(1 - np.abs(w) * 5, 0, 1)) + rng.normal(size=nw) * .0008
        rows.append(c + ray * (skin(c, ray) + high)[:, None])
    top = np.array(rows)
    nr = unit(np.cross(np.gradient(top, axis=0), np.gradient(top, axis=1)))
    nr *= np.sign((nr * along(np.array([s]), CU)).sum(2).mean())
    u, ww = np.linspace(0, 1, nu)[:, None], np.abs(w)[None]
    canto = np.maximum(step(u, .94, 1), step(ww, .93, 1) * .6)[..., None]
    c = mix(V(.026, .028, .032) * rng.uniform(.75, 1.3), V(.105, .070, .052), canto) * np.exp(rng.normal(size=(nu, nw, 1)) * .18)
    lamina("placa", top, top - nr * .030 * gr, HORN, np.tile(c.reshape(-1, 3), (2, 1)))
    filo.append((x0, px(top[6, [0, -1]])[np.argmin(top[6, [0, -1], 1])].tolist()))
    # la púa nace de la quilla de su placa y se vence hacia la cola; detrás, otra menor
    for alto, du in ((1., 7), (rng.uniform(.2, .6), rng.integers(9, 13))):
        if x0 < 225 or GRIS:
            break
        g_ = alto * rng.uniform(.65, 1.15)
        hgt = g_ * np.interp(x0, [225, 330, 600, 720, 900, 1100, 1300, 1500, 1800], [.18, .23, .25, .26, .21, .14, .11, .09, .09])
        lar = g_ * np.interp(x0, [225, 330, 720, 1100, 1400, 1800], [.25, .42, .55, .55, .42, .26])
        root, N0, T0 = top[du, nw // 2] - nr[du, nw // 2] * .02, nr[du, nw // 2], along(np.array([s + paso]), CT)[0]
        horn([root, root + N0 * hgt * .42 + T0 * lar * .22, root + N0 * hgt * .82 + T0 * lar * .58, root + N0 * hgt + T0 * lar], .085 * gr * (.6 + .4 * alto), SPIKE,
             lambda u: .25 * np.exp(-u * 8) + .75 * (1 - u) ** 1.2, .35, along(np.array([s]), CL)[0], 22, 12)
    s += paso
print("PLACAS", len(filo), flush=True)
# vello rojo entre las púas
k = rng.integers(np.searchsorted(CS, .5), len(CS) - 120, 3000 if FINE else 1200)
U = unit(CU[k] + CL[k] * rng.normal(size=(len(k), 1)) * .12)
fur(CC[k] + U * (skin(CC[k], U) + .03)[:, None], U, CT[k], rng.uniform(.06, .18, len(k)), np.tile(V(.62, .035, .010), (len(k), 1)), .9, .0045, 12, all_sides=True)
# pincel negro erizado de la cola, con el vientre rojo
n = 14000 if FINE else 7000
k = rng.integers(len(SC) - 11, len(SC), n)
D = unit(rng.normal(size=(n, 3)))
D = unit(D - ST[k] * (D * ST[k]).sum(1)[:, None])
e = (D * SU[k]).sum(1)
f_ = (k - len(SC) + 11) / 10
fur(SC[k] + D * SR[k][:, None] * .9, D, ST[k] + SU[k] * (.10 + .05 * e[:, None]), mix(.35, 1.45, f_ ** 1.5) * rng.uniform(.45, 1, n) * np.where(e < -.6, .6, 1),
    np.where((e < -.7)[:, None], V(.30, .022, .008), mix(BLACK * 1.8, V(.22, .185, .17), (rng.random((n, 1)) < .4) * 1.)), .07, .0075, 24, 8, .10, True, .20)

# ---------------------------------------------------------------- puntos para medir el parecido
F_ = np.array([f[1] for f in filo])
nuca = lambda x: (x, np.interp(x, F_[:, 0], F_[:, 1]))
P_ = {"ojo": px(head(EYE))[0], "comisura": px(surf(whole, *BOCA[-1]))[0], "raíz del sable": px(head(h(168, 543, 20)))[0], "codo": px(PATAS[0]["p"][1][0] + V(PATAS[0]["p"][1][1], 0, 0))[0],
      "rodilla": px(PATAS[2]["p"][0][0] - V(PATAS[2]["p"][0][1], 0, 0))[0], "corvejón": px(PATAS[2]["p"][2][0] + V(PATAS[2]["p"][2][1], 0, 0))[0],
      "borde de placas en la nuca": nuca(360), "borde de placas en el lomo": nuca(800), "borde de placas en la cola": nuca(1600)}
json.dump({k: [round(float(a), 1) for a in v] for k, v in P_.items()}, open(PUNTOS, "w"), ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- luz del atardecer, cámara y acabado
def light(p, energy, color, size, to):
    li = bpy.data.lights.new("l", "AREA")
    li.energy, li.color, li.size = energy, color, size
    o = bpy.data.objects.new("l", li)
    o.location, o.rotation_euler = p, (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    scene.collection.objects.link(o)


light((-17, 13, -.5), 15000, (1., .46, .13), 2.5, (-6, 1, -3))                     # el sol, bajo, detrás y a la izquierda
light((2, 14, .5), 5200, (1., .26, .06), 9., (1, 1, -3))                        # cielo rojo: filo del lomo y púas
light((0, 7, -6.5), 6000, (1., .22, .035), 9., (0, .8, -3.2))                     # suelo encendido por detrás: vientre y cola
light((-7, -12, 7), 1300, (1., .53, .34), 7., (0, 0, -3))                        # cielo de este lado: el costado se lee
ca = bpy.data.cameras.new("c")
cam = bpy.data.objects.new("c", ca)
scene.collection.objects.link(cam)
scene.camera, cam.location, cam.rotation_euler = cam, CAM, (math.radians(90), 0, 0)
ca.sensor_width, ca.lens = 36, 36 * DIST / VISTA[2]
ca.shift_x, ca.shift_y = (VISTA[0] + VISTA[2] / 2 - CX) / VISTA[2], -(VISTA[1] + VISTA[2] * 1536 / 2688 / 2 - CY) / VISTA[2]
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (.42, .14, .06, 1), .16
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
