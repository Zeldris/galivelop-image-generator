"""P-ehs9ay: pintura del aullador en salto (maqueta salto.json; postura aprobada por la persona el 2027-01-02, Q-131). Una pasada por ventana, como el quieto (auq4, 8).
La cabeza y las garras de delante, juntas a 0,28: es el foco y va en grande; lomo, cuartos traseros y cola, a 0,34. El mismo texto de pelo, placas y luz que el quieto, con púas grandes y separadas.
Montaje: el lomo (aus4b) acaba antes de la cadera; en la primera versión tapaba los cuartos traseros y dejaba unos pies como hojas, porque su texto no habla de patas. «A long pale cream band» salió como un cordón amarillo: no repetirlo.
La quijada (aus4e), aparte: el mechón tieso de la maqueta se volvió un pliegue de piel; se tapa en la maqueta y se pinta solo esa zona.
Uso: pinta_salto.py → init-aus4*.png y los pedidos aus4a…aus4e; pinta_salto.py SALIDA.png → los monta; pinta_salto.py --mira HOJA.png → solo las ventanas."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"; O = Path.home() / ".local/share/gvig/projects/tarkor/orders/video"; BASE = G / "salto/salto.png"
CINE = "Live-action film still from a dark fantasy epic, shot on 35mm film, real living creature, natural textures, high contrast. Frozen in the middle of a leap towards the camera, high in the air, nothing under it. "
PELO = ("Thick healthy coarse fur covers all of it without a gap, dark rusty red and brown, fine single hairs combed backwards along the body, a long pale cream band along the flank. Along its back a continuous ridge of overlapping "
        "matte black horn plates, and on them one single row of large curved dark red thorns, well apart from each other, all leaning backwards. ")
LUZ = "Strong low backlight from behind: a thin orange-red rim along the fur and the thorns, the body in warm deep red shadow where the texture still shows. All around it only plain smooth very dark red, empty and soft."
P = {"aus4a": ((0, 570, 1568, 896), .28, 9211, CINE + "The head, neck and two open front paws of one long red beast lunging at the camera from the right: slender tapering muzzle with a small black nose, mouth wide open in a snarl, dark red tongue, "
               "small sharp teeth, two very long slim curved ivory sabre fangs hanging from the upper jaw, one small narrow slanted amber eye with a vertical slit pupil under a heavy frowning brow, soft pale cream fur on the cheek and the jaw, "
               "tall pointed ears with black tips laid back. Broad dark grey paws with spread toes and long black claws, one on each side of the head. Fine short fur on the face, longer on the neck. " + LUZ),
     "aus4b": ((760, 20, 1120, 640), .34, 9212, CINE + "The long neck and back of one single very long red beast, arching up and away from the camera, its head out of the picture below on the left. " + PELO + LUZ),
     "aus4c": ((1160, 60, 1008, 576), .34, 9212, CINE + "The flank and hindquarters of one single very long red beast, seen from below, its two strong furry hind legs stretched out behind it, dark grey paws with spread toes and long black claws. " + PELO + LUZ),
     "aus4d": ((1680, 20, 1008, 576), .34, 9212, CINE + "The very long thick tail of one single red beast, stretched out straight to the right, with soft dark rings across the brown fur and a tuft of long black hair at the tip. " + PELO + LUZ),
     "aus4e": ((400, 800, 1008, 576), .34, 9213, CINE + "Close view of the cheek, the corner of the jaw and the throat of one long red beast, its mouth open on the left: continuous soft dense fur, pale cream on the jaw blending into rusty red on the neck, all combed backwards to the right, smooth rounded jaw line. " + LUZ)}
ORDEN = {"aus4d": (1900, 9999), "aus4b": (0, 1420), "aus4c": (1240, 9999), "aus4a": (0, 9999)}      # de abajo arriba, y entre qué x se usa cada una
MOTAS = ((1408, 217, 30, 10, 62), (2400, 322, 30, -66, 0), (872, 905, 22, 62, 50), (868, 945, 24, 62, 40), (725, 970, 13, 0, 42), (757, 973, 13, 0, 42), (790, 982, 13, 0, 42))       # de la cadera a la mejilla: una mancha amarilla en la cadera un gancho negro bajo la cola, el resto del pliegue y una hebra amarilla: lo de al lado encima
f32 = lambda i: np.asarray(i, np.float32)


def tapa(S, motas):
    for X, Y, r, dx, dy in motas:
        y, x = np.mgrid[-2 * r:2 * r, -2 * r:2 * r]; m = np.clip(2 - np.hypot(x, y) / r, 0, 1)[..., None]; z = np.s_[Y - 2 * r:Y + 2 * r, X - 2 * r:X + 2 * r]; S[z] = S[z] * (1 - m) + S[Y + dy - 2 * r:Y + dy + 2 * r, X + dx - 2 * r:X + dx + 2 * r] * m
    return S


def monta():       # de la cola a la cabeza; bordes difuminados salvo donde la ventana toca el borde del lienzo
    S = f32(Image.open(BASE).convert("RGB")); H, W = S.shape[:2]; lejos = lambda n: np.full(n, 9e3)
    for k in [k for k in [*ORDEN, "aus4e"] if (O / k).exists()]:
        (x, y, w, h), *_ = P[k]; q = sorted((O / k).glob("@*/attempts/q*.raw.png"))[-1]; im = f32(Image.open(q).convert("RGB").resize((w, h), Image.LANCZOS)); u, v = np.arange(w) + .5, np.arange(h) + .5
        dx = np.minimum(u if x else lejos(w), w - u if x + w < W else lejos(w)); dy = np.minimum(v if y else lejos(h), h - v if y + h < H else lejos(h)); m = np.minimum(dx[None] / 110, dy[:, None] / 70).clip(0, 1)
        if k in ORDEN: a, b = ORDEN[k]; m = np.minimum(m, np.clip(np.minimum((x + u - a) / 110 if a else lejos(w), (b - x - u) / 110), 0, 1)[None])
        else: im = im * np.float32([.86, .84, .84]); m = np.clip((1 - np.hypot((x + u[None] - 745) / 165, (y + v[:, None] - 1060) / 150)) * 1.7, 0, 1)
        m = (m * m * (3 - 2 * m))[..., None]
        S[y:y + h, x:x + w] = S[y:y + h, x:x + w] * (1 - m) + im * m
    tapa(S, MOTAS); return Image.fromarray(S.clip(0, 255).astype(np.uint8))


if sys.argv[1:2] == ["--mira"]:
    I = Image.open(BASE).convert("RGB"); D = ImageDraw.Draw(I); [D.rectangle((x, y, x + w, y + h), outline=c, width=6) for ((x, y, w, h), *_), c in zip(P.values(), ("white", "cyan", "yellow", "lime"))]; I.resize((1344, 768)).save(sys.argv[2]); sys.exit()
if len(sys.argv) > 1: monta().save(sys.argv[1]); sys.exit()
I = Image.open(BASE).convert("RGB")
for k, ((x, y, w, h), f, s, t) in P.items():
    assert x + w <= I.width and y + h <= I.height, k
    J = Image.fromarray(tapa(f32(I).copy(), ((745, 1000, 34, -95, 60), (740, 1060, 34, -95, 30), (737, 1120, 30, -95, -10), (690, 1010, 34, -75, 70), (722, 1172, 17, 20, 60), (752, 1170, 17, 20, 60))).clip(0, 255).astype(np.uint8)) if k == "aus4e" else I
    J.crop((x, y, x + w, y + h)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png")
    (G / f"{k}.json").write_text(json.dumps({"profile": "panorama", "prompt": t, "params": {"steps": 14}, "key": f"video/{k}", "seed": s, "count": 1, "initImage": f"entrega/referencias/init-{k}.png", "strength": f}, ensure_ascii=False))
