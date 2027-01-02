"""P-hrfeqw: remata el poblado ya montado por terreno_pinta.py: apoya los edificios, casa los caídos con la tierra y lo enciende con fue1, fue2 y hum1.
Uso: remate.py MONTAJE.png TERRENO (…/c3/C3c) SALIDA   → SALIDA.png, SALIDA-fondo.png (sin fuego), SALIDA-humo.png, SALIDA-fuego.png y SALIDA-luz.png
Cada fuego sale de un edificio de TERRENO-sitios.json y se mide en metros con su escala: si el poblado se mueve, el fuego va detrás."""
import json, sys
import numpy as np
from PIL import Image
import terreno3d as t3
from terreno_pinta import edificios
from incendio import W, H, bl, f32, humo, im, llamas
# edificio (grupo, clase, orden dentro del grupo), desvío a lo ancho y altura del pie en metros, alto y ancho de la llama en metros, ¿detrás?, fuerza
FUEGOS = [("centro", "salon", 0, 4.5, 3, 7, 6, 1, 1), ("centro", "salon", 0, -5, 1, 4.5, 4, 1, .9), ("g2", "choza", 1, 0, 2, 7, 6, 1, 1), ("g3", "choza", 0, 1, 2, 7.5, 7, 1, 1), ("g3", "choza", 0, -3.2, 0, 2.6, 3, 0, .9),
          ("g4", "choza", 1, 0, 2, 6.5, 6, 1, 1), ("g4", "choza", 1, 3.4, 0, 2.4, 2.6, 0, .9), ("g5", "choza", 1, 0, 2, 6, 6, 1, .9), ("g1", "tienda", 0, .5, 0, 3.2, 3.4, 0, .95), ("torre1", "atalaya", 0, 0, 7.5, 3.6, 3.2, 0, .9)]
# columnas de humo: edificio del que salen, ancho del cuadro de hum1 en metros y densidad
HUMOS = [("g5", "choza", 1, 75, .5), ("g3", "choza", 0, 85, .7), ("torre1", "atalaya", 0, 45, .5), ("g2", "choza", 1, 75, .65), ("g4", "choza", 1, 60, .65), ("centro", "salon", 0, 62, .8)]
CALOR = np.array([1, .46, .15], np.float32)
def sitio(D, g, e, i): return [s for s in D["edificios"] if (s["grupo"], s["edificio"]) == (g, e)][i]
def apoya(L, D, al, lo, ter, E):       # sombra pegada al pie de cada edificio y de cada caído; la piel, con el polvo y la luz de la tierra
    yy, xx = np.mgrid[:H, :W].astype(np.float32); s = np.zeros((H, W), np.float32)
    for e in D["edificios"]:
        a = t3.RADIO[e["edificio"]] * e["px_m"]; b = max(a * .13, 2.5); s = np.maximum(s, .62 * np.exp(-(((xx - e["x"] - .12 * a) / (1.05 * a)) ** 4) - ((yy - e["y"]) / b) ** 2))
    k = f32(Image.open(ter + "-m-caidos.png").convert("RGBA").getchannel("A")) / 255 * (1 - lo) * (1 - al[..., 0])
    s = np.maximum(s * (1 - k), .5 * np.roll(bl(k * 255, 2.5) / 255, (2, 2), (0, 1)) * (1 - k)) * (1 - al[..., 0]) * (1 - .8 * lo)
    u = np.zeros((H, W), np.float32); osc = (al[..., 0] > .9) & (E[..., :3].max(-1) < 48)       # umbral: lo oscuro de la puerta sale al suelo y se apaga, sin filo recto
    for e in D["edificios"]:
        p = e["px_m"]; Y, q, n = round(e["y"]), round(t3.RADIO[e["edificio"]] * p * .5), max(round(.9 * p), 4); xs = np.arange(max(round(e["x"]) - q, 0), min(round(e["x"]) + q, W))
        v = osc[Y - 2 * n:Y + n, xs]; v = v.sum(0) > n; t = [z for z in np.split(np.arange(len(xs)), np.nonzero(np.diff(v.astype(int)))[0] + 1) if v[z[0]]]
        if not t: continue
        z = xs[max(t, key=len)]; b = Y - 2 * n + int(np.median([np.nonzero(osc[Y - 2 * n:Y + n, x])[0][-1] for x in z])); m = len(z) / 2       # una sombra por puerta, tan ancha como su hueco
        u = np.maximum(u, .93 * np.exp(-(np.abs(xx - z.mean()) / (1.15 * m)) ** 6) * np.exp(-(np.clip(yy - b, 0, None) / (.9 * n)) ** 1.6) * (yy > b - 2 * n))
    u = u * (1 - al[..., 0]) * (1 - .8 * lo); s = np.maximum(s, u)
    g = L @ np.array([.3, .59, .11], np.float32); piel = .62 * L * np.array([.95, .80, .70]) + .38 * g[..., None] * np.array([1.05, .70, .52]); k = .85 * k[..., None]
    return (L * (1 - k) + piel * k) * (1 - s[..., None] * np.array([.9, 1, 1]))
