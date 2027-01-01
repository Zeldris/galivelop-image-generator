"""P-71kwem, mano-intro: la mano sale del generador (#2454) y el teclado lo dibuja este script, para cumplir lo que la pasada no respetó:
hueco entre dedo y tecla, tecla Intro índigo, teclas sin letras y tercio izquierdo liso.   mano.py CRUDA SALIDA"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
FONDO, LINEA, INDIGO = (13, 23, 30), (230, 238, 243), (108, 92, 231)
W, H, E, K = 1920, 1080, 2, 1920 / 1344
SUBE, DER = 112, 40                         # cuánto se levanta la mano y se corre a la derecha (px de salida)
MANO = [(640, 545), (652, 568), (662, 580), (680, 582), (697, 573), (714, 554), (737, 519), (754, 496), (778, 462), (808, 426), (812, 428), (814, 452), (830, 476), (852, 492),
        (880, 500), (872, 520), (875, 541), (890, 559), (912, 566), (936, 557), (957, 536), (986, 506), (1002, 498), (1020, 507), (1046, 502), (1050, 481), (1072, 471), (1096, 463), (1099, 444),
        (1122, 424), (1166, 402), (1212, 374), (1252, 332), (1292, 292), (1344, 266), (1344, 0), (900, 0), (640, 300)]
mezcla = lambda a, b, k: tuple(round(x + (y - x) * k) for x, y in zip(a, b))
def mano(cruda):
    a = np.asarray(Image.open(cruda).convert("RGB"), float); l = a @ [.299, .587, .114]
    azul = ((a[..., 2] - a[..., 0] > 14) & (l < 75)).astype(np.uint8) * 255                 # el fondo de la pasada es azul; la tinta de la mano, negra
    azul = np.asarray(Image.fromarray(azul).filter(ImageFilter.MedianFilter(7)))
    P = Image.new("L", (1344 * 4, 768 * 4), 0); ImageDraw.Draw(P).polygon([(x * 4, y * 4) for x, y in MANO], fill=255); P = np.asarray(P.resize((1344, 768), Image.LANCZOS))
    al = Image.fromarray(np.where(azul > 0, 0, P).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    k = np.clip((l - 28) / (232 - 28), 0, 1)[..., None]; t = np.array(FONDO) * (1 - k) + np.array(LINEA) * k
    im = Image.fromarray(np.dstack([t, np.asarray(al)]).astype(np.uint8), "RGBA").resize((W, round(768 * K)), Image.LANCZOS)
    return im
def tecla(d, x0, x1, y0, y1, yf, intro=False):
    """Cara de arriba (y0 a y1) y frente (y1 a yf), rayados a buril; la perspectiva mete el canto de atrás."""
    s = lambda p: [(x * E, y * E) for x, y in p]; fuga = 1500; m = lambda x: x + (fuga - x) * .055
    tinta = INDIGO if intro else LINEA
    d.polygon(s([(m(x0), y0), (m(x1), y0), (x1, y1), (x0, y1)]), fill=INDIGO if intro else mezcla(FONDO, LINEA, .05))
    d.polygon(s([(x0, y1), (x1, y1), (x1 + 9, yf), (x0 - 9, yf)]), fill=mezcla(FONDO, INDIGO, .38) if intro else FONDO)
    if not intro:
        for i, y in enumerate(np.linspace(y0 + 7, y1 - 7, 11)):
            k = (y - y0) / (y1 - y0); a, b = m(x0) + (x0 - m(x0)) * k, m(x1) + (x1 - m(x1)) * k
            d.line(s([(a + 10, y), (b - 10 - (i % 3) * 22, y)]), fill=mezcla(FONDO, LINEA, .55), width=2)
    for x in np.arange(x0 + 7, x1 - 3, 7): d.line(s([(x, y1 + 7), (x + (x - (x0 + x1) / 2) * .03, yf - 7)]), fill=mezcla(FONDO, tinta, .8), width=2)
    for q in ([(m(x0), y0), (m(x1), y0), (x1, y1), (x0, y1)], [(x0, y1), (x1, y1), (x1 + 9, yf), (x0 - 9, yf)]): d.line(s(q + q[:1]), fill=mezcla(INDIGO, LINEA, .55) if intro else LINEA, width=5, joint="curve")
def main(cruda, salida):
    I = Image.new("RGB", (W * E, H * E), FONDO); d = ImageDraw.Draw(I)
    tecla(d, 610, 800, 800, 905, 985); tecla(d, 1268, 1440, 800, 905, 985); tecla(d, 1462, 1634, 800, 905, 985); tecla(d, 1656, 1828, 800, 905, 985); tecla(d, 1850, 2040, 800, 905, 985)
    tecla(d, 822, 1246, 800, 905, 985, True)
    for a, b in ((560, 760), (782, 982), (1004, 1204), (1226, 1426), (1448, 1648), (1670, 1870), (1892, 2100)): tecla(d, a, b, 1008, 1130, 1200)
    for i in range(9):                      # sombra de la yema en la tecla: rayas cortas, separadas del dedo
        y = 833 + i * 6; r = 74 * (1 - ((i - 4) / 5.2) ** 2) ** .5; d.line([((1012 - r) * E, y * E), ((1012 + r) * E, y * E)], fill=mezcla(FONDO, INDIGO, .45), width=5)
    o = np.asarray(I.resize((W, H), Image.LANCZOS), float); x = np.clip((np.arange(W) - 645) / 150, 0, 1)[None, :, None]; x = x * x * (3 - 2 * x)
    o = Image.fromarray((np.array(FONDO) * (1 - x) + o * x).round().astype(np.uint8)).convert("RGBA")
    M = Image.new("RGBA", (W, H), (0, 0, 0, 0)); m = mano(cruda); M.paste(m, (DER, round(-6 * K) - SUBE))
    borde = np.asarray(m)[:, -1:]; M.paste(Image.fromarray(np.repeat(borde, DER, 1), "RGBA"), (0, 0)) if 0 else None
    M = M.transform((W, H), Image.AFFINE, (1 - 2 * DER / W * 0 - DER / (W - 900), 0, 900 * DER / (W - 900), 0, 1, 0), Image.BICUBIC)     # estira un 4 % hacia la derecha para llegar al borde
    o.alpha_composite(M); o.convert("RGB").save(salida)
    a = np.asarray(M)[..., 3] > 128; ys, xs = np.nonzero(a[:, 800:1150]); print("yema en y =", ys.max(), "x =", 800 + int(np.median(xs[ys > ys.max() - 6])), "· canto de atrás de la tecla y = 800, centro 852")
    print("tercio liso:", bool((np.asarray(o.convert("RGB"))[:, :640] == FONDO).all()))
if __name__ == "__main__": main(*sys.argv[1:])
