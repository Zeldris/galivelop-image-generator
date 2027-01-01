"""Maqueta del Aullador Rojo en pleno salto hacia la cámara (ficha docs/metodo/fichas/aullador-salto-2.json): base de la pasada img2img.
blender -b -P aullador.py -- salida.png mascara.png [muestras] [% de tamaño: 25 para un borrador]
Unidad: el largo de la cabeza. Cámara en el origen mirando a +y; x a la derecha, z arriba. El cuerpo es una sola superficie (distancias
fundidas y malladas con OpenVDB); el pelo, hebras con dirección; placas, púas, garras y dientes, mallas asentadas en esa superficie."""
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
import openvdb
from mathutils import Vector
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MASK = args[:2]
SAMPLES, PCT = (int(args[2]) if len(args) > 2 else 24), (int(args[3]) if len(args) > 3 else 100)
FINE = PCT > 50
VOX = .010 if FINE else .014
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
V = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x) - a) / (b - a), 0, 1))
mix = lambda a, b, t: a * (1 - t) + b * t

# ---------------------------------------------------------------- postura: cabeza, espinazo y patas
yaw, pitch, roll = math.radians(25), math.radians(4), math.radians(-7)
HF = V(-math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))
HL = unit(np.cross(V(0, 0, 1), HF))
HU = np.cross(HF, HL)
HL, HU = HL * math.cos(roll) + HU * math.sin(roll), HU * math.cos(roll) - HL * math.sin(roll)
HM, HO = np.stack([HF, HL, HU]), V(-.56, 3.08, .02)         # filas: hocico, izquierda del animal, coronilla
LONG, HS = 1.36, .90                                         # el hocico, estirado desde el lagrimal; y la cabeza entera, a escala


def to_head(P):
    Q = (P - HO) @ HM.T / HS
    return np.c_[np.where(Q[:, 0] > .15, .15 + (Q[:, 0] - .15) / LONG, Q[:, 0]), Q[:, 1:]]


def head(x, y, z):
    return HO + HS * V(x if x < .15 else .15 + (x - .15) * LONG, y, z) @ HM
JAW, GAPE = V(-.13, 0, -.13), math.radians(45)               # la mandíbula gira en su articulación
cg, sg = math.cos(GAPE), math.sin(GAPE)


def jaw(p):
    """De la boca cerrada a la abierta, en coordenadas de la cabeza."""
    x, y, z = np.asarray(p, float) - JAW
    return JAW + V(x * cg + z * sg, y, -x * sg + z * cg)


def unjaw(Q):
    Q = Q - JAW
    return np.stack([Q[:, 0] * cg - Q[:, 2] * sg, Q[:, 1], Q[:, 0] * sg + Q[:, 2] * cg], 1) + JAW


#        punto                radio  cuánto se vuelca el lomo hacia la cámara
ROUTE = [(head(-.20, 0, -.02), .24, 0), (head(-.52, 0, -.10), .24, .1), (V(-.12, 3.98, .06), .315, .3), (V(.40, 4.75, .32), .285, .5), (V(.98, 5.58, .60), .27, .6),
         (V(1.62, 6.45, .71), .29, .6), (V(2.28, 7.15, .70), .245, .5), (V(2.96, 7.75, .76), .205, .45), (V(3.50, 8.28, 1.04), .16, .4), (V(3.70, 8.72, 1.50), .045, .4)]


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


SP, SS = spline([[*p, r, k] for p, r, k in ROUTE], 90)
SC, SR, SK = SP[:, :3], SP[:, 3], SP[:, 4]
ST = unit(np.gradient(SC, axis=0))                                               # hacia la cola
SU = np.outer(1 - SK, V(0, 0, 1)) + np.outer(SK, V(-.1, -.95, .45))
SU[:9] = mix(HU, SU[:9], np.linspace(0, 1, 9)[:, None])
SU = unit(SU - ST * (SU * ST).sum(1)[:, None])
SL = np.cross(SU, -ST)                                                           # izquierda del animal
HIP = int(np.argmin(np.linalg.norm(SC - ROUTE[5][0], axis=1)))

# articulaciones: hombro, codo, muñeca, nudillos | cadera, rodilla, corvejón, nudillos; y el dorso de la mano
LEGS = [dict(front=True, j=[V(.16, 3.82, -.06), V(.44, 3.52, -.32), V(.38, 3.04, -.42), V(.34, 2.78, -.45)], up=V(.10, -.45, .88)),
        dict(front=True, j=[V(-.42, 3.92, -.08), V(-.82, 3.64, -.29), V(-1.01, 3.20, -.40), V(-1.04, 2.95, -.43)], up=V(-.12, -.45, .88)),
        dict(front=False, j=[V(1.79, 6.29, .51), V(2.09, 6.35, .08), V(2.57, 6.79, -.07), V(2.87, 7.13, -.21)], up=V(.45, -.55, .55)),
        dict(front=False, j=[V(1.37, 6.65, .49), V(1.43, 6.79, .0), V(1.77, 7.32, -.23), V(2.01, 7.75, -.37)], up=V(.45, -.55, .55))]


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
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k * .25


