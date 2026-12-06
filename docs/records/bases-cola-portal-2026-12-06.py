"""Bases pintadas y pedidos de las filas 49, 51 y 64 del Portal, pedido 2026-12-06 (no encola nada).

Portadas de Runtime, Worlds y Artifacts: la figura de su tarjeta elegida (44c, 46d, 53b), más grande, sobre el mar q1670
sin espuma y con el tercio izquierdo y el inferior de agua tranquila. Método y clase `P` de bases-cola-portal-2026-12-04.py.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
OW = cf.OW; INK = (19, 33, 43); LW = (150, 190, 215)

class P:
    def __init__(s): s.sh = []
    def c(s, x, y, r, col): s.sh.append(('c', x, y, r, col))
    def e(s, x, y, rx, ry, col): s.sh.append(('e', x, y, rx, ry, col))
    def r(s, x0, y0, x1, y1, col): s.sh.append(('r', x0, y0, x1, y1, col))
    def t(s, x0, y0, x1, h, w, col): s.sh.append(('t', x0, y0, x1, h, w, w, col))
    def v(s, x0, y0, x1, y1, x2, y2, col): s.sh.append(('v', x0, y0, x1, y1, x2, y2, col))
    def ring(s, cx, cy, rx, ry, w, col):
        s.t(cx - rx, cy, cx + rx, ry, w, col); s.t(cx - rx, cy, cx + rx, -0.55 * ry, max(1.5, w - 1), col)

def runtime(p):
    AMB = (227, 160, 8); y = 330
    p.ring(1176, y + 24, 400, 74, 3, OW); p.ring(1176, y + 24, 300, 54, 2, OW)
    p.t(1030, y - 6, 1176, 26, 2, INK); p.t(1176, y - 6, 1322, 26, 2, INK)
    for x, col in ((1030, OW), (1176, OW), (1322, AMB)):
        p.e(x, y + 52, 54, 11, LW); p.c(x, y, 47, INK); p.c(x, y, 43, col)

def worlds(p):
    GRN = (90, 168, 50)
    p.ring(1245, 440, 430, 70, 3, OW); p.ring(1245, 440, 330, 50, 2, OW)
    p.e(1245, 446, 255, 22, LW)
    p.v(1000, 436, 1178, 262, 1250, 436, INK); p.v(1010, 430, 1178, 274, 1236, 430, OW)
    p.v(1170, 436, 1300, 170, 1485, 436, INK); p.v(1185, 430, 1300, 184, 1465, 430, OW)
    p.r(1297, 76, 1303, 182, INK); p.v(1303, 80, 1303, 134, 1400, 107, GRN)

def artifacts(p):
    COP = (176, 104, 58); cx, cy = 1070, 400
    p.ring(cx, cy + 40, 450, 80, 3, OW); p.ring(cx, cy + 40, 340, 58, 2, OW)
    p.e(cx + 10, cy + 70, 300, 24, LW)
    p.r(cx - 190, cy - 82, cx + 330, cy + 82, INK); p.r(cx - 184, cy - 76, cx + 324, cy + 76, OW)
    p.c(cx + 330, cy, 82, INK); p.c(cx + 330, cy, 76, OW)
    p.r(cx - 330, cy - 34, cx - 180, cy + 34, INK); p.r(cx - 326, cy - 30, cx - 184, cy + 30, OW)
    p.r(cx - 160, cy - 56, cx + 300, cy + 56, (250, 248, 240))
    p.r(cx - 378, cy - 40, cx - 326, cy + 40, INK); p.r(cx - 372, cy - 34, cx - 328, cy + 34, COP)

SEA = REF + 'mar-sin-espuma-q1670.png'
SCR = tempfile.mkdtemp()

def recorta(png):
    """Quita el marco crema del mar de partida (14 px) sin cambiar el tamaño."""
    size = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=s=x:p=0', png], text=True).strip().replace('x', ':')
    out = SCR + '/recorte.png'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', png, '-vf',
                    'crop=iw-28:ih-28:14:14,scale=%s:flags=lanczos' % size, '-pix_fmt', 'rgb24', out], check=True)
    shutil.copy(out, png)
OPEN = ("The same steel engraving of the open sea as in the source image, kept as it is, full bleed: fine parallel "
        "wave lines and cross-hatching, deep cerulean below, lighter cerulean above, reaching all four edges. ")
TAIL = (" Around it, two thin off-white ripple rings, wide flattened ellipses; the water right under it keeps the "
        "same engraved wave lines as the rest of the sea, no reflection, no dark streak or shadow. Everything else, "
        "the left third and the lower third, is only calm engraved water, unchanged. Never sky, horizon, border, "
        "text or numerals. Palette: cerulean blue #0072a8 and its tints, off-white #fbfcfd, ink grey #13212b, ")
ORDERS = [
    ('49b-portada-runtime', 4901, runtime, "49b-portada-runtime-colocado-q1670.png",
     "Already sketched in the source image, kept in exactly their place and size: three plain round ball floats in "
     "one straight level row, all the same size, evenly spaced, joined by one thin rope sagging on the water between "
     "them. The floats and rope are off-white with fine ink grey hatching. The rightmost float alone is flat warm "
     "amber #e3a008, like clear honey, the only amber in the picture." + TAIL + "warm amber #e3a008 on the rightmost float only. No mast, no flag, no boat."),
    ('51b-portada-worlds', 5101, worlds, "51b-portada-worlds-colocado-q1670.png",
     "Already sketched in the source image, kept in exactly their place, size and shape: a rocky islet of two steep "
     "peaks rising straight from the water, the right peak taller, both drawn as off-white engraved rock with fine "
     "ink grey hachures like an antique map, flat base at the waterline. On the very top of the taller peak stands "
     "one thin ink grey pole with one small triangular pennant, flat fresh leaf green #5aa832, the only green in the "
     "picture." + TAIL + "fresh leaf green #5aa832 on the pennant only. No extra rocks, no boat, no globe, no sphere."),
    ('64-portada-artifacts', 6401, artifacts, "64-portada-artifacts-colocado-q1670.png",
     "Already sketched in the source image, kept in exactly its place and size: one large corked glass bottle "
     "floating on its side, long rounded body, short narrow neck pointing to the left, one rolled sheet of blank "
     "paper inside. Glass and paper are off-white with fine ink grey hatching along the curve. The round stopper "
     "alone is flat warm copper #b0683a, the only copper in the picture." + TAIL + "warm copper #b0683a on the stopper only. No mast, no flag, no boat."),
]

sys.path.insert(0, REPO)
from gimg import schema
try: SCH = schema.load_schema('order')
except Exception: SCH = json.load(open(REPO + '/gimg/schemas/order.schema.json'))
for name, seed, fn, base, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    p = P(); fn(p)
    if '--no-paint' not in sys.argv:
        cf.paint(SEA, REF + base, p.sh)
        recorta(REF + base)
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": "portada", "seed": seed,
         "draft": False, "count": 1, "initImage": "referencias/" + base, "strength": 0.55, "prompt": OPEN + prompt}
    errs = schema.validate(o, SCH)
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(o['prompt'].split()), 'shapes', len(p.sh), 'schema errors', [str(e) for e in errs])
