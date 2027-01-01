"""P-hrfeqw: monta el poblado Maktor sobre el llano, a escala, con cada edificio pintado en grande (ficha maktor-por-piezas).
Uso: monta_poblado.py LLANO SALIDA [carpeta de máscaras m-*.png]   Si un edificio aún no está pintado, usa su maqueta y lo dice.
Saca SALIDA.png y SALIDA-edificios.png (solo los edificios, con transparencia)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)) + "/../../../"; V = os.path.expanduser("~/.local/share/gvig/projects/tarkor/orders/video/")
S = sys.argv[3] if len(sys.argv) > 3 else "/var/tmp/claude-1000/s/179152921972/scratchpad"
W, H, HZ, K = 2688, 1536, 808, 1.10       # horizonte y píxeles por metro = K × (y de la base − horizonte), como el niño
# nombre: (pintado, px/m y suelo de su maqueta, que salen en «ESCALA» al renderizarla)
ED = {"choza": ("examples/tarkor/entrega/referencias/choza/choza-llanuras-1.png", 95.74, 725.4), "tienda": ("tie1",), "atalaya": ("ata2",), "salon": ("sal1",), "totem": ("tot2",)}
ESC = {l.split()[0]: l.split() for l in open(f"{S}/escalas.txt")} if os.path.exists(f"{S}/escalas.txt") else {}
# (edificio, x del centro, y de la base, ¿en espejo?, tono)
SITIO = [("choza", 905, 825, 0, .9), ("atalaya", 760, 828, 0, .9), ("choza", 1640, 826, 1, .9), ("choza", 2010, 824, 0, .9), ("choza", 480, 826, 1, .9),
         ("salon", 1130, 838, 0, 1), ("choza", 1830, 833, 0, .95), ("totem", 1395, 842, 0, 1.05), ("choza", 590, 836, 0, .95), ("tienda", 2130, 836, 0, .95),
         ("choza", 850, 845, 1, 1), ("atalaya", 1960, 843, 1, 1), ("choza", 1620, 847, 0, 1), ("tienda", 360, 842, 1, 1), ("tienda", 1265, 851, 0, 1)]
LUZ = np.array([.60, .62, .70], np.float32)      # el anochecer frío de la escena: los edificios se pintaron con más luz
f32 = lambda i: np.asarray(i, np.float32); im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def sprite(n):
    d = ED[n]; p = [R + d[0]] if "/" in d[0] else glob.glob(f"{V}{d[0]}/@*/attempts/q*.png"); p = [x for x in p if not x.endswith(".raw.png")]
    m = Image.open(f"{S}/m-{n}.png")
    if not p: print(n, "SIN PINTAR: va su maqueta")
    i = Image.open(p[0]).convert("RGB") if p else m.convert("RGB"); w = m.width
    px, su = d[1:] if len(d) > 1 else (float(ESC[n][4]), float(ESC[n][9]))
    al = m.getchannel("A").filter(ImageFilter.MinFilter(3)).resize(i.size, Image.LANCZOS); q = i.width / w
    return np.dstack([f32(i), f32(al)]), px * q, su * q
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
        x0, y0 = round(x - w / 2), round(b - su * e); ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
        s_ = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]; d = np.s_[ya:yb, xa:xb]; A = al[s_]
        # sombra de contacto: una mancha baja y ancha en el suelo
        yy, xx = np.mgrid[ya:min(H, b + 14), xa:xb]; anch = (al.max(0)[:, 0] > .5).sum() / 2
        som = .5 * np.exp(-(((xx - x) / (anch * 1.05)) ** 2) ** 3) * np.exp(-((yy - b + 1) / 5.) ** 2); L[ya:min(H, b + 14), xa:xb] *= 1 - som[..., None]
        L[d] = L[d] * (1 - A) + rgb[s_]; E[d] = E[d] * (1 - A) + np.dstack([rgb[s_], 255 * A])
        print(n, x, b, "alto", h, "px/m", round(K * (b - HZ), 1))
    # el pasto de delante tapa los pies: las briznas del llano, subidas hasta la base de cada fila
    pasto(L, E, L0)
    im(L).save(sys.argv[2] + ".png"); E[..., :3] /= np.maximum(E[..., 3:] / 255, 1e-3); Image.fromarray(E.clip(0, 255).astype(np.uint8), "RGBA").save(sys.argv[2] + "-edificios.png")
if __name__ == "__main__": main()
