"""P-71kwem: dos bocetos para la miniatura del vídeo de GVTerm (1920x1080, grabado a línea).
bocetos.py pedidos            escribe la base de corte-mar y los dos pedidos en examples/portal
bocetos.py acaba CLAVE CRUDA SALIDA [x0,y0,x1,y1]   16:9, tintas exactas; el cuadro es la zona (en 1920x1080) del acento índigo"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
RAIZ = Path(__file__).resolve().parents[3]
FONDO, LINEA, INDIGO = (13, 23, 30), (230, 238, 243), (108, 92, 231)
TRAZO = ("Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, "
         "crisp thin outlines, few large shapes, strong contrast. Off-white #e6eef3 lines on a very dark blue black #0d171e ground.")
NO = "No photographic rendering, no 3D, no text, no letters, no numbers, no signs, no logo, no watermark, full-bleed edge to edge, no frame."
P = {
 "mano-intro": (7101, None, None, "Close side view of one single human hand hovering just above a computer keyboard, the index finger pointing down and "
   "stopped a finger's width above one large wide key, not touching it: a clear gap of dark space between the fingertip and the key. The hand and "
   "a short piece of plain sleeve come in from the upper right and fill the right half of the picture, very large, five natural fingers, calm. "
   "That one large key is flat indigo violet #6c5ce7, the only colour in the picture; the few other keys beside it are blank plain blocks with "
   "straight edges, drawn with a few lines. The whole left third of the picture is empty, flat, very dark blue black #0d171e, with nothing on it."),
 "corte-mar": (7102, "corte-mar-base", .55, "Cutaway side view of the sea, like a cross-section in an old atlas. A nearly straight water surface crosses the "
   "whole picture a little above the middle, drawn with a few long wave lines. One single simple desktop monitor with straight edges, seen from the "
   "front, floats upright on the surface at the centre, its foot in the water, with a few thin ripples around; its screen is one flat plain indigo violet "
   "#6c5ce7 rectangle, empty, the only colour in the picture. Above, an empty dark night sky. Under the surface, a few horizontal hatching lines "
   "that soon fade, and then one very large calm area of plain very dark blue black #0d171e water, almost smooth, empty, with nothing in it."),
}
def base():
    e = 2; I = Image.new("RGB", (1344 * e, 768 * e), FONDO); d = ImageDraw.Draw(I); r = np.random.default_rng(7)
    Y = (6 + 756 * .35) * e; x = np.arange(0, 1344 * e + 8, 8)
    ola = lambda y, a, f: [(float(u), float(y + a * np.sin(u / 97 / e * 2.1 + f) + a * .5 * np.sin(u / 41 / e + 2 * f))) for u in x]
    cx, an, al = 672 * e, 340 * e, 196 * e; y1 = Y - 26 * e; y0 = y1 - al
    d.polygon([(cx - 30 * e, y1), (cx + 30 * e, y1), (cx + 34 * e, Y + 14 * e), (cx - 34 * e, Y + 14 * e)], fill=(120, 130, 138), outline=LINEA)
    d.rectangle((cx - an / 2, y0, cx + an / 2, y1), fill=(40, 52, 62), outline=LINEA, width=4 * e)
    d.rectangle((cx - an / 2 + 14 * e, y0 + 14 * e, cx + an / 2 - 14 * e, y1 - 14 * e), fill=INDIGO)
    d.polygon(ola(Y, 3 * e, 0) + [(1344 * e + 8, 768 * e), (0, 768 * e)], fill=FONDO)
    for i in range(16):   # las líneas del agua se apagan pronto: debajo queda la zona lisa
        y = Y + (i * 4 + i * i * .32) * e; k = max(0, 1 - i / 15) ** 1.3
        c = tuple(round(a + (b - a) * k) for a, b in zip(FONDO, LINEA)); pts = ola(y, max(.6, 3 - i * .2) * e, i * .5)
        if i == 0: d.line(pts, fill=c, width=4 * e); continue
        u = 0
        while u < len(pts) - 4:
            n = int(r.integers(20, 90)); d.line(pts[u:u + n], fill=c, width=2 * e); u += n + int(r.integers(4, 24))
    for j in range(3): d.arc((cx - (70 + 44 * j) * e, Y - (6 + 3 * j) * e, cx + (70 + 44 * j) * e, Y + (10 + 5 * j) * e), 0, 180, fill=LINEA, width=2 * e)
    return I.resize((1344, 768), Image.LANCZOS)
def pedidos():
    base().save(RAIZ / "examples/portal/referencias/corte-mar-base.png")
    for n, (s, b, f, t) in P.items():
        o = {"$schema": "../../../../gvig/schemas/order.schema.json", "key": "marca/" + n, "profile": "portada", "seed": s, "count": 1, "prompt": " ".join((TRAZO, t, NO))}
        if b: o |= {"initImage": f"referencias/{b}.png", "strength": f}
        (RAIZ / "examples/portal/orders/marca" / (n + ".json")).write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
def acaba(n, cruda, salida, zona=None):
    I = Image.open(cruda).convert("RGB"); w, h = I.size; c = round(w * 9 / 16); t = (h - c) // 2
    a = np.asarray(I.crop((0, t, w, t + c)).resize((1920, 1080), Image.LANCZOS)).astype(float)
    l = a @ [.299, .587, .114]; lo, hi = np.percentile(l, 20) + 8, np.percentile(l, 99.5); k = np.clip((l - lo) / (hi - lo), 0, 1)[..., None]
    f = lambda c: np.array(c, float); out = f(FONDO) * (1 - k) + f(LINEA) * k
    if zona:   # el acento: lo que la pasada pintó de violeta dentro de la zona, con su sombreado
        sat = np.clip((a[..., 2] - a[..., 1] - 25) / 45, 0, 1); z = np.zeros_like(sat); x0, y0, x1, y1 = zona; z[y0:y1, x0:x1] = 1
        m = Image.fromarray((sat * z * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)); m = (np.asarray(m) / 255.)[..., None]
        v = np.ones_like(m) if n == "corte-mar" else l[..., None] / max(1, np.median(l[m[..., 0] > .6])); out = out * (1 - m) + np.clip(f(INDIGO) * np.clip(v, .25, 1), 0, 255) * m
    if n == "mano-intro":   # tercio izquierdo liso
        x = np.clip((np.arange(1920) - 640) / 90, 0, 1)[None, :, None]; out = f(FONDO) * (1 - x) + out * x
    Image.fromarray(out.round().astype("uint8")).save(salida)
if __name__ == "__main__":
    if sys.argv[1] == "pedidos": pedidos()
    else: acaba(*sys.argv[2:5], *([tuple(map(int, sys.argv[5].split(",")))] if len(sys.argv) > 5 else []))
