"""P-hrfeqw: terreno 3D del fondo nuevo (ficha maktor-terreno), con la cámara del niño; tres perspectivas: A loma baja, B loma alta, C vaguada en diagonal.
Solo numpy:  python terreno3d.py A|B|C SALIDA   → SALIDA-sitios.json (edificios: base, distancia, escala) y SALIDA-gris.png (colocación).
En Blender:  blender -b -P terreno3d.py -- A|B|C SALIDA [%] [muestras]   → SALIDA.png (terreno solo, cielo transparente) y SALIDA-loma.png (máscara de la loma).
Metros; la cámara está en (0, 0, 0,91) y mira hacia +y. El suelo del niño es z = 0."""
import json, os, sys
import numpy as np
W, H, HZ, F, OJO = 2688, 1536, 808, 2613, .91
# por opción: baja = metros que baja el llano; borde = dónde acaba la loma; ladera = lo que tarda en bajar
# sitios: grupo, edificio, x en el lienzo, distancia, ¿espejo?   caminos: puntos (x en el lienzo, distancia)
OP = {
    "A": dict(baja=7, borde=9.5, ladera=15, plaza=(1000, 168, 17), sitios=[
        ("centro", "salon", 880, 186, 0), ("centro", "totem", 1085, 163, 0), ("torre1", "atalaya", 1235, 205, 0), ("torre2", "atalaya", 2625, 222, 1), ("g1", "choza", 320, 127, 1), ("g1", "tienda", 534, 117, 0),
        ("g2", "choza", 46, 236, 0), ("g2", "choza", 159, 238, 1), ("g3", "choza", 1341, 279, 0), ("g3", "tienda", 1450, 281, 1), ("g4", "tienda", 2069, 128, 1), ("g4", "choza", 2260, 147, 0),
        ("g4", "choza", 2452, 133, 1), ("g5", "choza", 2035, 312, 1), ("g5", "choza", 2125, 408, 0), ("g6", "choza", 562, 309, 1), ("g6", "tienda", 664, 317, 0)],
        carcava=[(-700, 190), (0, 178), (220, 172), (400, 165), (520, 158)]),
    "B": dict(baja=16, borde=6.6, ladera=30, plaza=(960, 192, 20), sitios=[
        ("centro", "salon", 840, 216, 0), ("centro", "totem", 1075, 188, 0), ("torre1", "atalaya", 1201, 237, 0), ("torre2", "atalaya", 2600, 290, 1), ("g1", "choza", 230, 153, 1), ("g1", "tienda", 420, 143, 0),
        ("g2", "choza", 90, 292, 0), ("g2", "choza", 205, 318, 1), ("g3", "choza", 520, 338, 0), ("g3", "choza", 619, 343, 1), ("g4", "choza", 1338, 280, 0), ("g4", "tienda", 1440, 260, 1),
        ("g5", "tienda", 2065, 181, 1), ("g5", "choza", 2235, 168, 0), ("g5", "choza", 2450, 157, 1), ("g6", "choza", 2110, 388, 1), ("g6", "choza", 2210, 415, 0), ("g7", "choza", 1130, 440, 1),
        ("g7", "tienda", 1260, 419, 0)],
        carcava=[(-700, 215), (0, 200), (250, 190), (430, 182), (540, 172)]),
    "C": dict(baja=8, borde=7.2, ladera=22, plaza=(960, 172, 17), sitios=[
        ("centro", "salon", 830, 192, 0), ("centro", "totem", 1060, 168, 0), ("torre1", "atalaya", 1215, 222, 0), ("torre2", "atalaya", 2610, 212, 1), ("g1", "choza", 205, 138, 1), ("g1", "tienda", 401, 127, 0),
        ("g2", "choza", 430, 262, 0), ("g2", "choza", 545, 280, 1), ("g3", "choza", 1345, 248, 0), ("g3", "tienda", 1450, 262, 1), ("g4", "choza", 2072, 140, 1), ("g4", "choza", 2240, 162, 0),
        ("g4", "tienda", 2420, 138, 1), ("g5", "choza", 2330, 242, 0), ("g5", "choza", 2470, 256, 1), ("g6", "choza", 2060, 322, 0), ("g6", "tienda", 2150, 345, 1)],
        carcava=[(-700, 195), (0, 185), (220, 178), (400, 172), (520, 165)])}
