"""P-hrfeqw: monta el poblado Maktor sobre el llano, a escala, con cada edificio pintado en grande (ficha maktor-por-piezas).
Uso: monta_poblado.py LLANO SALIDA [carpeta de máscaras m-*.png]   Si un edificio aún no está pintado, usa su maqueta y lo dice.
Saca SALIDA.png y SALIDA-edificios.png (solo los edificios, con transparencia)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)) + "/../../../"; V = os.path.expanduser("~/.local/share/gvig/projects/tarkor/orders/video/")
S = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3][0] != "-" else "/var/tmp/claude-1000/s/179152921972/scratchpad"
W, H, HZ, K = 2688, 1536, 808, 1.10       # horizonte y píxeles por metro = K × (y de la base − horizonte), como el niño
# nombre: (pintado, px/m y suelo de su maqueta, que salen en «ESCALA» al renderizarla)
ED = {"choza": ("examples/tarkor/entrega/referencias/choza/choza-llanuras-1.png", 95.74, 725.4), "tienda": ("tie1",), "atalaya": ("ata2",), "salon": ("sal1",), "totem": ("examples/tarkor/entrega/referencias/totem/gran-totem-1.png", 143.77, 1261.5)}
ESC = {l.split()[0]: l.split() for l in open(f"{S}/escalas.txt")} if os.path.exists(f"{S}/escalas.txt") else {}
# (edificio, x del centro, y de la base, ¿en espejo?, tono)
SITIO = [("choza", 930, 825, 0, .9), ("atalaya", 690, 828, 0, .9), ("choza", 1590, 826, 1, .9), ("choza", 2060, 824, 0, .9), ("choza", 330, 825, 1, .9),
         ("salon", 1150, 838, 0, 1), ("choza", 1870, 832, 0, .95), ("totem", 1440, 843, 0, 1.4), ("choza", 500, 835, 0, .95), ("tienda", 2190, 836, 0, .95),
         ("choza", 800, 844, 1, 1), ("atalaya", 2010, 843, 1, 1), ("choza", 1705, 847, 0, 1), ("tienda", 620, 847, 1, 1), ("tienda", 230, 838, 0, 1)]
LUZ = np.array([.60, .62, .70], np.float32)      # el anochecer frío de la escena: los edificios se pintaron con más luz
f32 = lambda i: np.asarray(i, np.float32); im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def sprite(n):
    d = ED[n]; p = [R + d[0]] if "/" in d[0] else glob.glob(f"{V}{d[0]}/@*/attempts/q*.png"); p = [x for x in p if not x.endswith(".raw.png")]
    m = Image.open(f"{S}/m-{n}.png")
    if not p: print(n, "SIN PINTAR: va su maqueta")
    i = Image.open(p[0]).convert("RGB") if p else m.convert("RGB"); w = m.width
    px, su = d[1:] if len(d) > 1 else (float(ESC[n][4]), float(ESC[n][9]))
    al = m.getchannel("A").filter(ImageFilter.MinFilter(3)).resize(i.size, Image.LANCZOS); q = i.width / w
    a = f32(i); al = f32(al); hz = int(float(ESC[n][7]) * q) - 6 if p else 0
    if hz > 0: al[:hz] = recorte(a[:hz], al[:hz], int(q * w / 22))
    return np.dstack([a, al]), px * q, su * q
def recorte(a, al, margen):
    """Sobre el horizonte manda lo pintado, no la maqueta: es cielo lo que se parece al cielo de su fila y llega al borde, o cae en un hueco de la maqueta."""
    h, w, _ = a.shape; b = w // 14; X = np.linspace(0, 1, w)[None, :, None]
    lado = lambda z: f32(im(np.repeat(np.median(z, 1)[:, None], 9, 1)).filter(ImageFilter.GaussianBlur(4)))[:, 4:5]
    d = np.abs(f32(im(a).filter(ImageFilter.GaussianBlur(1))) - (lado(a[:, :b]) * (1 - X) + lado(a[:, -b:]) * X)).max(-1)
    cerca = f32(Image.fromarray(al.astype(np.uint8)).resize((w // 4, h // 4)).filter(ImageFilter.MaxFilter(margen // 4 * 2 + 1)).resize((w, h))) > 127
    cielo = Image.fromarray(((d < np.where(al > 100, 13, np.interp(np.arange(h) / h, [.4, .6], [13, 34])[:, None])) | ~cerca).astype(np.uint8) * 255).convert("L"); m = Image.new("L", (w + 2, h + 1), 255); m.paste(cielo, (1, 1)); ImageDraw.floodfill(m, (0, 0), 128)
    m = np.asarray(m)[1:, 1:-1]; fuera = (m == 128) | ((m == 255) & (al < 100))
    o = Image.fromarray((~fuera).astype(np.uint8) * 255).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)); return f32(o)
def pasto(L, E, L0):
    y0, y1 = HZ + 24, HZ + 110; z = L0[y0:y1]; g = z.mean(-1); loc = f32(im(g).filter(ImageFilter.GaussianBlur(9)))
    hebra = np.clip((g - loc + 3) / 9, 0, 1); yy = np.arange(y1 - y0)[:, None]; rng = np.random.default_rng(5)
    borde = np.interp(np.arange(W), np.arange(0, W + 24, 24), rng.uniform(4, 26, W // 24 + 2 if W % 24 else W // 24 + 1))[None]   # matas de alto desigual
    q = np.clip((yy - borde) / 9, 0, 1); q = np.maximum(q * q, hebra * np.clip((yy - borde + 12) / 12, 0, 1))[..., None]
    L[y0:y1] = L[y0:y1] * (1 - q) + z * q; E[y0:y1, :, :] *= 1 - q
def main():
    L = f32(Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)); E = np.zeros((H, W, 4), np.float32); C = {}; L0 = L.copy()
    bruma = L[HZ - 50:HZ - 20].mean((0, 1)); suelo = L[HZ + 30:HZ + 90, 400:2200].mean()
    for n, x, b, esp, tono in sorted(SITIO, key=lambda t: t[2]):
        a, px, su = C.setdefault(n, sprite(n)); e = K * (b - HZ) / px
        t = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"); t = t.transpose(Image.FLIP_LEFT_RIGHT) if esp else t
        prem = f32(t); prem[..., :3] *= prem[..., 3:] / 255; t = [Image.fromarray(prem[..., c]).resize((max(1, round(t.width * e)), max(1, round(t.height * e))), Image.LANCZOS) for c in range(4)]
        t = np.dstack([f32(c) for c in t]).clip(0, 255); h, w, _ = t.shape; al = t[..., 3:] / 255
        neb = .42 * np.exp(-(b - HZ - 22) / 26); rgb = t[..., :3] * LUZ * tono * (1 - neb) + bruma * neb * al      # más lejos, más bruma
        pie = np.clip((np.arange(h) - su * e + K * (b - HZ) * .9) / (K * (b - HZ) * .9), 0, 1)[:, None, None]; rgb = rgb * (1 - .38 * pie)   # a ras de suelo, en sombra
        fin = np.where(al[..., 0].max(0) > .5, h - 1 - (al[::-1, :, 0] > .5).argmax(0), 0).astype(np.float32); m_ = K * (b - HZ); rng = np.random.default_rng(x)
        fin = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(fin, 2, mode='edge'), 5), -1); ru = np.interp(np.arange(w), np.arange(0, w + 9, 7), rng.uniform(.02, .2, len(np.arange(0, w + 9, 7)))) * m_
        q = np.clip((fin[None] - ru[None] - np.arange(h)[:, None]) / (.1 * m_), 0, 1); q = np.where(fin[None] > su * e - .5 * m_, q, 1)[..., None]; al = al * q; rgb = rgb * q      # el pie se pierde en el polvo, sin corte
        x0, y0 = round(x - w / 2), round(b - su * e); ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
        s_ = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]; d = np.s_[ya:yb, xa:xb]; A = al[s_]
        # sombra de contacto: la silueta de los pies, aplastada y desenfocada
        pies = (al[..., 0] * (np.arange(h)[:, None] > su * e - .45 * m_)).max(0); y1, y2 = max(0, round(b - .5 * m_)), min(H, round(b + .5 * m_)); yy = np.arange(y1, y2)[:, None]
        som = np.asarray(Image.fromarray((np.repeat(pies[None], 9, 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2, .18 * m_))), np.float32)[4][None] / 255 * np.exp(-((yy - b - .04 * m_) / (.2 * m_)) ** 2)
        L[y1:y2, xa:xb] *= 1 - .62 * som[:, xa - x0:xb - x0, None]
        L[d] = L[d] * (1 - A) + rgb[s_]; E[d] = E[d] * (1 - A) + np.dstack([rgb[s_], 255 * A])
        print(n, x, b, "alto", h, "px/m", round(K * (b - HZ), 1))
    # el pasto de delante tapa los pies: las briznas del llano, subidas hasta la base de cada fila
    if "--pasto" in sys.argv: pasto(L, E, L0)
    im(L).save(sys.argv[2] + ".png"); E[..., :3] /= np.maximum(E[..., 3:] / 255, 1e-3); Image.fromarray(E.clip(0, 255).astype(np.uint8), "RGBA").save(sys.argv[2] + "-edificios.png")
if __name__ == "__main__": main()
