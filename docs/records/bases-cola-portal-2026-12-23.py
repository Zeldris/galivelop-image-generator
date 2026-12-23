"""Bases y pedidos de la cola del 2026-12-23 (no encola nada): P-7ye3qe, Galivelop Marketplace, filas 79 y 80.

- Fila 79: portada, dos candidatos sobre la misma base (semilla y fuerza distintas).
- Fila 80: OG, un candidato.

La escena es la de la tarjeta aprobada (fila 76, q2069): `muelle` de bases-cola-portal-2026-12-14.py sin las elipses
de agua clara, que en la q2069 dejaron un óvalo azul bajo el muelle. `--force` reescribe los pedidos que ya existen;
`--no-paint` no repinta las bases. Clase `P`: la de bases-cola-portal-2026-12-14.py.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
OW = cf.OW; INK = (19, 33, 43)
BLUE = (26, 133, 200)    # #1a85c8, acento de Marketplace

class P:
    """Formas con una transformación (ox, oy, k)."""
    def __init__(s, ox=0, oy=0, k=1.0): s.ox, s.oy, s.k, s.sh = ox, oy, k, []
    def X(s, x): return round(s.ox + s.k * x)
    def Y(s, y): return round(s.oy + s.k * y)
    def R(s, r): return max(1.5, round(s.k * r, 1))
    def c(s, x, y, r, col): s.sh.append(('c', s.X(x), s.Y(y), s.R(r), col))
    def r(s, x0, y0, x1, y1, col): s.sh.append(('r', s.X(x0), s.Y(y0), s.X(x1), s.Y(y1), col))
    def t(s, x0, y0, x1, h, w, col): s.sh.append(('t', s.X(x0), s.Y(y0), s.X(x1), round(s.k * h), s.R(w), s.R(w), col))
    def v(s, x0, y0, x1, y1, x2, y2, col): s.sh.append(('v', s.X(x0), s.Y(y0), s.X(x1), s.Y(y1), s.X(x2), s.Y(y2), col))
    def q(s, a, b, c, d, col): s.v(*a, *b, *c, col); s.v(*a, *c, *d, col)
    def line(s, x0, y0, x1, y1, w, col):
        if abs(x1 - x0) >= abs(y1 - y0): s.q((x0, y0 - w / 2), (x1, y1 - w / 2), (x1, y1 + w / 2), (x0, y0 + w / 2), col)
        else: s.q((x0 - w / 2, y0), (x0 + w / 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1), col)
    def ring(s, cx, cy, rx, ry, w, col):
        s.t(cx - rx, cy, cx + rx, ry, w, col); s.t(cx - rx, cy, cx + rx, -0.55 * ry, max(1.5, w - 1), col)

def muelle(p, b=0, rx=440):
    """Muelle con tres cajas selladas y una balanza de dos platos; a su derecha, la baliza, corrida `b` px."""
    p.ring(1080 + b / 2, 548, rx, 36, 2, OW)
    for x in (740, 890, 1040, 1190): p.r(x, 452, x + 12, 514, INK)
    p.r(700, 430, 1260, 454, INK); p.r(706, 436, 1254, 448, OW)
    for x0, y0 in ((736, 338), (844, 338), (790, 246)):               # cajas lisas: fleje y un sello redondo
        x1, y1, xm, ym = x0 + 100, y0 + 92, x0 + 50, y0 + 46
        p.r(x0, y0, x1, y1, INK); p.r(x0 + 6, y0 + 6, x1 - 6, y1 - 6, OW)
        p.r(xm - 4, y0, xm + 4, y1, INK); p.c(xm, ym, 14, INK); p.c(xm, ym, 8, OW)
    p.r(1070, 418, 1150, 430, INK); p.r(1105, 286, 1115, 420, INK); p.c(1110, 282, 11, INK)   # balanza: pie, columna
    p.r(1022, 290, 1198, 298, INK)                                                              # astil nivelado
    for cx in (1030, 1190):                                                                     # platos vacíos
        p.line(cx, 298, cx - 32, 372, 4, INK); p.line(cx, 298, cx + 32, 372, 4, INK)
        p.r(cx - 36, 370, cx + 36, 375, INK); p.t(cx - 36, 372, cx + 36, 18, 3, INK)
    p.q((1372 + b, 512), (1448 + b, 512), (1432 + b, 262), (1388 + b, 262), INK)
    p.q((1380 + b, 506), (1440 + b, 506), (1426 + b, 268), (1394 + b, 268), OW)
    p.q((1387 + b, 400), (1433 + b, 400), (1431 + b, 360), (1389 + b, 360), BLUE)               # banda del acento
    p.c(1410 + b, 236, 30, INK); p.c(1410 + b, 236, 23, OW)
    p.r(1408 + b, 110, 1412 + b, 208, INK); p.v(1412 + b, 114, 1412 + b, 160, 1486 + b, 137, BLUE)

SEA, SEAOG = REF + 'mar-sin-espuma-q1670.png', SCR + '/mar-og-sin-espuma.png'
SCENE = json.load(open(ORD + '76-tarjeta-marketplace-c.json'))['prompt']      # la frase que dio la q2069
def swap(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, (text.count(a), a)
        text = text.replace(a, b)
    return text
COVER = swap(SCENE, ("in the middle, a short wooden pier", "on the right, a short wooden pier"),
             ("no flat grey oval under the pier", "no flat oval or patch of colour under the pier"))
OG = swap(COVER, ("The left third and the lower third are only calm engraved water.",
                  "The left third is only calm engraved water, with nothing floating in it. Few large simple shapes "
                  "that read at a glance."))
T79, T80 = '79-portada-marketplace-colocado-q1670.png', '80-og-marketplace-colocado-q1670.png'
BASES = [  # base, mar, transformación (ox, oy, k), baliza corrida, radio de la onda
    (T79, SEA, (-110, -35, 1.12), 0, 440),       # nada pintado bajo y = 605 de 900 ni a la izquierda de x = 600
    (T80, SEAOG, (-312, -30, 1.05), -70, 360),   # sobre 1200×630: nada a la izquierda de x = 400
]
ORDERS = [  # nombre, perfil, semilla, base, fuerza, prompt
    ('79-portada-marketplace-a', 'portada', 7901, T79, 0.45, COVER),
    ('79-portada-marketplace-b', 'portada', 7902, T79, 0.5, COVER),
    ('80-og-marketplace-a', 'social', 8001, T80, 0.45, OG),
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
    for base, sea, tr, b, rx in BASES:
        p = P(*tr); muelle(p, b, rx); cf.paint(sea, REF + base, p.sh); recorta(REF + base)
        print(base, 'shapes', len(p.sh), 'leftmost x', min(s[1] for s in p.sh))

sys.path.insert(0, REPO)
from gvig import schema
SCH = schema.load_schema('order')
for name, prof, seed, base, strength, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    assert 'sky blue' not in prompt and 'transparent' not in prompt, name     # `neverWrite` de la hoja de marca
    o = {"$schema": "../../../../gvig/schemas/order.schema.json", "key": "marca/" + name, "profile": prof, "seed": seed,
         "draft": False, "count": 1, "initImage": "referencias/" + base, "strength": strength, "prompt": prompt}
    errs = schema.validate(o, SCH)
    assert not errs, (name, [str(e) for e in errs])
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(prompt.split()))
