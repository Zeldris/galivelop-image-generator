"""Bases pintadas y pedidos de las filas 60, 38, 39, 57, 58 y 63 (no encola nada)."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
OW = cf.OW; INK = (19, 33, 43); LW = (150, 190, 215); CER = (0, 114, 168); GREY = (120, 130, 138)

class P:
    """Formas con una transformación (ox, oy, s) para llevar la portada a la og."""
    def __init__(s, ox=0, oy=0, k=1.0): s.ox, s.oy, s.k, s.sh = ox, oy, k, []
    def X(s, x): return round(s.ox + s.k * x)
    def Y(s, y): return round(s.oy + s.k * y)
    def R(s, r): return max(1.5, round(s.k * r, 1))
    def c(s, x, y, r, col): s.sh.append(('c', s.X(x), s.Y(y), s.R(r), col))
    def e(s, x, y, rx, ry, col): s.sh.append(('e', s.X(x), s.Y(y), s.R(rx), s.R(ry), col))
    def r(s, x0, y0, x1, y1, col): s.sh.append(('r', s.X(x0), s.Y(y0), s.X(x1), s.Y(y1), col))
    def t(s, x0, y0, x1, h, w, col): s.sh.append(('t', s.X(x0), s.Y(y0), s.X(x1), round(s.k * h), s.R(w), s.R(w), col))
    def v(s, x0, y0, x1, y1, x2, y2, col): s.sh.append(('v', s.X(x0), s.Y(y0), s.X(x1), s.Y(y1), s.X(x2), s.Y(y2), col))
    def q(s, a, b, c, d, col): s.v(*a, *b, *c, col); s.v(*a, *c, *d, col)
    def line(s, x0, y0, x1, y1, w, col):
        if abs(x1 - x0) >= abs(y1 - y0): s.q((x0, y0 - w / 2), (x1, y1 - w / 2), (x1, y1 + w / 2), (x0, y0 + w / 2), col)
        else: s.q((x0 - w / 2, y0), (x0 + w / 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1), col)
    def ring(s, cx, cy, rx, ry, w, col):
        s.t(cx - rx, cy, cx + rx, ry, w, col); s.t(cx - rx, cy, cx + rx, -0.55 * ry, max(1.5, w - 1), col)

def voz(p):
    PINK = (217, 70, 122); cx, cy = 1280, 525
    for rx, ry, w in ((620, 150, 2), (430, 104, 3), (270, 64, 4)): p.ring(cx, cy + 5, rx, ry, w, OW)
    p.e(cx, cy + 22, 185, 36, LW)
    p.e(cx, cy, 156, 50, INK); p.e(cx, cy, 150, 45, OW); p.e(cx, cy - 6, 92, 22, INK)
    p.h = None
    p.sh.append(('h', p.X(cx), p.Y(400), p.R(62), OW))
    p.r(cx - 62, 398, cx + 62, 480, OW); p.r(cx - 80, 474, cx + 80, 500, OW)
    p.line(cx, 300, cx - 122, cy, 7, INK); p.line(cx, 300, cx + 122, cy, 7, INK)
    p.r(cx - 3, 205, cx + 3, 302, INK)
    p.v(cx + 3, 208, cx + 3, 262, cx + 118, 236, PINK)

def atlas(p):
    ORQ = (180, 85, 200); cx, cy = 1000, 390
    p.e(cx, cy + 96, 350, 40, LW)
    p.q((cx - 264, cy - 90), (cx + 264, cy - 90), (cx + 318, cy + 96), (cx - 318, cy + 96), INK)
    p.q((cx - 250, cy - 80), (cx + 250, cy - 80), (cx + 300, cy + 80), (cx - 300, cy + 80), OW)
    p.q((cx - 4, cy - 80), (cx + 4, cy - 80), (cx + 5, cy + 86), (cx - 5, cy + 86), INK)
    for sg in (-1, 1):
        a, b = sorted((cx + sg * 235, cx + sg * 40))
        p.t(a, cy - 35, b, 24, 2, CER); p.t(a - 10, cy + 30, b, -22, 2, CER); p.t(a + 30, cy + 45, b - 30, 14, 2, CER)
    for bx in (640, 1370):
        p.e(bx, 498, 62, 12, LW); p.c(bx, 480, 39, INK); p.c(bx, 480, 34, OW)
    p.r(1367, 362, 1373, 442, INK); p.v(1373, 365, 1373, 411, 1452, 388, ORQ)

def terminal(p):
    DEEP = (83, 65, 201); VIVO = (108, 92, 231)
    p.ring(1140, 505, 360, 62, 3, OW); p.ring(1140, 505, 420, 96, 2, OW)
    p.e(1140, 506, 310, 32, LW)
    p.r(893, 163, 1387, 507, INK); p.r(900, 170, 1380, 500, OW); p.r(900, 170, 1380, 230, DEEP)
    p.r(940, 272, 1180, 282, GREY); p.r(940, 312, 1260, 322, GREY); p.r(940, 352, 1120, 362, GREY)
    p.r(900, 432, 1380, 437, INK)
    p.q((1203, 390), (1337, 390), (1313, 432), (1227, 432), INK); p.q((1215, 397), (1325, 397), (1307, 426), (1233, 426), OW)
    p.v(1236, 392, 1304, 392, 1270, 346, INK); p.v(1249, 391, 1291, 391, 1270, 362, OW)
    p.r(1268, 300, 1272, 348, INK); p.v(1272, 302, 1272, 330, 1322, 316, VIVO)

def ade(p):
    TEAL = (0, 151, 172); DEEP = (0, 128, 148)
    def body(x0, y0, x1, y1, c, col):
        p.r(x0, y0 + c, x1, y1, col); p.r(x0, y0, x1 - c, y0 + c, col); p.v(x1 - c, y0, x1 - c, y0 + c, x1, y0 + c, col)
    p.e(1120, 436, 200, 26, LW)
    p.line(1000, 425, 812, 505, 5, INK); p.line(1240, 425, 1428, 505, 5, INK); p.line(1120, 430, 1120, 545, 5, INK)
    body(993, 183, 1247, 437, 64, INK); body(1000, 190, 1240, 430, 60, OW)
    p.r(1000, 355, 1240, 392, DEEP)
    p.r(1077, 92, 1083, 186, INK); p.v(1083, 96, 1083, 148, 1176, 122, TEAL)
    for bx, by in ((790, 520), (1120, 560), (1450, 520)):
        p.e(bx, by + 16, 48, 10, LW); p.c(bx, by, 31, INK); p.c(bx, by, 26, OW)

SEA, SEAOG = REF + 'mar-sin-espuma-q1670.png', SCR + '/mar-og-sin-espuma.png'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SEA, '-vf', 'crop=1600:840:0:30,scale=1200:630', SEAOG], check=True)
OPEN = ("The steel engraving of the open sea in the source image, kept exactly as it is, full bleed: calm water "
        "seen from above, fine parallel wave lines reaching all four edges. ")
PAL = " Palette: cerulean #0072a8 and tints, off-white #fbfcfd, ink grey #13212b, "
NO = "no sky, no horizon, no border, no text or numbers."
ATLAS = ("On this sea floats one open chart atlas, exactly where it is sketched in the source image, same place and "
         "size, drawn with the same burin: a single thin book lying flat and open on the water, two off-white paper "
         "pages side by side, one ink grey spine line down the middle, a thin dark cover rim. The pages "
         "stay off-white, with only a few fine cerulean coast lines. Beside the book, "
         "float two small round off-white ball buoys, one each side. The right buoy carries a "
         "thin mast with one little pennant, flat orchid magenta #b455c8, the only magenta in the picture. The water "
         "under the book stays light. %s No second book, no blue pages, no flag on the book, no reflection, no cast "
         "shadow, " + NO + PAL + "orchid magenta #b455c8 on the pennant only.")
TERM = ("On this sea stands one paper terminal, exactly where it is sketched in the source image, same place and size, "
        "drawn with the same burin: a flat upright off-white paper panel with a crisp ink grey "
        "outline, its foot in the water. Across its top runs one flat band of deep indigo #5341c9. Below the band, "
        "three short plain grey dashes, blank strokes only. Near the bottom runs one thin ink line, the status line, "
        "and on it sits one small folded paper boat, with a tiny pennant in vivid indigo "
        "#6C5CE7. Around the foot of the panel, two or three thin off-white ripple rings. The "
        "water under the panel stays light. %s No keyboard, no second boat, no reflection, no cast "
        "shadow, " + NO + PAL + "deep indigo #5341c9 on the band, vivid indigo #6C5CE7 on the pennant only.")
ORDERS = [
    ('60-portada-voz', 'portada', 6011, 3, 0.6, SEA, '60-portada-voz-colocado-q1670.png', voz, (0, 0, 1),
     OPEN + "On this sea floats one small bell buoy, exactly where it is sketched in the source image, same place and "
     "size, drawn with the same burin: a low round off-white float ring, on it a short open "
     "frame of thin ink grey struts with one off-white bell hanging inside, shaded with fine curved hatching, and on "
     "top a thin mast with one little pennant streaming to the right. The pennant is flat raspberry pink #D9467A, the "
     "only pink in the picture. From the buoy spread its sound waves as rings on the water: thin off-white arcs, wide "
     "flattened ellipses, the nearer ones bolder, the farther ones fading into the wave lines. The water under "
     "the float stays light. The left third and the lower third are only calm engraved water. No "
     "reflection, no cast shadow, no second buoy, no boat, " + NO + PAL + "raspberry pink #D9467A on the pennant only."),
    ('38f-portada-models', 'portada', 7540, 1, 0.55, SEA, '38f-models-atlas-q1670.png', atlas, (0, 0, 1),
     OPEN + ATLAS % "The left third and the lower third are only calm engraved water."),
    ('39f-og-models', 'social', 7541, 1, 0.55, SEAOG, '39f-models-atlas-q1670.png', atlas, (130, 19, 0.72),
     OPEN + ATLAS % "The book sits on the right; the left third is only calm engraved water."),
    ('57-portada-terminal', 'portada', 5701, 1, 0.55, SEA, '57-portada-terminal-colocado-q1670.png', terminal, (0, 0, 1),
     OPEN + TERM % "The left third and the lower third are only calm engraved water."),
    ('58-og-terminal', 'social', 5801, 1, 0.55, SEAOG, '58-og-terminal-colocado-q1670.png', terminal, (59, 49, 0.72),
     OPEN + TERM % "The panel sits on the right; the left third is only calm engraved water."),
    ('63-tarjeta-ade', 'portada', 6301, 1, 0.55, SEA, '63-tarjeta-ade-colocado-q1670.png', ade, (0, 0, 1),
     OPEN + "On this sea floats one square beacon, exactly where it is sketched in the source image, same place and "
     "size, drawn with the same burin: a flat off-white square block with a crisp ink grey outline, "
     "sharp corners, and its top right corner cut off straight at 45 degrees. One flat band of "
     "deep teal #008094 crosses its lower part. From its top rises a thin mast with one little pennant, flat teal "
     "#0097ac. Three straight ink grey ropes run from the foot of the beacon to three "
     "small round off-white ball buoys around it. Flat "
     "inks with hard edges: no gradient, no blur, no rounded corner on the beacon. The water under it "
     "stays light. The left third and the lower third are only calm engraved water. No reflection, no cast shadow, "
     "" + NO + PAL + "teal #0097ac on the pennant and deep teal #008094 on the band only."),
]

def recorta(png):
    """Quita el marco crema del mar de partida (14 px) sin cambiar el tamaño."""
    size = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=s=x:p=0', png], text=True).strip().replace('x', ':')
    out = SCR + '/recorte.png'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', png, '-vf',
                    'crop=iw-28:ih-28:14:14,scale=%s:flags=lanczos' % size, '-pix_fmt', 'rgb24', out], check=True)
    shutil.copy(out, png)

sys.path.insert(0, REPO)
from gimg import schema
try: SCH = schema.load_schema('order')
except Exception: SCH = json.load(open(REPO + '/gimg/schemas/order.schema.json'))
for name, prof, seed, count, st, sea, base, fn, tr, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    p = P(*tr); fn(p)
    if '--no-paint' not in sys.argv:
        cf.paint(sea, REF + base, p.sh)
        recorta(REF + base)
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": prof, "seed": seed,
         "draft": False, "count": count, "initImage": "referencias/" + base, "strength": st, "prompt": prompt}
    errs = schema.validate(o, SCH)
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(prompt.split()), 'shapes', len(p.sh), 'schema errors', [str(e) for e in errs])
