"""P-ehs9ay: recorte del salto pintado, aprobado por la persona el 2027-01-02 (Q-132) con esta condición: oscurecerlo hacia rojo y a contraluz, sin volver a pintar.
Alfa: la máscara de la maqueta manda dentro; en el borde, el pelo pintado que destaca del fondo. Al borde se le quita el color del fondo para que no lleve halo sobre la tormenta.
Uso: recorta_salto.py PINTADO.png SALIDA.png → SALIDA.png, SALIDA-ojo.png (el ojo aparte, mismo lienzo)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
f32 = lambda i: np.asarray(i, np.float32)
I = Image.open(sys.argv[1]).convert("RGB"); a = f32(I); M = Image.open(Path.home() / ".cache/gvt/gorhorn2/salto/salto-mascara.png").convert("L"); m = f32(M) / 255
bl = lambda x, r: f32(Image.fromarray((x.clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255
fuera = m < .02; lejos = f32(M.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(9))) < 5
# fondo: media suave de lo que está lejos del animal, extendida por debajo de él
def fondo():
    w = lejos.astype(np.float32); s = (I.width // 16, I.height // 16); r = lambda x: f32(Image.fromarray(x).resize(s, Image.BOX)); W = r(w); C = np.stack([r(a[..., i] * w) for i in range(3)], -1)
    for _ in range(90):
        P = np.pad(np.dstack([C, W]), ((1, 1), (1, 1), (0, 0)), "edge"); P = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + P[1:-1, 1:-1]) / 5; k = (W < .5)[..., None]; C = np.where(k, P[..., :3], C); W = np.where(k[..., 0], P[..., 3], W)
    C = C / np.maximum(W, 1e-4)[..., None]; return np.stack([f32(Image.fromarray(C[..., i]).resize(I.size, Image.BICUBIC)) for i in range(3)], -1)
B = fondo(); dif = np.abs(a - B).max(-1); pelo = np.clip((dif - 12) / 46, 0, 1) * ~lejos

# silueta: dentro, la maqueta metida un píxel; en los pies de atrás y en la punta de la cola manda lo pintado (garras más cortas, pelo suelto), cerrado para que no queden agujeros
pies = np.zeros_like(m); pies[415:640, 1290:1860] = 1; cola = np.zeros_like(m); cola[60:420, 2330:] = 1; pies, cola = bl(pies, 8), bl(cola, 8); zona = np.maximum(pies, cola)
paso = lambda q, r, u: np.clip((bl(q.astype(np.float32), r) - u) / .12 + .5, 0, 1)
cierra = lambda q, r: paso(paso(q, r, .2), r, .8)      # cierre redondo: engorda y adelgaza con un desenfoque; con cuadrados la punta de la cola salía a escuadra
toca = (dif > 15) & (m > .02) | (dif > 26) & ~lejos; hondo = bl(f32(M.filter(ImageFilter.MinFilter(25))) / 255, 5)
def rellena(q):      # tapa los huecos cerrados, sin tocar los mechones sueltos
    z = Image.fromarray(np.where(bl(q.astype(np.float32), .8) > .4, 255, 0).astype(np.uint8)).copy(); ImageDraw.floodfill(z, (I.width - 1, I.height - 1), 128); assert z.getpixel((I.width - 1, I.height - 1)) == 128, 'el relleno no marcó el exterior'; return bl((f32(z) != 128).astype(np.float32), .9)
pintado = cierra(toca, 4) * (pies >= cola) + np.maximum(rellena((dif > 17) & (m > .02) | (dif > 30) & ~lejos), np.clip(hondo * 2 - .9, 0, 1)) * (cola > pies)
entra = bl(f32(M.filter(ImageFilter.MinFilter(3))) / 255, .8); entra = np.clip((entra - .35) / .6, 0, 1)
A = np.maximum(entra * (1 - zona) + pintado * zona, pelo); A = np.clip(A, 0, 1); A[A < .03] = 0
F = np.clip(B + (a - B) / np.maximum(A, .18)[..., None], 0, 255); F = np.where((A > .97)[..., None], a, F)
assert A[lejos].max() == 0, 'hay algo opaco lejos del animal'
# luz: menos frente y más rojo; el filo de arriba y de atrás, encendido desde detrás
y, x = np.mgrid[:a.shape[0], :a.shape[1]]; l = F @ np.float32([.3, .59, .11]) / 255; ojo = np.clip(1.9 - np.hypot((x - 527) / 27, (y - 937) / 21), 0, 1); ojo = bl(ojo, 2)
hueco = lambda dx, dy, r: np.clip(A - np.roll(bl(A, r), (dy, dx), (0, 1)), 0, 1); filo = np.clip(hueco(-7, 12, 7) * 1.7 - .25, 0, 1)      # luz de arriba y de la derecha, desde atrás
G = F * np.float32([.66, .46, .42]) * (0.72 + .55 * l)[..., None]; G = G + filo[..., None] * (.35 + 1.3 * l)[..., None] * np.float32([235, 74, 26]) * .85
G = G * (1 - ojo[..., None]) + F * ojo[..., None]; G = G.clip(0, 255); o = Path(sys.argv[2])
pon = lambda rgb, al, p: Image.fromarray(np.dstack([np.where(al[..., None] > 0, rgb, 0), al * 255]).round().astype(np.uint8), "RGBA").save(p)
pon(G, A, o); pon(F, ojo * A, o.with_name(o.stem + "-ojo.png")); print("caja", Image.fromarray((A * 255).astype(np.uint8)).getbbox(), "media L", round(float((G @ np.float32([.3, .59, .11]))[A > .9].mean()), 1), "antes", round(float(l[A > .9].mean() * 255), 1))