RADIO = dict(choza=4.6, tienda=3, atalaya=3, salon=7.5, totem=2.4); ALTO = dict(choza=5.75, tienda=3, atalaya=10, salon=11, totem=8)
RET = np.random.default_rng(4).uniform(-1, 1, (256, 256)).astype(np.float32)
def s(v): t = np.clip(v, 0, 1); return t * t * (3 - 2 * t)
def ruido(x, y, esc, cap=1, k=0):
    o = 0; a = 1
    for i in range(cap):
        u, v = x / esc * 2 ** i + 37.3 * i + k * 11.7, y / esc * 2 ** i + 91.1 * i + k * 5.3; ix, iy = np.floor(u).astype(int), np.floor(v).astype(int); fx, fy = s(u - ix), s(v - iy)
        r = lambda p, q: RET[(iy + q) & 255, (ix + p) & 255]
        o = o + a * ((r(0, 0) * (1 - fx) + r(1, 0) * fx) * (1 - fy) + (r(0, 1) * (1 - fx) + r(1, 1) * fx) * fy); a *= .5
    return o
m = lambda x, d: ((x - W / 2) / F * d, d)       # del lienzo al suelo
def curva(P, n=3):
    P = np.array([m(*p) for p in P], float)
    for _ in range(n): P = np.vstack([P[:1], np.stack([P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75], 1).reshape(-1, 2), P[-1:]])
    return P
def dist(X, Y, P):
    k = (X > P[:, 0].min() - 20) & (X < P[:, 0].max() + 20) & (Y > P[:, 1].min() - 20) & (Y < P[:, 1].max() + 20); x, y = X[k], Y[k]; o = np.full(x.shape, 1e9, np.float32); O = np.full(X.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]):
        d = (b - a).astype(np.float32); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-6), 0, 1); o = np.minimum(o, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))
    O[k] = o; return O
def caminos(op):
    """El sendero baja de la loma y entra en curva en la plaza; de ella sale un ramal a cada grupo."""
    o = OP[op]; px, pd, _ = o["plaza"]; b = o["borde"]
    R = [[(2100, 2.1), (1800, 4.3), (1560, 6), (1330, b), (1240, b + 12), (1360, b + 45), (1470, pd * .62), (1390, pd * .8), (1200, pd * .92), (px, pd)]]
    for g in sorted({t[0] for t in o["sitios"]} - {"centro", "torre1", "torre2"}):
        q = [t for t in o["sitios"] if t[0] == g]; x, d = np.mean([t[2] for t in q]), np.mean([t[3] for t in q]) - 4; n = 60 if x < px else -60
        R.append([(px, pd), (px * .65 + x * .35 + n, pd * .55 + d * .45), (px * .3 + x * .7 - n, pd * .3 + d * .7 - 6), (x, d)])
    x, d, _ = o["plaza"]; R.append([(x, d), (x + 260, d * 1.7), (x + 60, d * 2.6), (x + 420, d * 5)])
    return [curva(c) for c in R]
def llano(op, X, D):
    o = OP[op]; z = -o["baja"] + ruido(X, D, 75, 2) * 1.1 + ruido(X, D, 17, 2, 3) * .28
    if op == "C":          # sube de abajo a la izquierda a arriba a la derecha, en bancales de roca
        t = .088 * X + .016 * (D - 180) + ruido(X, D, 48, 2, 7) * 1.3; z = z + np.clip(t, -7, 14 + ruido(X, D, 90, 2, 5) * 2.5) ; q = z / 3.1; e = np.floor(q)
        z = z * .25 + .75 * 3.1 * (e + s((q - e - .72) / .2)); lejos = s((D - 480) / 500); z = z * (1 - lejos) - 9 * lejos
    return z
