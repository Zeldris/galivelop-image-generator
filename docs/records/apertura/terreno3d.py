"""P-hrfeqw: terreno 3D del fondo nuevo (ficha maktor-terreno), con la cámara del niño: vaguada en diagonal, muro de troncos destruido y suelo de batalla.
Solo numpy:  python terreno3d.py SALIDA   → SALIDA-sitios.json (edificios: base, distancia, escala; muro en pie; caídos), SALIDA-gris.png y SALIDA-fondo.png.
En Blender:  blender -b -P terreno3d.py -- SALIDA [%] [muestras]   → SALIDA.png (terreno solo, cielo transparente), SALIDA-fondo.png (distancia / 1000 m, en 16 bits)
             y las máscaras SALIDA-m-loma.png, -llano, -muro, -restos y -caidos (alfa: lo que se ve de cada capa), y -sangre, -senderos y -plaza (gris).
             Y SALIDA-limpio.png (sin armas ni caídos) y SALIDA-escena.json (para docs/metodo/coherencia.py).
Metros; la cámara está en (0, 0, 0,91) y mira hacia +y. El suelo del niño es z = 0."""
import functools, json, os, sys
import numpy as np
W, H, HZ, F, OJO = 2688, 1536, 808, 2613, .91
BAJA, BORDE, LADERA, PLAZA = 8, 7.2, 22, (960, 172, 17)       # metros que baja el llano, dónde acaba la loma, lo que tarda en bajar; plaza: x en el lienzo, distancia, radio
# grupo, edificio, x en el lienzo, distancia, ¿espejo?
SITIOS = [
    ("centro", "salon", 830, 186, 0), ("centro", "totem", 1121, 177, 0), ("torre1", "atalaya", 1251, 297, 0), ("torre2", "atalaya", 2623, 157, 1),
    ("g1", "choza", 189, 147, 1), ("g1", "tienda", 510, 159, 0), ("g2", "choza", 479, 276, 0), ("g2", "choza", 622, 260, 1),
    ("g2", "choza", 357, 254, 0), ("g3", "choza", 1390, 267, 0), ("g3", "tienda", 1482, 210, 1), ("g4", "choza", 2066, 130, 1),
    ("g4", "choza", 2273, 182, 0), ("g4", "tienda", 2411, 153, 1), ("g5", "choza", 2403, 270, 0), ("g5", "choza", 2503, 274, 1),
    ("g6", "choza", 2062, 322, 0), ("g6", "tienda", 2147, 298, 1), ("g7", "choza", 1015, 249, 1), ("g7", "tienda", 1222, 233, 0),]
CARCAVA = [(-700, 195), (0, 185), (200, 179), (330, 174)]; NINO = (.775, 4.75)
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
def curva(P, n=3, lienzo=True):
    P = np.array([m(*p) for p in P] if lienzo else P, float)
    for _ in range(n): P = np.vstack([P[:1], np.stack([P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75], 1).reshape(-1, 2), P[-1:]])
    return P
def franja(D, a, b): return slice(*np.searchsorted(D[:, 0], [a, b]))       # filas de la rejilla entre dos distancias
def dist(X, D, P, lim=26):
    """Distancia a una línea; más allá de `lim` no se calcula."""
    O = np.full(X.shape, 1e3, np.float32)
    for a, b in zip(P[:-1], P[1:]):
        f = franja(D, min(a[1], b[1]) - lim, max(a[1], b[1]) + lim); d = b - a; t = np.clip(((X[f] - a[0]) * d[0] + (D[f] - a[1]) * d[1]) / max(d @ d, 1e-6), 0, 1); O[f] = np.minimum(O[f], np.hypot(X[f] - a[0] - t * d[0], D[f] - a[1] - t * d[1]))
    return O
def anda(P, paso):       # puntos cada `paso` metros de una línea
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, L[-1], paso); return np.c_[np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1])]
@functools.cache
def cerco():
    """Línea cerrada del muro, un punto cada 0,4 m: rodea los grupos a unos 11 m; empieza y acaba en la brecha, por donde entra el sendero."""
    S = np.array([[*m(x, d), RADIO[n]] for _, n, x, d, _ in SITIOS]); c = S[:, :2].mean(0); v = S[:, :2] - c; a, l = np.arctan2(v[:, 1], v[:, 0]), np.hypot(*v.T) + S[:, 2] + 11; t = np.linspace(-np.pi, np.pi, 720, False)
    r = (l * np.exp(-((t[:, None] - a + np.pi) % (2 * np.pi) - np.pi) ** 2 / .5)).max(1); k = np.exp(-np.linspace(-2, 2, 41) ** 2); r = np.convolve(np.r_[r[-20:], r, r[:20]], k / k.sum(), "valid") + 1.6 * ruido(np.cos(t) * 5, np.sin(t) * 5, 1, 3, 4)
    P = c + np.c_[np.cos(t), np.sin(t)] * r[:, None]; P = np.roll(P, -int(np.argmin(np.abs(P[:, 0] / P[:, 1] * F + W / 2 - 1400) + 1e4 * (P[:, 1] > c[1]))), 0); return anda(np.vstack([P, P[:1]]), .4)