def melt(ds, k):
    d = ds[0]
    for e in ds[1:]:
        d = smin(d, e, k)
    return d


def d_cavity(Q):
    """Hueco de la boca, de la garganta hacia delante, entre los dos maxilares."""
    a = GAPE * .5
    return np.minimum(cone(Q, V(-.14, 0, -.20), JAW + V(math.cos(a) * .40, 0, -math.sin(a) * .40), .075, .155),
                      ell(Q, V(.20, 0, -.125), V(.24, .052, .045)))


def d_eye(Q, grow=0.):
    s = np.where(Q[:, 1] >= 0, 1., -1.)
    R = Q * np.stack([np.ones_like(s), s, np.ones_like(s)], 1)
    f = unit(V(.80, -.50, -.26))                                                 # el lagrimal cae hacia la nariz
    n = unit(V(.62, .74, .24) - f * (V(.62, .74, .24) @ f))
    return ell(R, EYE + n * .030, V(.060, .055, .023) + grow, np.stack([f, n, np.cross(f, n)]))


EYE = V(.135, .110, .060)


def d_head(P):
    Q = to_head(P)
    S = np.stack([Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]], 1)
    d = melt([ell(Q, V(-.16, 0, .035), V(.29, .205, .170)), ell(S, V(-.15, .120, -.060), V(.21, .095, .110)), cone(Q, V(.02, 0, .025), V(.46, 0, -.040), .135, .050),
              cone(Q, V(.06, 0, .090), V(.46, 0, -.004), .07, .034)], .09)
    d = smin(d, ell(S, V(.42, .038, -.066), V(.10, .040, .040)), .04)            # belfos
    d = smin(d, ell(S, V(.120, .090, .100), V(.100, .045, .028)), .05)           # arco de la ceja
    d = smin(d, ell(S, V(.11, .122, -.01), V(.11, .040, .032)), .05)              # pómulo
    J = unjaw(Q)
    K = np.stack([J[:, 0], np.abs(J[:, 1]), J[:, 2]], 1)
    low = melt([cone(K, V(-.13, .120, -.17), V(.20, .062, -.185), .066, .043), cone(K, V(.20, .062, -.185), V(.455, .026, -.165), .043, .034),
                cone(J, V(-.05, 0, -.215), V(.40, 0, -.195), .066, .024)], .05)
    d = smin(d, low, .05)
    d = smin(d, cone(S, V(-.16, .140, -.13), V(-.04, .130, -.23), .080, .058), .07)  # músculo del carrillo, da continuidad a la comisura
    d = -smin(-d, d_cavity(Q), .025)
    d = -smin(-d, d_eye(Q), .012)
    nose = ell(Q, V(.515, 0, -.018), V(.044, .052, .038))
    d = smin(d, nose, .014)
    return -smin(-d, ell(S, V(.553, .028, -.022), V(.018, .013, .010)), .006) * HS


def reach(P):
    """Centro y radio de un bloque de puntos: lo que queda lejos de él no se calcula."""
    c = (P.min(0) + P.max(0)) / 2
    return c, np.linalg.norm(P.max(0) - c) + .32


def d_body(P):
    """Tubo de la nuca a la cola, con la masa del pecho."""
    d, (c, far) = np.full(len(P), 9.), reach(P)
    for i in range(0, len(SC) - 2, 2):
        j = min(i + 2, len(SC) - 1)
        if far < 1 and np.linalg.norm(SC[i] - c) - SR[i] - .12 > far:
            continue
        d = smin(d, cone(P, SC[i], SC[j], SR[i], SR[j]), .03)
    return smin(d, ell(P, V(-.08, 3.86, .0), V(.32, .38, .31)), .15)


def d_leg(P, L):
    a, b, c, e = L["j"]
    if L["front"]:
        return melt([cone(P, a, b, .215, .150), cone(P, b, c, .150, .122), cone(P, c, e, .122, .115)], .09)
    return melt([cone(P, a, b, .31, .20), cone(P, b, c, .175, .088), cone(P, c, e, .088, .095)], .09)


def paw_frame(L):
    d = unit(L["j"][3] - L["j"][2])
    n = unit(L["up"] - d * (L["up"] @ d))
    return d, n, np.cross(n, d)


def toes(L):
    """Cuatro dedos abiertos: nudillo alto, yema y dirección de la garra; y el espolón."""
    d, n, s = paw_frame(L)
    k, c = (1., L["j"][3]) if L["front"] else (1.08, L["j"][3])
    o = []
    for x, a, ln in ((-1.5, -28, .86), (-.5, -9, 1.), (.5, 9, 1.), (1.5, 28, .86)):
        a = math.radians(a * (1. if L["front"] else .7))
        v = d * math.cos(a) + s * math.sin(a)
        p0 = c + s * x * .064 * k
        p1 = p0 + (v * .105 * ln + n * .038) * k
        p2 = p1 + (v * .095 * ln - n * .055) * k
        o.append((p0, p1, p2, v, .058 * k))
    return o


