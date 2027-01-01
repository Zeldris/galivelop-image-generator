"""P-hrfeqw: pinta la C3 aprobada (ficha maktor-terreno) por piezas, cada una en grande y en una sola pasada.
Uso: terreno_pinta.py CARPETA_C3 cie2 | lln1 … lln5 | loc1 loc2      → init en examples/tarkor/entrega/referencias y pedido en ~/.cache/gvt/gorhorn2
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
   "Old dark dried red stains soaked deep into the earth with uneven faded edges. Small fallen warriors in leather and hide lying still on the ground, seen from far away, plain and without detail. Thin wooden spears stuck in the earth. "
   "No roads, no wheel tracks, no machines, no houses, no standing people, no animals, no fire, no text."),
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
def base(d, v="C3"):       # la maqueta sin edificios, sobre el cielo; la sangre, a rojo oscuro; la tierra pisada, menos blanca
    a = f32(Image.open(d / f"{v}.png")); m = lambda n: f32(Image.open(d / f"{v}-m-{n}.png"))[..., None]; s, p = m("sangre"), m("senderos"); s, p = s / max(s.max(), 1), p / max(p.max(), 1); p = p * (1 - f32(Image.open(d / f"{v}-m-loma.png").convert("RGBA").getchannel("A"))[..., None] / 255)
    rng = np.random.default_rng(7); q = 0     # la sangre, absorbida a manchas: bordes rotos y huecos de tierra, no una cinta
    for r, k in ((2, .3), (7, .4), (20, .3)):
        z = f32(Image.fromarray(rng.integers(0, 256, (H // 2, W), np.uint8)).resize((W, H)).filter(ImageFilter.GaussianBlur(r))); q = q + k * (z - z.mean()) / z.std()
    s = f32(Image.fromarray((s[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)))[..., None] / 255; s = np.clip((s - .42 + .30 * q[..., None]) * 2.2, 0, 1) * (s > .04)
    c = a[..., :3]; l = c @ [.3, .59, .11]; l = l[..., None]; c = c * (1 - .55 * p) + .55 * p * l * [1.22, .93, .68]; c = c * (1 - .8 * s) + .8 * s * (l * [.62, .10, .07] + [20, 2, 2])
    t = a[..., 3:] / 255; return Image.fromarray(np.clip(c * t + np.clip(mt.bl(cielo2(), 2), 0, 255) * (1 - t), 0, 255).astype(np.uint8))
if __name__ == "__main__":
    d = Path(sys.argv[1]).expanduser(); B = {}
    for k in sys.argv[2:]:
        s, f, t = P.get(k) or P["llano"]; o = {"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}
        if f:
            v, (x, y), w, h = ("C3b", LOMA[k], 1440, 823) if k in LOMA else ("C3", LLANO[k], VW, VH); B[v] = B.get(v) or base(d, v)
            B[v].crop((x, y, x + w, y + h)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png"); o |= {"initImage": f"entrega/referencias/init-{k}.png", "strength": f}
        (G / f"{k}.json").write_text(json.dumps(o, ensure_ascii=False)); print(k, "listo")