@functools.cache
def tramos():
    """Lo que queda en pie del muro: (primer poste, último), en tramos de 4 a 13 m; el resto son tocones, troncos caídos y huecos."""
    r = np.random.default_rng(23); n = len(cerco()); T = []; i = 24
    while i < n - 30:
        k = int(r.uniform(11, 35)); x, d = cerco()[min(i + k // 2, n - 1)]
        if d < 140 or not .05 < x / d < .25: T.append((i, min(i + k, n - 24)))       # al fondo, detrás de los brazos del niño, nada en pie
        i += k + int(r.uniform(42, 138))
    return T
@functools.cache
def caminos():
    """El sendero baja de la loma y entra en curva por la brecha a la plaza; de ella sale un ramal a cada grupo y otro hacia el horizonte."""
    px, pd, _ = PLAZA; bx, bd = cerco()[0]; b = bx / bd * F + W / 2
    R = [[(2100, 2.1), (1800, 4.3), (1560, 6), (1330, BORDE), (1240, 19), (1360, 52), (b, bd - 9), (b - 6, bd + 7), (1330, pd * .83), (1160, pd * .93), (px, pd)]]
    for g in sorted({t[0] for t in SITIOS} - {"centro", "torre1", "torre2"}):
        q = [t for t in SITIOS if t[0] == g]; x, d = np.mean([t[2] for t in q]), np.mean([t[3] for t in q]) - 5; n = 60 if x < px else -60; R.append([(px, pd), (px * .65 + x * .35 + n, pd * .55 + d * .45), (px * .3 + x * .7 - n, pd * .3 + d * .7 - 6), (x, d)])
    R.append([(px, pd), (px + 260, pd * 1.6), (px + 60, pd * 2.6), (px + 420, pd * 5)]); return [curva(c, 2) for c in R]
def guerra(X, D):
    """Cuánto se luchó en cada punto (0-1): la brecha, el sendero y la plaza; se apaga hacia los lados y hacia el niño."""
    bx, bd = cerco()[0]; px, pd = m(*PLAZA[:2]); C = caminos(); g = np.exp(-((X - bx) ** 2 + (D - bd) ** 2) / 19 ** 2); g = np.maximum(g, .7 * np.exp(-(dist(X, D, C[0]) / 9) ** 2) * s((D - 30) / 30)); g = np.maximum(g, .75 * s((PLAZA[2] * 1.6 - np.hypot(X - px, D - pd)) / 14))
    for P in C[1:-1]: g = np.maximum(g, .36 * np.exp(-(dist(X, D, P) / 6) ** 2))
    g = np.maximum(g, .34 * np.exp(-(dist(X, D, cerco()[::12]) / 7) ** 2)); return g * np.clip(1 + .5 * ruido(X, D, 13, 2, 21), .3, 1)
@functools.cache
def caidos():
    """Los caídos, todos orcos del poblado: cinco en el charco de la brecha, tres en la plaza, tres al final de un arrastre y tres sueltos. Devuelve (montón o −1, x, y, hacia dónde cae)."""
    bx, bd = cerco()[0]; px, pd = m(*PLAZA[:2])
    return [(0, bx + a, bd + b, c) for a, b, c in ((-5.3, -5.6, .15), (-1.7, -7.2, 3.3), (2.7, -5.9, -.2), (-3.2, -1.4, 2.9), (4.6, -2.2, .45))] + [(1, px + a, pd + b, c) for a, b, c in ((-4.5, -11, .2), (-.6, -13, 3.0), (3.4, -10.5, -.3))] + [(-1, *m(x, d), a) for x, d, a in ((1215, 105, .2), (1462, 107, 2.9), (2085, 99, .3), (1010, 121, 3.3), (2235, 110, .4), (880, 127, 2.8))]
@functools.cache
def rastros():
    """Rastros de sangre: (arrastre o goteo, puntos en metros, ancho). Cada arrastre va seguido hasta un cuerpo."""
    bx, bd = cerco()[0]; px, pd = m(*PLAZA[:2]); K = caidos(); fin = lambda i: tuple(np.add(K[i][1:3], (.3, .5))); return [
        ("arrastre", [(bx - 3, bd - 5), (bx - 5, bd - 14), m(1235, 113), fin(8)], .8), ("arrastre", [(bx + 3, bd - 5), (bx + 5.5, bd - 13), m(1468, 114), fin(9)], .8), ("arrastre", [m(2010, 124), m(2120, 114), m(2050, 106), fin(10)], .9), ("arrastre", [(px + 2, pd - 12), m(1060, 145), m(985, 132), fin(11)], .95),
        ("goteo", [m(900, 158), m(850, 148), fin(13)], .6), ("goteo", [(-2.0, 7.5), (-2.45, 6.2), (-2.3, 5.0), (-2.6, 4.1)], .05)]
def ladera(X, D):
    """La brecha sube hacia dentro y mira a la cámara: cuánto sube el suelo (m); ahí está el charco."""
    bx, bd = cerco()[0]; u = np.abs(X - bx) + ruido(X, D, 5, 2, 44); return (.17 * np.clip(D - bd + 11, 0, 13) - .09 * np.clip(bx - X, -7, 7) * s((D - bd + 11) / 6)) * s((10 - u) / 4) * s((bd + 9 - D) / 7)
def libre(x, d): return min(np.hypot(c[1] - x, c[2] - d) for c in caidos()) > 2.6 and np.hypot((x - cerco()[0][0]) / 9, (d - cerco()[0][1] + 4.5) / 6) > 1       # nada tapa a los caídos ni el charco
# huellas de la loma, de 0,29 m las del orco y 0,25 las de la bota (el pie del niño, 0,18); se pisan unas a otras: quién (orco descalzo o bota goirnte con clavos), por dónde va y su zancada. Salen y vuelven al poblado; ninguna a menos de un metro del niño
HUELLAS = [("orco", [(-.25, 7.3), (-.75, 6), (-1.15, 4.6), (-1.2, 3.5)], .74), ("bota", [(-1.0, 3.5), (-1.05, 4.6), (-.8, 5.8), (-.1, 7.3)], .6), ("bota", [(2.75, 7.2), (2.2, 5.9), (1.95, 4.6), (1.75, 3.6)], .6), ("orco", [(2.0, 3.7), (2.1, 4.9), (2.05, 6), (2.5, 7.3)], .78)]
def pisadas():
    for q, P, z in HUELLAS:
        P = anda(curva(P, 3, False), z / 2)
        for i, (c, t) in enumerate(zip(P[:-1], np.diff(P, axis=0))):
            t = t / np.hypot(*t); la = i % 2 * 2 - 1; c = c + np.array([t[1], -t[0]]) * la * (.15 if q == "orco" else .11)
            if np.hypot(*(c - NINO)) > 1.2: yield q, c, t, la
def costra(X, D):
    """Tierra dura de la loma: placas agrietadas a distinta altura, algunas levantadas o saltadas. Devuelve el relieve (m) y la grieta (0-1)."""
    f = D[:, 0] < BORDE + 3; x, d = (X[f] + .10 * ruido(X[f], D[f], .5, 3, 45)) / .36, (D[f] + .10 * ruido(X[f], D[f], .5, 3, 46)) / .36; i, j = np.floor(x).astype(int), np.floor(d).astype(int); A = np.full(x.shape, 9., np.float32); B = A.copy(); pl = np.zeros_like(A); az = lambda a, b, k: RET[(b * 7 + k * 31) & 255, (a * 5 + k * 17) & 255] * .5 + .5
    for a in range(-1, 2):
        for b in range(-1, 2): c, e = i + a, j + b; u, v = x - c - .1 - .8 * az(c, e, 1), d - e - .1 - .8 * az(c, e, 2); q = np.hypot(u, v); n = q < A; B = np.where(n, A, np.minimum(B, q)); A = np.where(n, q, A); pl = np.where(n, (az(c, e, 3) - .5) * .012 + .022 * ((az(c, e, 4) - .5) * u + (az(c, e, 5) - .5) * v) - .016 * (az(c, e, 6) > .86), pl)
    zo = s((ruido(X[f], D[f], 1.5, 3, 47) + .75) / .5) * s((BORDE + 2.5 - D[f]) / 2)
    for _, c, _, _ in pisadas(): w = franja(D[f], c[1] - .35, c[1] + .35); zo[w] *= .12 + .88 * s((np.hypot(X[f][w] - c[0], D[f][w] - c[1]) - .14) / .2)        # la huella manda sobre la grieta
    g = s((.07 * (.3 + .7 * zo) * (1 + .6 * ruido(x, d, .6, 2, 49)) - B + A) / .05) * zo; Z, G = np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32); Z[f] = pl * zo - .015 * g; G[f] = g; return Z, G
def marcas(X, D):
    """Lo que la batalla hizo en el suelo: relieve en metros y cuánto hay de hollín, ceniza, tierra removida y sangre seca."""
    r = np.random.default_rng(31); G = guerra(X, D); Z, ho, re, sa, cl = (np.zeros(X.shape, np.float32) for _ in range(5)); S = np.array([[*m(x, d), RADIO[n]] for _, n, x, d, _ in SITIOS]); K = caidos(); V = np.array([c[1:3] for c in K])
    def hoyo(x, d, R, h, ne=0.):       # h > 0, hoyo con su reborde; h < 0, montón de tierra
        f = franja(D, d - R * 2, d + R * 2); q = np.hypot(X[f] - x, D[f] - d) / R; q = q * (1 + .22 * ruido(X[f], D[f], R * .9, 2, 22)); Z[f] += -h * s(1.12 - q) + max(h, 0) * .45 * np.exp(-((q - 1.15) / .22) ** 2); re[f] = np.maximum(re[f], s((1.9 - q) / .7)); ho[f] = np.maximum(ho[f], ne * s((1.5 - q) / .8))
    def mancha(x, d, R, ma=1., al=1.): f = franja(D, d - R * 2, d + R * 2); q = np.hypot((X[f] - x) / al, D[f] - d) / R * (1 + .45 * ruido(X[f], D[f], R * .7, 3, 34)); sa[f] = np.maximum(sa[f], ma * s((1.15 - q) / .3))
    def surco(P, an, h): l = dist(X, D, P, 6) / an; l = l * (1 + .3 * ruido(X, D, an * 4, 2, 24)); Z[...] += -h * s(1.3 - l) + h * .5 * np.exp(-((l - 1.35) / .35) ** 2); re[...] = np.maximum(re, .8 * s(2.2 - l)); return l
    (bx, bd), (px, pd) = cerco()[0], m(*PLAZA[:2]); p = np.c_[r.uniform(-130, 150, 9000), r.uniform(50, 380, 9000)]; i = np.searchsorted(D[:, 0], p[:, 1]); j = np.searchsorted(X[0] / D[0], p[:, 0] / p[:, 1]); k = (j > 0) & (j < X.shape[1]); g = np.where(k, G[i, np.minimum(j, X.shape[1] - 1)], 0) ** 1.6; k = r.uniform(size=9000) < g * .2; n = 0
    for (x, d), e in zip(p[k], g[k]):
        if n < 190 and (np.hypot(S[:, 0] - x, S[:, 1] - d) > S[:, 2] * 1.5 + 2).all() and np.hypot(*(V - (x, d)).T).min() > 4: R = r.uniform(.7, 1.6) + 2.1 * e * r.uniform() ** 2; u = r.uniform(); hoyo(x, d, R, R * (.3 if u < .68 else -.24), .8 * (r.uniform() < .4)); n += 1
    for x, d, R, h in ((bx - 7, bd - 9, 2.6, .5), (bx + 5, bd - 3, 2.2, .5), (bx + 6, bd + 9, 2.4, .5), (bx + 11, bd + 3, 2.2, -.7), (bx - 11, bd - 5, 2.6, -.8), (-9, 74, 3.2, .8), (3, 72, 2.2, .6)): hoyo(x, d, R, h, .7)
    for k in range(9): a = r.uniform(-.7, .7) + np.pi / 2; l = r.uniform(6, 16); c = np.array([bx, bd]) + r.normal(size=2) * [10, 12]; u = np.array([np.cos(a), np.sin(a)]) * l / 2; surco(np.array([c - u, c + [1, 0], c + u]), r.uniform(.25, .5), .3)
    Z += ruido(X, D, .3, 3, 42) * .018 * s((.55 - dist(X, D, caminos()[0], 2)) / .3) * (D < 12)       # pisado
    lej = D > 40; cl = s((1.25 - np.hypot((X - bx) / 11, (D - bd + 4.5) / 9) + .2 * ruido(X, D, 3, 3, 43)) / .35) * lej
    for q, P, an in rastros():
        P = curva(P, 2, False)
        if q == "arrastre": l = dist(X, D, P, 8) / an; cl = np.maximum(cl, s((3.6 - l + ruido(X, D, 2, 2, 43) * .7) / 1.4)); sa = np.maximum(sa, s((1 - l * (1 + .28 * ruido(X, D, 1.6, 3, 24))) / .25) * (.8 + .2 * s(ruido(X, D, .8, 2, 35) + .6)))
        else:
            for c in anda(P, an * 3.2): mancha(*(c + r.normal(size=2) * an * .8), an * r.uniform(.5, 1.15), .95, r.uniform(1, 1.6))
    for c in K: f = franja(D, c[2] - 6, c[2] + 6); cl[f] = np.maximum(cl[f], s((4.2 - np.hypot(X[f] - c[1], D[f] - c[2])) / 1.8))
    Z *= 1 - .9 * cl; ho *= 1 - cl; re *= 1 - .85 * cl; pl = s((PLAZA[2] + 1 - np.hypot(X - px, D - pd)) / 3); ho *= 1 - .8 * pl; re *= 1 - .6 * pl; Z *= 1 - .7 * pl
    mancha(bx - .3, bd - 4.6, 3.3, 1, 1.5); mancha(bx - 3.6, bd - 7, 1.5, 1, 1.4); mancha(bx + 3.8, bd - 3, 1.6, 1, 1.3); v = np.array([c[1:3] for c in K if c[0] == 1]); mancha(v[:, 0].mean(), v[:, 1].mean() - 1, 2.1, 1, 1.9)       # el charco de la brecha y el de la plaza
    for c in K[8:]: mancha(c[1] + .4, c[2] - .7, 1.3, 1, 1.3)
    Z += G * (ruido(X, D, 2.1, 3, 23) * .13 + .07 * np.abs(ruido(X, D, .9, 2, 25))) * (1 - .85 * cl); re = np.maximum(re, s((G - .25) / .5) * s(ruido(X, D, 5, 3, 26) + .6) * (1 - .85 * np.maximum(cl, pl))); ho = np.maximum(ho, .85 * s((G * 1.25 + ruido(X, D, 6, 3, 27) * .7 - .95 - .5 * s((PLAZA[2] + 2 - np.hypot(X - px, D - pd)) / 3)) / .25) * (1 - cl)); ce = s((G + ruido(X, D, 6, 3, 28) * .7 - .78) / .35) * (1 - np.maximum(cl, pl))
    h, gr = costra(X, D); Z += h; ho = np.maximum(ho, .55 * gr)
    for n, (q, c, t, la) in enumerate(pisadas()):
        f = franja(D, c[1] - .35, c[1] + .35); e = .69 if q == "orco" else .74; x, y = X[f] - c[0], D[f] - c[1]; ro = 1 + .30 * ruido(X[f], D[f], .05, 2, 37); u, v = (x * t[0] + y * t[1]) / e, (x * t[1] - y * t[0]) * la / e; el = lambda a, b, A, B: np.hypot((u - a) / A, (v - b) / B)       # u hacia la punta, v hacia fuera
        if q == "orco": k = np.minimum(np.minimum(el(-.12, 0, .085, .062), el(.055, .005, .105, .098)), el(-.04, .018, .11, .055)); de = np.minimum.reduce([el(.185 - .009 * i * i, -.075 + .043 * i, .034 - .003 * i, .024 - .002 * i) for i in range(5)]); k = k * ro; h = .013 * s((1.1 - k) / .3) + .012 * s((1.1 - de) / .35)
        else: k = np.minimum(el(.06, 0, .115, .056), el(-.105, 0, .058, .047)); k = np.where((u > -.06) & (u < -.035), 9, k * ro); cv = np.hypot(u / .037 - np.round(u / .037), v / .034 - np.round(v / .034)); h = .009 * s((1.1 - k) / .2) + .009 * (k < .92) * s((.42 - cv) / .14)
        h = h * (.55 + .45 * (n * 7 % 5) / 4); Z[f] += -h + .003 * np.exp(-((k - 1.25) / .16) ** 2) * ro; ho[f] = np.maximum(ho[f], .4 * s(h / .016))
    return Z, ho, ce, re, sa, cl
def roto(X, D):
    """Dónde se ha venido abajo el bancal (0-1): ahí es una rampa de tierra con bloques. Nunca junto a un edificio, ni en la plaza."""
    q = s((ruido(X, D, 24, 3, 36) - .02) / .25)
    for _, n, x, d, _ in SITIOS: x, d = m(x, d); q = q * s((np.hypot(X - x, D - d) - RADIO[n] * 2) / 6)
    px, pd = m(*PLAZA[:2]); return q * s((420 - D) / 60) * s((np.hypot(X - px, D - pd) - PLAZA[2] * 1.3) / 8)
def llano(X, D, liso=False):
    """Vaguada: sube de abajo a la izquierda a arriba a la derecha, en bancales de roca. Detrás del niño no pasa del horizonte; la cresta empieza a su derecha."""
    az = X / np.maximum(D, .1); z = -BAJA + ruido(X, D, 75, 2) * 1.1 + ruido(X, D, 17, 2, 3) * .28; t = .088 * X + .016 * (D - 180) + ruido(X, D, 48, 2, 7) * 1.3; z = z + np.clip(t, -7, 15 + ruido(X, D, 90, 2, 5) * 2.5)
    te = -2.2 + 21 * s((az - .245) / .17); z = te - np.logaddexp(0, (te - z) / 1.1) * 1.1; q = z / 3.1 + ruido(X, D, 6, 3, 31) * .13 + ruido(X, D, 1.7, 2, 32) * .04; e = np.floor(q); z = z - .3 if liso else z * .22 + .78 * 3.1 * (e + s((q - e - .80) / .09) + .4); lejos = s((D - 480) / 500); return z * (1 - lejos) - 9 * lejos
def alto(X, D):
    X, D = np.asarray(X, np.float32), np.asarray(D, np.float32); q = roto(X, D); z = llano(X, D) * (1 - q) + (llano(X, D, True) + ruido(X, D, 4, 3, 39) * .22) * q; c = dist(X, D, curva(CARCAVA)) + ruido(X, D, 9, 2, 9) * 2.2; z = z - 6 * s((8 - c) / 3); px, pd = m(*PLAZA[:2]); z0 = llano(np.float32(px), np.float32(pd)); q = s((PLAZA[2] * 1.5 - np.hypot(X - px, D - pd)) / (PLAZA[2] * .6)); z = z * (1 - q) + z0 * q
    for _, n, x, d, _ in SITIOS: sx, sd = m(x, d); q = s((RADIO[n] * 2 - np.hypot(X - sx, D - sd)) / RADIO[n]); z1 = z0 if n in ("salon", "totem") else llano(np.float32(sx), np.float32(sd)); z = z * (1 - q) + z1 * q
    az = X / np.maximum(D, .1); b = BORDE * (1 + .17 * ruido(az, az * 0, .16, 3, 2) + .08 * ruido(X, D, 1.1, 2, 4)); q = s((b + LADERA - D) / LADERA) ** 1.15      # la loma del niño
    z = z + ladera(X, D); lo = ruido(X, D, 2.3, 3, 6) * .035 * s((np.hypot(X - NINO[0], D - 4.9) - .7) / 1.5) + (.13 * s((az - .36) / .2) - .16 * s((-az - .06) / .25)) * s((D - 5) / 3); return z * (1 - q) + lo * q
def rejilla(c=None):
    D = np.concatenate([np.geomspace(1.6, 3, 40, False), np.geomspace(3, 9, 760, False), np.geomspace(9, 60, 170, False), np.geomspace(60, 420, 950, False), np.geomspace(420, 9000, 150)]); a = np.linspace(-W / 2 / F, W / 2 / F, c) if c else np.r_[np.linspace(-.95, -.53, 110, False), np.linspace(-.53, .53, 1400, False), np.linspace(.53, .75, 60)]
    Y = np.repeat(D[:, None], len(a), 1).astype(np.float32); X = (Y * a[None]).astype(np.float32); M = marcas(X, Y); return X, Y, alto(X, Y) + M[0] + ruido(X, Y, 3.1, 3, 8) * .07 * s((Y - 9) / 20), M[1:]
def zs(X, Y, Z, x, d): return Z[np.minimum(np.searchsorted(Y[:, 0], d), len(Z) - 1), np.minimum(np.searchsorted(X[0] / Y[0], np.asarray(x) / d), Z.shape[1] - 1)]       # altura del suelo ya hecho
def colocacion():
    L = []
    for g, n, x, d, e in SITIOS: z = float(alto(*[np.array([[v]]) for v in m(x, d)])[0, 0]); L.append(dict(grupo=g, edificio=n, x=x, y=round(HZ + F * (OJO - z) / d, 1), distancia=d, suelo=round(z, 2), px_m=round(F / d, 2), espejo=e))
    K = [dict(monton=k, x=round(W / 2 + F * x / d), y=round(HZ + F * (OJO - float(alto(np.array([[x]]), np.array([[d]]))[0, 0])) / d), distancia=round(float(d), 1)) for k, x, d, _ in caidos()]; return dict(edificios=L, caidos=K, muro_en_pie=round(sum(b - a for a, b in tramos()) / len(cerco()), 3))
def color(X, D, Z, M):
    """Color y aspereza de cada punto; qué parte está pisada, quemada o removida, y dónde hay pared de roca."""
    ho, ce, re, sa, cl = (v[..., None] for v in M); T = lambda *c: np.array(c, np.float32); v = s(ruido(X, D, 11, 4, 1) * .5 + .5)[..., None]; C = T(.155, .060, .035) * (1 - v) + T(.33, .145, .080) * v; ma = s((ruido(X, D, 24, 3, 12) - .25) / .5)[..., None] * .4 * (D > 40)[..., None]; C = C * (1 - ma) + T(.150, .115, .050) * ma
    gy, gx = np.gradient(Z); pe = np.hypot(gx / np.gradient(X, axis=1), gy / np.gradient(D, axis=0)); r = s((pe - .42) / .35)[..., None] * (D > 30)[..., None]; est = (.62 + .3 * np.sin(Z * 9 + ruido(X, D, 6) * 2) + .25 * ruido(X, D, 1.6, 2, 33))[..., None]; C = C * (1 - r) + T(.215, .075, .046) * est * r; q = np.zeros(X.shape)
    for i, P in enumerate(caminos()): an = np.interp(D, [0, 6, 30, 60], [.25, .3, 1, 3.6 if i == 0 else 2.7]) * (1 + .25 * ruido(X, D, 3.5, 2, 13) + .8 * ruido(X, D, .55, 3, 40) * s((20 - D) / 8)); q = np.maximum(q, s((an - dist(X, D, P)) / (an * .6) + .5) * .95)
    q = q * (.62 + .38 * s((ruido(X, D, 8, 2, 29) + .55 - guerra(X, D) * .25) / .35)); q = q * (1 - .75 * s((ruido(X, D, .8, 3, 41) + .1) / .4) * s((20 - D) / 8)) * (1 - .45 * re[..., 0]); cam = q; px, pd = m(*PLAZA[:2]); rp = np.hypot(X - px, D - pd) + ruido(X, D, 5, 2, 14) * .9; pla = s((PLAZA[2] - rp) / 1.6) * (.85 + .15 * s((rp - PLAZA[2] + 4) / 2)); q = np.maximum(q, pla * (1 - .25 * re[..., 0]))       # a trozos; la plaza, un disco con el borde más claro
    for _, n, x, d, _ in SITIOS: sx, sd = m(x, d); q = np.maximum(q, .5 * s((RADIO[n] * 1.6 - np.hypot(X - sx, D - sd)) / RADIO[n]))
    q = np.maximum(q, cl[..., 0] * (.52 + .2 * ruido(X, D, 3, 3, 48)))[..., None] * (1 - .7 * r); mez = lambda C, c, k: C * (1 - k) + c * k; C = mez(C, T(.82, .57, .42) * (.85 + .3 * v), q * np.interp(D, [7, 20], [.45, 1])[..., None]); C = mez(C, T(.17, .074, .045), .5 * re); C = mez(C, T(.25, .225, .205), .6 * ce * (1 - r)); C = mez(C, T(.030, .024, .022), .75 * ho); fu = .8 * s((5 - rp) / 3)[..., None]; C = mez(C, T(.045, .04, .038), fu); C = mez(C, T(.17, .008, .005), .95 * sa)
    return np.dstack([C * np.interp(D, [0, 3, 8, 70], [.36, .38, .52, 1])[..., None], .95 - .5 * sa]), np.maximum.reduce([q, re, ho, ce, fu, sa])[..., 0], r[..., 0], np.dstack([cam, pla])       # cerca, tan oscuro como el niño
def gris(sal):
    """Vista rápida sin Blender: el terreno con luz rasante, el muro en rayas y los caídos en puntos."""
    from PIL import Image, ImageDraw
    X, Y, Z, M = rejilla(896); C = color(X, Y, Z, M)[0][..., :3]; c = X.shape[1]; y = np.minimum.accumulate(HZ + F * (OJO - Z) / Y, 0); k = np.stack([np.searchsorted(-y[:, i], -np.arange(H)) for i in range(c)], 1); v = k < len(Y); k = np.minimum(k, len(Y) - 1); i = np.arange(c)[None]
    gy, gx = np.gradient(Z); N = np.dstack([-gx / np.gradient(X, axis=1), -gy / np.gradient(Y, axis=0), np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2)[..., None]; lu = np.clip(N @ np.array([-.75, .5, .35]), 0, 1); R = np.where(v[..., None], (C[k, i] * (.25 + 1.6 * lu[k, i])[..., None]).clip(0, 1) ** .45 * 255, 150)
    I = Image.fromarray(R.clip(0, 255).astype(np.uint8)).resize((W, H)); d = ImageDraw.Draw(I); en = np.zeros(len(cerco()), bool)
    for a, b in tramos(): en[a:b] = True
    for (x, q), e in zip(cerco(), en): z = zs(X, Y, Z, x, q); u = W / 2 + F * x / q; d.line([(u, HZ + F * (OJO - z) / q), (u, HZ + F * (OJO - z - (1.8 if e else .3)) / q)], fill=(40, 20, 15) if e else (110, 60, 45), width=4)
    for _, x, q, _ in caidos(): u, w = W / 2 + F * x / q, HZ + F * (OJO - zs(X, Y, Z, x, q)) / q; d.ellipse((u - 1.1 * F / q, w - .4 * F / q, u + 1.1 * F / q, w), fill=(70, 80, 60))
    I.save(sal + "-gris.png"); Image.fromarray(np.where(v, Y[:, 0][k], 0).clip(0, 1000) / 1000 * 65535).convert("I").resize((W, H), Image.NEAREST).convert("I;16").save(sal + "-fondo.png")
# --- piezas: cada una devuelve una Pila en torno al origen, tendida a lo largo de x. Color: rojo, verde, azul, aspereza y sangre
MAD, QUE, TOC = (.14, .075, .042, .9, 0), (.022, .018, .016, .95, 0), (.27, .16, .09, .95, 0); HUE, HIE, ALE, CUE, FIB, PIEL, SAN = (.46, .38, .27, .75, 0), (.035, .033, .034, .5, 0), (.20, .205, .22, .42, 0), (.075, .038, .024, .9, 0), (.30, .22, .12, .95, 0), (.20, .21, .12, .8, 0), (.11, .008, .006, .35, 1)
class Pila:
    """Mallas de cuadriláteros que se juntan en una."""
    def __init__(o): o.V, o.Q, o.C, o.n, o.N = [], [], [], 0, []       # N: nombre de cada pieza, para escena.py
    def rej(o, V, col):       # rejilla de puntos (filas, columnas, 3)
        a, b = V.shape[:2]; i = np.arange(a * b).reshape(a, b) + o.n; o.V.append(V.reshape(-1, 3)); o.Q.append(np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)); o.C.append(np.broadcast_to(np.asarray(col, float), (a, b, 5)).reshape(-1, 5)); o.n += a * b; return o
    def tubo(o, P, R, col, k=7):       # tronco, palo, hueso o miembro: una línea con su grueso en cada punto
        P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), len(P)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [0, .05, 1] if abs(t[:, 2]).mean() < .8 else [1, 0, .05]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u); a = np.linspace(0, 2 * np.pi, k + 1)
        V = P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]); c = np.asarray(col, float); return o.rej(np.concatenate([P[:1, None].repeat(k + 1, 1), V, P[-1:, None].repeat(k + 1, 1)]), c if c.ndim == 1 else np.r_[c[:1], c, c[-1:]][:, None])
    def hoja(o, L, M, g, col): L, M = np.asarray(L, float), np.asarray(M, float); n = np.array([0, 0, g]); return o.rej(np.stack([L + n, M, L - n, L + n], 1), col)       # hoja con lomo L y filo M
    def mete(o, p, xyz, rz=0., ry=0., rx=0., e=1.):
        c, n = np.cos, np.sin; R = np.array([[c(rz), -n(rz), 0], [n(rz), c(rz), 0], [0, 0, 1]]) @ np.array([[c(ry), 0, n(ry)], [0, 1, 0], [-n(ry), 0, c(ry)]]) @ np.array([[1, 0, 0], [0, c(rx), -n(rx)], [0, n(rx), c(rx)]])
        o.V.append(np.vstack(p.V) @ R.T * e + np.asarray(xyz, float)); o.Q.append(np.vstack(p.Q) + o.n); o.C.append(np.vstack(p.C)); o.n += p.n; return o
    def junta(o): return np.vstack(o.V), np.vstack(o.Q), np.vstack(o.C)