def enciende(L, D, al, lo):
    F, ll = np.zeros((H, W, 3), np.float32), llamas(); yy, xx = np.mgrid[:H, :W].astype(np.float32); ch = np.zeros((H, W), np.float32); tapa = 1 - lo[..., None]
    for n, (g, e, i, dx, alto, m, an, det, f) in enumerate(FUEGOS):
        s = sitio(D, g, e, i); p = s["px_m"]; x, y = round(s["x"] + dx * p), round(s["y"] - alto * p); a = ll[n % len(ll)]; h = round(m * p); w = round(a.shape[1] * h / a.shape[0]); ancho = round(an * p)
        if w > ancho:       # un frente largo se usa por trozos, no aplastado
            c = int(a.shape[1] * ancho / w); i0 = (n * 211) % max(1, a.shape[1] - c); a = a[:, i0:i0 + c] * np.clip(np.minimum(np.arange(c), np.arange(c)[::-1]) / (.22 * c), 0, 1)[None, :, None]; w = ancho
        a = f32(im(a).resize((w, h), Image.LANCZOS)) * f * np.clip(np.arange(h)[::-1] / (.12 * h), 0, 1)[:, None, None]; x0 = x - w // 2; xa, xb = max(0, x0), min(W, x0 + w); o = np.s_[y - h:y, xa:xb]
        F[o] = 255 - (255 - F[o]) * (1 - a[:, xa - x0:xb - x0] * (1 - al[o] * det) / 255)
        ch += f * m / 6 * (.45 if det else 1) * np.exp(-((xx - x) / (1.5 * m * p)) ** 2 - (np.clip(yy - s["y"], 0, None) / (.35 * m * p)) ** 2) * np.clip((yy - s["y"] + 1.2 * p) / (1.2 * p), 0, 1)
    F *= tapa; g = F.mean(-1, keepdims=True).repeat(3, -1); cerca, lejos = bl(g * 1.5, 9) / 255, sum(bl(g * 4, r) for r in (35, 100)) / 2 / 255
    luz = (cerca * 4 + lejos * 4.5 + (1 - np.exp(-ch * .8))[..., None] * (1 - al) * np.array([1, 1.15, .4], np.float32)) * CALOR * tapa; aire = (cerca * 9 + lejos * 26) * CALOR * tapa
    hu, pie = humo(); A, C = np.zeros((H, W, 1), np.float32), np.zeros((H, W, 3), np.float32); cl = (bl(g * 4, 50) * .6 + bl(g * 4, 120) * .9) / 255
    for ge, e, i, an, d in HUMOS:
        s = sitio(D, ge, e, i); an = round(an * s["px_m"]); q = an / hu.shape[1]; y = round(s["y"] - (7.5 if e == "atalaya" else 4) * s["px_m"]); t = f32(im(hu).resize((an, int(hu.shape[0] * q)), Image.LANCZOS)); y0, x0 = y - t.shape[0], int(s["x"] - pie * q)
        t = t[max(0, -y0):]; y0 = max(0, y0); xa, xb = max(0, x0), min(W, x0 + an); t = t[:, xa - x0:xb - x0]; o = np.s_[y0:y0 + t.shape[0], xa:xb]
        a = t[..., 1:2] / 255 * d * np.clip((y - np.arange(y0, y)) / 22., 0, 1)[:, None, None] * (1 - al[o]) * tapa[o]; c = np.array([27, 26, 29]) + np.array([44, 41, 42]) * np.clip((t[..., :1] - 70) / 110, 0, 1); C[o] = C[o] * (1 - a) + c * a; A[o] = A[o] * (1 - a) + a
    C += A * cl * CALOR * 74; k = np.clip(F.max(-1, keepdims=True) / 150, 0, 1) * .9; R = np.clip(L * (1 + luz) + aire, 0, 255) * (1 - A) + C
    return {"": R * (1 - k) + F, "-fondo": L, "-humo": np.dstack([C / np.maximum(A, 1e-3), A * 255]), "-fuego": F, "-luz": aire + L * luz}
if __name__ == "__main__":
    mon, ter, sal = sys.argv[1:4]; L = f32(Image.open(mon).convert("RGB")); D = json.load(open(ter + "-sitios.json")); E = edificios(ter); al = E[..., 3:] / 255; lo = f32(Image.open(ter + "-m-loma.png").convert("RGBA").getchannel("A")) / 255
    for n, a in enciende(apoya(L, D, al, lo, ter, E), D, al, lo).items(): im(a).save(f"{sal}{n}.png")
