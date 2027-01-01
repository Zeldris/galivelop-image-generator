"""P-ehs9ay: pintura del aullador quieto (maqueta auq3, aprobada para pintar por la persona el 2027-01-01).
Primera prueba (auq3ab, 6): dos ventanas de 1440x823 a 0,40. La maqueta ya tenía la cabeza del juego y esa fuerza la rehizo; «matted», «clumps» y «worn» daban calvas; «streaks of pale cream», pintura.
Segunda, pedida por la persona (01-01): la cabeza aparte y en grande a 0,28, con la mejilla aclarada antes, y el cuerpo en tres ventanas de 1008x576 a 0,34, sin esas palabras.
Uso: pinta_quieto.py → init-auq4*.png y los pedidos auq4c (cabeza), auq4d, auq4e y auq4f; pinta_quieto.py SALIDA.png → los monta"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"; O = Path.home() / ".local/share/gvig/projects/tarkor/orders/video"
CINE = "Live-action film still from a dark fantasy epic, shot on 35mm film, real living creature, natural textures, high contrast. Low camera, seen exactly from the side. "
PELO = ("Thick healthy coarse fur covers all of it without a gap, dark rusty red and brown, every hair combed backwards along the body, with long paler hairs along the flank. Along its back a continuous ridge of overlapping "
        "matte black horn plates, and on them one even low row of short curved dark red thorns, all leaning backwards. ")
LUZ = "Strong low backlight from behind: a thin orange-red rim along the fur and the thorns, the body in warm deep red shadow where the texture still shows. Behind it and below it only plain smooth very dark red, empty and soft."
PATAS = "Short strong bent legs, broad dark paws, long black claws. "
P = {"auq4c": ((30, 530, 784, 448), .28, 9112, CINE + "Close view of the head and neck of one long, low red beast, head low, facing left: slender narrow tapering muzzle, small black nose, closed mouth, small narrow slanted amber "
               "eye with a vertical slit pupil under a heavy frowning brow, soft long pale cream fur on the cheek and the jaw that blends into the rusty red fur, two long slim curved ivory sabre fangs hanging from the upper jaw, "
               "two very tall pointed ears with black tips and long pale hairs inside. Fine short fur on the face, longer on the neck. " + LUZ),
     "auq4d": ((400, 490, 1008, 576), .34, 9111, CINE + "The shoulders and long flank of one single very long, low red beast standing still, its head out of the picture on the left. " + PELO + PATAS + LUZ),
     "auq4e": ((1040, 490, 1008, 576), .34, 9111, CINE + "The flank and hindquarters of one single very long, low red beast standing still, its head out of the picture on the left: long low body, strong furry bent hind legs. " + PELO + PATAS + LUZ),
     "auq4f": ((1680, 490, 1008, 576), .34, 9111, CINE + "The very long thick tail of one single low red beast, stretched low to the right, with soft dark rings across the brown fur and a tuft of long black hair at the tip. " + PELO + LUZ)}
f32 = lambda i: np.asarray(i, np.float32)


def base():       # la maqueta, con el pelo ya claro de mejilla y quijada subido: a contraluz se quedaba en rojo oscuro
    I = Image.open(R / "init-auq3.png").convert("RGB"); a = f32(I); y, x = np.mgrid[:a.shape[0], :a.shape[1]]; l = a @ np.float32([.3, .59, .11])
    zona = np.clip(1.5 - ((x - 235) / 72) ** 2 - ((y - 818 + .18 * (x - 235)) / 30) ** 2, 0, 1); k = zona * np.clip((l - 48) / 50, 0, 1)
    k = f32(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))[..., None] / 255
    return Image.fromarray(np.clip(a * (1 - k) + k * l[..., None] * 1.55 * np.float32([1.22, .96, .72]), 0, 255).astype(np.uint8))


def monta():       # de la cola a la cabeza, cada ventana con los bordes difuminados; la de la cabeza acaba en el cuello, para no doblar la pata; fuera de ellas, el fondo de la maqueta
    S = f32(base())
    for k in reversed(P):
        (x, y, w, h), *_ = P[k]; q = sorted((O / k).glob("@*/attempts/q*.raw.png"))[-1]; im = f32(Image.open(q).convert("RGB").resize((w, h), Image.LANCZOS)); H, W = S.shape[:2]
        u, v = np.arange(w) + .5, np.arange(h) + .5; dx = np.minimum(u if x else u * 0 + 999, (560 - x if k == 'auq4c' else w) - u if x + w < W else u * 0 + 999); m = np.minimum(dx[None] / 110, np.minimum(v, h - v)[:, None] / 30).clip(0, 1); m = (m * m * (3 - 2 * m))[..., None]
        S[y:y + h, x:x + w] = S[y:y + h, x:x + w] * (1 - m) + im * m
    for X, Y, r, dx, dy in ((2055, 779, 8, 0, -22), (565, 762, 15, 42, 20)):       # una mota suelta en el aire junto a la cola y un mechón claro del hombro que parecía un diente: lo de al lado encima
        y, x = np.mgrid[-2 * r:2 * r, -2 * r:2 * r]; m = np.clip(2 - np.hypot(x, y) / r, 0, 1)[..., None]; z = np.s_[Y - 2 * r:Y + 2 * r, X - 2 * r:X + 2 * r]; S[z] = S[z] * (1 - m) + S[Y + dy - 2 * r:Y + dy + 2 * r, X + dx - 2 * r:X + dx + 2 * r] * m
    return Image.fromarray(S.clip(0, 255).astype(np.uint8))


if len(sys.argv) > 1: monta().save(sys.argv[1]); sys.exit()
I = base()
for k, ((x, y, w, h), f, s, t) in P.items():
    I.crop((x, y, x + w, y + h)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png")
    (G / f"{k}.json").write_text(json.dumps({"profile": "panorama", "prompt": t, "params": {"steps": 14}, "key": f"video/{k}", "seed": s, "count": 1, "initImage": f"entrega/referencias/init-{k}.png", "strength": f}, ensure_ascii=False))
