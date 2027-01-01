"""P-hrfeqw: monta los edificios pintados y al niño sobre el terreno de terreno3d.py, y comprueba la colocación.
Uso: monta_terreno.py TERRENO (sin .png) MÁSCARAS (carpeta de m-*.png y escalas.txt) [--gris]   → TERRENO-de-pie.png, TERRENO-alzando.png, TERRENO-edificios.png y TERRENO-m-cielo.png"""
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
def comprueba(D, C, vis, tierra, P, mal):
    """vis: parte tapada por edificios; tierra: parte que no es cielo; P: distancia de lo que se ve en cada punto."""
    falla = lambda si, que: mal.append(que) if si else None; L, K = D["edificios"], D["caidos"]; B = [caja(t, C) for t in L]; hu = {}; nom = lambda t: f"{t['grupo']} {t['edificio']} {t['x']}"; sal = next(b for t, b in zip(L, B) if t["edificio"] == "salon")
    for i, a in enumerate(L):
        falla(abs(a["px_m"] * a["distancia"] - t3.F) > 15, f"escala {nom(a)}"); falla(a["edificio"] == "choza" and (B[i][1] - B[i][0] > .95 * (sal[1] - sal[0]) or a["y"] - B[i][2] > .95 * (L[0]["y"] - sal[2])), f"más grande que el salón: {nom(a)}")
        for j in range(i + 1, len(L)):
            b = L[j]; dy = abs(a["y"] - b["y"]); falla(dy < 4, f"bases a {dy:.1f} px: {nom(a)} / {nom(b)}"); (xa, da), (xb, db) = t3.m(a["x"], a["distancia"]), t3.m(b["x"], b["distancia"]); h = np.hypot(xa - xb, da - db) - t3.RADIO[a["edificio"]] - t3.RADIO[b["edificio"]]
            if a["grupo"] != b["grupo"]:
                for g in (a["grupo"], b["grupo"]): hu[g] = min(h, hu.get(g, 1e3))
            falla(h < (8 if a["grupo"] != b["grupo"] else 2), f"hueco {h:.1f} m: {nom(a)} / {nom(b)}"); so = min(B[i][1], B[j][1]) - max(B[i][0], B[j][0]); falla(so > 0 and min(a["y"], b["y"]) > max(B[i][2], B[j][2]), f"se montan {so:.0f} px: {nom(a)} / {nom(b)}")
    vi = sum(t["edificio"] in ("choza", "tienda") for t in L); falla(vi != 16, f"{vi} chozas y tiendas"); mu = D["muro_en_pie"]; falla(not .15 <= mu <= .20, f"muro en pie: {mu:.0%}"); falla(not 10 <= len(K) <= 15, f"{len(K)} caídos"); Y, X = np.mgrid[:H, :W]; nino = np.zeros((H, W), bool); R = {}
    for p in ("de-pie", "alzando", "grito"):
        z = f32(pon(p).getchannel("A").filter(ImageFilter.MaxFilter(9))) > 60; nino |= z; s_ = (vis > .1) & z; falla(s_.any(), f"{int(s_.sum())} px detrás de {p}")
        xs = np.where(z.any(0))[0]; c = (tierra[:HZ + 20, xs[0]:xs[-1]] > .5); R[p] = HZ + 20 - int(c.sum(0).max()); falla(R[p] < HZ, f"la cresta sube a y = {R[p]} detrás de {p}")       # por encima del horizonte, cielo limpio en todo su ancho
    for k in K:
        x, y, e = k["x"], k["y"], t3.F / k["distancia"]; o = np.s_[int(y - .3 * e):int(y) + 1, int(x - .9 * e):int(x + .9 * e)]; falla(nino[o].any(), f"caído tapado por el niño: {x}, {y}"); falla((vis[o] > .1).any(), f"caído sobre un edificio: {x}, {y}"); falla(np.median(np.abs(P[o] - k["distancia"])) > 4, f"caído que no se ve: {x}, {y}")
    for t, b in zip(L, B): print(f"  {t['grupo']:7}{t['edificio']:8} x {t['x']:5} base {t['y']:6.0f}  a {t['distancia']} m  {t['px_m']:5.1f} px/m  alto {t['y'] - b[2]:4.0f} px")
    print(f"{vi} chozas y tiendas; hueco de cada grupo al más cercano, {min(hu.values()):.0f}-{max(hu.values()):.0f} m, media {np.mean(list(hu.values())):.0f} (la C anterior: 21-77, media 39); muro en pie {mu:.0%}; {len(K)} caídos; lo más alto del terreno detrás del niño (horizonte {HZ}): {R}"); print("TODO BIEN" if not mal else "  MAL: " + "\n  MAL: ".join(mal))
