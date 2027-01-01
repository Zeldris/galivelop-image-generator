"""P-hrfeqw: monta los edificios pintados y al niño sobre el terreno de terreno3d.py, y comprueba la colocación.
Uso: monta_terreno.py A|B|C TERRENO (sin .png) MÁSCARAS (carpeta de m-*.png y escalas.txt) [--gris]   → TERRENO-de-pie.png, TERRENO-alzando.png y TERRENO-edificios.png"""
import functools, glob, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import coloca, monta_poblado as mp, terreno3d as t3
W, H, HZ = t3.W, t3.H, t3.HZ; f32, im = mp.f32, mp.im; bl = lambda a, r: f32(im(a).filter(ImageFilter.GaussianBlur(r)))
pon = functools.lru_cache(None)(coloca.pon)
def cielo():
    N = Image.open(sorted(glob.glob(mp.V + "cie1/@panorama/attempts/q*.raw.png"))[-1]).convert("RGB"); N = bl(f32(N.crop((0, 0, N.width, int(N.height * .71))).resize((W, HZ + 12), Image.LANCZOS)), 1.2)
    return np.concatenate([N, np.repeat(N[-1:], H - len(N), 0)]) * 1.25
def caja(t, C):       # silueta del edificio en el lienzo: x0, x1, y de arriba
    a, px, su = C[t["edificio"]]; e = t["px_m"] / px; v = a[:int(su)] * (a[:int(su), :, 3:] > 110); ys, xs = np.where(v[..., 3] > 0); c = a.shape[1] / 2; xs = (xs - c) * (-1 if t["espejo"] else 1)
    return t["x"] + xs.min() * e, t["x"] + xs.max() * e, t["y"] - (su - ys.min()) * e
def comprueba(L, C, vis, mal):
    n = 0
    for i, a in enumerate(L):
        r = a["px_m"] * a["distancia"]; mal += [f"escala {a['edificio']}"] * (abs(r - t3.F) > 15)
        for b in L[i + 1:]:
            if a["grupo"] == b["grupo"]: continue
            dy = abs(a["y"] - b["y"]); n += 1
            if dy < 4: mal.append(f"bases a {dy:.1f} px: {a['grupo']} {a['edificio']} {a['x']} / {b['grupo']} {b['edificio']} {b['x']}")
            (xa, da), (xb, db) = t3.m(a["x"], a["distancia"]), t3.m(b["x"], b["distancia"]); hu = np.hypot(xa - xb, da - db) - t3.RADIO[a["edificio"]] - t3.RADIO[b["edificio"]]
            if hu < 16: mal.append(f"hueco {hu:.0f} m: {a['grupo']} {a['edificio']} / {b['grupo']} {b['edificio']}")
            A, B = caja(a, C), caja(b, C); so = min(A[1], B[1]) - max(A[0], B[0])
            if so > 6 and min(a["y"], b["y"]) > max(A[2], B[2]): mal.append(f"se montan {so:.0f} px: {a['grupo']} {a['edificio']} {a['x']} / {b['grupo']} {b['edificio']} {b['x']}")
    for p in ("de-pie", "alzando", "grito"):
        z = f32(pon(p).getchannel("A").filter(ImageFilter.MaxFilter(9))) > 60; s_ = (vis > .1) & z; mal += [f"{int(s_.sum())} px detrás de {p}"] * bool(s_.any())
    for t in L: print(f"  {t['grupo']:7}{t['edificio']:8} x {t['x']:5} base {t['y']:6.0f}  a {t['distancia']} m  {t['px_m']:5.1f} px/m  alto {t['y'] - caja(t, C)[2]:4.0f} px")
    print(f"{n} parejas;", "TODO BIEN" if not mal else "\n  MAL: " + "\n  MAL: ".join(mal))
def main():
    op, ter = sys.argv[1:3]; g = "--gris" in sys.argv; R = Image.open(ter + ("-gris.png" if g else ".png")).convert("RGBA").resize((W, H), Image.LANCZOS); R = f32(R); al = R[..., 3:] / 255; T = R[..., :3]; L = T * al + cielo() * (1 - al)
    P = f32(Image.fromarray(t3.profundidad(op)[0]).resize((W, H), Image.NEAREST)); S = json.load(open(ter + "-sitios.json")); C = {n: mp.sprite(n) for n in mp.ED}; E = np.zeros((H, W, 4), np.float32); G = L.copy(); oc = []
    for t in sorted(S, key=lambda t: -t["distancia"]):
        a, px, su = C[t["edificio"]]; e = t["px_m"] / px; d = t["distancia"]; a = a[:, ::-1] if t["espejo"] else a; w, h = round(a.shape[1] * e), round(a.shape[0] * e); al = a[..., 3] / 255
        q = np.dstack([f32(Image.fromarray(c).resize((w, h), Image.LANCZOS)) for c in (*np.moveaxis(a[..., :3] * al[..., None], 2, 0), al)]); al = q[..., 3:].clip(0, 1); rgb = q[..., :3].clip(0, 255)
        x0, y0 = round(t["x"] - w / 2), round(t["y"] - su * e); ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w); o = np.s_[ya:yb, xa:xb]; s_ = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]
        br = L[HZ + 2:HZ + 12, max(0, t["x"] - 90):t["x"] + 90].mean((0, 1)); n = 1 - np.exp(-d / 1300); ras = np.clip((np.arange(h) - su * e + 1.6 * t["px_m"]) / (1.6 * t["px_m"]), 0, 1)[:, None, None]
        v = bl(np.repeat((P[o] >= d - t3.RADIO[t["edificio"]] * .75)[..., None] * 255., 3, 2), .8)[..., :1] / 255; A = al[s_] * v        # lo que tiene delante lo tapa
        oc += [f"tapado al {100 - 100 * A.sum() / al[:int(su * e)].sum():.0f} %: {t['grupo']} {t['edificio']}"] * bool(A.sum() < .8 * al[:int(su * e)].sum())
        c = rgb * np.array([.86, .78, .78]) * (1 - .35 * ras) * (1 - n) + br * n * al; G[o] = G[o] * (1 - A) + c[s_] * v; E[o] = E[o] * (1 - A) + np.dstack([c[s_] * v, 255 * A])
    comprueba(S, C, E[..., 3] / 255, oc); E[..., :3] /= np.maximum(E[..., 3:] / 255, 1e-3); Image.fromarray(E.clip(0, 255).astype(np.uint8), "RGBA").save(ter + "-edificios.png")
    lo = None if g else f32(Image.open(ter + "-loma.png").convert("RGBA").resize((W, H), Image.LANCZOS))[..., 3:] / 255
    if lo is not None: G = G * (1 - lo) + L * lo      # la loma y sus matas, por delante
    for p in ("de-pie", "alzando"):
        k = pon(p); x0, _, x1, y1 = k.getchannel("A").point(lambda v: 255 * (v > 120)).getbbox(); cx = 1772 if p == "de-pie" else 1762; s_ = Image.new("L", (W, H), 0); D = ImageDraw.Draw(s_); D.ellipse((cx - 110, y1 - 34, cx + 115, y1 + 16), fill=170)
        r = im(G * (1 - f32(s_.filter(ImageFilter.GaussianBlur(11)))[..., None] / 255 * .7)).convert("RGBA"); r.alpha_composite(k); r.convert("RGB").save(f"{ter}-{p}.png")
if __name__ == "__main__": main()
