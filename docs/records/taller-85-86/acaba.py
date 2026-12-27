"""P-9nygag: acabado de la tercera tanda. Uso: ~/.cache/gvig-taller/venv/bin/python docs/records/taller-85-86/acaba.py <carpeta de salida>
Recorta los artesanos (croma, sin tinte verde ni restos sueltos), pone el hogar apagado sobre la base que encaja con el encendido y monta la escena.
Sale en 16:9 y al doble del tamaño generado (Lanczos)."""
import sys
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.argv, S = sys.argv[:1], Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
D = Path.home() / ".local/share/gvig/projects/portal/orders/marca"; R = Path("examples/portal/referencias")
def suave(a, r):
    n = int(3 * r) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / r) ** 2); k /= k.sum()
    for e in (0, 1): b = np.pad(a, [(n, n) if e == j else (0, 0) for j in (0, 1)], "edge"); a = sum(c * np.take(b, range(j, j + a.shape[e]), e) for j, c in enumerate(k))
    return a
def crudo(p, f, q): return np.asarray(Image.open(D / p / f"@{f}/attempts/q{q}.raw.png").convert("RGB")).astype(float)
def mayor(m, n=400):   # solo los grupos de n píxeles o más
    v = ~m; out = np.zeros_like(m); h, w = m.shape
    for y0, x0 in np.argwhere(m):
        if v[y0, x0]: continue
        p, g = [(y0, x0)], []; v[y0, x0] = True
        while p:
            y, x = p.pop(); g.append((y, x))
            for b, c in ((y+1,x),(y-1,x),(y,x+1),(y,x-1),(y+1,x+1),(y-1,x-1),(y+1,x-1),(y-1,x+1)):
                if 0 <= b < h and 0 <= c < w and not v[b, c]: v[b, c] = True; p.append((b, c))
        if len(g) >= n: ys, xs = zip(*g); out[ys, xs] = True
    return out
def u8(a): return Image.fromarray(a.clip(0, 255).round().astype("uint8"))
def hd(I): w, h = I.size; c = round(w * 9 / 16); t = (h - c) // 2; return I.crop((0, t, w, t + c)).resize((2688, 1512), Image.LANCZOS)
QUITA = [(374, 955), (392, 955), (442, 1034), (442, 1068), (435, 1068), (428, 1059), (410, 1053), (390, 1039), (374, 1024), (368, 1010), (369, 985)]   # resto de sombra entre las botas de «imagen» (coordenadas de 768x1152)
FIG = {"voz": 2289, "pintura": 2292, "musica": 2290, "imagen": 2291}
def figura(par):
    n, q = par
    a = crudo(f"85-artesano-{n}-3", "vertical", q); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    exceso = g - np.maximum(r, b); al = np.clip(1 - (exceso - 25) / 110, 0, 1)      # croma: cuánto sobra de verde
    al = np.where(mayor(al > .1), al, 0)
    if n == "voz":   # hueco del asa, que salió relleno, y la misma luz cálida que los demás
        z = Image.new("L", (768, 1152), 0); ImageDraw.Draw(z).polygon([(470, 500), (524, 500), (532, 562), (464, 566)], fill=255)
        z = (np.asarray(z) > 0) & (a.max(-1) < 70); al = al * (1 - suave(z * 1., .7)); al = np.where(mayor(al > .3), al, 0); x = np.arange(768)[None, :]; k = np.clip((x - 300) / 190, 0, 1)[..., None]
        a = a * (1 + k * np.array([.14, .02, -.18])); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    c = np.stack([r, np.where(r > b, np.minimum(g, r * (.72 + .26 * b / np.maximum(r, 1))), np.minimum(g, (r + b) / 2 + 4)), b], -1)
    if n == "imagen":
        z = Image.new("L", (768, 1152), 0); ImageDraw.Draw(z).polygon(QUITA, fill=255); al = al * (1 - suave((np.asarray(z) > 0) * 1., .6))
    capa = Image.fromarray(np.dstack([c.clip(0, 255), al * 255]).round().astype("uint8"), "RGBA")
    if n == "voz":
        g4 = Image.new("RGBA", (3072, 4608), (0, 0, 0, 0)); ImageDraw.Draw(g4).arc((1876, 2030, 2140, 2670), 180, 360, fill=(58, 46, 34, 255), width=11)
        w = g4.resize((768, 1152), Image.LANCZOS); w.alpha_composite(capa); capa = w
    capa.resize((1536, 2304), Image.LANCZOS).save(S / f"85-artesano-{n}.png")