def alto(op, X, D, det=True):
    o = OP[op]; X, D = np.asarray(X, np.float32), np.asarray(D, np.float32); z = llano(op, X, D)
    c = dist(X, D, curva(o["carcava"])) + ruido(X, D, 9, 2, 9) * 2.2; z = z - (4.5 if op == "A" else 6) * s((8 - c) / 4.5)
    px, pd = m(*o["plaza"][:2]); z0 = llano(op, np.float32(px), np.float32(pd)); q = s((o["plaza"][2] * 1.5 - np.hypot(X - px, D - pd)) / (o["plaza"][2] * .6)); z = z * (1 - q) + z0 * q
    for _, n, x, d, _ in o["sitios"]:
        sx, sd = m(x, d); q = s((RADIO[n] * 2 - np.hypot(X - sx, D - sd)) / RADIO[n]); z1 = z0 if n in ("salon", "totem") else llano(op, np.float32(sx), np.float32(sd)); z = z * (1 - q) + z1 * q
    az = X / np.maximum(D, .1); b = o["borde"] * (1 + .17 * ruido(az, az * 0, .16, 3, 2) + .08 * ruido(X, D, 1.1, 2, 4)); q = s((b + o["ladera"] - D) / o["ladera"]) ** 1.15      # la loma del niño
    lo = ruido(X, D, 2.3, 3, 6) * .07 * s((np.hypot(X - .77, D - 4.9) - .7) / 1.5) + (.13 * s((az - .36) / .2) - .16 * s((-az - .06) / .25)) * s((D - 5) / 3); z = z * (1 - q) + lo * q
    if det: z = z + ruido(X, D, 3.1, 3, 8) * .07 * (1 - q)
    return z
