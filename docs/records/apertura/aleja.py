"""P-hrfeqw: lleva el poblado encendido más lejos, todo a la vez: se reduce desde el horizonte, como si la cámara se alejara.
Uso: aleja.py TERRENO POBLADO ENCENDIDO SALIDA [factor .6] [x del centro 800]   (TERRENO.png; POBLADO-edificios.png; ENCENDIDO.png, -fuego.png y -humo.png)"""
import sys
import numpy as np
from PIL import Image, ImageFilter
W, H, HZ = 2688, 1536, 808; te, po, en, sa = sys.argv[1:5]; F = float(sys.argv[5]) if len(sys.argv) > 5 else .6; CX = float(sys.argv[6]) if len(sys.argv) > 6 else 800
ab = lambda p, m="RGB": np.asarray(Image.open(p + ".png").convert(m), np.float32)
def lleva(a, fuera):
    """Reduce un canal con (1200, HZ) -> (CX, HZ); lo que cae fuera del cuadro de origen vale `fuera`."""
    i = Image.fromarray(a).resize((round(W * F), round(H * F)), Image.LANCZOS); o = Image.new("F", (W, H), fuera); o.paste(i, (round(CX - 1200 * F), round(HZ - HZ * F))); return np.asarray(o)
L, R, E, G = ab(te), ab(en), ab(po + "-edificios", "RGBA")[..., 3] / 255, ab(en + "-fuego").max(-1) / 150
q = np.clip((R + 2) / (L + 2), 0, 6)                                          # lo que el poblado hace al suelo: sombra y luz
yy, xx = np.mgrid[:H, :W].astype(np.float32); b = np.clip(np.minimum(xx, W - 1 - xx) / 160, 0, 1) * np.clip((1100 - yy) / 120, 0, 1) * (yy > HZ)
U = ab(en + "-humo", "RGBA"); t = np.clip((yy - 20) / 560, 0, 1); ua = U[..., 3] / 255 * t * t * (3 - 2 * t) * np.clip(xx / 320, 0, 1)      # el humo va con su capa y se deshace al subir, antes del borde
q = 1 + (q - 1) * b[..., None]; A = np.clip(E + np.clip(G, 0, 1) * .9, 0, 1)
Q = np.dstack([lleva(q[..., c], 1.) for c in range(3)]); M = np.clip(lleva(A, 0.), 0, 1)[..., None]; C = np.dstack([lleva(R[..., c] * A, 0.) for c in range(3)]) / np.maximum(M, .02)
bruma = L[HZ - 50:HZ - 20].mean((0, 1)); luz = np.clip(lleva(G, 0.), 0, 1)[..., None]; n = .5 * (1 - F) * .7 * (1 - luz)
hA = np.clip(lleva(ua, 0.), 0, 1)[..., None]; hC = np.dstack([lleva(U[..., c] * ua, 0.) for c in range(3)]); cielo = L * (1 - hA) + hC * .92 + bruma * hA * .08
o = np.where((yy > HZ)[..., None], L * np.clip(Q, 0, 6), cielo) * (1 - M) + (C * (1 - n) + bruma * n) * M
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(sa + ".png")