def web(f):
    I = Image.open(f); I = I if I.width < 1600 else I.resize((1600, round(I.height * 1600 / I.width)), Image.LANCZOS); I.save(f.with_suffix(".webp"), quality=90, method=4)
P = get_context("fork").Pool(4); P.map(figura, FIG.items())
enc = Image.open(R / "85-taller-encendido-3.png").convert("RGB"); hd(enc).save(S / "85-taller-fragua-encendida.png")
base = np.asarray(Image.open(R / "85-taller-apagado-base3.png").convert("RGB")).astype(float); gen = crudo("85-taller-apagado", "portada", 2293)
m = Image.new("L", (1344, 768), 0); ImageDraw.Draw(m).polygon([(1034, 404), (1098, 404), (1100, 530), (1126, 542), (1120, 564), (1008, 564), (1006, 542), (1034, 532)], fill=255)
m = suave(np.asarray(m) / 255., 3)[..., None]; hd(u8(base * (1 - m) + gen * m)).save(S / "85-taller-fragua-apagada.png")
E1 = Image.open(S / "85-taller-fragua-encendida.png").copy()
for n, x, h in (("voz", 235, 930), ("pintura", 600, 905), ("musica", 965, 885), ("imagen", 1410, 865)):
    c = Image.open(S / f"85-artesano-{n}.png"); A = np.asarray(c)[..., 3] > 100; ys, xs = np.where(A); print(n, xs.min(), ys.min(), xs.max(), ys.max())
    c = c.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); e = h / c.height; c = c.resize((round(c.width * e), h), Image.LANCZOS); y = 1452 - (930 - h) // 2
    sh = Image.new("L", E1.size, 0); ImageDraw.Draw(sh).ellipse((x - c.width // 2 - 60, y - 26, x + c.width // 2 - 20, y + 10), fill=255)
    sh = suave(np.asarray(sh)[y-70:y+60] / 255., 10) * .6; f = np.asarray(E1).astype(float).copy(); f[y-70:y+60] *= 1 - sh[..., None]; E1 = u8(f); E1.paste(c, (x - c.width // 2, y - h), c)
E1.save(S / "85-escena-montada-referencia.png")
B = hd(Image.fromarray(crudo("86-banco-trabajo-d", "portada", 2294).astype("uint8")))
def tapa(cx, cy, a, b, c):   # tapa con color liso una marca de la placa que parece letra; medidas sobre un recorte ampliado 830/608
    f = 608 / 830; u, v = np.array([.8, -.6]), np.array([.64, .77]); o = np.array([2080 + cx * f, 820 + cy * f]); q = [tuple(o + (i * a * u + j * b * v) * f) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    z = Image.new("L", B.size, 0); ImageDraw.Draw(z).polygon(q, fill=255); m = suave(np.asarray(z)[780:1300, 2040:] / 255., 1)[..., None]
    f_ = np.asarray(B).astype(float).copy(); f_[780:1300, 2040:] = f_[780:1300, 2040:] * (1 - m) + np.array(c) * m; return u8(f_)
CHIP, AZUL = (20, 24, 28), (22, 88, 156)
for t in ((337, 148, 19, 17, CHIP), (452, 232, 16, 14, CHIP), (547, 321, 16, 14, CHIP), (360, 418, 19, 17, CHIP), (195, 220, 32, 12, CHIP), (238, 158, 46, 11, AZUL), (512, 408, 30, 6, AZUL), (425, 466, 18, 14, AZUL)): B = tapa(*t)
B.save(S / "86-banco-trabajo.png")
P.map(web, sorted(S.glob("8*.png")))