def rejilla(op, n=1500, c=1100, az=(-.95, .75)):
    D = np.concatenate([np.geomspace(1.6, 40, n * 3 // 10, False), np.geomspace(40, 600, n * 6 // 10, False), np.geomspace(600, 9000, n // 10)]); a = np.linspace(*az, c); Y = np.repeat(D[:, None], c, 1); X = Y * a[None]
    return X.astype(np.float32), Y.astype(np.float32), alto(op, X, Y)
def profundidad(op, c=896):
    """Distancia del terreno que se ve en cada punto del lienzo: el rayo para en el primer suelo que toca."""
    X, Y, Z = rejilla(op, 1500, c, (-W / 2 / F, W / 2 / F)); y = np.minimum.accumulate(HZ + F * (OJO - Z) / Y, 0); P = np.full((H, c), 1e5, np.float32)
    for i in range(c):
        k = np.searchsorted(-y[:, i], -np.arange(H)); v = k < len(y); P[v, i] = Y[k[v], 0]
    return P, X, Y, Z, y
def sitios(op):
    L = []
    for g, n, x, d, e in OP[op]["sitios"]:
        z = float(alto(op, *[np.array([v]) for v in m(x, d)], False)[0]); L.append(dict(grupo=g, edificio=n, x=x, y=round(HZ + F * (OJO - z) / d, 1), distancia=d, suelo=round(z, 2), px_m=round(F / d, 2), espejo=e))
    return L
def color(op, X, D, Z):
    o = OP[op]; v = s(ruido(X, D, 11, 4, 1) * .5 + .5)[..., None]; T = lambda *c: np.array(c, np.float32); C = T(.155, .060, .035) * (1 - v) + T(.33, .145, .080) * v
    ma = s((ruido(X, D, 24, 3, 12) - .05) / .5)[..., None] * .55 * (D > 40)[..., None]; C = C * (1 - ma) + T(.150, .115, .050) * ma
    gy, gx = np.gradient(Z); pe = np.hypot(gx / np.gradient(X, axis=1), gy / np.gradient(D, axis=0)); r = s((pe - .35) / .4)[..., None] * (D > 30)[..., None]; est = (.75 + .35 * np.sin(Z * 5 + ruido(X, D, 6) * 2))[..., None]; C = C * (1 - r) + T(.235, .085, .052) * est * r
    an = np.interp(D, [0, 6, 30, 60], [.27, .33, .8, 1.7]) * (1 + .25 * ruido(X, D, 3.5, 2, 13)); q = np.zeros(X.shape)
    for i, P in enumerate(caminos(op)): q = np.maximum(q, s((an * (1.25 if i == 0 else .8) - dist(X, D, P)) / (an * .6) + .5) * (.9 if i == 0 else .7))
    px, pd = m(*o["plaza"][:2]); rp = np.hypot(X - px, D - pd) + ruido(X, D, 7, 2, 14) * 2; q = np.maximum(q, .85 * s((o["plaza"][2] - rp) / 4))
    for _, n, x, d, _ in o["sitios"]: sx, sd = m(x, d); q = np.maximum(q, .55 * s((RADIO[n] * 1.7 - np.hypot(X - sx, D - sd)) / RADIO[n]))
    q = q[..., None]; C = C * (1 - q) + T(.46, .265, .165) * (.85 + .3 * v) * q; ce = (.55 * s((5 - rp) / 4))[..., None]; return C * (1 - ce) + T(.07, .06, .055) * ce, np.maximum(q[..., 0], r[..., 0])
def gris(op, sal):
    from PIL import Image, ImageDraw
    P, X, Y, Z, y = profundidad(op); C, _ = color(op, X, Y, Z); gy, gx = np.gradient(Z); gx = gx / np.gradient(X, axis=1); gy = gy / np.gradient(Y, axis=0); N = np.dstack([-gx, -gy, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2)[..., None]
    lu = np.clip(N @ np.array([-.75, .5, .35]), 0, 1); R = np.zeros((H, X.shape[1], 3)) + 150; k = np.clip(np.searchsorted(Y[:, 0], P), 0, len(Y) - 1); c = np.arange(X.shape[1])[None]; v = P < 1e4
    R = np.where(v[..., None], (C[k, c] * (.25 + 1.6 * lu[k, c])[..., None]).clip(0, 1) ** .45 * 255, R); Image.fromarray(R.clip(0, 255).astype(np.uint8)).resize((W, H)).save(sal + "-gris.png"); return P
def blender(op, sal, pct=100, mu=48):
    import bpy, math
    os.environ["MASCARA"] = "1"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as q
    from mathutils import Vector
    def malla(n, V, Q, mat, col=None):
        me = bpy.data.meshes.new(n); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); k = Q.shape[1]; me.loops.add(Q.size); me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", np.arange(0, Q.size, k, dtype=np.int32)); me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(Q), bool)); me.materials.append(mat)
        if col is not None: me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
        o = bpy.data.objects.new(n, me); q.scene.collection.objects.link(o); return o
    def bruma(mat):        # más lejos, más bruma: cálida hacia el sol y fría al otro lado
        N, L = mat.node_tree.nodes, mat.node_tree.links; out = N["Material Output"]; su = out.inputs[0].links[0].from_socket; cd, mt, mx, em, tc, xy, rp = [N.new("ShaderNode" + t) for t in ("CameraData", "Math", "MixShader", "Emission", "TexCoord", "SeparateXYZ", "ValToRGB")]
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mt.operation = "POWER"; L.new(cd.outputs["View Distance"], mr.inputs[0]); mr.inputs[1].default_value = -900; mr.inputs[2].default_value = 5200; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1; L.new(mr.outputs[0], mt.inputs[0]); mt.inputs[1].default_value = .62
        sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.use_clamp = True; L.new(mt.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = .14
        L.new(tc.outputs["Window"], xy.inputs[0]); L.new(xy.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (.36, .175, .095, 1); e[1].color = (.085, .095, .125, 1); e[1].position = .9; L.new(rp.outputs[0], em.inputs[0]); L.new(sb.outputs[0], mx.inputs[0]); L.new(su, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return mat
    tie = bpy.data.materials.new("tierra"); tie.use_nodes = True; N, L = tie.node_tree.nodes, tie.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; at, co = N.new("ShaderNodeAttribute"), N.new("ShaderNodeTexCoord"); at.attribute_name = "col"
    no, vo, rg, mu1, mu2, bu, bu2 = [N.new("ShaderNode" + t) for t in ("TexNoise", "TexVoronoi", "MapRange", "Mix", "Mix", "Bump", "Bump")]; mu1.data_type = mu2.data_type = "RGBA"; no.inputs["Scale"].default_value = 2.2; no.inputs["Detail"].default_value = 14; vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 2.6
    wr = N.new("ShaderNodeVectorMath"); wr.operation = "ADD"; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3; sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = .35; L.new(co.outputs["Object"], n2.inputs[0]); L.new(n2.outputs["Color"], sc.inputs[0]); L.new(co.outputs["Object"], wr.inputs[0]); L.new(sc.outputs[0], wr.inputs[1]); L.new(wr.outputs[0], vo.inputs[0]); L.new(co.outputs["Object"], no.inputs[0])
    L.new(vo.outputs["Distance"], rg.inputs[0]); rg.inputs[2].default_value = .035; rg.inputs[3].default_value = .45
    for x, a, f in ((mu1, at.outputs["Color"], 1), (mu2, mu1.outputs["Result"], 1)): x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = f; L.new(a, x.inputs["A"])
    r2 = N.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].color = (.45, .43, .42, 1); r2.color_ramp.elements[1].color = (1.5, 1.45, 1.4, 1); r2.color_ramp.elements[0].position = .3; r2.color_ramp.elements[1].position = .7; L.new(no.outputs["Fac"], r2.inputs[0]); L.new(r2.outputs[0], mu1.inputs["B"]); L.new(rg.outputs[0], mu2.inputs["B"]); L.new(mu2.outputs["Result"], b.inputs["Base Color"])
    bu.inputs["Strength"].default_value = .7; bu.inputs["Distance"].default_value = .05; L.new(no.outputs["Fac"], bu.inputs["Height"]); bu2.inputs["Strength"].default_value = .8; bu2.inputs["Distance"].default_value = .03; L.new(rg.outputs[0], bu2.inputs["Height"]); L.new(bu.outputs["Normal"], bu2.inputs["Normal"]); L.new(bu2.outputs["Normal"], b.inputs["Normal"]); bruma(tie)
    roca = bruma(q.material("roca", (.10, .038, .024), (.29, .115, .070), .93, .9, 1.)); lejana = bruma(q.material("mesa", (.13, .045, .028), (.29, .11, .065), .95, .012, .6, stretch=(1, 1, 7))); mata = bruma(q.material("mata", (.075, .062, .026), (.27, .205, .095), .9, 3, .2))
    X, Y, Z = rejilla(op); C, limpio = color(op, X, Y, Z); n, c = X.shape; V = np.dstack([X, Y, Z]); k = int(np.searchsorted(Y[:, 0], OP[op]["borde"] + OP[op]["ladera"])); idx = np.arange(n * c).reshape(n, c); cara = lambda i: np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); cerca = []
    for a, z_, nom in ((0, k + 1, "loma"), (k, n, "llano")):
        o = malla(nom, V[a:z_].reshape(-1, 3), cara(idx[:z_ - a]), tie, C[a:z_].reshape(-1, 3)); cerca += [o] * (a == 0)
    r = np.random.default_rng(8)
    def matojo(al, an, nb):
        vs, fs = [], []
        for i in range(nb):
            a, d = r.uniform(0, 6.3), r.uniform(0, 1) ** .7; p = np.array([np.cos(a), np.sin(a), 0]) * an * .45 * d; u = np.array([np.cos(a), np.sin(a), 0]) * an * .6 * d * r.uniform(.4, 1.3); w = np.cross(u + [1e-3, 0, 0], [0, 0, 1]); w = w / np.linalg.norm(w) * al * .012 * (1 if al < .9 else 2.4); h = al * r.uniform(.45, 1) * (1 - .4 * d); j = len(vs)
            vs += [p - w, p + w, p + u * .45 + [0, 0, h * .62] + w * .7, p + u * .45 + [0, 0, h * .62] - w * .7, p + u * 1.1 + [0, 0, h] + w * .1, p + u * 1.1 + [0, 0, h] - w * .1]; fs += [(j, j + 1, j + 2, j + 3), (j + 3, j + 2, j + 4, j + 5)]
        o = malla("mata", np.array(vs), np.array(fs), mata); o.hide_render = True; return o.data
    hierba = [matojo(.42, .42, 230) for _ in range(4)]; arbusto = [matojo(1, 1.5, 260) for _ in range(4)]; piedras = []
    for i in range(6): q.stone((0, 0, -900), 1, roca); piedras.append(bpy.context.object.data)
    def pon(me, x, d, e, z=0, hund=0):
        o = bpy.data.objects.new("x", me); o.location = (x, d, float(alto(op, np.array([x]), np.array([d]))[0]) - hund * e); o.scale = (e,) * 3; o.rotation_euler = (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(0, 6.3)); q.scene.collection.objects.link(o); return o
    bo = OP[op]["borde"]
    for cx, cd, nu in ((20, .74, 4), (690, 1., 2), (610, .58, 1), (2650, .70, 5), (2345, .96, 1), (1120, 1.03, 1)):       # matas sueltas y piedras, a los lados
        for _ in range(nu): x, d = m(cx + r.normal() * 60, cd * bo + r.normal() * .3); cerca.append(pon(hierba[r.integers(4)], x, d, r.uniform(.3, .8), hund=.02))
        for _ in range(nu + 3): x, d = m(cx + r.normal() * 150, cd * bo + r.normal() * .5); cerca.append(pon(piedras[r.integers(6)], x, d, r.uniform(.02, .17) ** 1., hund=.25))
    for _ in range(90): x, d = m(r.uniform(0, W), r.uniform(3.4, bo)); cerca.append(pon(piedras[r.integers(6)], x, d, .012 + .03 * r.uniform() ** 3, hund=.2))
    az, di = r.uniform(-.62, .62, 5200), np.exp(r.uniform(np.log(bo + OP[op]["ladera"]), np.log(1100), 5200)); i, j = np.searchsorted(Y[:, 0], di), np.searchsorted(X[0] / Y[0], az); ver = ruido(az * di, di, 24, 3, 12)
    for a, d, lim, g, u in zip(az, di, limpio[i, j], ver, r.uniform(size=5200)):
        if lim < .12 and g > r.uniform(-.5, .35): pon(arbusto[r.integers(4)], a * d, d, r.uniform(.5, 1.25) * (1 + d / 900), hund=.03) if u < .8 else pon(piedras[r.integers(6)], a * d, d, .25 + 1.3 * u ** 9, hund=.3)
    def meseta(x, d, an, al, ag=0):       # talud abajo y pared arriba; `ag` la estrecha en aguja
        nt, t = 150, np.array([0, .18, .36, .46, .5, .56, .68, .8, .92, 1, 1.0]); f = np.array([1.75, 1.5, 1.27, 1.13, 1.0, .97, .96, .9, .89, .86, 0]); f = np.where(t > .4, f * (1 - ag * t), f); an_ = np.linspace(0, 2 * np.pi, nt, False); cx, cy = m(x, d); sd = x * .01; rr = 1 + .30 * ruido(np.cos(an_) * 1.3, np.sin(an_) * 1.3, 1, 2, sd) + .13 * ruido(np.cos(an_) * 7, np.sin(an_) * 7, 1, 2, sd); vs = []
        for tt, ff in zip(t, f): ro = an * ff * (rr + .07 * ruido(np.cos(an_) * 14, np.sin(an_) * 14 + tt * 3, 1, 2, sd) * (tt > .1)); top = 1 + .16 * ruido(np.cos(an_) * 1.7, np.sin(an_) * 1.7, 1, 3, sd + 3) * (tt > .45); vs.append(np.c_[cx + np.cos(an_) * ro, cy + np.sin(an_) * ro * .7, -OP[op]["baja"] - 4 + al * tt * top])
        nf = len(t); ii = np.c_[np.arange(nt * nf).reshape(nf, nt), np.arange(nf) * nt]; malla("mesa", np.vstack(vs), cara(ii), lejana)
    for a in ((330, 2300, 210, 120), (95, 2100, 60, 135, .35), (640, 4300, 420, 150), (1130, 5200, 60, 190, .5), (1215, 5300, 42, 150, .6), (1370, 5600, 330, 120), (2290, 3300, 330, 170), (2585, 1650, 130, 118), (2085, 5200, 50, 170, .5), (2010, 5600, 130, 90)): meseta(*a)
    for t in sitios(op):        # bloques que no se ven y dan la sombra
        x, d = m(t["x"], t["distancia"]); n_, al = t["edificio"], ALTO[t["edificio"]]; z = t["suelo"]
        if n_ in ("choza", "salon"): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, d, z)); bpy.context.object.scale = (RADIO[n_] * .9, RADIO[n_] * .9, al * .85); pie = []
        elif n_ == "tienda": bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.8, radius2=.9, depth=al, location=(x, d, z + al / 2)); pie = []
        elif n_ == "totem": bpy.ops.mesh.primitive_cylinder_add(radius=.9, depth=al, location=(x, d, z + al / 2)); pie = [(0, 0, 2.3, .4, 2, al * .8)]
        else: bpy.ops.mesh.primitive_cube_add(size=1, location=(x, d, z + 8)); bpy.context.object.scale = (3.4, 3.4, 3.6); pie = [(i * 1.5, j * 1.5, .16, .16, 7, 3.5) for i in (-1, 1) for j in (-1, 1)]
        ob = [bpy.context.object]
        for a, b_, sx, sy, sz, zz in pie: bpy.ops.mesh.primitive_cube_add(size=1, location=(x + a, d + b_, z + zz)); bpy.context.object.scale = (sx * 2, sy * 2, sz); ob.append(bpy.context.object)
        for o in ob: o.visible_camera = False
    for rad, al, z in ((.17, .75, .55), (.1, .24, 1.03)): bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=al, location=(.775, 4.75, z)); bpy.context.object.visible_camera = False       # y la del niño
    li = bpy.data.lights.new("sol", "SUN"); li.energy, li.color, li.angle = 5.5, (1, .50, .25), math.radians(1.2); o = bpy.data.objects.new("sol", li); el, a = math.radians(9), math.radians(52); o.rotation_euler = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), -math.sin(el))).to_track_quat("-Z", "Y").to_euler(); q.scene.collection.objects.link(o)
    def lejos(*_): q.scene.camera.data.clip_end = 20000       # si no, corta a 1000 m
    bpy.app.handlers.render_pre.append(lejos)
    cam = ((0, -1e-6, OJO), 36 * F / W, (HZ - H / 2) / W, (.16, .20, .29), .95); q.render(sal + ".png", mu, *cam, pct)
    ce = {o.name for o in cerca}
    for o in q.scene.objects:
        if o.type == "MESH" and o.name not in ce: o.hide_render = True
    q.render(sal + "-loma.png", 8, *cam, pct)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    json.dump(sitios(a[0]), open(a[1] + "-sitios.json", "w"), indent=1)
    if "--" in sys.argv: blender(a[0], a[1], *map(int, a[2:]))
    else: gris(a[0], a[1])
