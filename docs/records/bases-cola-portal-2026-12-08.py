"""Bases pintadas y pedidos de las filas 65, 66, 68, 69 y 72 del Portal, petición P-bktr0n (no encola nada).

Client Center (cuaderno de bitácora sobre una balsa), Client Catcher (catalejo sobre una boya, tres islotes) y la
tarjeta de Share Dealer (faro de práctico, dos boyas y una botella). Método y clase `P` (con la transformación de
portada a OG) de bases-cola-portal-2026-12-04.py: formas planas sobre el mar q1670 sin espuma, img2img a 0,55.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
OW = cf.OW; INK = (19, 33, 43); LW = (150, 190, 215); PAGE = (250, 248, 240)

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

def cuaderno(p):
    """Balsa de troncos vista de canto, cuaderno cerrado encima con su cinta, mástil con banderín."""
    SLATE = (86, 112, 140)
    p.ring(1160, 490, 400, 70, 3, OW); p.ring(1160, 490, 300, 50, 2, OW)
    p.e(1160, 494, 285, 22, LW)
    for x in range(928, 1400, 58):
        p.c(x, 462, 30, INK); p.c(x, 462, 24, OW)
    p.r(896, 424, 1424, 442, INK); p.r(902, 429, 1418, 437, OW)
    p.r(1010, 336, 1320, 424, INK); p.r(1017, 343, 1313, 392, OW); p.r(1017, 398, 1313, 418, PAGE)
    p.r(1232, 336, 1262, 424, SLATE)
    p.r(946, 236, 952, 424, INK); p.v(952, 240, 952, 296, 1048, 268, SLATE)

def catalejo(p):
    """Boya de bola con el catalejo apoyado, apuntando arriba a la izquierda, a tres islotes; banderín en el del medio."""
    GRN = (21, 154, 92)
    p.ring(1340, 505, 300, 52, 3, OW); p.ring(1340, 505, 215, 36, 2, OW)
    for x, y, w, h in ((700, 200, 52, 46), (900, 178, 66, 62), (1100, 200, 52, 46)):
        p.e(x, y + 4, w + 22, 7, LW)
        p.v(x - w, y, x, y - h, x + w, y, INK); p.v(x - w + 12, y - 5, x, y - h + 13, x + w - 12, y - 5, OW)
    p.r(898, 52, 902, 122, INK); p.v(902, 55, 902, 93, 966, 74, GRN)
    p.e(1340, 528, 78, 13, LW); p.c(1340, 470, 64, INK); p.c(1340, 470, 57, OW)
    def tube(a, b, w, col, d=0):
        """Tramo recto de a a b, de ancho w, con las caras perpendiculares al eje; d lo alarga por los dos extremos."""
        ux, uy = b[0] - a[0], b[1] - a[1]; n = (ux * ux + uy * uy) ** 0.5; ux, uy = ux / n, uy / n
        a = (a[0] - d * ux, a[1] - d * uy); b = (b[0] + d * ux, b[1] + d * uy); nx, ny = -uy * w / 2, ux * w / 2
        p.q((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), col)
    seg = (((1436, 463), (1362, 414), 28), ((1362, 414), (1282, 362), 40), ((1282, 362), (1184, 297), 52))
    for a, b, w in seg: tube(a, b, w + 12, INK, 6)
    for a, b, w in seg: tube(a, b, w, OW, -3)

def dealer(p):
    """Faro de práctico en un muelle, a la derecha; dos boyas unidas por un cabo y una botella entre las dos."""
    BLUE = (67, 145, 215)
    p.ring(960, 500, 330, 46, 2, OW)
    p.e(1410, 476, 190, 14, LW)
    for x in (1270, 1400, 1530): p.r(x, 420, x + 12, 474, INK)
    p.r(1236, 398, 1580, 422, INK); p.r(1242, 404, 1574, 416, OW)
    p.q((1372, 398), (1488, 398), (1466, 226), (1394, 226), INK); p.q((1380, 392), (1480, 392), (1460, 232), (1400, 232), OW)
    p.q((1385, 330), (1475, 330), (1470, 290), (1390, 290), BLUE)
    p.r(1388, 184, 1472, 226, INK); p.r(1395, 191, 1465, 220, OW); p.r(1424, 191, 1436, 220, INK)
    p.v(1378, 184, 1482, 184, 1430, 138, INK)
    p.r(1428, 80, 1432, 140, INK); p.v(1432, 83, 1432, 121, 1496, 102, BLUE)
    p.t(800, 462, 1120, 28, 2, INK)
    for x in (800, 1120):
        p.e(x, 500, 50, 10, LW); p.c(x, 468, 36, INK); p.c(x, 468, 30, OW)
    p.r(922, 458, 990, 488, INK); p.r(927, 463, 985, 483, OW); p.r(936, 468, 974, 478, PAGE)
    p.r(990, 466, 1010, 480, INK); p.r(990, 470, 1006, 476, OW)

SEA, SEAOG = REF + 'mar-sin-espuma-q1670.png', SCR + '/mar-og-sin-espuma.png'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SEA, '-vf', 'crop=1600:840:0:30,scale=1200:630', SEAOG], check=True)
OPEN = ("The steel engraving of the open sea in the source image, kept exactly as it is, full bleed: calm water "
        "seen from above, fine parallel wave lines reaching all four edges. ")
PAL = " Palette: cerulean #0072a8 and tints, off-white #fbfcfd, ink grey #13212b, "
NO = "no sky, no horizon, no border, no text or numbers."
HARD = "Flat inks with hard edges: no gradient, no blur. "
BOOK = ("On this sea floats one small raft, exactly where it is sketched in the source image, same place and size, "
        "drawn with the same burin: a short row of round off-white logs lashed side by side under a thin plank deck, "
        "crisp ink grey outlines. On the raft lies one closed logbook, flat, a thick hardbound book with a plain "
        "off-white cover and a band of blank page edges, tied shut by one flat ribbon in slate blue #56708C. The "
        "cover is blank: no title, no label, no writing, no open page, no loose sheet. At the left end of the raft "
        "stands a thin mast with one little triangular pennant, flat slate blue #56708C. Around the raft, two or "
        "three thin off-white ripple rings. " + HARD + "The water under the raft stays light. %s No second book, no "
        "oars, no sail, no person, no reflection, no cast shadow, " + NO + PAL + "slate blue #56708C on the ribbon and "
        "the pennant only.")
SPY = ("On this sea floats one round ball buoy, exactly where it is sketched in the source image, same place and size, "
       "drawn with the same burin: off-white with a crisp ink grey outline and fine curved hatching. Resting across "
       "the top of the buoy lies one old spyglass, a telescope of three sliding tubes, its widest end pointing up and "
       "to the left, off-white engraved brass with ink grey joint rings. It points at three small rocky islets far "
       "away near the top of the picture, exactly where they are sketched: small pointed off-white rocks with ink "
       "grey hachures like on an antique map, in one loose row, each rising straight from the same engraved water. "
       "The middle islet alone carries a thin pole with one little triangular pennant, flat emerald green #159A5C, "
       "the only green in the picture. Around the buoy, two thin off-white ripple rings. " + HARD + "The same "
       "engraved sea runs on behind the islets up to the top edge. %s No net, no hook, no fishing rod, no funnel, no "
       "boat, no person, no reflection, no cast shadow, " + NO + PAL + "emerald green #159A5C on the pennant only.")
DEALER = ("On this sea, exactly where they are sketched in the source image, same place and size, drawn with the same "
          "burin: on the right, a short wooden pier on thin posts, and on it one small pilot lighthouse, a plain "
          "tapered off-white tower with a crisp ink grey outline, a small lantern room and a pointed roof. One flat "
          "band of blue #4391d7 crosses the tower, and from the roof rises a thin pole with one little triangular "
          "pennant, flat blue #4391d7. To the left of the pier float two small round off-white ball buoys, joined by "
          "one thin ink grey rope sagging on the water between them. Halfway along the rope floats one small corked "
          "glass bottle lying on its side, a rolled blank paper inside, travelling from one buoy to the other. "
          + HARD + "No light beam, no glow. The water under them stays light. The left third and the lower third are "
          "only calm engraved water. No boat, no person, no second lighthouse, no reflection, no cast shadow, "
          + NO + PAL + "blue #4391d7 on the tower band and the pennant only.")
CALM = "The left third and the lower third are only calm engraved water."
ORDERS = [
    ('65-portada-client-center', 'portada', 6501, SEA, '65-portada-client-center-colocado-q1670.png', cuaderno, (0, 0, 1),
     OPEN + BOOK % CALM),
    ('66-og-client-center', 'social', 6601, SEAOG, '66-og-client-center-colocado-q1670.png', cuaderno, (120, 40, 0.72),
     OPEN + BOOK % "The raft sits on the right; the left third is only calm engraved water."),
    ('68-portada-client-catcher', 'portada', 6801, SEA, '68-portada-client-catcher-colocado-q1670.png', catalejo, (0, 0, 1),
     OPEN + SPY % CALM),
    ('69-og-client-catcher', 'social', 6901, SEAOG, '69-og-client-catcher-colocado-q1670.png', catalejo, (48, 90, 0.72),
     OPEN + SPY % "The buoy sits on the right; the left third is only calm engraved water."),
    ('72-tarjeta-shared-dealer', 'portada', 7201, SEA, '72-tarjeta-shared-dealer-colocado-q1670.png', dealer, (0, 0, 1),
     OPEN + DEALER),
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
for name, prof, seed, sea, base, fn, tr, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    p = P(*tr); fn(p)
    if '--no-paint' not in sys.argv:
        cf.paint(sea, REF + base, p.sh)
        recorta(REF + base)
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": prof, "seed": seed,
         "draft": False, "count": 1, "initImage": "referencias/" + base, "strength": 0.55, "prompt": prompt}
    errs = schema.validate(o, SCH)
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(o['prompt'].split()), 'shapes', len(p.sh), 'schema errors', [str(e) for e in errs])