recta = lambda a, b, n=6: np.linspace(a, b, n)
def asta(l, r, col, r0, comba=.02): P = recta((-l / 2, 0, 0), (l / 2, 0, 0), 9); P[:, 1] += comba * l * np.sin(np.linspace(0, 3.1, 9)) + r0.normal(size=9) * r * .15; return P, r * (1 + .12 * r0.normal(size=9)), col
def hacha(r):       # hierro negro, mellada, mango de madera con tiras de cuero (hacha-guerra-maktor-rota)
    p = Pila().tubo(*asta(1.35, .027, MAD, r))
    for x in (-.5, -.42, -.35, .1, .17, .24): p.tubo(recta((x, 0, 0), (x + .055, 0, 0), 3), .036, CUE)
    n = 26; t = np.linspace(-1, 1, n); me = np.abs(r.normal(size=n)) * .025 * (r.uniform(size=n) < .5); L = np.c_[.52 + .085 * t, np.full(n, .02), 0 * t]; M = np.c_[.52 + .30 * t + .05 * t * t, .40 - .13 * t * t - me, 0 * t]; A = (L * .35 + M * .65); A[:, 2] = 0; p.rej(np.stack([L + [0, 0, .035], A + [0, 0, .018], M, A - [0, 0, .018], L - [0, 0, .035], L + [0, 0, .035]], 1), HIE)
    p.hoja(M[::4] * [1, .88, 1], M[::4], .004, SAN); k = np.linspace(-1, 1, 7); return p.hoja(np.c_[.52 + .07 * k, 0 * k - .02, 0 * k], np.c_[.52 + .10 * k, -.17 + .1 * np.abs(k), 0 * k], .03, HIE)
