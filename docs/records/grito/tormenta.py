"""P-ehs9ay: acaba la tormenta (tor1, #2464): seca el verde del pasto y la lleva a 2688×1536. Uso: tormenta.py CRUDA SALIDA"""
import sys
import numpy as np
from PIL import Image, ImageFilter
i = Image.open(sys.argv[1]).convert("RGB").resize((2688, 1536), Image.LANCZOS); a = np.asarray(i, np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
v = np.clip((g / np.maximum(r, 8) - .62) / .14, 0, 1) * np.clip((g - b + 2) / 5, 0, 1); v[:890] = 0      # donde el verde se acerca al rojo y supera al azul: la hierba, no las piedras
v = np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
seco = a.mean(-1, keepdims=True) * np.array([1.5, .98, .62], np.float32)      # paja en sombra roja
Image.fromarray(np.clip(a * (1 - v) + seco * v, 0, 255).astype(np.uint8)).save(sys.argv[2]); print("hierba:", round(float(v.mean() * 100), 2), "%")