def main():
    ter = sys.argv[1]; g = "--gris" in sys.argv; R = Image.open(ter + ("-gris.png" if g else ".png")).convert("RGBA").resize((W, H), Image.LANCZOS); R = f32(R); al = R[..., 3:] / 255; T = R[..., :3]; L = T * al + cielo() * (1 - al)
    im(255 - 255 * al[..., 0]).save(ter + "-m-cielo.png"); P = f32(Image.open(ter + "-fondo.png").resize((W, H), Image.NEAREST)) / 65.535; P[P < 1] = 1e5; D_ = json.load(open(ter + "-sitios.json")); tierra = P < 9e4 if g else al[..., 0]; S = D_["edificios"]; C = {n: mp.sprite(n) for n in mp.ED}; E = np.zeros((H, W, 4), np.float32); G = L.copy(); oc = []
    for t in sorted(S, key=lambda t: -t["distancia"]):
        a, px, su = C[t["edificio"]]; e = t["px_m"] / px; d = t["distancia"]; a = a[:, ::-1] if t["espejo"] else a; w, h = round(a.shape[1] * e), round(a.shape[0] * e); al = a[..., 3] / 255
        q = np.dstack([f32(Image.fromarray(c).resize((w, h), Image.LANCZOS)) for c in (*np.moveaxis(a[..., :3] * al[..., None], 2, 0), al)]); al = q[..., 3:].clip(0, 1); rgb = q[..., :3].clip(0, 255)
        x0, y0 = round(t["x"] - w / 2), round(t["y"] - su * e); ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w); o = np.s_[ya:yb, xa:xb]; s_ = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]
        br = L[HZ + 2:HZ + 12, max(0, t["x"] - 90):t["x"] + 90].mean((0, 1)); n = 1 - np.exp(-d / 1300); ras = np.clip((np.arange(h) - su * e + 1.6 * t["px_m"]) / (1.6 * t["px_m"]), 0, 1)[:, None, None]
        v = bl(np.repeat((P[o] >= d - t3.RADIO[t["edificio"]] * 1.1)[..., None] * 255., 3, 2), .8)[..., :1] / 255; A = al[s_] * v        # lo que tiene delante lo tapa
        oc += [f"tapado al {100 - 100 * A.sum() / al[:int(su * e)].sum():.0f} %: {t['grupo']} {t['edificio']}"] * bool(A.sum() < .8 * al[:int(su * e)].sum())
        c = rgb * np.array([.86, .78, .78]) * (1 - .35 * ras) * (1 - n) + br * n * al; G[o] = G[o] * (1 - A) + c[s_] * v; E[o] = E[o] * (1 - A) + np.dstack([c[s_] * v, 255 * A])
    comprueba(D_, C, E[..., 3] / 255, tierra, P, oc); E[..., :3] /= np.maximum(E[..., 3:] / 255, 1e-3); Image.fromarray(E.clip(0, 255).astype(np.uint8), "RGBA").save(ter + "-edificios.png")
    lo = None if g else f32(Image.open(ter + "-m-loma.png").convert("RGBA").resize((W, H), Image.LANCZOS))[..., 3:] / 255
    if lo is not None: G = G * (1 - lo) + L * lo      # la loma y sus matas, por delante
    for p in ("de-pie", "alzando"):
        k = pon(p); x0, _, x1, y1 = k.getchannel("A").point(lambda v: 255 * (v > 120)).getbbox(); cx = 1772 if p == "de-pie" else 1762; s_ = Image.new("L", (W, H), 0); D = ImageDraw.Draw(s_); D.ellipse((cx - 110, y1 - 34, cx + 115, y1 + 16), fill=170)
        r = im(G * (1 - f32(s_.filter(ImageFilter.GaussianBlur(11)))[..., None] / 255 * .7)).convert("RGBA"); r.alpha_composite(k); r.convert("RGB").save(f"{ter}-{p}.png")
if __name__ == "__main__": main()
