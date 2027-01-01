"""P-hrfeqw: pinta la C3 aprobada (ficha maktor-terreno) por piezas, cada una en grande y en una sola pasada.
Uso: terreno_pinta.py CARPETA_C3 cie2 | llc1 llc2 llc3      → init en examples/tarkor/entrega/referencias y pedido en ~/.cache/gvt/gorhorn2
El llano va en tres ventanas de 1000x571 que se solapan 156 px, pintadas a 1344x768 (1,34 veces su tamaño)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import monta_terreno as mt
W, H = 2688, 1536; G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"
f32 = lambda i: np.asarray(i, np.float32)
LLANO = {"llc1": (844, 556), "llc2": (0, 556), "llc3": (1688, 556)}; VW, VH = 1000, 571
CINE = ("Live-action film still from a dark fantasy epic, real location, natural textures, high contrast. Dusk in a red desert: the last low sun is far behind and to the left, "
        "raking warm light along the edges of the ground, long deep shadows falling to the right and towards the camera. Muted colours: dark umber, ochre, dried-blood red earth, cold blue grey sky. ")
P = {
 "cie2": (9402, None, CINE + "Only sky, filling the whole picture: a heavy dusk sky over a flat desert, large torn banks of dark slate blue storm cloud stretched by the wind from left to right in several "
   "layers, thick and weighty in the upper right, thinner and broken towards the lower left, where a pale dull gold glow comes from below the picture and lights the undersides of the clouds with faint ember "
   "orange. Real soft volume inside the clouds, smooth clean gradients between them. No sun, no moon, no stars, no birds, no smoke, no lightning, no rain, no land, no text."),
 "llano": (9411, .50, CINE + "Wide view from a low rise over a real eroded red earth plain after a battle, seen from far away with a long lens. Low broken earth terraces with crumbling irregular edges, hard dry cracked ground, "
   "churned and trampled soil, shallow ruts, scattered stones, a few small dry scrub tufts, faint worn footpaths of paler trodden earth half erased. The remains of a low wall of rough sharpened logs, black and burnt, most of it fallen. "
   "Dark dried red stains soaked into the soil, a wide dark red stain with drag marks leading out of it, and a few tiny distant fallen warriors lying still on the ground, without any detail. Thin spears stuck in the earth. "
   "Dust haze in the distance. No houses, no tents, no standing people, no animals, no fire, no text."),
}
def cielo2():       # cie2: la franja de encima de su horizonte, sin estirarla; menos verde arriba a la derecha
    import glob
    N = Image.open(sorted(glob.glob(mt.mp.V + "cie2/@panorama/attempts/q*.raw.png"))[-1]).convert("RGB"); N = f32(N.crop((0, 100, N.width, 556)).resize((W, 820), Image.LANCZOS))
    l = (N @ [.3, .59, .11])[..., None]; N = N * .72 + l * [.27, .28, .30]; return np.concatenate([N, np.repeat(N[-1:], H - 820, 0)])
def base(d):       # la maqueta sin edificios, sobre el cielo; la sangre, a rojo oscuro; la tierra pisada, menos blanca
    a = f32(Image.open(d / "C3.png")); m = lambda n: f32(Image.open(d / f"C3-m-{n}.png"))[..., None]; s, p = m("sangre"), m("senderos"); s, p = s / max(s.max(), 1), p / max(p.max(), 1)
    c = a[..., :3]; l = c @ [.3, .59, .11]; l = l[..., None]; c = c * (1 - .55 * p) + .55 * p * l * [1.22, .93, .68]; c = c * (1 - .8 * s) + .8 * s * (l * [.62, .10, .07] + [20, 2, 2])
    t = a[..., 3:] / 255; return Image.fromarray(np.clip(c * t + np.clip(mt.bl(cielo2(), 2), 0, 255) * (1 - t), 0, 255).astype(np.uint8))
if __name__ == "__main__":
    d = Path(sys.argv[1]).expanduser(); B = None
    for k in sys.argv[2:]:
        s, f, t = P.get(k) or P["llano"]; o = {"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}
        if f:
            B = B or base(d); x, y = LLANO[k]; B.crop((x, y, x + VW, y + VH)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png"); o |= {"initImage": f"entrega/referencias/init-{k}.png", "strength": f}
        (G / f"{k}.json").write_text(json.dumps(o, ensure_ascii=False)); print(k, "listo")
