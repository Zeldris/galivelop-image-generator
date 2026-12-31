"""Compara la presencia de una imagen con la de Gorhorn sentado: luz, color y brillos de la zona que importa.
presencia.py IMAGEN x0,y0,x1,y1   (en tanto por uno). Con numpy y Pillow: ~/.cache/gvig-taller/venv/bin/python
Pasteloso = más croma y medios más claros que la referencia, con brillos más bajos."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REF = Path(__file__).resolve().parents[3] / "examples/tarkor/entrega/referencias/gorhorn/gorhorn-reposo-1.png"


def measure(path, box):
    a = Image.open(path).convert("RGB")
    a = a.crop([round(v * s) for v, s in zip(box, a.size * 2)])
    x = np.asarray(a).astype(float) / 255
    lum = x @ [.2126, .7152, .0722]
    return float((x.max(2) - x.min(2)).mean()), float(np.median(lum)), float(np.percentile(lum, 98))


if __name__ == "__main__":
    print(f"{'':24}croma  medios  brillos")
    for name, path, box in (("Gorhorn sentado", REF, (.26, .10, .74, .94)), (Path(sys.argv[1]).name, sys.argv[1], [float(v) for v in sys.argv[2].split(",")])):
        print(f"{name[:23]:24}" + "   ".join(f"{v:.2f}" for v in measure(path, box)))