def d_paw(P, L):
    d, n, s = paw_frame(L)
    c = L["j"][3]
    o = [ell(P, c - d * .02, V(.15, .135, .082), np.stack([d, s, n]))]
    for p0, p1, p2, v, r in toes(L):
        fold = .0035 * np.sin((P - p0) @ v * 120) * step((P - p0) @ n, -.02, .03)    # escamas cruzadas del dorso
        o.append(np.minimum(smin(cone(P, p0, p1, r, r * 1.06), cone(P, p1, p2, r * .94, r * .84), .02) + fold, ell(P, p2 - n * .012, V(1, 1, 1) * r)))
    d_ = melt(o[1:], .012)
    return smin(o[0], d_, .035)


def whole(P):
    c, far = reach(P)
    d = d_body(P)
    if far > 1 or np.linalg.norm(HO - c) < far + 1.:
        d = smin(d_head(P), d, .12)
    for L in LEGS:
        if far < 1 and min(np.linalg.norm(p - c) for p in L["j"]) > far + .55:
            continue
        d = smin(d, smin(d_leg(P, L), d_paw(P, L), .09), .11 if L["front"] else .13)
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
    return p * vox + lo, [tuple(map(int, f)) for f in np.vstack([t, t])[:len(t)]] + [tuple(map(int, f)) for f in q]