def maza(r):       # maza-orca-banner: bola de piedra agrietada con pinchos de hierro negro, cuello remachado y mango de madera con cuero; 1,15 m, cabeza de 31 cm
    r.normal(size=14); q = np.random.default_rng(5); az = q.normal(size=(40, 3)); az /= np.linalg.norm(az, axis=1)[:, None]; hx = .42; p = Pila().tubo(*asta(1.0, .027, MAD, q, .012)); p.V[0][:, 0] -= .075        # `r` gasta lo mismo que antes: lo demás de la escena no se mueve
    a, b = np.meshgrid(np.linspace(0, np.pi, 70), np.linspace(0, 2 * np.pi, 120), indexing="ij"); U = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1)
    def radio(u): c = np.clip(u @ az[:18].T, .3, 1); return np.minimum((np.linspace(.138, .158, 18) / c).min(-1), .16)        # caras de piedra picada
    k = np.sort(u_ := U @ az[18:].T, -1); gr = s(1 - (k[..., -1] - k[..., -2]) / .05); gr[:, -1] = gr[:, 0]; R = radio(U) - .016 * gr; C = np.zeros(U.shape[:2] + (5,)); C[...] = (.235, .18, .13, .92, 0); C[..., :3] *= (.75 + .5 * q.uniform(size=22)[u_.argmax(-1)])[..., None]; C[..., :3] = C[..., :3] * (1 - gr[..., None]) + np.array([.035, .006, .005]) * gr[..., None]
    o = np.array([hx, 0, 0]); p.rej(U * R[..., None] + o, C)
    i = np.arange(17); x = 1 - 2 * (i + .5) / 17; f = i * 2.39996; D = np.c_[x, np.sqrt(1 - x * x) * np.cos(f), np.sqrt(1 - x * x) * np.sin(f)] + q.normal(size=(17, 3)) * .09; D /= np.linalg.norm(D, axis=1)[:, None]
    for j, u in enumerate(D[D[:, 0] > -.72]):        # pinchos gruesos y desiguales, con arandela; dos partidos
        ra, l, g = radio(u), q.uniform(.075, .135), q.uniform(.85, 1.2); p.tubo([o + u * (ra - .015), o + u * (ra + .002), o + u * (ra + .006)], [.038 * g, .038 * g, .031 * g], HIE, 9)
        w = q.normal(size=3) * .006; p.tubo([o + u * ra, o + u * (ra + l * .45) + w, o + u * (ra + l * (.5 if j in (4, 9) else 1))], [.030 * g, .018 * g, .014 * g if j in (4, 9) else .002], HIE, 8)
    for g in np.arange(0, 6.2, 1.571) + .4:        # cuatro lengüetas de hierro que abrazan la piedra desde el cuello
        t = np.linspace(2.95, 1.95, 7); L = np.stack([np.stack([np.cos(t), np.sin(t) * np.cos(g + w / np.maximum(np.sin(t), .2)), np.sin(t) * np.sin(g + w / np.maximum(np.sin(t), .2))], -1) for w in (-.13, 0, .13)], 1); p.rej(L * (.166 * np.array([.96, 1.02, .96]))[None, :, None] + o, HIE)
    p.tubo([(.13, 0, 0), (.14, 0, 0), (.27, 0, 0), (.285, 0, 0)], [.036, .046, .056, .05], HIE, 12)
    for g in np.arange(0, 6.2, .9): p.tubo([(.2, .045 * np.cos(g), .045 * np.sin(g)), (.2, .064 * np.cos(g), .064 * np.sin(g))], [.011, .006], ALE, 5)
    for x in np.r_[np.arange(-.5, -.12, .042), .04, .08]: d = q.normal() * .006; p.tubo([(x, 0, 0), (x + .006, 0, d), (x + .034, 0, -d), (x + .044, 0, 0)], [.033, .037, .036, .032], CUE, 9)        # cuero enrollado en la empuñadura y bajo el cuello
    p.tubo(recta((-.1, 0, 0), (-.07, 0, 0), 3), .038, HIE, 10); p.tubo([(-.585, 0, 0), (-.58, 0, 0), (-.54, 0, 0), (-.52, 0, 0)], [.03, .042, .044, .032], HIE, 10)
    for d in (-1, 1): p.tubo([(-.5, 0, -.02), (-.56, .07 * d, -.03), (-.62, .09 * d + .03, -.035)], [.011, .009, .003], CUE, 5)        # cabos sueltos
    return p
