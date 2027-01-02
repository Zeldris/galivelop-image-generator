"""P-hrfeqw: sombra de una pose sobre el fondo del poblado, en capa aparte (la pose no la lleva).
Uso: sombra_nino.py POSE.png PIE_Y SOMBRA.png [FONDO.png CONJUNTO.png]. El sol, bajo, detrás y a la izquierda: la sombra cae a la derecha y hacia la cámara."""
import sys
import numpy as np
from PIL import Image, ImageFilter
def sombra(pose, pie, largo=.62, caida=.26, fuerza=.86):
    W, H = pose.size; a = pose.getchannel("A")       # un punto a la altura h sobre el pie cae en (x + largo·h, pie + caida·h)
    s = a.transform((W, H), Image.AFFINE, (1, -largo / caida, largo * pie / caida, 0, -1 / caida, pie + pie / caida), Image.BILINEAR)
    c, l = (np.asarray(s.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 for r in (2.5, 13)); y = np.arange(H)[:, None]; k = np.clip((y - pie) / 170, 0, 1); s = (c * (1 - k) + l * k) * (1 - .35 * k) * (y >= pie - 3)
    p = np.asarray(a.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 * np.exp(-((y - pie + 4) / 11) ** 2)       # contacto bajo los pies
    o = np.zeros((H, W, 4), np.uint8); o[..., :3] = (16, 8, 8); o[..., 3] = (np.maximum(s * fuerza, p * .9) * 255).clip(0, 255); return Image.fromarray(o)
if __name__ == "__main__":
    P = Image.open(sys.argv[1]).convert("RGBA"); S = sombra(P, int(sys.argv[2])); S.save(sys.argv[3])
    if len(sys.argv) > 5: F = Image.open(sys.argv[4]).convert("RGBA"); F.alpha_composite(S); F.alpha_composite(P); F.convert("RGB").save(sys.argv[5])
