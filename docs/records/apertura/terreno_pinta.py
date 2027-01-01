"""P-hrfeqw: pinta la C3 aprobada (ficha maktor-terreno) por piezas, cada una en grande y en una sola pasada.
Uso: terreno_pinta.py CARPETA_C3 cie2 | lln1 … lln5 | loc1 loc2 | SALIDA.png (montaje)      → init en examples/tarkor/entrega/referencias y pedido en ~/.cache/gvt/gorhorn2
El llano va en cinco ventanas de 672x384 sin cielo que se solapan 168 px, pintadas al doble y a 0,36. En tres de 1000x571 y a 0,50 (llc1)
el modelo rehacía la escena: borró caídos y troncos, y «ruts» y «drag marks» dieron rodadas de coche.
La loma, en dos de 1440x823 que se solapan 192 px, sobre la C3b (la maza nueva). Al montar, siempre con las máscaras C3b."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import monta_terreno as mt
W, H = 2688, 1536; G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"
f32 = lambda i: np.asarray(i, np.float32)
LLANO = {f"lln{i + 1}": (504 * i, 815) for i in range(5)}; VW, VH = 672, 384
LOMA = {"loc1": (0, 713), "loc2": (1248, 713)}
CINE = ("Live-action film still from a dark fantasy epic, real location, natural textures, high contrast. Dusk in a red desert: the last low sun is far behind and to the left, "
        "raking warm light along the edges of the ground, long deep shadows falling to the right and towards the camera. Muted colours: dark umber, ochre, dried-blood red earth, cold blue grey sky. ")
P = {
 "cie2": (9402, None, CINE + "Only sky, filling the whole picture: a heavy dusk sky over a flat desert, large torn banks of dark slate blue storm cloud stretched by the wind from left to right in several "
   "layers, thick and weighty in the upper right, thinner and broken towards the lower left, where a pale dull gold glow comes from below the picture and lights the undersides of the clouds with faint ember "
   "orange. Real soft volume inside the clouds, smooth clean gradients between them. No sun, no moon, no stars, no birds, no smoke, no lightning, no rain, no land, no text."),
 "llano": (9431, .36, CINE + "Looking slightly down across a real eroded red earth slope after an ancient battle, no sky in the picture. Hard dry cracked ground with crumbling irregular edges, low broken earth ledges, "
   "gritty trampled soil, pebbles, loose stones, dust, small dry scrub tufts, patches of paler trodden earth. Sharpened rough wooden logs, black and charred, standing crooked or fallen. "
   "Old dark dried red stains soaked deep into the earth with uneven faded edges. Only earth, stone, dry scrub and burnt wood. "
   "No roads, no wheel tracks, no machines, no metal, no cloth, no bright objects, no rubbish, no poles, no houses, no standing people, no animals, no fire, no text."),
 "loc1": (9421, .45, CINE + "Low camera close to hard cracked red earth on a bare rise, trodden by a battle: dry polygonal mud plates with crumbling edges, irregular cracks of different widths, dust, grit, small stones, broad bare "
   "footprints pressed into the crust, a few tufts of dry scrub. On the left a broken curved tower shield of dull grey metal half buried in the earth, scratched and dented. Right of it a heavy dark war mace lying on the ground: round head of "
   "pitted cracked brown stone with dried blood in the cracks, thick uneven black iron spikes, a riveted iron collar, a dark wooden shaft wrapped in worn leather. Far behind, out of focus, an eroded red plain. No people, no buildings, no fire, no text."),
 "loc2": (9421, .45, CINE + "Low camera close to hard cracked red earth on a bare rise, trodden by a battle: dry polygonal mud plates with crumbling edges, irregular cracks of different widths, dust, grit, small stones, broad bare "
   "footprints pressed into the crust, tufts of dry scrub on the right. On the right a broken long pike of dull grey metal and a wooden spear with a dirty bone point lie on the ground, scratched and dusty. "
   "Far behind, out of focus, eroded red earth terraces. No people, no buildings, no fire, no text."),
}
def cielo2():       # cie2: la franja de encima de su horizonte, sin estirarla; menos verde arriba a la derecha
    import glob
    N = Image.open(sorted(glob.glob(mt.mp.V + "cie2/@panorama/attempts/q*.raw.png"))[-1]).convert("RGB"); N = f32(N.crop((0, 100, N.width, 556)).resize((W, 820), Image.LANCZOS))
    l = (N @ [.3, .59, .11])[..., None]; N = N * .72 + l * [.27, .28, .30]; return np.concatenate([N, np.repeat(N[-1:], H - 820, 0)])
def alfa(d, v, n): a = f32(Image.open(d / f"{v}-m-{n}.png").convert("RGBA").getchannel("A")); return a / max(a.max(), 1)
def rellena(c, m):       # tapa cada pieza con la tierra de al lado, a la misma altura (misma escala), y difumina el borde
    dil = lambda a, r: np.asarray(Image.fromarray(a.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(r))) > 0
    m = dil(m > .03, 9); o = c.copy(); t = dil(m, 5).reshape(H // 8, 8, W // 8, 8).any((1, 3)); L = np.zeros(t.shape, int); cajas = []
    for p in zip(*np.nonzero(t)):       # piezas sueltas, en cuadros de 8 px
        if L[p]: continue
        cola, v = [p], [p]; L[p] = len(cajas) + 1
        while cola:
            a, b = cola.pop()
            for n in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= n[0] < t.shape[0] and 0 <= n[1] < t.shape[1] and t[n] and not L[n]: L[n] = L[p]; cola.append(n); v.append(n)
        y, x = zip(*v); cajas.append((slice(min(y) * 8, max(y) * 8 + 8), slice(min(x) * 8, max(x) * 8 + 8)))
    L = L.repeat(8, 0).repeat(8, 1)
    for q, z in enumerate(cajas, 1):
        g = (L[z] == q) & m[z]; x0, x1 = z[1].start, z[1].stop; best = None
        for dx in sorted((e * k for k in range(x1 - x0, 1400, 12) for e in (1, -1)), key=abs):
            if x0 + dx < 0 or x1 + dx > W: continue
            u = m[z[0], x0 + dx:x1 + dx][g].mean()
            if best is None or u < best[0] - .02: best = (u, dx)
            if u == 0: break
        if best: o[z][g] = c[z[0], x0 + best[1]:x1 + best[1]][g]
    k = mt.bl(m.astype(np.float32), 2)[..., None]; return c * (1 - np.clip(k * 2, 0, 1)) + o * np.clip(k * 2, 0, 1)
def monta(d, v="C3b"):       # lo pintado en su sitio, con las máscaras de la maqueta; lo que aún no está pintado se ve en maqueta
    import glob
    A = f32(base(d, v)); loma, k = alfa(d, v, "loma"), np.clip(alfa(d, v, "caidos") + alfa(d, v, "restos"), 0, 1); M = A.copy()
    for n, (x, y), w, h, z in [(n, p, VW, VH, 1 - loma) for n, p in LLANO.items()] + [(n, p, 1440, 823, loma) for n, p in LOMA.items()]:
        f = sorted(glob.glob(mt.mp.V + f"{n}/@panorama/attempts/q*.raw.png")); h = min(h, H - y)
        if not f: continue
        I = Image.open(f[-1]).convert("RGB").resize((w, 384 if w == VW else 823), Image.LANCZOS).crop((0, 0, w, h)); g = np.ones((h, w), np.float32); u = np.arange(w, dtype=np.float32); e = 160 if w == VW else 185
        if x: g *= np.clip(u / e, 0, 1)
        if w == VW: g *= np.clip(np.arange(h, dtype=np.float32) / 12, 0, 1)[:, None]
        g = (g * z[y:y + h, x:x + w])[..., None]; M[y:y + h, x:x + w] = M[y:y + h, x:x + w] * (1 - g) + f32(I) * g
    k = (k * (1 - loma))[..., None]; M = M * (1 - k) + A * k; I = Image.fromarray(M.clip(0, 255).astype(np.uint8)).convert("RGBA"); I.alpha_composite(Image.open(d / f"{v}-edificios.png")); return I.convert("RGB")
def base(d, v="C3"):       # la maqueta sin edificios, sobre el cielo; la sangre, a rojo oscuro; la tierra pisada, menos blanca
    a = f32(Image.open(d / f"{v}.png")); m = lambda n: f32(Image.open(d / f"{v}-m-{n}.png"))[..., None]; s, p = m("sangre"), m("senderos"); s, p = s / max(s.max(), 1), p / max(p.max(), 1); p = p * (1 - f32(Image.open(d / f"{v}-m-loma.png").convert("RGBA").getchannel("A"))[..., None] / 255)
    rng = np.random.default_rng(7); q = 0     # la sangre, absorbida a manchas: bordes rotos y huecos de tierra, no una cinta
    for r, k in ((2, .3), (7, .4), (20, .3)):
        z = f32(Image.fromarray(rng.integers(0, 256, (H // 2, W), np.uint8)).resize((W, H)).filter(ImageFilter.GaussianBlur(r))); q = q + k * (z - z.mean()) / z.std()
    s = f32(Image.fromarray((s[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)))[..., None] / 255; s = np.clip((s - .42 + .30 * q[..., None]) * 2.2, 0, 1) * (s > .04)
    c = a[..., :3]; l = c @ [.3, .59, .11]; l = l[..., None]; c = c * (1 - .55 * p) + .55 * p * l * [1.22, .93, .68]; c = c * (1 - .8 * s) + .8 * s * (l * [.62, .10, .07] + [20, 2, 2])
    if v == 'C3': c = rellena(c, np.maximum(alfa(d, v, 'caidos'), alfa(d, v, 'restos')))     # los caídos salen como maderos: ellos y las armas se quitan antes de pintar y se montan después
    t = a[..., 3:] / 255; return Image.fromarray(np.clip(c * t + np.clip(mt.bl(cielo2(), 2), 0, 255) * (1 - t), 0, 255).astype(np.uint8))
if __name__ == "__main__":
    d = Path(sys.argv[1]).expanduser(); B = {}
    for k in sys.argv[2:]:
        if k.endswith('.png'): monta(d).save(k); continue
        s, f, t = P.get(k) or P["llano"]; o = {"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}
        if f:
            v, (x, y), w, h = ("C3b", LOMA[k], 1440, 823) if k in LOMA else ("C3", LLANO[k], VW, VH); B[v] = B.get(v) or base(d, v)
            B[v].crop((x, y, x + w, y + h)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png"); o |= {"initImage": f"entrega/referencias/init-{k}.png", "strength": f}
        (G / f"{k}.json").write_text(json.dumps(o, ensure_ascii=False)); print(k, "listo")
