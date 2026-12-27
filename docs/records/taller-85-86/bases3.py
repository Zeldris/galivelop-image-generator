"""P-9nygag: bases de la tercera tanda, desde los crudos de la segunda. Uso: ~/.cache/gvig-taller/venv/bin/python docs/records/taller-85-86/bases3.py
Artesanos: quita los retales oscuros que venían de bases.py y pinta la luz de la fragua. Taller: tono de papel y versión apagada. Banco: visto a plomo."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = Path.home() / ".local/share/gvig/projects/portal/orders/marca"; R = Path("examples/portal/referencias")
VERDE = np.array([0, 255, 0.]); PAPEL = np.array([13, 23, 30.])
def crudo(p, perfil, q): return np.asarray(Image.open(D / p / f"@{perfil}/attempts/q{q}.raw.png").convert("RGB")).astype(float)
def poli(ps, h, w):
    m = Image.new("L", (w, h), 0); g = ImageDraw.Draw(m)
    for p in ps: g.polygon(p, fill=255)
    return np.asarray(m) > 0
def suave(a, r):   # gaussiana separable; Pillow no difumina en coma flotante
    n = int(3 * r) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / r) ** 2); k /= k.sum(); a = np.asarray(a, float)
    for eje in (0, 1): b = np.pad(a, [(n, n) if e == eje else (0, 0) for e in (0, 1)], "edge"); a = sum(c * np.take(b, range(j, j + a.shape[eje]), eje) for j, c in enumerate(k))
    return a
def luz(a): return a @ np.array([.3, .59, .11])
def guarda(a, n): Image.fromarray(a.clip(0, 255).astype("uint8")).save(R / n)
def tinta(a, k=.65):
    """Lleva los tonos fríos a la rampa papel -> cerúleo apagado -> blanco roto; lo cálido no se toca."""
    L = luz(a); X = [0, 40, 100, 160, 240]; r = np.stack([np.interp(L, X, c) for c in ([9, 20, 52, 135, 230], [16, 37, 98, 168, 238], [22, 51, 128, 188, 243])], -1)
    frio = np.clip((a[..., 2] - a[..., 0] + 12) / 24, 0, 1)[..., None] * k
    return a * (1 - frio) + r * frio

def motas(m, n=90):
    """Quita de la figura los grupos sueltos de menos de n píxeles."""
    m = m.copy(); vis = ~m; h, w = m.shape
    for y0, x0 in np.argwhere(m):
        if vis[y0, x0]: continue
        pila, g = [(y0, x0)], []; vis[y0, x0] = True
        while pila:
            y, x = pila.pop(); g.append((y, x))
            for v, u in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= v < h and 0 <= u < w and not vis[v, u]: vis[v, u] = True; pila.append((v, u))
        if len(g) < n:
            for q in g: m[q] = False
    return m

# color: solo lo parecido al retal (4,23,53) dentro de la zona; todo: la zona entera
ZONAS = {
 "voz": (2279, [], []),
 "pintura": (2285, [[(505,262),(532,262),(532,480),(545,530),(585,540),(603,600),(592,650),(520,650),(508,500)], [(370,915),(412,915),(418,1030),(400,1042),(362,1020)], [(478,925),(522,890),(505,1022),(480,1010)]], []),
 "musica": (2282, [[(499,450),(622,500),(622,650),(520,660),(499,560)], [(528,690),(552,690),(552,762),(530,762)], [(482,885),(507,865),(507,1012),(478,1000),(476,940)], [(395,900),(412,900),(418,1000),(410,1040),(385,1030),(372,960)]], []),
 "imagen": (2283, [[(496,435),(645,575),(655,640),(545,640),(560,600),(498,632),(488,560)], [(500,905),(532,895),(532,1022),(505,1005),(497,960)], [(395,905),(440,905),(450,1000),(440,1040),(385,1010),(375,960)]],
            [[(558,622),(655,622),(655,890),(522,900),(526,700)]]),
}
FAROL = [(576,640),(616,640),(626,680),(648,690),(646,800),(632,835),(634,852),(556,852),(551,835),(539,800),(541,685),(570,675)]
for n, (q, color, todo) in ZONAS.items():
    a = crudo("85-artesano-" + n, "vertical", q); h, w = a.shape[:2]
    retal = np.linalg.norm(a - [6, 22, 48], axis=-1) < 42
    m = poli(color, h, w) & retal
    if todo: m |= poli(todo, h, w) & ~poli([FAROL], h, w)
    if n == "imagen": m |= poli([[(60,380),(170,380),(170,530),(60,530)]], h, w)
    verde = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 40) | m
    if n == "pintura":   # halo oscuro alrededor de toda la figura
        for _ in range(8): verde |= np.asarray(Image.fromarray(verde).convert("L").filter(ImageFilter.MaxFilter(3))).astype(bool) & retal
    verde = ~motas(~verde)
    # luz de la fragua: por fila, distancia al borde derecho de la figura
    x = np.arange(w)[None, :]; d = np.full((h, w), 999.)
    borde = np.where((~verde).any(1), w - 1 - np.argmax((~verde)[:, ::-1], 1), 0).astype(float)
    cuerpo = np.minimum(borde, 505 if n != "imagen" else 495); d = np.maximum(cuerpo[:, None] - x, 0)
    if n != "imagen": cara = slice(60, 260)
    k = suave(np.exp(-d / 60), 5) * (x <= cuerpo[:, None] + 2); s = suave(.62 + .38 * np.exp(-d / 150), 5); s = np.where(x > cuerpo[:, None], 1, s)
    L = luz(a)[..., None]; b = tinta(a) * s[..., None]
    b = b * (1 - .7 * k[..., None]) + (L * [1.08, .80, .40]) * .7 * k[..., None]
    b[verde] = VERDE; I = Image.fromarray(b.clip(0, 255).astype("uint8")); g = ImageDraw.Draw(I)
    if n == "pintura": g.arc((510, 575, 582, 740), 190, 350, fill=(120, 110, 90), width=3)
    if n == "imagen":    # asa del farol y objetivo recto de latón con su lente
        g.arc((553, 585, 640, 800), 190, 350, fill=(120, 86, 40), width=4)
        g.rectangle((112, 415, 172, 497), fill=(150, 108, 40), outline=(13, 23, 30), width=4); g.rectangle((96, 406, 114, 506), fill=(184, 134, 43), outline=(13, 23, 30), width=4)
        g.ellipse((84, 408, 108, 504), fill=(200, 220, 228), outline=(13, 23, 30), width=4)
    I.save(R / f"85-artesano-{n}-base3.png")

# Taller: papel, ventana de noche y losas; de él sale el apagado, con el mismo encuadre
a = tinta(crudo("85-taller-encendido", "portada", 2280)); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
v = suave(poli([[(533,470),(533,350),(560,325),(615,316),(670,325),(702,345),(702,470)]], h, w) * 1., 2)[..., None]; a = a * (1 - .5 * v)
frio = np.clip((a[..., 2] - a[..., 0]) / 20, 0, 1); L = luz(a); sob = np.clip((suave(L, 14) - 48) / 60, 0, 1) * frio * (1 - v[..., 0]); a = a * (1 - .45 * sob)[..., None]
guarda(a, "85-taller-encendido-3.png")
L = luz(a); M = suave(L, 22) + 6; amb = np.minimum(M, 34) * 1.45; o = np.clip(L / M, 0, 2.6) * amb
hogar = poli([[(1030,398),(1102,398),(1104,540),(1125,540),(1125,568),(1005,568),(1005,540),(1030,540)]], h, w) & (y < 540)
o = np.where(hogar, 9 + 5 * ((y // 2) % 3 == 0), o); g = np.stack([o] * 3, -1); g[..., 2] += 8
g = tinta(g, 1); g = np.where(v > .3, a * .95, g); guarda(g, "85-taller-apagado-base3.png")

# Banco a plomo: siluetas planas y grabado de líneas
W, H = 1344, 768; I = Image.new("RGB", (W, H), (34, 40, 44)); g = ImageDraw.Draw(I); O = (13, 23, 30); C = (205, 208, 200); S = (150, 150, 140)
a0 = Image.fromarray(crudo("86-banco-trabajo-b", "portada", 2281).astype("uint8"))
yy, xx = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(3); on = np.sin(yy / 2.6 + 3 * np.sin(xx / 210 + yy // 154) + 1.5 * np.sin(xx / 57 + 2 * (yy // 154)))
r = np.sqrt(((xx - 690) / 430) ** 2 + ((yy - 400) / 270) ** 2); p = np.clip(1.25 - r, 0, 1)[..., None] ** 1.2
f = (np.array([24, 33, 39.]) + 13 * on[..., None]) * (1 - p) + (np.array([172, 122, 44.]) + 30 * on[..., None]) * p; f[(yy % 154) < 4] = [8, 13, 17]
obj = Image.new("L", (W, H), 0); q = ImageDraw.Draw(obj); I = Image.fromarray(f.clip(0, 255).astype("uint8")); g = ImageDraw.Draw(I)
def pol(P, c, w_=5): g.polygon(P, fill=c); g.line(P + [P[0]], fill=O, width=w_); q.polygon(P, fill=255)
def elp(b, c, w_=5): g.ellipse(b, fill=c, outline=O, width=w_); q.ellipse(b, fill=255)
pol([(110,150),(140,120),(235,125),(262,60),(285,38),(300,55),(345,85),(335,105),(300,100),(285,170),(290,205),(310,290),(280,290),(255,215),(165,212),(150,290),(118,290),(125,200),(95,235),(82,220)], C)   # caballo tumbado de lado
elp((270,265,325,320), S); g.ellipse((292,287,303,298), fill=O); elp((345,205,400,260), S); g.ellipse((367,227,378,238), fill=O)   # una rueda puesta y otra suelta
elp((60,370,270,580), C); elp((82,392,248,558), (120, 122, 116)); elp((120,430,210,520), (90, 94, 92), 3)   # cuenco desde arriba
pol([(290,390),(306,398),(262,560),(248,556)], S)
nb = Image.new("RGB", (W, H)); nb.paste(a0, (0, 0)); mp = Image.new("L", (W, H), 0); ImageDraw.Draw(mp).polygon([(905,17),(1010,58),(1083,92),(1272,158),(1130,385),(930,288),(745,208)], fill=255); I.paste(nb, (30, -5), mp); q.bitmap((30, -5), mp, fill=255)
pol([(1075,455),(1165,410),(1262,560),(1170,608)], (22, 74, 104)); 
for i in range(9): u, t = 1100 + (i % 3) * 32 + (i // 3) * 26, 470 - (i % 3) * 14 + (i // 3) * 42; g.rectangle((u, t, u + 15, t + 10), fill=C)
g.arc((1200,400,1320,520), 200, 80, fill=S, width=4)
pol([(330,600),(420,585),(560,600),(585,640),(575,745),(450,738),(320,748),(310,670)], C); g.line([(350,625),(550,628)], fill=(0, 114, 168), width=5); g.line([(500,665),(570,690)], fill=O, width=4)
pol([(1130,655),(1160,655),(1160,745),(1130,745)], S); pol([(1160,668),(1240,668),(1240,732),(1160,732)], (0, 92, 136)); pol([(1240,655),(1270,655),(1270,745),(1240,745)], S)
for u, t in ((640,700),(700,85),(470,110)): g.arc((u, t, u + 46, t + 34), 20, 300, fill=(190, 150, 80), width=8)
b = np.asarray(I).astype(float); mo = np.asarray(obj) > 0; sh = suave(np.roll(np.roll(mo * 1., 9, 0), 5, 1), 6)[..., None] * (~mo[..., None]) * .55; b = b * (1 - sh)
L = luz(b); hat = np.sin((yy + .35 * xx) * 2 * np.pi / 6); b = np.where((mo & (hat > np.clip(L / 130 - .75, -.2, .93)))[..., None], b * .45 + np.array([5, 14, 20]), b)
guarda(b, "86-banco-trabajo-base3.png")
