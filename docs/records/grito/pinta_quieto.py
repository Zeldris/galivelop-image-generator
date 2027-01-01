"""P-ehs9ay: prueba de pintura del aullador quieto (maqueta auq3, aprobada para pintar por la persona el 2027-01-01).
Mide 2580 px de largo y 430 de alto: entero a 1344x768 la cabeza se quedaría en 150 px. Va en dos ventanas de 1440x823 (delante y detrás) que se solapan 192 px, una sola pasada a 0,40.
Uso: pinta_quieto.py → init-auq3a/b.png y los pedidos auq3a y auq3b"""
import json
from pathlib import Path
from PIL import Image
G = Path.home() / ".cache/gvt/gorhorn2"; R = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias"
CINE = ("Live-action film still from a dark fantasy epic, shot on 35mm film, real animatronic creature, natural textures, high contrast. Low camera, seen exactly from the side. ")
PELO = ("Real coarse fur, dirty rusty red and brown, dusty and matted, in clumps of different length with separate wiry guard hairs, paler along the flank. Along its back a continuous ridge of overlapping "
        "worn black horn scales, chipped and matte, with an uneven dense row of thin dark red spikes of different lengths leaning backwards. ")
LUZ = ("Strong low backlight from behind: a thin bright orange-red rim along the fur and the spikes, the body in warm deep red shadow where the texture still shows. Behind it and below it only plain smooth very dark red, empty and soft.")
P = {"auq3a": (0, 9111, CINE + "The front half of one single very long, low red beast standing still, head low, facing left: long narrow muzzle with a wet black nose and dark whisker spots, closed mouth, two long curved "
       "ivory sabre fangs hanging from the upper jaw, stained near the gums, one frowning burning amber eye with a slit pupil and a black rim, two broad streaks of pale cream fur across the cheek, two very tall pointed "
       "ears with black backs and long pale hairs inside. " + PELO + "Short strong bent legs, broad dark paws, long black claws. " + LUZ),
     "auq3b": (1248, 9111, CINE + "The rear half of one single very long, low red beast standing still, its head out of the picture on the left: long low body, strong furry bent hind legs, broad dark paws with long black claws, "
       "and a very long thick tail low behind it to the right, with soft dark rings across the brown fur and a tuft of long black hair at the tip. " + PELO + LUZ)}
I = Image.open(R / "init-auq3.png").convert("RGB")
for k, (x, s, t) in P.items():
    I.crop((x, 351, x + 1440, 351 + 823)).resize((1344, 768), Image.LANCZOS).save(R / f"init-{k}.png")
    (G / f"{k}.json").write_text(json.dumps({"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1, "initImage": f"entrega/referencias/init-{k}.png", "strength": .40}, ensure_ascii=False))
