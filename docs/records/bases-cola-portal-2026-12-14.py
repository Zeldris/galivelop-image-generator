"""Bases, icono y pedidos de la cola nocturna del 2026-12-14 (no encola nada).

- Fila 74 (P-gqhy1q): la q1438 con la cuenta pasada de naranja a oro #b8862b por código, base del img2img.
- Fila 75 (P-1ksw3b): icono GVMK por código (rejilla y línea GV de GVADE 62c y de 67/70/71), sin GPU.
- Fila 76 (P-1ksw3b): tarjeta de Marketplace, dos candidatos sobre la misma base pintada (muelle, cajas, balanza, baliza).
- P-mvhw87: fondos del OG (2) y portadas (3) de la web corporativa; texto a imagen, sin base.

Método y clase `P` de bases-cola-portal-2026-12-08.py: formas planas sobre el mar q1670 sin espuma.
`--force` reescribe los pedidos que ya existen; `--no-paint` no repinta las bases.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location('cf', REPO + '/docs/records/coloca-formas.py')
cf = importlib.util.module_from_spec(spec); spec.loader.exec_module(cf)
REF = REPO + '/examples/portal/referencias/'
ORD = REPO + '/examples/portal/orders/marca/'
ICON = REPO + '/piloto/portal-marca/portal-web-final/galivelop-marketplace/svg/75-icono-galivelop-marketplace-gvmk.svg'
DATA = os.environ.get('GIMG_DATA_HOME') or os.path.expanduser('~/.local/share/gimg')
Q1438 = DATA + '/projects/portal/orders/marca/24e-og-tarkor-img2img-50/@social/attempts/q1438.raw.png'
OW = cf.OW; INK = (19, 33, 43); LW = (150, 190, 215)
SKY = (26, 133, 200)     # #1a85c8, acento de Marketplace
GOLD = (184, 134, 43)    # #b8862b, acento de Tarkor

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
    def line(s, x0, y0, x1, y1, w, col):
        if abs(x1 - x0) >= abs(y1 - y0): s.q((x0, y0 - w / 2), (x1, y1 - w / 2), (x1, y1 + w / 2), (x0, y0 + w / 2), col)
        else: s.q((x0 - w / 2, y0), (x0 + w / 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1), col)
    def ring(s, cx, cy, rx, ry, w, col):
        s.t(cx - rx, cy, cx + rx, ry, w, col); s.t(cx - rx, cy, cx + rx, -0.55 * ry, max(1.5, w - 1), col)

def muelle(p):
    """Muelle corto con tres cajas selladas y una balanza de dos platos; a su derecha, una baliza con banda y banderín."""
    p.ring(1080, 548, 460, 40, 2, OW)
    p.e(980, 518, 300, 14, LW); p.e(1410, 522, 100, 14, LW)          # agua clara bajo el muelle y la baliza (sin estela)
    for x in (740, 890, 1040, 1190): p.r(x, 452, x + 12, 514, INK)
    p.r(700, 430, 1260, 454, INK); p.r(706, 436, 1254, 448, OW)
    for x0, y0 in ((736, 338), (844, 338), (790, 246)):               # cajas lisas: fleje y un sello redondo, nada más
        x1, y1, xm, ym = x0 + 100, y0 + 92, x0 + 50, y0 + 46
        p.r(x0, y0, x1, y1, INK); p.r(x0 + 6, y0 + 6, x1 - 6, y1 - 6, OW)
        p.r(xm - 4, y0, xm + 4, y1, INK); p.c(xm, ym, 14, INK); p.c(xm, ym, 8, OW)
    p.r(1070, 418, 1150, 430, INK); p.r(1105, 286, 1115, 420, INK); p.c(1110, 282, 11, INK)   # balanza: pie, columna
    p.r(1022, 290, 1198, 298, INK)                                                              # astil nivelado
    for cx in (1030, 1190):                                                                     # platos vacíos
        p.line(cx, 298, cx - 32, 372, 4, INK); p.line(cx, 298, cx + 32, 372, 4, INK)
        p.r(cx - 36, 370, cx + 36, 375, INK); p.t(cx - 36, 372, cx + 36, 18, 3, INK)
    p.q((1372, 512), (1448, 512), (1432, 262), (1388, 262), INK); p.q((1380, 506), (1440, 506), (1426, 268), (1394, 268), OW)
    p.q((1387, 400), (1433, 400), (1431, 360), (1389, 360), SKY)                                # banda plana del acento
    p.c(1410, 236, 30, INK); p.c(1410, 236, 23, OW)
    p.r(1408, 110, 1412, 208, INK); p.v(1412, 114, 1412, 160, 1486, 137, SKY)

def cuenta_oro(src, dst):
    """Pasa a oro la cuenta naranja de q1438 (caja 950-998 × 254-300 del crudo 1344×704) y no toca nada más.

    Peso por píxel: cuánto tiene de naranja (r muy por encima de b y de g); el oro lleva la luz del píxel (r/240).
    """
    w = "clip((r(X,Y)-b(X,Y)-40)/60,0,1)*clip((r(X,Y)-g(X,Y)-20)/40,0,1)*between(X,950,998)*between(Y,254,300)"
    vf = "format=rgb24,geq=" + ":".join(
        "%s='%s(X,Y)*(1-%s)+%d*min(r(X,Y)/240,1.08)*%s'" % (ch, ch, w, GOLD[i], w) for i, ch in enumerate('rgb'))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', vf, '-pix_fmt', 'rgb24', dst], check=True)

GVMK = '''<svg xmlns="http://www.w3.org/2000/svg" width="459" height="512" viewBox="10 34 104 116" role="img" aria-labelledby="t">
  <title id="t">Galivelop Marketplace</title>
  <!-- Monograma GVMK en dos líneas: GV sobre MK. La línea GV es la de GVADE (62c), GVCE (67) y GVCC (70); la línea MK es más baja (caja 48 frente a 60) y ocupa el mismo ancho, 104; trazo 12/128; interlínea 8; una tinta, sin fondo; remates rectos y uniones a inglete. -->
  <defs>
    <clipPath id="l1"><rect x="10" y="34" width="104" height="60"/></clipPath>
    <clipPath id="l2"><rect x="0" y="0" width="104" height="48"/></clipPath>
  </defs>
  <g fill="none" stroke="#1a85c8" stroke-width="12" stroke-linecap="butt" stroke-linejoin="miter" stroke-miterlimit="4">
    <g clip-path="url(#l1)">
      <path d="M55.4 45.6 A24 24 0 1 0 64 64"/>
      <path d="M50 64 H83.8"/>
      <path d="M66.6 22 L89.5 78 L112.4 22"/>
    </g>
    <g transform="translate(10 102)"><g clip-path="url(#l2)">
      <path d="M6 60 V6 L25 27 L44 6 V60"/>
      <path d="M66 -6 V54"/>
      <path d="M107.5 -12 L71.5 24 L107.5 60"/>
    </g></g>
  </g>
</svg>
'''

SEA = REF + 'mar-sin-espuma-q1670.png'
OPEN = ("The steel engraving of the open sea in the source image, kept exactly as it is, full bleed: calm water "
        "seen from above, fine parallel wave lines reaching all four edges. ")
PAL = " Palette: cerulean #0072a8 and tints, off-white #fbfcfd, ink grey #13212b, "
NO = "no sky, no horizon, no border, no text or numbers."
HARD = "Flat inks with hard edges: no gradient, no blur. "
MARKET = ("On this sea, exactly where they are sketched in the source image, same place and size, drawn with the same "
          "burin: in the middle, a short wooden pier on thin posts, its deck one long plank. On the left of the pier "
          "stand three sealed wooden crates and only three, two side by side and one on top of them, plain off-white plank "
          "boxes with crisp ink grey outlines and fine wood hatching, each closed by one flat strap and one small "
          "round wax seal. Every face of every crate is blank wood: no label, no stencil, no stamp, no mark. On the "
          "right of the pier stands one old two-pan balance scale: a thin upright column, a level beam across its "
          "top and two shallow empty pans hanging from thin cords, in ink grey line work. Beside the pier, on the "
          "right, one harbour beacon rises straight out of the water: a plain tapered off-white tower with a crisp "
          "ink grey outline and a round ball on its top. One flat band of blue #1a85c8 crosses the tower, and "
          "from the ball rises a thin pole with one little triangular pennant, flat blue #1a85c8, the only "
          "bright blue in the picture. " + HARD + "No light beam, no glow. The water under them stays light. The "
          "left third and the lower third are only calm engraved water. No boat, no person, no crane, no barrel, "
          "no sack, no coin, no weight, no paper, no fourth crate, no second beacon, no reflection, no cast shadow, "
          + NO + PAL + "blue #1a85c8 on the tower band and the pennant only.")
TUSKS = ("Antique steel engraving of a calm sea, flat printed sheet seen straight on. Exactly the picture in the source "
         "image: same positions, same sizes, same curves, same colours, same empty areas. Two-ink print on off-white "
         "paper #fbfcfd: cerulean blue #0072a8 in tints and shades, plus fine ink-grey #13212b line art. The calm sea "
         "fills the whole image edge to edge, drawn with fine parallel engraved wave lines. The whole left half of "
         "the image is only quiet water: no object, no ripple, no foam, nothing else. In the right third, two "
         "matching ivory tusks float side by side on the water, the same size and the same gentle curve, drawn in "
         "off-white with a crisp engraved ink-grey outline and light hatching along the curve for roundness. Each "
         "tusk narrows evenly to a point; the ivory is plain and smooth, with no cracks and no carving. A thin "
         "ink-grey cord ties the two thick ends together, and where the cord crosses sits one single small round "
         "bead, filled flat matte old gold #b8862b, a dull ochre gold: not orange, not red, not yellow, not shiny. "
         "Around the pair, a few soft concentric ripples drawn as fine off-white lines, fading out well before the "
         "middle of the image. Open water surrounds the pair on every side; nothing touches the edges. Flat graphic "
         "print, crisp lines. Not a photograph, not a painting, no horizon, no sky, no cast shadows, no reflections, "
         "no glow, no gradient. No third tusk, no second bead, no horn, no skull, no animal, no person, no boats, "
         "no text, no letters, no numbers, no compass rose, no border, no frame. Palette: cerulean #0072a8 and "
         "tints, off-white #fbfcfd, ink grey #13212b, old gold #b8862b on the bead only.")
# Web corporativa (línea de empresa, oscura). El monograma GV no se nombra: se compone después, por código.
DARK = ("Abstract dark technical background, flat graphic design seen straight on. The whole image is one very dark "
        "blue-black sheet, colour #03090f, almost black, the same dark tone from edge to edge and in all four corners. ")
ONLY = (" Only three colours in the whole image: blue-black #03090f, bright azure #1aa6df and deep blue #0072a8. No other "
        "colour: no white areas, no grey, no purple, no green, no orange, no red. No text, no letters, no numbers, "
        "no code, no glyphs, no logo, no symbol, no icon, no people, no face, no hand, no robot, no screen, no photo, "
        "no 3D render, no lens flare, no border, no frame.")
CENTRE = ("The exact centre of the image is a calm empty clearing: a plain round area of the same blue-black, about "
          "half the image height across, with nothing drawn inside it. ")
OG_A = (DARK + CENTRE + "Around this clearing run thin concentric rings, like sonar rings or the depth contours of a "
        "chart: fine crisp lines of one even width, the inner rings bright azure #1aa6df, the outer rings deep "
        "blue #0072a8, each ring fainter than the one before, until they sink into the dark well before the edges. "
        "A few rings are broken into long arcs, and a few tiny round dots sit on the rings like nodes. Perfectly "
        "centred and symmetrical, quiet, precise, premium. The outer quarter of the image on every side is plain "
        "dark." + ONLY)
OG_B = (DARK + CENTRE + "Around this clearing floats a loose ring of small round nodes joined by thin straight lines, "
        "a network drawn as a clean diagram, like a constellation: the nodes nearest the clearing are bright "
        "azure #1aa6df, the farther ones are smaller and deep blue #0072a8, and the lines are hair-thin. The network "
        "is densest just around the clearing and thins out evenly on every side, ending well before the edges. "
        "Centred and balanced, quiet, precise, premium. The outer quarter of the image on every side is plain dark."
        + ONLY)
LEFT = ("The whole left half of the image is quiet and almost empty: plain blue-black with, at most, a few very faint "
        "deep blue #0072a8 hairlines, low contrast, nothing bright. All the drawing sits in the right half and thins "
        "out towards the middle. ")
HERO_A = (DARK + LEFT + "In the right half, a neural network drawn as a clean technical diagram: several loose "
          "columns of small round nodes joined by many hair-thin straight lines, the lines deep blue #0072a8, a "
          "few of the nodes and one or two paths through them lit in bright azure #1aa6df, as if a signal were "
          "travelling across. The network grows denser towards the right edge and dissolves into scattered single "
          "dots towards the middle of the image. Thin lines of even width, crisp, flat, elegant, a lot of dark "
          "space between them." + ONLY)
HERO_B = (DARK + LEFT + "In the right half, an isometric lattice of plain cubes drawn only as thin outlines, like "
          "software modules being stacked into a structure: most of the cubes are hair-thin deep blue #0072a8 wire "
          "outlines, and a few of them have one face filled flat bright azure #1aa6df. The stack is tallest "
          "near the right edge and breaks up into single loose cubes and then into small dots towards the middle "
          "of the image. Precise technical drawing, lines of even width, crisp, flat, elegant, a lot of dark space."
          + ONLY)
HERO_C = (DARK + LEFT + "In the right half, the construction drawing of a mark: large thin circles and arcs that "
          "overlap, with straight guide lines and a fine square grid behind them, like the geometry a designer "
          "draws before a logo exists, but showing no finished logo and no letter. The grid and the guide lines "
          "are hair-thin deep blue #0072a8; two or three of the arcs are drawn brighter, in bright azure #1aa6df, "
          "with a small round dot where they cross. The largest circle is cut by the right edge, and the drawing "
          "fades to single faint lines towards the middle of the image. Lines of even width, crisp, flat, elegant, "
          "a lot of dark space." + ONLY)
T74, T76 = '74-og-tarkor-oro-desde-q1438.png', '76-tarjeta-marketplace-colocado-q1670.png'
ORDERS = [  # nombre, perfil, semilla, base (o None), fuerza, prompt
    ('74-og-tarkor-oro', 'social', 7401, T74, 0.35, TUSKS),
    ('76-tarjeta-marketplace-a', 'portada', 7601, T76, 0.55, OPEN + MARKET),
    ('76-tarjeta-marketplace-b', 'portada', 7602, T76, 0.55, OPEN + MARKET),
    ('gv9-og-inicio-a', 'social', 7701, None, None, OG_A),
    ('gv9-og-inicio-b', 'social', 7702, None, None, OG_B),
    ('gv9-portada-inicio-a', 'portada', 7711, None, None, HERO_A),
    ('gv9-portada-inicio-b', 'portada', 7712, None, None, HERO_B),
    ('gv9-portada-inicio-c', 'portada', 7713, None, None, HERO_C),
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
    p = P(); muelle(p); cf.paint(SEA, REF + T76, p.sh); recorta(REF + T76)
    print(T76, 'shapes', len(p.sh))
    if os.path.exists(Q1438): cuenta_oro(Q1438, REF + T74); print(T74, 'from', Q1438)
    else: print(T74, 'NOT repainted: missing', Q1438)
    os.makedirs(os.path.dirname(ICON), exist_ok=True)
    open(ICON, 'w', encoding='utf-8').write(GVMK); print('icon', ICON)

sys.path.insert(0, REPO)
from gimg import schema
try: SCH = schema.load_schema('order')
except Exception: SCH = json.load(open(REPO + '/gimg/schemas/order.schema.json'))
for name, prof, seed, base, strength, prompt in ORDERS:
    assert not os.path.exists(ORD + name + '.json') or '--force' in sys.argv, name
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": prof, "seed": seed,
         "draft": False, "count": 1}
    if base: o.update(initImage="referencias/" + base, strength=strength)
    o["prompt"] = prompt
    errs = schema.validate(o, SCH)
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(prompt.split()), 'chars', len(prompt), 'schema errors', [str(e) for e in errs])
