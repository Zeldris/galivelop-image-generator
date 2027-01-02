"""P-hrfeqw: capas del poblado aprobado (poblado-1) para animar; se apilan sin mover y dan la imagen aprobada.
Uso: capas.py MONTAJE.png …/c3/C3c CARPETA_DE_POSES SALIDA (prefijo). Orden: cielo, terreno, luz (en modo sumar), humo-1…6, fuego-1…7, suelo, sombra, pose.
Con `suelo-pasos` en vez de `suelo` desde que cae. Las huellas se calculan; el relieve de suelo10.py aquí salía como una mancha."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import remate as r
import terreno_pinta as tp
from sombra_nino import sombra
H, W, f32, im = r.H, r.W, r.f32, r.im
PIES = {"de-pie": 1306, "de-rodillas": 1251, "grito": 1252}
HOR, FOC, OJO = 808, 2613, .91       # la cámara de la maqueta: horizonte, focal en px y altura del ojo en metros
# huellas de pie descalzo: x del talón en px, y del talón en px, pie (-1 izquierdo, 1 derecho) y fuerza. Viene de la cámara hacia el poblado, pasos de medio metro
ATRAS = [(1836, 1358, 1, .8), (1712, 1424, -1, .9), (1858, 1506, 1, 1)]
DE_PIE = [(1733, 1307, -1, .9), (1828, 1308, 1, .9)]
# la planta en metros (de lado, a lo largo, radios): talón, borde de fuera, almohadilla y cinco dedos
PLANTA = [(0, .03, .027, .031), (.010, .085, .021, .055), (0, .135, .038, .027), (-.027, .182, .013, .016), (-.006, .187, .009, .012), (.010, .183, .008, .011), (.023, .176, .0075, .010), (.034, .167, .007, .009)]
def huellas(L, lista):       # hundimiento en el suelo visto por la misma cámara; el sol, bajo, detrás y a la izquierda: la pared de ese lado queda en sombra y la otra se enciende
    yy, xx = np.mgrid[:H, :W].astype(np.float32); z = FOC * OJO / np.maximum(yy - HOR, 1); X = (xx - W / 2) * z / FOC; k = np.ones((H, W), np.float32)
    def hondo(u, v, e): return np.max([1 / (1 + np.exp(np.clip((np.hypot((u * e - a) / c, (v - b) / d) - 1) * 5, -30, 30))) for a, b, c, d in PLANTA], 0)
    for x, y, e, f in lista:
        z0 = FOC * OJO / (y - HOR); g = np.radians(7 * e); o = np.s_[y - 70:min(y + 25, H), x - 80:x + 80]; a, b = X[o] - (x - W / 2) * z0 / FOC, z[o] - z0; q = .003
        def h(a, b): return hondo(a * np.cos(g) - b * np.sin(g), a * np.sin(g) + b * np.cos(g), e)
        sol = (h(a - .8 * q, b + .6 * q) - h(a + .8 * q, b - .6 * q)) / (2 * q)       # lo que sube o baja el suelo en la dirección del sol
        k[o] *= np.clip(1 + f * (np.clip(sol * .011, -.55, .45) - .20 * h(a, b)), .3, 1.5)
    return L * k[..., None]
def rgba(c, a): return Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip(a, 0, 255)]).round().astype(np.uint8))
def fuego(F): k = np.clip(F.max(-1, keepdims=True) / 150, 0, 1) * .9; a = np.maximum(k, F.max(-1, keepdims=True) / 255); return rgba(F / np.maximum(a, 1e-3), a * 255)
def main(mon, ter, poses, sal):
    M = f32(Image.open(mon).convert("RGB")); D = json.load(open(ter + "-sitios.json")); E = r.edificios(ter); al = E[..., 3:] / 255; lo = f32(Image.open(ter + "-m-loma.png").convert("RGBA").getchannel("A")) / 255
    L = r.apoya(M, D, al, lo, ter, E); todo = r.enciende(L, D, al, lo); luz, F = todo["-luz"], todo["-fuego"]; cielo = np.clip(tp.mt.bl(tp.cielo2(), 2), 0, 255); im(cielo).save(sal + "cielo.png")
    # el filo pintado pasa unos píxeles de la máscara: se suma lo que es tierra (más oscuro o más rojo que el cielo), no el ribete claro
    a = np.maximum(f32(Image.open(ter + ".png").convert("RGBA").getchannel("A"))[..., None] / 255, al); v = f32(im(a[..., 0] * 255).filter(ImageFilter.MaxFilter(15)))[..., None] / 255; a = np.maximum(a, v * np.clip(np.maximum((cielo - L).mean(-1, keepdims=True) - 6, (L - cielo)[..., :1] - (L - cielo)[..., 2:] - 22) / 10, 0, 1)); a[835:] = 1; rgba((L - cielo * (1 - a)) / np.maximum(a, .02), a * 255).save(sal + "terreno.png"); im(luz).save(sal + "luz.png")
    hs = r.HUMOS; n = 0
    for h in hs:
        r.HUMOS = [h]; n += 1; x = r.enciende(L, D, al, lo)["-humo"]; rgba(x[..., :3], x[..., 3:]).save(f"{sal}humo-{n}.png")
    r.HUMOS = hs; focos = list(dict.fromkeys(f[:3] for f in r.FUEGOS)); yy, xx = np.mgrid[:H, :W]; d = []
    for f in focos: s = r.sitio(D, *f); d.append(np.hypot(xx - s["x"], yy - s["y"] + 3 * s["px_m"]) / s["px_m"])
    q = np.argmin(d, 0)
    for n, f in enumerate(focos): fuego(F * (q == n)[..., None]).save(f"{sal}fuego-{n + 1}.png")
    al2 = np.clip((np.arange(H) - 1040) / 60, 0, 1); al2 = np.repeat((al2 * al2 * (3 - 2 * al2))[:, None, None], W, 1) * 255; lit = np.clip(L + luz, 0, 255)
    rgba(huellas(lit, ATRAS), al2).save(sal + "suelo.png"); rgba(huellas(lit, ATRAS + DE_PIE), al2).save(sal + "suelo-pasos.png")
    for p, y in PIES.items(): sombra(Image.open(f"{poses}/tarkor-apertura-clave-{p}.png").convert("RGBA"), y).save(f"{sal}clave-{p}-sombra.png")
    im(todo[""]).save(sal + "fondo.png"); b = Image.fromarray(f32(Image.open(sal + "cielo.png")).astype(np.uint8)).convert("RGBA"); b.alpha_composite(Image.open(sal + "terreno.png")); b = im(f32(b.convert("RGB")) + f32(Image.open(sal + "luz.png"))).convert("RGBA")
    im(f32(b.convert("RGB"))).save(sal + "sin-humo-ni-fuego.png")
    for n in range(len(hs)): b.alpha_composite(Image.open(f"{sal}humo-{n + 1}.png"))
    for n in range(len(focos)): b.alpha_composite(Image.open(f"{sal}fuego-{n + 1}.png"))
    e = np.abs(f32(b.convert("RGB")) - f32(Image.open(sal + "fondo.png"))).max(-1); print("apiladas frente al fondo: media", e.mean().round(3), "máx", e.max(), "px > 8:", int((e > 8).sum())); im(e * 8).save(sal + "dif.png")
    for p in PIES:
        c = b.copy(); [c.alpha_composite(Image.open(x).convert("RGBA")) for x in (sal + ("suelo" if p == "de-pie" else "suelo-pasos") + ".png", f"{sal}clave-{p}-sombra.png", f"{poses}/tarkor-apertura-clave-{p}.png")]; c.convert("RGB").save(f"{sal}montada-{p}.png")
if __name__ == "__main__": main(*sys.argv[1:5])