# ---------------------------------------------------------------- materiales y mallas
def material(name, color=None, rough=.6, bump=0., scale=30., stretch=(1, 1, 1), glow=0., coat=0., vary=.35, sss=0.):
    """Sin color, lo toma del atributo `tinte` (piel y pelo)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value, b.inputs["Subsurface Weight"].default_value = rough, coat, sss
    b.inputs["Specular IOR Level"].default_value = {"pelo": .12, "pua": .18, "cuerno": .35}.get(name, .5)
    b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value = (1, .3, .2), .03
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
        u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .02
        L.new(n.outputs["Fac"], u.inputs["Height"])
        L.new(u.outputs["Normal"], b.inputs["Normal"])
    return m


SKIN = material("piel", None, .62, .5, 60)
HORN = material("cuerno", (.020, .018, .020), .36, .35, 34, coat=.25)
SPIKE = material("pua", (.17, .009, .005), .5, .3, 20, glow=.02, sss=.3)
IVORY = material("marfil", (.62, .47, .27), .30, .25, 18, (1, 1, .25), coat=.3, vary=.18, sss=.15)
CLAW = material("garra", (.012, .010, .010), .28, .3, 30, coat=.4)
TONGUE = material("lengua", (.42, .065, .055), .32, .5, 70, coat=.5, sss=.2)
HAIR = material("pelo", None, .55)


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


# ---------------------------------------------------------------- piel: malla y color por zonas
RUST, DEEP, CREAM, GREY, BLACK = V(.36, .088, .026), V(.17, .036, .014), V(.92, .74, .55), V(.120, .096, .086), V(.014, .011, .010)
WET, THROAT = V(.30, .035, .030), V(.030, .004, .004)


def zones(P, N):
    """Color, largo del pelo y dirección del pelo en cada punto de la piel."""
    n = len(P)
    Q, J = to_head(P), None
    J = unjaw(Q)
    wh = step(d_body(P) - d_head(P), -.10, .10)                                  # 1 en la cabeza
    i = np.concatenate([np.argmin(((p[:, None] - SC[None]) ** 2).sum(2), 1) for p in np.array_split(P, 40)])
    up = ((P - SC[i]) * SU[i]).sum(1) / SR[i]                                    # 1 en el lomo, -1 en el vientre
    far = SS[i]
    side = np.abs(((P - SC[i]) * SL[i]).sum(1))
    wob = .16 * np.sin(far * 9 + P[:, 2] * 5) + .10 * np.sin(far * 23 + P[:, 0] * 11)
    c = mix(DEEP, RUST, step(up + wob, 1.0, .25)[:, None])
    c = mix(c, CREAM, (step(up + wob * 1.5, -.35, -.80) * .85)[:, None])
    c = mix(c, CREAM, (step(far, 2.0, 1.2) * step(up, .05, -.45) * .9)[:, None])                      # garganta y pecho
    c = mix(c, CREAM, (.92 * step(np.abs(up - .05 + wob), .26, .06) * step(far, .9, 1.6))[:, None])   # vetas claras del costado
    c = mix(c, BLACK, (step(far, SS[-1] - 1.9, SS[-1] - .8) * .97)[:, None])
    ln, go = mix(.125, .18, step(far, SS[HIP], SS[HIP] + 1)), ST[i].copy()
    bald = (side < mix(.195, .075, step(far, .55 * SS[-1], SS[-1]))) & (up > .2)  # bajo las placas no hay pelo
    c[bald] = BLACK
    # cabeza
    hc = np.tile(RUST, (n, 1))
    hc = mix(hc, CREAM, (step(Q[:, 2], .025, -.020) * step(np.abs(Q[:, 1]), .025, .055) * .95)[:, None])            # bigotera y carrillos claros
    hc = mix(hc, DEEP, (step(np.abs(Q[:, 1]), .05, .0) * step(Q[:, 0], .42, .1) * .7)[:, None])
    hc = mix(hc, CREAM, (step(J[:, 2], -.16, -.20) * step(Q[:, 2], -.14, -.2))[:, None])                             # barbilla y garganta
    e = d_eye(Q)
    hc = mix(hc, CREAM, (step(np.abs(e - .055), .03, .0) * step(Q[:, 2], .05, .12) * .5)[:, None])
    tear = cone(np.stack([Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]], 1), V(.17, .115, .05), V(.33, .085, -.03), .018, .008)
    hc = mix(hc, BLACK, np.maximum(step(e, .026, .008), step(tear, .018, .0) * .8)[:, None])
    hl = mix(.022, .17, step(np.where(Q[:, 2] < -.13, np.maximum(Q[:, 0], J[:, 0]), Q[:, 0]), .20, -.30)) * mix(1, .35, step(e, .07, .02))
    out = np.stack([np.zeros(n), np.sign(Q[:, 1]), np.zeros(n)], 1)
    hd = unit(V(-1, 0, 0) + out * .35 * step(Q[:, 0], .1, -.1)[:, None] + np.where(Q[:, 2] < -.1, 1, 0)[:, None] * V(0, 0, -.35)) @ HM
    # boca: encías, paladar y garganta; labio negro en el borde; nariz
    cav = d_cavity(Q)
    upin = (Q[:, 2] < -.088) & (Q[:, 0] > -.02) & (np.abs(Q[:, 1]) < .088) & ((N @ HU) < -.35) & (J[:, 2] > -.10)
    lowin = (J[:, 2] > -.158) & (J[:, 0] > -.05) & (Q[:, 2] < -.12) & (np.abs(J[:, 1]) < .105)
    mouth = (wh > .5) & ((cav < .012) | upin | lowin)
    lip = (wh > .5) & ~mouth & ((cav < .034) | ((Q[:, 2] < -.095) & (Q[:, 0] > .1) & (J[:, 2] > .0)) | ((J[:, 2] > -.172) & (J[:, 0] > 0) & (Q[:, 2] < -.14)))
    nose = ell(Q, V(.515, 0, -.018), V(.044, .052, .038)) < .008
    hc[mouth] = mix(WET, THROAT, step(Q[mouth, 0], .22, -.02)[:, None])
    hc[lip | nose] = BLACK
    hl[mouth | nose] = 0
    hl[lip] = .012
    crown = (np.abs(Q[:, 1]) < .07) & (Q[:, 0] < .06) & (Q[:, 2] > .08)          # placas de la frente a la nuca
    hc[crown], hl[crown] = BLACK, 0
    scar = np.minimum(cone(Q, V(.07, .175, .01), V(-.04, .245, -.13), .006, .004), cone(Q, V(.36, .005, .035), V(.29, .075, -.03), .006, .003)) < .014
    hc[scar], hl[scar] = V(.62, .27, .21), 0
    c, ln, go = mix(c, hc, wh[:, None]), mix(ln, hl, wh), mix(go, hd, wh[:, None])
    # patas
    rest = np.minimum(d_body(P), d_head(P))
    for L in LEGS:
        dl, dp = d_leg(P, L), d_paw(P, L)
        w = step(rest - np.minimum(dl, dp), -.02, .14)
        d, nn, s = paw_frame(L)
        a, b, k, g = L["j"]
        along = ((P - k) @ unit(g - k))
        shin = unit(k - b)
        bare = step((P - k) @ shin, -.34, .16) if L["front"] else step((P - k) @ unit(g - k), -.25, .22)
        lc = mix(RUST, CREAM, (step((N @ nn), -.1, -.7) * .4)[:, None])
        lc = mix(lc, GREY, bare[:, None])
        pad = (dp < .01) & ((N @ nn) < -.45) & (along > .2)
        lc[pad] = BLACK * 1.6
        ld = unit(mix(np.tile(unit(b - a), (n, 1)), np.tile(shin, (n, 1)), step((P - b) @ unit(k - a), -.15, .15)[:, None]))
        ll = mix(mix(.13, .040, bare), .013, step(along, -.05, .12))             # pelo cada vez más corto, hasta la garra
        c, ln, go = mix(c, lc, w[:, None]), mix(ln, ll, w), mix(go, ld, w[:, None])
    ln[bald & (wh < .5)] = 0
    return c, ln, unit(go)


lo, hi = V(-1.45, 2.25, -.75), V(4.1, 9.3, 2.35)
PV, PF = polygonize(whole, lo, hi, VOX)
body = mesh("piel", PV, PF, SKIN)
PN = np.empty(len(PV) * 3)
body.data.vertices.foreach_get("normal", PN)
PN = PN.reshape(-1, 3)
if ((PN[:2000] * (PV[:2000] - SC[np.argmin(((PV[:2000, None] - SC[None]) ** 2).sum(2), 1)])).sum(1)).mean() < 0:
    body.data.flip_normals()
    PN = -PN
tint, flen, fdir = zones(PV, PN)
a_ = body.data.attributes.new("tinte", "FLOAT_COLOR", "POINT")
a_.data.foreach_set("color", np.c_[tint * mix(.55, 1, flen < .035)[:, None], np.ones(len(PV))].astype(np.float32).ravel())
print("MALLA", len(PV), flush=True)


# ---------------------------------------------------------------- pelo
def fur(P, N, D, LN, C, lift=.42, thick=.0017, clump=90, pts=6):
    """Hebras desde los puntos P: salen según la normal, se tumban en la dirección D y se juntan por la punta en mechones."""
    keep = ((N * unit(-P)).sum(1) > -.45) & (LN > .008)
    P, N, D, LN, C = P[keep], N[keep], D[keep], LN[keep], C[keep]
    n = len(P)
    D = unit(D - N * (D * N).sum(1)[:, None])
    D = unit(D + np.cross(N, D) * rng.normal(size=(n, 1)) * .16)
    L = LN * rng.uniform(.65, 1.2, n)
    seeds = rng.choice(n, max(n // clump, 1), replace=False)
    kd = KDTree(len(seeds))
    for k, s in enumerate(seeds):
        kd.insert(Vector(P[s]), k)
    kd.balance()
    own = seeds[np.array([kd.find(Vector(p))[1] for p in P])]
    u = np.linspace(0, 1, pts)[None, :, None]
    lf = (lift * rng.uniform(.5, 1.5, n))[:, None, None]
    way = lambda p, nn, d, l: p[:, None] + l[:, None, None] * (d[:, None] * u * (.9 + .1 * u) + nn[:, None] * lf * (u - .55 * u * u))
    X = way(P, N, D, L)
    Y = way(P[own], N[own], D[own], LN[own] * 1.05)
    X = mix(X, Y, .62 * u ** 1.5) + V(0, 0, -1) * (u * u) * (L * .10)[:, None, None]
    h = bpy.data.hair_curves.new("pelo")
    h.add_curves([pts] * n)
    h.attributes["position"].data.foreach_set("vector", X.astype(np.float32).ravel())
    r = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", (thick * np.linspace(1, .18, pts)[None] * (.7 + .3 * P[:, 1:2] / 3)).repeat(1, 0).astype(np.float32).ravel())
    t = h.attributes.new("tinte", "FLOAT_COLOR", "CURVE")
    shade = np.exp(rng.normal(size=(n, 1)) * .22) * np.exp(rng.normal(size=n) * .16)[np.searchsorted(np.sort(seeds), own)][:, None]
    t.data.foreach_set("color", np.c_[np.clip(C * shade, 0, 1), np.ones(n)].astype(np.float32).ravel())
    h.materials.append(HAIR)
    scene.collection.objects.link(bpy.data.objects.new("pelo", h))
    print("PELO", n, flush=True)


# densidad por tamaño en pantalla y por largo: hebras cortas, más juntas
NEAR = 3. / PV[:, 1]
w_ = np.where(flen > .008, NEAR ** 1.6 * np.clip(.10 / np.maximum(flen, .02), .8, 2.6), 0) * ((PN * unit(-PV)).sum(1) > -.45)
pick = rng.choice(len(PV), 420000 if FINE else 150000, p=w_ / w_.sum())
jit = rng.normal(size=(len(pick), 3)) * VOX * .5
jit -= PN[pick] * ((jit * PN[pick]).sum(1)[:, None] + .004)
fur(PV[pick] + jit, PN[pick], fdir[pick], flen[pick], tint[pick], thick=.0016 if FINE else .0026)


# ---------------------------------------------------------------- orejas
def ear(s):
    """Oreja grande y cóncava echada atrás: dorso negro, borde mellado; cara interior clara en la raíz."""
    base, ax = head(-.17, .118 * s, .070), unit(V(-.40, .27 * s, .88) @ HM)
    op = V(.62, .70 * s, .02) @ HM                                                # hacia dónde se abre
    op = unit(op - ax * (op @ ax))
    sd = np.cross(ax, op)
    nv, nw = 60, 41
    v, w = np.linspace(0, 1, nv)[:, None], np.linspace(-1, 1, nw)[None]
    half = .185 * (1 - step(v, .25, 1.02) ** .85 * .985) * (.38 + .62 * step(v, 0, .38))
    tear = 1 - .16 * np.exp(-((v - .56) / .030) ** 2) * (w > .6) - .12 * np.exp(-((v - .74) / .022) ** 2) * (w < -.6) * (s > 0)
    ang = w * mix(1.9, 1.15, v)
    X = base + ax * (.88 * v)[..., None] * 1. + sd * (half * np.sin(ang) * tear)[..., None] - op * (half * .95 * np.cos(ang) + .05 * np.sin(v * 3) - .10 * v * v)[..., None]
    nrm = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)))
    nrm *= np.sign((nrm * op).sum(2).mean())
    idx = lambda i, j, k: k * nv * nw + i * nw + j
    f = [(idx(i, j, k), idx(i, j + 1, k), idx(i + 1, j + 1, k), idx(i + 1, j, k)) for k in (0, 1) for i in range(nv - 1) for j in range(nw - 1)]
    rim = [(0, j) for j in range(nw)] + [(i, nw - 1) for i in range(1, nv)] + [(nv - 1, j) for j in range(nw - 2, -1, -1)] + [(i, 0) for i in range(nv - 2, 0, -1)]
    f += [(idx(*a, 0), idx(*a, 1), idx(*b, 1), idx(*b, 0)) for a, b in zip(rim, rim[1:] + rim[:1])]
    th = (.020 * (1 - v * .6))[..., None]
    pts = np.stack([X, X - nrm * th]).reshape(-1, 3)
    vv, ww = np.broadcast_to(v, (nv, nw)).ravel(), np.broadcast_to(np.abs(w), (nv, nw)).ravel()
    inner = mix(mix(CREAM * .8, V(.40, .17, .12), step(vv, .15, .65)[:, None]), BLACK * 2, (step(ww, .84, .97) * .9 * step(vv, .12, .3) + step(vv, .75, 1) * .7).clip(0, 1)[:, None])
    back = mix(RUST, BLACK, step(vv, .10, .34)[:, None])
    mesh("oreja", pts, f, SKIN, np.vstack([inner * .7, back]))
    n = 26000 if FINE else 9000
    for side, col, ln, dens in ((nrm, inner, mix(.17, .024, step(vv, .05, .6)) * mix(.6, 1.5, step(ww, .5, .95)), 1), (-nrm, back, mix(.10, .030, step(vv, 0, .35)), 1)):
        k = rng.integers(0, nv * nw, n)
        P = (X if side is nrm else X - nrm * th).reshape(-1, 3)[k] + rng.normal(size=(n, 3)) * .005
        N = side.reshape(-1, 3)[k]
        fur(P, N, np.tile(ax, (n, 1)) + N * 0, ln[k], col[k], .35, .0014 if FINE else .0024, 40)


ear(1)
ear(-1)


# ---------------------------------------------------------------- ojos, dientes y lengua
def eyeball(s):
    c, r = head(*(EYE * V(1, s, 1) - V(.010, .012 * s, 0))), .046 * HS
    n = 90
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, n), indexing="ij")
    D = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    g = unit(unit(-c) * .75 + (V(.75, .55 * s, .10) @ HM) * .55)
    u = unit(HU - g * (HU @ g))
    k = np.cross(g, u)
    q = np.degrees(np.arccos(np.clip(D @ g, -1, 1)))
    px, py = D @ k, D @ u
    col = mix(V(1., .42, .035), V(.85, .16, .010), step(q, 12, 38)[:, None])
    col = mix(col, V(.03, .008, .004), step(q, 38, 46)[:, None])
    col = mix(col, V(.002, .002, .002), ((np.abs(px) / .20) ** 2 + (py / .48) ** 2 < 1)[:, None] * 1.)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    mesh("ojo", c + D * r, f, EYES, col)


EYES = material("ojo", None, .08, coat=1.)
nt = EYES.node_tree
nt.links.new(nt.nodes["Attribute"].outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .40
for s in (1, -1):
    eyeball(s)
    # colmillo de sable: nace de la encía, baja y se curva hacia atrás
    horn([head(.405, .050 * s, -.070), head(.425, .058 * s, -.17), head(.420, .064 * s, -.30), head(.385, .066 * s, -.43), head(.325, .062 * s, -.55)], .029, IVORY,
         lambda u: (1 - u ** 1.9) ** .9, .72, HL, 40, 20)
    tooth = lambda p, q, r: horn([p, mix(p, q, .5) + HF * .004, q], r, IVORY, lambda u: (1 - u ** 1.6) ** .9, n=12, w=10)
    for x, y, h, r in ((.462, .012, .040, .011), (.455, .030, .046, .012), (.335, .062, .046, .017), (.275, .068, .056, .021), (.205, .074, .066, .027), (.125, .080, .050, .024)):
        tooth(head(x, y * s, -.100), head(x - .008, y * s, -.118 - h), r)
    for x, y, h, r in ((.470, .009, .030, .009), (.465, .023, .034, .010), (.435, .038, .100, .019), (.345, .056, .045, .016), (.240, .064, .052, .020), (.170, .074, .058, .024), (.100, .084, .044, .021)):
        tooth(head(*jaw((x, y * s, -.170))), head(*jaw((x - .010, y * s * 1.04, -.145 + h))), r)
TP = np.array([head(*jaw(p)) for p in ((-.06, 0, -.150), (.06, 0, -.120), (.18, 0, -.108), (.30, 0, -.122), (.395, 0, -.118))])
TR = [(.052, .026), (.060, .030), (.056, .026), (.046, .019), (.024, .012)]


def d_tongue(P):
    d = np.full(len(P), 9.)
    up = jaw((0, 0, 1)) - jaw((0, 0, 0))
    C, _ = spline([[*p, *r] for p, r in zip(TP, TR)], 22)
    T = unit(np.gradient(C[:, :3], axis=0))
    for c, t in zip(C, T):
        n = unit((up @ HM) - t * ((up @ HM) @ t))
        d = smin(d, ell(P, c[:3], V(.045, c[3], c[4]), np.stack([t, HL, n])), .02)
    groove = np.abs((P - HO) @ HL)
    return d + .006 * np.exp(-(groove / .010) ** 2)


mesh("lengua", *polygonize(d_tongue, TP.min(0) - .15, TP.max(0) + .15, .006, 16), TONGUE)

# ---------------------------------------------------------------- garras
for L in LEGS:
    d, n, s = paw_frame(L)
    for p0, p1, p2, v, r in toes(L):
        a = p2 + v * r * .35 + n * r * .25
        horn([a, a + v * .055 + n * .012, a + v * .105 - n * .018, a + v * .135 - n * .065], r * .50, CLAW, lambda u: (1 - u ** 1.5) ** .9, .8, s)
    a = L["j"][2] + s * (.10 if L["j"][2][0] < 0 else -.10) + d * .04
    horn([a, a + d * .05 - n * .01, a + d * .085 - n * .05], .020, CLAW)

# ---------------------------------------------------------------- cresta: de la frente a la punta de la cola
HC = np.array([head(x, 0, z) for x, z in ((.16, -.02), (.02, -.02), (-.10, -.02))])
CC, CS = spline(np.vstack([HC, SC[2::4], SC[-1:]]), 700)
CT = unit(np.gradient(CC, axis=0))
j_ = np.argmin(((CC[:, None] - SC[None]) ** 2).sum(2), 1)
CU = np.where((CS < .30)[:, None], HU, SU[j_])
k_ = np.hanning(61) / np.hanning(61).sum()
CU = np.stack([np.convolve(np.pad(CU[:, i], 30, "edge"), k_, "valid") for i in range(3)], 1)
CU = unit(CU - CT * (CU * CT).sum(1)[:, None])
CL = np.cross(CU, -CT)


def skin(c, d):
    """Distancia del eje a la piel en la dirección d (una fila por rayo)."""
    t = np.full(len(d), .62)
    for _ in range(30):
        t = t - np.clip(np.minimum(d_head(c + d * t[:, None]), d_body(c + d * t[:, None])), -.05, .1) * .85
    return np.clip(t, .02, .62)


s, plate = .16, 0
while s < CS[-1] - .05:
    at = lambda x, A: np.stack([np.interp(x, CS, A[:, i]) for i in range(3)], -1)
    g = s / CS[-1]
    wide = mix(.085, .215, step(s, .0, .75)) * mix(1, .36, step(g, .55, 1))
    pitch_ = mix(.085, .195, step(s, 0, .9)) * mix(1, .60, step(g, .6, 1))
    nu, nw = 12, 21
    w = np.linspace(-1, 1, nw)
    rows = []
    for i, u in enumerate(np.linspace(0, 1, nu)):
        x = np.minimum(s + pitch_ * (1.55 * u + .22 * (1 - np.abs(w) ** 1.5) * u), CS[-1])   # borde de atrás en punta
        c, T, U, L_ = at(x, CC), at(x, CT), unit(at(x, CU)), unit(at(x, CL))
        R0 = skin(c[10:11], U[10:11])[0]
        nar = 1 - .16 * u * u
        ph = (w * nar * wide / R0)[:, None]
        ray = U * np.cos(ph) + L_ * np.sin(ph)
        t = skin(c, ray)
        high = .006 + (.010 + .062 * u) * (1 - np.abs(w) ** 4 * .6) + .022 * np.clip(1 - np.abs(w) * 3, 0, 1) + rng.normal(size=nw) * .0008
        rows.append(c + ray * (t + high * mix(.55, 1, wide / .215))[:, None])
    top = np.array(rows)
    nr = unit(np.cross(np.gradient(top, axis=0), np.gradient(top, axis=1)))
    nr *= np.sign((nr * at(np.array([s]), CU)).sum(2).mean())
    low = top - nr * .020 * mix(.5, 1, wide / .215)
    idx = lambda i, j, k: k * nu * nw + i * nw + j
    f = [(idx(i, j, k), idx(i, j + 1, k), idx(i + 1, j + 1, k), idx(i + 1, j, k)) for k in (0, 1) for i in range(nu - 1) for j in range(nw - 1)]
    rim = [(0, j) for j in range(nw)] + [(i, nw - 1) for i in range(1, nu)] + [(nu - 1, j) for j in range(nw - 2, -1, -1)] + [(i, 0) for i in range(nu - 2, 0, -1)]
    f += [(idx(*a, 0), idx(*a, 1), idx(*b, 1), idx(*b, 0)) for a, b in zip(rim, rim[1:] + rim[:1])]
    mesh("placa", np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]), f, HORN)
    # la púa nace de la quilla de su placa y se vence hacia la cola
    if s < .42:                                                                  # en la frente, placas sin púa
        s, plate = s + pitch_, plate + 1
        continue
    root, N0 = top[6, 10] - nr[6, 10] * .012, nr[6, 10]
    T0 = at(np.array([s + pitch_]), CT)[0]
    hgt = mix(.09, .185, step(s, .0, 1.)) * mix(1, .42, step(g, .55, 1)) * rng.uniform(.88, 1.12)
    horn([root - T0 * .01, root + N0 * hgt * .36 + T0 * hgt * .10, root + N0 * hgt * .72 + T0 * hgt * .36, root + N0 * hgt * .94 + T0 * hgt * .80],
         .032 * mix(.45, 1, wide / .215), SPIKE, lambda u: .30 * np.exp(-u * 9) + .70 * (1 - u) ** .85, 1.5, CL[0] * 0 + at(np.array([s]), CL)[0], 22, 12)
    s, plate = s + pitch_, plate + 1
print("PLACAS", plate, flush=True)
# mechón negro de la punta de la cola
n = 9000 if FINE else 3500
k = rng.integers(len(SC) - 14, len(SC), n)
D = unit(rng.normal(size=(n, 3)))
D = unit(D - ST[k] * (D * ST[k]).sum(1)[:, None])
fur(SC[k] + D * SR[k][:, None] * .9, D, ST[k], rng.uniform(.12, .40, n) + .45 * ((k - len(SC) + 14) / 13) ** 3 * rng.uniform(.3, 1, n), np.tile(BLACK, (n, 1)), -.10, .0030, 70)


# ---------------------------------------------------------------- luz, cámara y acabado
def light(p, energy, color, size, at):
    li = bpy.data.lights.new("l", "AREA")
    li.energy, li.color, li.size = energy, color, size
    o = bpy.data.objects.new("l", li)
    o.location, o.rotation_euler = p, (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    scene.collection.objects.link(o)


light((1.8, 13.5, -2.2), 9000, (1., .20, .045), 4., (.3, 4, .2))                   # contraluz bajo, desde detrás
light((-5.5, 8.0, .4), 4200, (1., .24, .06), 2., (-.3, 3.3, .2))               # filo por la izquierda
light((5.2, 3.2, 3.4), 170, (1., .40, .28), 2.2, (.9, 5.2, .4))                   # rasante: saca el canto de las placas y el costado
light((1.5, 13., 6.0), 600, (1., .18, .05), 3., (.6, 4.6, .4))                   # filo alto del lomo
light((-1.6, -.6, 1.9), 66, (1., .50, .38), 2.6, (0, 3.6, .1))                    # relleno rojo oscuro: el frente se lee
ca = bpy.data.cameras.new("c")
cam = bpy.data.objects.new("c", ca)
scene.collection.objects.link(cam)
scene.camera, cam.rotation_euler, ca.sensor_width, ca.lens = cam, (math.radians(90), 0, 0), 36, 35
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (.16, .020, .012, 1), .55
r = scene.render
r.engine, scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CYCLES", "CPU", SAMPLES, True
scene.cycles.max_bounces, scene.cycles.sample_clamp_indirect = 5, 4
r.resolution_x, r.resolution_y, r.resolution_percentage, r.threads_mode, r.threads = 2688, 1536, PCT, "FIXED", 6
scene.view_settings.view_transform = "Khronos PBR Neutral"
r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode, r.filepath = True, "PNG", "RGBA", MASK
bpy.ops.render.render(write_still=True)


def save(path, A):
    h, w = A.shape[:2]
    im = bpy.data.images.new("s", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([A, np.ones((h, w))]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()


im = bpy.data.images.load(MASK)
im.colorspace_settings.name, im.alpha_mode = "Non-Color", "CHANNEL_PACKED"
w, h = im.size
A = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(A)
A = A.reshape(h, w, 4)
# bruma roja lisa: más clara abajo y al centro, por donde entra el contraluz
y, x = np.mgrid[0:h, 0:w] / V(h, w)[:, None, None]
glow = np.exp(-(((x - .58) / .42) ** 2 + ((y - .30) / .42) ** 2))[..., None]
haze = mix(V(.115, .022, .020), V(.36, .078, .046), glow) + rng.normal(size=(h, w, 1)) * .004
a = A[..., 3:]
save(OUT, np.clip(A[..., :3] * a + haze * (1 - a), 0, 1))
save(MASK, np.repeat(a, 3, 2))
print("HECHO", OUT, f"alfa toca el borde: {max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()):.2f}")
