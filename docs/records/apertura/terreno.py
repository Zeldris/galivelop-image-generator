"""P-hrfeqw: terreno vacío del fondo nuevo: cielo limpio de la escena aprobada, tierra lejana de lla1 (#2458) y primer plano aprobado sin tocar.
Uso: terreno.py SALIDA [--nubes: el dibujo de cie1 sobre el tono del cielo aprobado]   (cielo-sin.png = la base de fondo9.py sin chozas ni humo)"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
T = os.path.expanduser("~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-apertura-fondo.png"); G = os.path.expanduser("~/.cache/gvt/gorhorn2/")
W, H, HZ, HL = 2688, 1536, 808, 614       # HL: el horizonte de lla1 a 2688
f32 = lambda i: np.asarray(i, np.float32); im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); bl = lambda a, r: f32(im(a).filter(ImageFilter.GaussianBlur(r)))
s = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0, 1))[:, None, None]; Y = np.arange(H)
C = f32(Image.open(G + "cielo-sin.png").convert("RGB")); A = f32(Image.open(T).convert("RGB"))
p = [q for q in glob.glob(os.path.expanduser("~/.local/share/gvig/projects/tarkor/orders/video/lla1/@panorama/attempts/q*.raw.png"))][-1]
Z = f32(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)); gz = np.abs(np.diff(bl(Z, 1.5).mean(-1), axis=0)); hz = [int(gz[HL - 24:HL + 40, x:x + 60].mean(1).argmax()) + HL - 24 for x in range(900, W - 60, 60)]   # el horizonte de lla1 cae hacia la derecha: se endereza
xs = np.arange(900, W - 60, 60) + 30; k = np.polyfit(xs, hz, 1); hx = np.round(np.polyval(k, np.arange(W))).astype(int); print("horizonte de lla1:", hx[900], "a", hx[-1])
Z = Z[np.clip(np.arange(H)[:, None] - HZ + hx[None] + 1, 0, H - 1), np.arange(W)[None]]
# cielo: el limpio, liso hasta el horizonte; de lla1 solo lo que oscurece (la mesa lejana)
fila = np.median(C[:HZ - 70, 1800:2600], 1); fila = np.concatenate([fila, np.repeat(fila[-1:], H - len(fila), 0)]); cielo = bl(np.repeat(fila[:, None], W, 1), 14)
ref = np.maximum.accumulate(bl(Z, 3)[HZ - 110:HZ - 100].mean(0, keepdims=True), 1) * 0 + bl(Z, 3)[HZ - 110:HZ - 100].mean(0, keepdims=True)
mesa = np.clip(bl(Z, 1) / np.maximum(ref, 1), 0, 1).mean(-1, keepdims=True); mesa = np.clip((mesa - .45) / .4, 0, 1); mesa[:HZ - 90] = 1
if "--nubes" in sys.argv:       # cie1 trae tierra debajo: solo su cielo, bajado al horizonte; mitad su color, mitad el tono de la escena
    N = Image.open(sorted(glob.glob(os.path.expanduser("~/.local/share/gvig/projects/tarkor/orders/video/cie1/@panorama/attempts/q*.raw.png")))[-1]).convert("RGB")
    N = bl(f32(N.crop((0, 0, N.width, int(N.height * .71))).resize((W, HZ + 6), Image.LANCZOS)), 1.2); N = np.concatenate([N, np.repeat(N[-1:], H - len(N), 0)])
    lu = lambda a: a.mean(-1, keepdims=True); base = bl(N, 150); N = N * (lu(base) + 20) / (lu(base) * 1.9) ; N = N * (lu(cielo)[:HZ].mean() / lu(N)[:HZ].mean())     # aplana su claro de la izquierda
    cielo = cielo * .45 + N * .55
L = cielo * (.62 + .38 * mesa)
# tierra lejana: tono de la escena y bruma hacia el horizonte
g = Z.mean(-1, keepdims=True); m = bl(np.repeat(g, 3, -1), 60)[..., :1]; col = A[1300:1500, 300:1300].mean((0, 1)) * np.array([.92, .98, .98])     # su dibujo, con la tierra de la escena
t = col * np.clip(g / np.maximum(m, 6), .45, 1.5) ** .6 * (.8 + .2 * np.clip(Z / np.maximum(g, 4) / (Z / np.maximum(g, 4)).mean((0, 1)), .8, 1.2)); n = .5 * np.exp(-np.maximum(Y - HZ, 0) / 16.)[:, None, None]; t = t * (1 - n) + cielo[HZ - 20].mean(0) * n
q = s((Y - HZ + 3) / 5); L = L * (1 - q) + t * q
q = s((Y - 905) / 60); L = L * (1 - q) + A * q
L += np.random.default_rng(9).normal(0, .35, (H, W, 1)).astype(np.float32); im(L).save(sys.argv[1])