def lanza(r, l=2.3):       # punta de hueso atada con fibra
    p = Pila().tubo(*asta(l, .024, MAD, r)); t = np.linspace(0, 1, 9); a = .062 * np.sin(np.pi * np.clip(t * .8 + .2, 0, 1)) + .002; L = np.c_[l / 2 - .03 + .36 * t, 0 * t, 0 * t]
    for g in (-1, 1): p.hoja(L, L + np.c_[0 * t, g * a, 0 * t], .017, HUE)
    return p.tubo(recta((l / 2 - .13, 0, 0), (l / 2 + .02, 0, 0), 4), .038, FIB)
def pica(r):       # goirnte, quebrada: dos trozos de asta gris y la punta larga
    p = Pila().tubo(*asta(1.9, .024, ALE, r, .004)); t = np.linspace(0, 1, 5); L = np.c_[.95 + .5 * t, 0 * t, 0 * t]
    for g in (-1, 1): p.hoja(L, L + np.c_[0 * t, g * (.035 * (1 - t) + .001), 0 * t], .014, ALE)
    q = Pila().tubo(*asta(1.3, .024, ALE, r, .01)); p.mete(q, (-1.55, .22, .01), .5)
    for k in range(4): p.tubo([(-.93, 0, 0), (-1.06 - .03 * k, .012 * (k - 1.5), .01 * (k % 2))], [.009, .001], TOC, 4)
    return p
def escudo(r):       # escudo de torre goirnte, curvado y partido de arriba abajo: dos trozos
    p = Pila()
    for g, c0, c1, dx, gi in ((1, -1., .12, 0, 0), (-1, .18, 1., .13, .28)):
        v = np.linspace(0, 1, 13); u = np.linspace(-.58, .58, 17); q = Pila(); ro = .09 * r.normal(size=17).cumsum() * .25; U, V = np.meshgrid(u, v, indexing="ij"); a, b = (c0, c1 + ro) if g > 0 else (c0 + ro, c1); S = np.broadcast_to(np.asarray(a).reshape(-1, 1) * (1 - v) + np.asarray(b).reshape(-1, 1) * v, U.shape); E = lambda f: np.stack([U * (1 - .05 * S ** 2), .37 * f * np.sin(S * .95) / .95, .37 * f * (np.cos(S * .95) - .8)], -1)
        q.rej(E(1.06), ALE); q.rej(E(.99), CUE); q.rej(np.stack([E(1.06)[:, 0], E(.99)[:, 0]], 1), ALE); q.rej(np.stack([E(1.06)[:, -1], E(.99)[:, -1]], 1), ALE)
        for k in (0, -1): q.tubo(E(1.04)[k], .018, HIE, 5)
        q.tubo(E(1.04)[:, 0 if g > 0 else -1], .018, HIE, 5); p.mete(q, (dx, -dx, 0), gi, 0, gi * .6)
    return p.mete(Pila().tubo([(-.1, 0, .06), (0, 0, .11), (.1, 0, .06)], [.06, .1, .06], HIE, 9), (0, 0, .03))
def estandarte(r):       # palo partido, travesaño y paño rasgado con el colmillo mellado en ceniza
    p = Pila().tubo(*asta(3.6, .05, MAD, r)); p.tubo([(1.55, -.65, .03), (1.55, 0, .07), (1.6, .6, .02)], .035, MAD); n = 22; u, v = np.meshgrid(np.linspace(-.6, .55, n), np.linspace(0, 1, n), indexing="ij"); la = 1.35 - .5 * np.abs(r.normal(size=n)) * (r.uniform(size=n) < .6); V = np.stack([1.52 - v * la[:, None], u, .05 - .25 * v + .07 * np.sin(u * 9 + v * 3)], -1); C = np.zeros((n, n, 5)) + np.array([.13, .03, .022, .95, 0])
    C[(np.abs(u - .22 * (v - .2) ** 2 * 3) < .17 * (1 - v * 1.25)) & (v > .12) & (v < .75) & ~((v > .4) & (v < .47) & (u > .02))] = (.5, .46, .4, .95, 0); return p.rej(V, C)
