"""Bases y pedidos de la cola del 2026-12-21 (no encola nada): P-g9ab36, Galivelop Share Dealer, filas 77 y 78.

- Fila 77: portada, tres candidatos (semillas 7701-7703 de la fila, claves `77-…`) sobre la misma base pintada.
- Fila 78: OG, dos candidatos sobre la misma base pintada.

La escena es la de la tarjeta aprobada (fila 72, q2024): faro de práctico en un muelle a la derecha, dos boyas unidas
por un cabo y una botella con mensaje entre las dos. La base se pinta con las mismas formas que dieron la q2024
(`dealer` de bases-cola-portal-2026-12-08.py), no con los píxeles de la q2024: ver cola-portal-2026-12-21.md.

Método y clase `P` de bases-cola-portal-2026-12-14.py: formas planas sobre el mar q1670 sin espuma.
`--force` reescribe los pedidos que ya existen; `--no-paint` no repinta las bases.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
OW = cf.OW; INK = (19, 33, 43); LW = (150, 190, 215); PAGE = (250, 248, 240)
BLUE = (67, 145, 215)    # #4391d7, acento de Share Dealer

class P:
    """Formas con una transformación (ox, oy, s), como en las bases del 12-08."""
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
    def ring(s, cx, cy, rx, ry, w, col):
        s.t(cx - rx, cy, cx + rx, ry, w, col); s.t(cx - rx, cy, cx + rx, -0.55 * ry, max(1.5, w - 1), col)

def faro(p):
    """Muelle corto sobre postes y, encima, el faro de práctico con una banda y el banderín del acento (el de la 72)."""
    p.e(1410, 476, 190, 14, LW)                                       # agua clara bajo el muelle (sin estela)
    for x in (1270, 1400, 1530): p.r(x, 420, x + 12, 474, INK)
    p.r(1236, 398, 1580, 422, INK); p.r(1242, 404, 1574, 416, OW)
    p.q((1372, 398), (1488, 398), (1466, 226), (1394, 226), INK); p.q((1380, 392), (1480, 392), (1460, 232), (1400, 232), OW)
    p.q((1385, 330), (1475, 330), (1470, 290), (1390, 290), BLUE)
    p.r(1388, 184, 1472, 226, INK); p.r(1395, 191, 1465, 220, OW); p.r(1424, 191, 1436, 220, INK)
    p.v(1378, 184, 1482, 184, 1430, 138, INK)
    p.r(1428, 80, 1432, 140, INK); p.v(1432, 83, 1432, 121, 1496, 102, BLUE)

def boya(p, x):
    p.e(x, 500, 50, 10, LW); p.c(x, 468, 36, INK); p.c(x, 468, 30, OW)

def botella(p, cx, cy, f):
    """Botella tumbada, con el papel dentro y el cuello a la derecha; `f` la agranda sobre la de la tarjeta (68 px)."""
    p.r(cx - 34 * f, cy - 15 * f, cx + 34 * f, cy + 15 * f, INK); p.r(cx - 29 * f, cy - 10 * f, cx + 29 * f, cy + 10 * f, OW)
    p.r(cx - 20 * f, cy - 5 * f, cx + 18 * f, cy + 5 * f, PAGE)
    p.r(cx + 34 * f, cy - 7 * f, cx + 54 * f, cy + 7 * f, INK); p.r(cx + 34 * f, cy - 3 * f, cx + 50 * f, cy + 3 * f, OW)

def portada(p):
    """La escena entera de la tarjeta 72; la botella, un 30 % mayor, sobre el cabo entre las dos boyas."""
    p.ring(960, 500, 330, 46, 2, OW)
    faro(p)
    p.t(800, 462, 1120, 28, 2, INK)
    boya(p, 800); boya(p, 1120)
    botella(p, 952, 474, 1.3)

def og(p):
    """La escena recortada: faro en su muelle, una boya a su izquierda y la botella al lado de la boya. Sin cabo."""
    p.ring(1060, 500, 170, 34, 2, OW)
    faro(p)
    boya(p, 1130)
    p.e(1000, 500, 70, 10, LW); botella(p, 996, 478, 1.5)

SEA, SEAOG = REF + 'mar-sin-espuma-q1670.png', SCR + '/mar-og-sin-espuma.png'
OPEN = ("The steel engraving of the open sea in the source image, kept exactly as it is, full bleed: calm water "
        "seen from above, fine parallel wave lines reaching all four edges. ")
PAL = " Palette: cerulean #0072a8 and tints, off-white #fbfcfd, ink grey #13212b, "
NO = "no sky, no horizon, no border, no text or numbers."
HARD = "Flat inks with hard edges: no gradient, no blur. "
TOWER = ("on the right, a short wooden pier on thin posts, and on it one small pilot lighthouse, a plain tapered "
         "off-white tower with a crisp ink grey outline, a small lantern room and a pointed roof. One flat band of "
         "blue #4391d7 crosses the tower, and from the roof rises a thin pole with one little triangular pennant, "
         "flat blue #4391d7. ")
SKETCH = ("On this sea, exactly where they are sketched in the source image, same place and size, drawn with the same "
          "burin: ")
END = ("No boat, no person, no second lighthouse, no reflection, no cast shadow, " + NO + PAL
       + "blue #4391d7 on the tower band and the pennant only.")
# Portada: la frase de la 72 (la que dio la q2024), con la botella sin «small» porque la base la trae mayor.
COVER = (OPEN + SKETCH + TOWER + "To the left of the pier float two small round off-white ball buoys, joined by one "
         "thin ink grey rope sagging on the water between them. Halfway along the rope floats one corked glass "
         "bottle lying on its side, a rolled blank paper inside, travelling from one buoy to the other. " + HARD
         + "No light beam, no glow. The water under them stays light. The left third and the lower third are only "
         "calm engraved water, with nothing floating in them. No third buoy, no second bottle, " + "no" + END[2:])
OG = (OPEN + SKETCH + TOWER + "To the left of the pier floats one round off-white ball buoy with a crisp ink grey "
      "outline, and beside it, on its left, floats one corked glass bottle lying on its side, as long as the buoy is "
      "wide, clearly readable as a bottle, a rolled blank paper inside. Few large simple shapes that read at a "
      "glance. " + HARD + "No light beam, no glow. The water under them stays light. The left third is only calm "
      "engraved water, with nothing floating in it. No rope, no second buoy, no second bottle, " + "no" + END[2:])
T77, T78 = '77-portada-shared-dealer-colocado-q1670.png', '78-og-shared-dealer-colocado-q1670.png'
BASES = [  # base, mar, función, transformación (ox, oy, k)
    (T77, SEA, portada, (-240, -20, 1.15)),     # escena un 15 % mayor que en la tarjeta; nada pintado bajo y = 608 de 900
    (T78, SEAOG, og, (-568, -20, 1.1)),         # sobre 1200×630: nada pintado a la izquierda de x = 410
]
ORDERS = [  # nombre, perfil, semilla, base, fuerza, prompt
    ('77-portada-shared-dealer-a', 'portada', 7701, T77, 0.55, COVER),
    ('77-portada-shared-dealer-b', 'portada', 7702, T77, 0.55, COVER),
    ('77-portada-shared-dealer-c', 'portada', 7703, T77, 0.55, COVER),
    ('78-og-shared-dealer-a', 'social', 7801, T78, 0.55, OG),
    ('78-og-shared-dealer-b', 'social', 7802, T78, 0.55, OG),
]

def recorta(png):
    """Quita el marco crema del mar de partida (14 px) sin cambiar el tamaño."""
    size = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=s=x:p=0', png], text=True).strip().replace('x', ':')
    out = SCR + '/recorte.png'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', png, '-vf',
                    'crop=iw-28:ih-28:14:14,scale=%s:flags=lanczos' % size, '-pix_fmt', 'rgb24', out], check=True)
    shutil.copy(out, png)

if '--no-paint' not in sys.argv:
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SEA, '-vf', 'crop=1600:840:0:30,scale=1200:630', SEAOG],
                   check=True)
    for base, sea, fn, tr in BASES:
        p = P(*tr); fn(p); cf.paint(sea, REF + base, p.sh); recorta(REF + base)
        xs = [s[1] for s in p.sh]
        print(base, 'shapes', len(p.sh), 'leftmost x', min(xs))

sys.path.insert(0, REPO)
from gimg import schema
try: SCH = schema.load_schema('order')
except Exception: SCH = json.load(open(REPO + '/gimg/schemas/order.schema.json'))
for name, prof, seed, base, strength, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    assert 'sky blue' not in prompt and 'transparent' not in prompt, name     # `neverWrite` de la hoja de marca
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": prof, "seed": seed,
         "draft": False, "count": 1, "initImage": "referencias/" + base, "strength": strength, "prompt": prompt}
    errs = schema.validate(o, SCH)
    assert not errs, (name, [str(e) for e in errs])
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(prompt.split()), 'chars', len(prompt), 'schema errors', [str(e) for e in errs])
