"""P-hrfeqw: enciende el poblado montado. El fuego pintado sobre negro (fue1, fue2) es luz: se suma, no se recorta.
Uso: incendio.py BASE SALIDA   (BASE.png y BASE-edificios.png, de monta_poblado.py)
Saca SALIDA.png, SALIDA-humo.png (con transparencia), SALIDA-fuego.png (capa de llamas, para sumar sobre negro) y SALIDA-luz.png (su resplandor)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
V = os.path.expanduser("~/.local/share/gvig/projects/tarkor/orders/video/"); W, H, HZ, K = 2688, 1536, 808, 1.10
f32 = lambda i: np.asarray(i, np.float32); im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); bl = lambda a, r: f32(im(a).filter(ImageFilter.GaussianBlur(r)))
def llamas():
    """Cada fuego suelto de fue1 y fue2, recortado por columnas con luz."""
    o = []
    for k in ("fue1", "fue2"):
        for p in sorted(glob.glob(f"{V}{k}/@panorama/attempts/q*.raw.png"))[-1:]:
            a = np.clip(f32(Image.open(p).convert("RGB")) - 14, 0, 255) * 1.06; m = a.max(-1) > 60
            c = np.convolve(m.sum(0), np.ones(25) / 25, "same") > 2; e = np.flatnonzero(np.diff(np.r_[0, c.astype(int), 0]))
            for x0, x1 in zip(e[::2], e[1::2]):
                if x1 - x0 < 50: continue
                y = np.flatnonzero(m[:, x0:x1].sum(1) > 2); o.append(a[max(0, y[0] - 20):y[-1] + 4, max(0, x0 - 20):x1 + 20])
    return o
# (x del centro, y del pie, y de la base del edificio [da la escala], alto y ancho en metros, detrás de los edificios?, fuerza)
FUEGOS = [(1085, 752, 838, 7, 9, 1, 1), (1000, 800, 838, 6, 6, 1, .9), (850, 758, 844, 5.5, 6, 1, 1), (775, 742, 844, 3.2, 4, 0, .9), (610, 806, 847, 3.6, 4, 0, 1), (640, 812, 847, 3.5, 4, 1, 1),
          (930, 806, 825, 9, 9, 1, .8), (2060, 806, 824, 9, 9, 1, .85), (1595, 803, 826, 9, 10, 1, .9), (1640, 790, 847, 3.5, 4, 1, .9), (335, 803, 825, 8, 8, 1, .85), (2190, 815, 836, 4, 4, 1, .8)]
# interiores que arden: (x, y del suelo, medio ancho, alto en px)
BRASA = [(798, 842, 62, 78), (1150, 836, 42, 92), (612, 845, 30, 60), (500, 833, 40, 50)]
# columnas de humo: (x del pie, y del pie, ancho del cuadro de hum1 en px, densidad, detrás de los edificios?)
HUMOS = [(930, 812, 1150, .55, 1), (2060, 812, 1050, .5, 1), (335, 812, 950, .5, 1), (1590, 806, 1300, .6, 1), (1085, 770, 1900, .92, 1), (640, 790, 1250, .75, 1), (855, 760, 1450, .8, 1)]
def humo():
    """hum1 sobre cielo claro liso: la opacidad es lo que oscurece; el volumen, su dibujo. Devuelve también el pie de la columna."""
    a = f32(Image.open(sorted(glob.glob(f"{V}hum1/@panorama/attempts/q*.raw.png"))[-1]).convert("RGB"))[:736]; g = a.mean(-1); h, w = g.shape
    cielo = np.median(g[:, :int(.1 * w)], 1)[:, None] * 0 + np.percentile(g, 88); al = np.clip((cielo - g - 12) / 62, 0, 1)
    al = al * np.clip(np.arange(w) / (.3 * w), 0, 1)[None] * np.clip(np.arange(h) / (.22 * h), 0, 1)[:, None]; r = .32 * np.clip(np.arange(h) / h * 2 - .6, 0, 1)[:, None]; al = np.clip((al - r) / (1 - r), 0, 1)      # sin el velo del cielo junto al pie
    pie = int(np.convolve(al[-40:].sum(0), np.ones(60), "same").argmax())       # el centro de la columna; la media de todo el ancho la ponía 180 px a la izquierda
    return np.dstack([g, al * 255, al * 255]), pie
def main():
    b, s = sys.argv[1:3]; L = f32(Image.open(b + ".png").convert("RGB")); al = f32(Image.open(b + "-edificios.png"))[..., 3:] / 255; F = np.zeros((H, W, 3), np.float32); ll = llamas()
    print("fuegos sueltos:", [x.shape[:2] for x in ll])
    for n, (x, y, yb, m, an, det, f) in enumerate(FUEGOS):
        a = ll[n % len(ll)]; h = int(m * K * (yb - HZ)); w = int(a.shape[1] * h / a.shape[0]); ancho = int(an * K * (yb - HZ))
        if w > ancho:       # un frente largo se usa por trozos, no aplastado
            c = int(a.shape[1] * ancho / w); i0 = (n * 211) % max(1, a.shape[1] - c); a = a[:, i0:i0 + c] * np.clip(np.minimum(np.arange(c), np.arange(c)[::-1]) / (.22 * c), 0, 1)[None, :, None]; w = ancho
        a = f32(im(a).resize((w, h), Image.LANCZOS)) * f; a *= np.clip(np.arange(h)[::-1] / (.12 * h), 0, 1)[:, None, None]
        y0, x0 = y - h, x - w // 2; xa, xb = max(0, x0), min(W, x0 + w); t = a[:, xa - x0:xb - x0]
        if det: t = t * (1 - al[y0:y, xa:xb])
        F[y0:y, xa:xb] = 255 - (255 - F[y0:y, xa:xb]) * (1 - t / 255)
    F = np.clip(F, 0, 255); cal = np.array([1, .46, .15], np.float32); g = F.mean(-1, keepdims=True).repeat(3, -1); yy, xx = np.mgrid[:H, :W].astype(np.float32)
    B = sum(np.exp(-((xx - x) / a) ** 2 - ((yy - y) / h) ** 2 * (yy < y) - ((yy - y) / 5) ** 2 * (yy >= y)) for x, y, a, h in BRASA)[..., None]
    osc = np.clip(1 - bl(L, 2).mean(-1, keepdims=True) / 34, 0, 1) * al          # solo brilla el hueco oscuro de la puerta
    cerca, lejos = bl(g * 1.5, 14) / 255, sum(bl(g * 4, r) for r in (45, 120)) / 2 / 255; suelo = (yy > HZ)[..., None]
    # charco de luz delante de cada fuego: aplastado por la cámara baja, más débil si el fuego está detrás; sobre edificios no cae
    ch = sum(f * m / 6 * (.3 if det else 1) * np.exp(-((xx - x) / (17 * m + 1.1 * np.abs(yy - yb))) ** 2) * np.exp(-(np.clip(yy - yb - 12, 0, None) / 60) ** 1.3) * np.clip((yy - yb + 22) / 44, 0, 1) for x, y, yb, m, an, det, f in FUEGOS)
    ch = (1 - np.exp(-ch * .8) + .16 * np.exp(-((xx - 850) / 700) ** 2) * np.exp(-((yy - 930) / 90) ** 2))[..., None] * (1 - al)
    luz = (cerca * 5 + lejos * (4.5 + 2 * suelo) + B * .9 + ch * np.array([1, 1.15, .4], np.float32)) * cal; aire = (cerca * 9 + lejos * 34 + B * osc * 120) * cal          # la luz enciende el material; el aire, menos
    R = np.clip(L * (1 + luz) + aire, 0, 255); tapa = np.clip(F.max(-1, keepdims=True) / 150, 0, 1) * .9
    # humo: gris pardo del anochecer, encendido por debajo cerca de las llamas
    hu, pie = humo(); A = np.zeros((H, W, 1), np.float32); C = np.zeros((H, W, 3), np.float32); cl = (bl(g * 4, 60) * .6 + bl(g * 4, 130) * .9) / 255
    for x, y, an, d, det in HUMOS:
        q = an / hu.shape[1]; t = f32(im(hu).resize((an, int(hu.shape[0] * q)), Image.LANCZOS)); y0, x0 = y - t.shape[0], int(x - pie * q)
        t = t[max(0, -y0):]; y0 = max(0, y0); xa, xb = max(0, x0), min(W, x0 + an); t = t[:, xa - x0:xb - x0]; a = t[..., 1:2] / 255 * d
        a = a * np.clip((y - np.arange(y0, y0 + t.shape[0])) / 22., 0, 1)[:, None, None]; a = a * (1 - al[y0:y0 + t.shape[0], xa:xb]) if det else a
        c = np.array([25, 25, 29], np.float32) + np.array([44, 42, 44], np.float32) * np.clip((t[..., :1] - 70) / 110, 0, 1); k = (slice(y0, y0 + t.shape[0]), slice(xa, xb))
        C[k] = C[k] * (1 - a) + c * a; A[k] = A[k] * (1 - a) + a
    C = C + A * cl * cal * 74
    R = R * (1 - A) + C; R = R * (1 - tapa) + F; o = np.dstack([C / np.maximum(A, 1e-3), A * 255]); Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), "RGBA").save(s + "-humo.png")
    im(R).save(s + ".png"); im(F).save(s + "-fuego.png"); im(aire + L * luz).save(s + "-luz.png")
if __name__ == "__main__": main()