def caido(r, k):       # un orco tendido: solo el bulto
    p = Pila(); ab = [.16, .5, .3, .1][k % 4]; do = [0, .5, .15, .9][k % 4]; p.tubo([(-.1, 0, .17), (.15, 0, .2), (.5, .02, .25), (.75, 0, .2)], [.17, .2, .27, .13], PIEL, 9); p.tubo([(.75, 0, .17), (.93, .04, .16), (1.08, .05, .14)], [.1, .145, .09], [PIEL, PIEL, QUE], 8); p.tubo([(-.3, 0, .15), (-.05, 0, .18), (.1, 0, .19)], [.2, .225, .215], CUE, 9)
    for g in (-1, 1): d = do * (g > 0); ro = np.array([-.62, g * (.13 + ab * .6 + d * .3), .13 + d * .12]); p.tubo([(-.15, g * .1, .15), ro, ro + [-.5 + d * .55, g * (ab * .4 - d * .1), -.04 - d * .1], ro + [-.62 + d * .6, g * (ab * .4 + .05), -.03 - d * .08]], [.125, .09, .07, .04], PIEL)
    g = 1 if k % 2 else -1; p.tubo([(.6, g * .2, .22), (.72 - .3 * do, g * .55, .1), (1.05 - .7 * do, g * (.8 + .1 * ab), .07), (1.15 - .7 * do, g * .86, .06)], [.09, .07, .055, .05], PIEL); return p.tubo([(.55, -g * .22, .2), (.25, -g * .38, .1), (.0, -g * .36, .08)], [.09, .065, .05], PIEL)
def muro(r, z):
    """Troncos en bruto, cada uno distinto: los tramos en pie, con su travesaño atado; el resto, tocones a saltos, caídos cruzados y huecos."""
    P = cerco(); n = len(P); o = Pila(); en = np.zeros(n, bool); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; nor = np.c_[-t[:, 1], t[:, 0]]; brecha = np.minimum(np.arange(n), n - np.arange(n)) * .4
    def tronco(l, ra, pta, col, k=8):       # a lo largo de z; pta: afilado o astillado
        h = np.linspace(0, 1, 7); Q = np.c_[r.normal(size=7).cumsum() * .034 * l, r.normal(size=7).cumsum() * .034 * l, h * l - .25]; R = ra * (1.15 - .28 * h) * (1 + .09 * r.normal(size=7)); p = Pila()
        if pta: return p.tubo(np.vstack([Q, Q[-1] + [.01, 0, ra * 2.2]]), np.r_[R, .012], [col] * 6 + [TOC if col != QUE else QUE] * 2, k)
        p.tubo(Q, R, col, k)
        for _ in range(4): a = r.uniform(0, 6.3); b = Q[-1] + np.array([np.cos(a), np.sin(a), 0]) * ra * .55; p.tubo([b - [0, 0, .1], b + [0, 0, r.uniform(.1, .45)]], [ra * .45, .008], TOC if col != QUE else QUE, 4)
        return p
    for a, b in tramos():
        en[a:b] = True; inc = r.normal(size=2) * [.16, .10]; h0 = r.uniform(1.55, 2.05); Q = []; q0 = r.uniform() < .35
        for i in range(a, b):
            bo = min(i - a, b - 1 - i); ro = bo < 3 and r.uniform() < .55 or r.uniform() < .1; h = h0 * r.uniform(.62, 1.15) * (r.uniform(.4, .75) if ro else 1); x, y = P[i] + nor[i] * r.normal() * .07; col = QUE if q0 or r.uniform() < .18 else SAN if r.uniform() < .03 else np.array(MAD) * [*[r.uniform(.7, 1.35)] * 3, 1, 1]; col = tuple(col)
            if r.uniform() > .38: ix, iy = nor[i] * (inc[0] + r.normal() * .13) + t[i] * (inc[1] + r.normal() * .15); o.mete(tronco(h + .25, r.uniform(.17, .32), not ro, col), (x, y, z(x, y)), 0, ix, -iy)
            Q.append((*(P[i] + nor[i] * (.2 + inc[0] * h0 * .6)), z(x, y) + h0 * .58 + r.normal() * .02))
        if len(Q) > 8:       # el travesaño, atado con fibra a los postes
            u = r.integers(0, 3); w = len(Q) - r.integers(0, 4); G = np.array(Q[u:w])[::3]; o.tubo(G, .085, MAD)
            for g in Q[u:w:2]: o.tubo([np.array(g) - [0, 0, .13], np.array(g) + [0, 0, .13]], .2, FIB, 8)
    for i in np.where(~en)[0]:
        x, y = P[i]; ce = np.exp(-(brecha[i] / 14) ** 2); u = r.uniform() if ce < .3 and ruido(x, y, 7, 2, 38) > -.05 or ce >= .3 else .5; quem = r.uniform() < .35 + .4 * ce
        if u < .26 - .12 * ce and brecha[i] > 2.5 and libre(x, y): ix, iy = r.normal(size=2) * .28; o.mete(tronco(r.uniform(.45, 1.35), r.uniform(.17, .32), False, QUE if quem else MAD), (x, y, z(x, y)), 0, ix, iy)
        elif u > .76 - .12 * ce:       # caído cerca de la línea; en la brecha, hacia dentro y amontonados
            l = r.uniform(1.5, 2.9); q = P[i] + nor[i] * r.normal() * (1.2 + 2.5 * ce) + t[i] * r.normal() * ce * 1.5; rz = r.uniform(0, 6.3); p = tronco(l, r.uniform(.17, .3), r.uniform() < .5, QUE if quem else MAD); e = z(*q) + .12 + .35 * ce * r.uniform(), rz, np.pi / 2 + r.normal() * .09 - .2 * ce * r.uniform()
            if libre(*q): o.mete(p, (*q, e[0]), *e[1:])
    return o
def restos(r, z):
    """Armas: en la loma, tres piezas a los lados, medio enterradas; lejos, en grupos donde se luchó. Casi todo es orco; lo goirnte, poco y roto. Cada una, tendida siguiendo el suelo o clavada casi de pie: lo mide docs/metodo/coherencia.py."""
    o = Pila(); bx, bd = cerco()[0]; px, pd = m(*PLAZA[:2]); U = []
    for f, x, d, rz, ry, rx, h in ((escudo, 350, 5.7, .75, -.2, .2, -.07), (maza, 1090, 6.1, 2.6, -.015, .3, .035), (functools.partial(lanza, l=1), 2480, 6.9, 2.7, -.05, 0, .05), (pica, 0, 0, 0, 0, 0, 0)):
        p = f(r); x, d = m(x, d)
        if d: o.mete(p, (x, d, z(x, d) + h), rz, ry, rx); o.N.append(f"{getattr(f, 'func', f).__name__} delante {len(o.N) + 1}")       # la pica cruzaba la lanza: se quitó (01-01), pero gasta su azar para no mover lo demás
    for cx, cd, R, n in ((bx - 5, bd - 8, 5, 9), (bx - 1, bd + 11, 6, 11), (*m(1365, 194), 4, 8), (px + 3, pd - 12, 7, 10), (*m(640, 138), 5, 5), (*m(2230, 128), 5, 6)):       # brecha por fuera y por dentro, sendero, plaza y los dos flancos del muro
        for i in range(n):
            x, d = np.array([cx, cd]) + r.normal(size=2) * R * .6; u = r.uniform()
            f = estandarte if i == 0 else escudo if i == 1 and n > 6 else pica if i == 2 and n > 8 else (hacha, lanza, lanza, maza)[r.integers(4)]; cl = f in (estandarte, lanza) and u < .75; l = {estandarte: 1.5, lanza: .95}.get(f, .1); ry = -r.uniform(.85, 1.35) if cl else r.normal() * .1
            p = f(r); rz, rx = r.uniform(0, 6.3), r.uniform(-.3, .3)
            if not libre(x, d): continue
            if cl and not delante(x, d): ry = -1.28 - .5 * (-ry - .85); h = z(x, d) + l * np.sin(-ry)       # clavada, a menos de 17° de la vertical
            else:       # tendida: las dos puntas al suelo que tienen debajo
                V = np.vstack(p.V)[:, 0] * 1.15; a, b = (z(x + t * np.cos(rz), d + t * np.sin(rz)) for t in (V.min(), V.max())); ry = -np.arctan2(b - a, np.ptp(V)); h = a - V.min() * np.sin(-ry) + .05; rx *= .3
                if abs(ry) > .5: continue       # en un cortado no se queda
            o.mete(p, (x, d, h), rz, ry, rx, 1.15); v = puntas(o.V[-1])
            if any(cruzan(v, w) for w in U): o.n -= p.n; o.V.pop(), o.Q.pop(), o.C.pop(); continue       # dos palos que se cruzan parecen colgados uno del otro
            U.append(v); o.N.append(f"{f.__name__} x{W / 2 + F * x / d:.0f} a {d:.0f} m")
    return o
def puntas(V):       # las dos puntas de una pieza, en la imagen
    c = V - V.mean(0); t = c @ np.linalg.svd(c, full_matrices=False)[2][0]; return [(W / 2 + F * a / b, HZ + F * (OJO - h) / b) for a, b, h in (V[t.argmin()], V[t.argmax()])]
