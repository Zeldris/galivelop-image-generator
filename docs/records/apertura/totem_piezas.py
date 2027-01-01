"""totem_piezas.py corta <render grande> [fuerza] [sufijo] | monta <tótem entero pintado> <salida> [sufijo] [máscara de la maqueta]
Cada animal del tótem, en grande y en una pasada sobre su trozo de la maqueta, y luego en su sitio exacto (pintar en grande y montar).
Los trozos salen del mismo render, así que encajan sin mover nada."""
import json
import sys
from glob import glob
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HOME, ROOT = Path.home(), Path(__file__).resolve().parents[3]
SIDE = 1100                                                  # lado del trozo en el render de 2615 × 3360
AT = {"totg": (690, 2010), "totc": (690, 1180), "totp": (700, 290)}
LIGHT = ("Live-action film still from a dark fantasy epic, 35mm film, real full-size practical prop carved by hand from old swamp wood. Close view. Dusk: the last "
         "low sun behind and to the left gives a thin warm rim, the front in deep brown shadow with faint raking firelight from the left. Muted colours: dark umber, "
         "ochre, dried-blood red, dirty ivory, cold grey sky. High contrast, fine film grain. ")
END = " Dry matte flaking pigment, long cracks in the wood, deep chisel marks. Plain dark grey sky behind."
mode, src, *rest = sys.argv[1:]
if mode == "corta":
    sys.argv = ["x", "", ""]
    text = {}
    exec((Path(__file__).parent / "poblado_pedido.py").read_text().split("WHAT = {")[0], text)
    what = {"totg": "One floor of a huge orc totem pole. " + text["GARGANTUA"].replace("At the bottom, a", "A"),
            "totc": "The middle floor of a huge orc totem pole: " + text["RUNNER"] + " Bands of red hide studded with bone above and below it.",
            "totp": "The top of a huge orc totem pole: " + text["BIRD"]}
    force, tag = float(rest[0]) if rest else .42, rest[1] if len(rest) > 1 else "1"
    big = Image.open(src).convert("RGB")
    k = big.width / 2615
    for key, (x, y) in AT.items():
        name = f"init-{key}-{tag}.png"
        big.crop([round(c * k) for c in (x, y, x + SIDE, y + SIDE)]).resize((1024, 1024), Image.LANCZOS).save(ROOT / "examples/tarkor/entrega/referencias" / name)
        order = {"profile": "square", "prompt": LIGHT + what[key] + END, "params": {"steps": 12}, "key": f"video/{key}{tag}", "seed": 8820, "count": 1,
                 "initImage": f"entrega/referencias/{name}", "strength": force}
        (HOME / f".cache/gvt/gorhorn2/{key}{tag}.json").write_text(json.dumps(order))
        print(key + tag, len(order["prompt"]))
else:
    out, tag = rest[0], rest[1] if len(rest) > 1 else "1"
    shape = Image.open(rest[2]).getchannel("A").resize((2615, 3360)) if len(rest) > 2 else Image.new("L", (2615, 3360), 255)
    shape = np.asarray(shape.resize((654, 840)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).resize((2615, 3360)), float)[..., None] / 255   # el cielo, del entero
    base = np.asarray(Image.open(src).convert("RGB").resize((2615, 3360), Image.LANCZOS), float)
    for key in ("totp", "totg", "totc"):
        x, y = AT[key]
        f = [p for p in sorted(glob(str(HOME / f".local/share/gvig/projects/tarkor/orders/video/{key}{tag}/@square/attempts/q*.png"))) if ".raw" not in p][-1]
        t = np.asarray(Image.open(f).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS), float)
        m = Image.new("L", (SIDE, SIDE), 0)
        m.paste(255, (90, 90, SIDE - 90, SIDE - 90))
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(38)), float)[..., None] / 255
        m = m * shape[y:y + SIDE, x:x + SIDE]
        here = base[y:y + SIDE, x:x + SIDE]
        t = t + ((here - t) * m).sum((0, 1)) / m.sum() * .7       # el tono medio, el del entero
        base[y:y + SIDE, x:x + SIDE] = here * (1 - m) + t * m
    Image.fromarray(base.clip(0, 255).astype("uint8")).resize((1792, 2304), Image.LANCZOS).save(out)
    print(out)