def cruzan(a, b):
    l = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0]); return l(*a, b[0]) * l(*a, b[1]) < 0 and l(*b, a[0]) * l(*b, a[1]) < 0
def delante(x, d): return any(d < e[3] and abs(W / 2 + F * x / d - e[2]) < RADIO[e[1]] * F / e[3] + 10 for e in SITIOS)       # de pie, taparía un edificio
def cuerpos(r, z):
    o = Pila()
    for i, (k, x, y, a) in enumerate(caidos()): o.mete(caido(r, i), (x, y, .03), a, 0, 0, 1.25); v = o.V[-1]; v[:, 2] += z(v[:, 0], v[:, 1])       # se amolda al suelo
    return o
def blender(sal, pct=100, mu=48):
    import bpy, math
    os.environ["MASCARA"] = "1"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import maqueta as q
    from mathutils import Vector
    def malla(n, V, Q, mat, col=None):       # col: rojo, verde, azul, aspereza, sangre y, en el suelo, senderos y plaza
        me = bpy.data.meshes.new(n); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); k = Q.shape[1]; me.loops.add(Q.size); me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", np.arange(0, Q.size, k, dtype=np.int32)); me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(Q), bool)); me.materials.append(mat)
        if col is not None: me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", col[:, :4].astype(np.float32).ravel()); [me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32)) for a, v in zip(("sangre", "senderos", "plaza"), col.T[4:])]
        o = bpy.data.objects.new(n, me); q.scene.collection.objects.link(o); return o
    def bruma(mat):        # más lejos, más bruma: cálida hacia el sol y fría al otro lado
        N, L = mat.node_tree.nodes, mat.node_tree.links; out = N["Material Output"]; su = out.inputs[0].links[0].from_socket; cd, mt, mx, em, tc, xy, rp = [N.new("ShaderNode" + t) for t in ("CameraData", "Math", "MixShader", "Emission", "TexCoord", "SeparateXYZ", "ValToRGB")]
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mt.operation = "POWER"; L.new(cd.outputs["View Distance"], mr.inputs[0]); mr.inputs[1].default_value = -900; mr.inputs[2].default_value = 5200; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1; L.new(mr.outputs[0], mt.inputs[0]); mt.inputs[1].default_value = .62
        sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.use_clamp = True; L.new(mt.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = .14
        L.new(tc.outputs["Window"], xy.inputs[0]); L.new(xy.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (.36, .175, .095, 1); e[1].color = (.085, .095, .125, 1); e[1].position = .9; L.new(rp.outputs[0], em.inputs[0]); L.new(sb.outputs[0], mx.inputs[0]); L.new(su, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return mat
    def tierra(nom, esc, grietas):       # color de cada vértice × ruido; las grietas, finas y solo por zonas
        mat = bpy.data.materials.new(nom); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; b = N["Principled BSDF"]; at, co, no, r2, mu1, bu = [N.new("ShaderNode" + t) for t in ("Attribute", "TexCoord", "TexNoise", "ValToRGB", "Mix", "Bump")]; at.attribute_name = "col"; L.new(at.outputs["Alpha"], b.inputs["Roughness"])
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = esc, 14; L.new(co.outputs["Object"], no.inputs[0]); e = r2.color_ramp.elements; e[0].color, e[1].color, e[0].position, e[1].position = (.45, .43, .42, 1), (1.5, 1.45, 1.4, 1), .3, .7; L.new(no.outputs["Fac"], r2.inputs[0])
        mu1.data_type, mu1.blend_type = "RGBA", "MULTIPLY"; mu1.inputs["Factor"].default_value = 1; L.new(at.outputs["Color"], mu1.inputs["A"]); L.new(r2.outputs[0], mu1.inputs["B"]); bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = .7, .11 / esc; L.new(no.outputs["Fac"], bu.inputs["Height"]); col, nor = mu1.outputs["Result"], bu.outputs["Normal"]
        if grietas:
            n2, zo, sc, wr, vo, an, rg, mu2, bu2 = [N.new("ShaderNode" + t) for t in ("TexNoise", "TexNoise", "VectorMath", "VectorMath", "TexVoronoi", "MapRange", "MapRange", "Mix", "Bump")]; n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value, zo.inputs["Scale"].default_value, zo.inputs["Detail"].default_value = 3.5, 6, .62, 4
            sc.operation, wr.operation, vo.feature = "SCALE", "ADD", "DISTANCE_TO_EDGE"; sc.inputs["Scale"].default_value, vo.inputs["Scale"].default_value = .55, 4.3; L.new(co.outputs["Object"], n2.inputs[0]); L.new(co.outputs["Object"], zo.inputs[0]); L.new(n2.outputs["Color"], sc.inputs[0]); L.new(co.outputs["Object"], wr.inputs[0]); L.new(sc.outputs[0], wr.inputs[1]); L.new(wr.outputs[0], vo.inputs[0])
            L.new(zo.outputs["Fac"], an.inputs[0])
            for i, v in enumerate((.50, .68, .0005, .026)): an.inputs[i + 1].default_value = v
            L.new(vo.outputs["Distance"], rg.inputs[0]); L.new(an.outputs[0], rg.inputs[2]); rg.inputs[3].default_value = .42       # el ancho de la grieta sale de la zona
            mu2.data_type, mu2.blend_type = "RGBA", "MULTIPLY"; mu2.inputs["Factor"].default_value = 1; L.new(col, mu2.inputs["A"]); L.new(rg.outputs[0], mu2.inputs["B"]); bu2.inputs["Strength"].default_value, bu2.inputs["Distance"].default_value = .6, .015; L.new(rg.outputs[0], bu2.inputs["Height"]); L.new(nor, bu2.inputs["Normal"]); col, nor = mu2.outputs["Result"], bu2.outputs["Normal"]
        L.new(col, b.inputs["Base Color"]); L.new(nor, b.inputs["Normal"]); return bruma(mat)
    suelo, cosa = tierra("tierra", 2.2, True), tierra("cosa", 14, False); roca = bruma(q.material("roca", (.10, .038, .024), (.29, .115, .070), .93, .9, 1.)); guija = q.material("guija", (.045, .019, .013), (.12, .05, .032), .93, 2, 1.)
    lejana = bruma(q.material("mesa", (.13, .045, .028), (.29, .11, .065), .95, .012, .6, stretch=(1, 1, 7))); mata = bruma(q.material("mata", (.06, .05, .022), (.20, .155, .075), .9, 3, .2))
    X, Y, Z, M = rejilla(); C, limpio, pared, sen = color(X, Y, Z, M); C = np.dstack([C, M[3], sen]); n, c = X.shape; V = np.dstack([X, Y, Z]); k = int(np.searchsorted(Y[:, 0], BORDE + LADERA)); idx = np.arange(n * c).reshape(n, c); cara = lambda i: np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); G = guerra(X, Y); z = functools.partial(zs, X, Y, Z); import escena as es; es.escribe(sal + "-escena.json", X, Y, Z)
    capa = {nom: [malla(nom, V[f].reshape(-1, 3), cara(idx[:len(V[f])]), suelo, C[f].reshape(-1, 7))] for nom, f in (("loma", np.s_[:k + 1]), ("llano", np.s_[k:]))}
    for nom, f in (("muro", muro), ("restos", restos), ("caidos", cuerpos)): a, b_, e = f(np.random.default_rng(11), z).junta(); capa[nom] = [malla(nom, a, b_, cosa, e)]
    r = np.random.default_rng(8)
    def matojo(al, an, nb):
        vs, fs = [], []
        for i in range(nb):
            a, d = r.uniform(0, 6.3), r.uniform(0, 1) ** .7; p = np.array([np.cos(a), np.sin(a), 0]) * an * .45 * d; u = np.array([np.cos(a), np.sin(a), 0]) * an * .6 * d * r.uniform(.4, 1.3); w = np.cross(u + [1e-3, 0, 0], [0, 0, 1]); w = w / np.linalg.norm(w) * al * .012 * (1 if al < .9 else 2.4); h = al * r.uniform(.45, 1) * (1 - .4 * d); j = len(vs)
            vs += [p - w, p + w, p + u * .45 + [0, 0, h * .62] + w * .7, p + u * .45 + [0, 0, h * .62] - w * .7, p + u * 1.1 + [0, 0, h] + w * .1, p + u * 1.1 + [0, 0, h] - w * .1]; fs += [(j, j + 1, j + 2, j + 3), (j + 3, j + 2, j + 4, j + 5)]
        o = malla("mata", np.array(vs), np.array(fs), mata); o.hide_render = True; return o.data
    hierba = [matojo(.42, .42, 230) for _ in range(4)]; arbusto = [matojo(1, 1.5, 260) for _ in range(4)]; piedras, guijas = [], []
    for i in range(12): q.stone((0, 0, -900), 1, roca if i < 6 else guija); (piedras if i < 6 else guijas).append(bpy.context.object.data)
    def pon(me, x, d, e, hund=0, ca="llano"):
        if d > 40 and not libre(x, d): return
        o = bpy.data.objects.new("x", me); o.location = (x, d, z(x, d) - hund * e); o.scale = (e,) * 3; o.rotation_euler = (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(0, 6.3)); q.scene.collection.objects.link(o); capa[ca].append(o)
    for cx, cd, nu in ((20, .74, 4), (690, 1., 1), (2650, .70, 4)):       # en la loma: pocas matas sueltas y piedras, a los lados
        for _ in range(nu): x, d = m(cx + r.normal() * 60, cd * BORDE + r.normal() * .3); pon(hierba[r.integers(4)], x, d, r.uniform(.25, .6), .02, "loma")
        for _ in range(nu + 3): x, d = m(cx + r.normal() * 150, cd * BORDE + r.normal() * .5); pon(guijas[r.integers(6)], x, d, r.uniform(.02, .15), .25, "loma")
    for _ in range(330): x, d = m(r.uniform(0, W), r.uniform(3.3, BORDE + .4)); pon(guijas[r.integers(6)], x, d, .008 + .055 * r.uniform() ** 4, .2, "loma")
    az, di = r.uniform(-.62, .62, 9000), np.exp(r.uniform(np.log(BORDE + LADERA), np.log(900), 9000)); x = az * di; en = lambda A: zs(X, Y, A, x, di)
    for a, d, lim, g, pa, gu, ro, u in zip(x, di, en(limpio), ruido(x, di, 15, 2, 12), en(pared), en(G), roto(x, di), r.uniform(size=9000)):       # matas en rodales sueltos, nunca en fila, ni donde se luchó, ni detrás de los brazos; bloques al pie de la roca
        if u < .22 and g > .62 and lim < .12 and gu < .2 and not (.05 < a / d < .25 and d > 170): pon(arbusto[r.integers(4)], a, d, r.uniform(.35, .95) * (1 + d / 900), .03)
        elif pa > .3 and u > .45: pon(piedras[r.integers(6)], a, d, .25 + 1.5 * r.uniform() ** 4, .3)
        elif .1 < ro < .9 and u > .6: pon(piedras[r.integers(6)], a, d, .3 + 1.5 * r.uniform() ** 3, .35)
        elif gu > .3 and u > .72: pon(piedras[r.integers(6)], a, d, .1 + .35 * r.uniform() ** 4, .3)
    px, pd = m(*PLAZA[:2])
    for a in np.arange(0, 2 * np.pi, .075):       # cerco de piedras de la plaza, con faltas
        if r.uniform() < .72: pon(piedras[r.integers(6)], px + np.cos(a) * (PLAZA[2] + r.normal() * .25), pd + np.sin(a) * (PLAZA[2] + r.normal() * .25), r.uniform(.45, .85), .2)
    def meseta(x, d, an, al, ag=0):       # talud abajo y pared arriba; `ag` la estrecha en aguja
        nt, t = 150, np.array([0, .18, .36, .46, .5, .56, .68, .8, .92, 1, 1.0]); f = np.array([1.75, 1.5, 1.27, 1.13, 1.0, .97, .96, .9, .89, .86, 0]); f = np.where(t > .4, f * (1 - ag * t), f); an_ = np.linspace(0, 2 * np.pi, nt, False); cx, cy = m(x, d); sd = x * .01; rr = 1 + .30 * ruido(np.cos(an_) * 1.3, np.sin(an_) * 1.3, 1, 2, sd) + .13 * ruido(np.cos(an_) * 7, np.sin(an_) * 7, 1, 2, sd); vs = []
        for tt, ff in zip(t, f): ro = an * ff * (rr + .07 * ruido(np.cos(an_) * 14, np.sin(an_) * 14 + tt * 3, 1, 2, sd) * (tt > .1)); top = 1 + .16 * ruido(np.cos(an_) * 1.7, np.sin(an_) * 1.7, 1, 3, sd + 3) * (tt > .45); vs.append(np.c_[cx + np.cos(an_) * ro, cy + np.sin(an_) * ro * .7, -BAJA - 4 + al * tt * top])
        nf = len(t); ii = np.c_[np.arange(nt * nf).reshape(nf, nt), np.arange(nf) * nt]; malla("mesa", np.vstack(vs), cara(ii), lejana)
    for a in ((330, 2300, 210, 120), (95, 2100, 60, 135, .35), (640, 4300, 420, 150), (1130, 5200, 60, 190, .5), (1215, 5300, 42, 150, .6), (1310, 5600, 170, 120), (2420, 3300, 235, 170), (2585, 1650, 130, 118), (2120, 5200, 46, 170, .5)): meseta(*a)
    for t in colocacion()["edificios"]:        # bloques que no se ven y dan la sombra
        x, d = m(t["x"], t["distancia"]); n_, al = t["edificio"], ALTO[t["edificio"]]; z = t["suelo"]
        if n_ in ("choza", "salon"): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, d, z)); bpy.context.object.scale = (RADIO[n_] * .9, RADIO[n_] * .9, al * .85); pie = []
        elif n_ == "tienda": bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.8, radius2=.9, depth=al, location=(x, d, z + al / 2)); pie = []
        elif n_ == "totem": bpy.ops.mesh.primitive_cylinder_add(radius=.9, depth=al, location=(x, d, z + al / 2)); pie = [(0, 0, 2.3, .4, 2, al * .8)]
        else: bpy.ops.mesh.primitive_cube_add(size=1, location=(x, d, z + 8)); bpy.context.object.scale = (3.4, 3.4, 3.6); pie = [(i * 1.5, j * 1.5, .16, .16, 7, 3.5) for i in (-1, 1) for j in (-1, 1)]
        ob = [bpy.context.object]
        for a, b_, sx, sy, sz, zz in pie: bpy.ops.mesh.primitive_cube_add(size=1, location=(x + a, d + b_, z + zz)); bpy.context.object.scale = (sx * 2, sy * 2, sz); ob.append(bpy.context.object)
        for o in ob: o.visible_camera = False
    for rad, al, z in ((.17, .75, .55), (.1, .24, 1.03)): bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=al, location=(.775, 4.75, z)); bpy.context.object.visible_camera = False       # y la del niño
    li = bpy.data.lights.new("sol", "SUN"); li.energy, li.color, li.angle = 8.5, (1, .50, .25), math.radians(1.2); o = bpy.data.objects.new("sol", li); el, a = math.radians(9), math.radians(52); o.rotation_euler = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), -math.sin(el))).to_track_quat("-Z", "Y").to_euler(); q.scene.collection.objects.link(o)
    def lejos(*_): q.scene.camera.data.clip_end = 20000       # si no, corta a 1000 m
    pinta = q.render       # lo ya pintado no se repite: si el equipo para la tarea a medias, se vuelve a lanzar y sigue (para rehacer, borra los archivos)
    q.render = lambda f, *r: print("ya está:", f) if os.path.exists(f) else (pinta(f[:-4] + ".parte.png", *r), os.replace(f[:-4] + ".parte.png", f))
    bpy.app.handlers.render_pre.append(lejos); cam = ((0, -1e-6, OJO), 36 * F / W, (HZ - H / 2) / W, (.16, .20, .29), .62); q.render(sal + ".png", mu, *cam, pct); capa["llano"] += [o for o in q.scene.objects if o.name.startswith("mesa")]; todo = [o for l in capa.values() for o in l]
    for v in (True, False):       # el suelo sin armas ni caídos: es el que se pinta, y ellos se montan después; taparlos con tierra copiada dejaba cortes
        for o in capa["restos"] + capa["caidos"]: o.hide_render = v
        if v: q.render(sal + "-limpio.png", mu, *cam, pct)
    for nom, l in capa.items():       # una máscara por capa: las demás tapan, pero no pintan
        for o in todo: o.is_holdout = o not in l
        q.render(f"{sal}-m-{nom}.png", 4, *cam, pct)
    for o in todo: o.is_holdout = False
    def crudo(*_): e = q.scene; e.view_settings.view_transform = "Raw"; e.cycles.use_denoising = e.render.film_transparent = False; e.world.node_tree.nodes["Background"].inputs[1].default_value = 0; i = e.render.image_settings; i.color_mode, i.color_depth = "BW", "16"
    bpy.app.handlers.render_pre.append(crudo)
    for nom, nodo, sale, por in (("fondo", "CameraData", "View Z Depth", .001), *((f"m-{a}", "Attribute", "Fac", 1) for a in ("sangre", "senderos", "plaza"))):       # dato de cada punto, sin luz
        mat = bpy.data.materials.new(nom); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; em, da = N.new("ShaderNodeEmission"), N.new("ShaderNode" + nodo); em.inputs[1].default_value = por; L.new(em.outputs[0], N["Material Output"].inputs[0]); L.new(da.outputs[sale], em.inputs[0])
        if nodo == "Attribute": da.attribute_name = nom[2:]
        q.scene.view_layers[0].material_override = mat; q.render(f"{sal}-{nom}.png", 1 if por < 1 else 8, *cam, pct)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; json.dump(colocacion(), open(a[0] + "-sitios.json", "w"), indent=1)
    if "--" in sys.argv: blender(a[0], *map(int, a[1:]))
    else: gris(a[0])
