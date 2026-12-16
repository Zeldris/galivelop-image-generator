#!/usr/bin/env python3
"""Pedidos de P-fary9y (web corporativa, GV-15): cinco OG por sección. Mismo lenguaje que gv9-og-inicio (línea de
empresa, oscura); `og-taller` en la línea clara del Portal. Escribe y valida los JSON en examples/portal/orders/marca/.
No encola: eso va con `gimg order submit` (ver docs/records/cola-gv15-2026-12-15.md)."""
import json, os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORD = REPO + '/examples/portal/orders/marca/'
DARK = ("Abstract dark technical background, flat graphic design seen straight on. The whole image is one very dark "
        "blue-black sheet, colour #03090f, almost black, the same dark tone from edge to edge and in all four corners. ")
CENTRE = ("The exact centre of the image is a calm empty clearing: a plain round area of the same blue-black, about "
          "half the image height across, with nothing drawn inside it. ")
ONLY = (" Only three colours in the whole image: blue-black #03090f, bright azure #1aa6df and deep blue #0072a8. No other "
        "colour: no white areas, no grey, no purple, no green, no orange, no red. No text, no letters, no numbers, "
        "no code, no glyphs, no logo, no symbol, no icon, no people, no face, no hand, no robot, no screen, no photo, "
        "no 3D render, no lens flare, no border, no frame.")
QUIET = " Centred and balanced, quiet, precise, premium. The outer quarter of the image on every side is plain dark."
SERVICIOS = (DARK + CENTRE + "Around this clearing sit three small clusters of equal size, spaced evenly like the points "
    "of a triangle and joined by hair-thin lines: one is a few round nodes linked by thin lines, one is two thin "
    "overlapping circles with a guide line, one is three plain cubes drawn as thin outlines. Each cluster is mostly "
    "deep blue #0072a8 with a few details in bright azure #1aa6df. All three are drawn with the same thin line and "
    "the same weight, so they read as one family." + QUIET + ONLY)
PRODUCTOS = (DARK + CENTRE + "Around this clearing runs one closed thin circle, like a boundary, and inside the ring "
    "between the clearing and this circle sit a few small plain cubes and round nodes joined by hair-thin lines, a "
    "compact workbench of tools kept together. Nothing crosses the circle and no line leaves it: it is fully "
    "self-contained, with no cloud and no outside connection. The circle and lines are deep blue #0072a8, the cubes "
    "and nodes have a few bright azure #1aa6df details." + QUIET + ONLY)
SOBRE = (DARK + CENTRE + "Around this clearing, the construction drawing of a mark: two large thin circles of the same "
    "size that overlap symmetrically, a fine square grid and a few straight guide lines faintly behind them, like the "
    "geometry a designer draws before a logo exists, but showing no finished logo and no letter. The grid and guides "
    "are hair-thin deep blue #0072a8; the two circles are drawn in bright azure #1aa6df, with a small round dot "
    "where they cross. Everything fades out well before the edges." + QUIET + ONLY)
CONTACTO = (DARK + CENTRE + "Around this clearing, a single bright azure #1aa6df thin circle that is open: it has a "
    "clear gap on its right side, like an open door. Outside it, one small round node in azure sits at the gap, and "
    "a few thin deep blue #0072a8 arcs ripple outward from it, each fainter than the one before, as a signal "
    "reaching towards the circle. No envelope, no mailbox, no paper plane, no speech bubble." + QUIET + ONLY)
TALLER = ("Abstract light technical background, flat graphic design seen straight on, in the style of a nautical chart "
    "printed on paper. The whole image is one light off-white paper sheet, colour #fbfcfd, the same tone from edge to "
    "edge. The exact centre of the image is a calm empty clearing of plain paper, about half the image height "
    "across, with nothing drawn inside it. Around it run thin concentric contour lines like the depth contours of a "
    "chart, in cerulean blue #0072a8 and fainter tints of it, over a fine square graticule of hair-thin ink grey "
    "#13212b lines, with tiny tick marks along a few of the lines. Each contour is fainter than the one before, "
    "until they fade into the paper well before the edges. Centred, quiet, precise, calm. The outer quarter of the "
    "image on every side is plain paper. Only three colours: paper #fbfcfd, cerulean #0072a8 and ink grey #13212b. "
    "No text, no letters, no numbers, no compass rose, no logo, no symbol, no people, no photo, no 3D render, no "
    "border, no frame, no dark areas, no glow, no gradient, no shading.")
# Ronda 2 (escalera v2): prompts corregidos tras la nota de la ronda 1 (servicios 7,5: cuatro grupos y sin círculos;
# productos 7: módulos en el borde y trazos que salían del aro).
SERVICIOS2 = (DARK + CENTRE + "Around this clearing sit exactly three small drawings of equal size, evenly spaced, "
    "one at the top, one at the lower left and one at the lower right, and each one is a different kind. The top one "
    "is a small network: five round nodes joined by thin straight lines. The lower left one is two thin circles of the "
    "same size that overlap, with one thin guide line through their centres. The lower right one is a small stack of "
    "three plain cubes drawn as thin outlines. No other drawing anywhere: only these three, no two alike. All three "
    "use the same hair-thin line, mostly deep blue #0072a8 with a few details in bright azure #1aa6df." + QUIET + ONLY)
PRODUCTOS2 = (DARK + CENTRE + "One thin closed circle surrounds the clearing, at about three quarters of the image "
    "height across, like a boundary. Inside this circle, between the clearing and the circle, sit four small plain "
    "cubes drawn as thin outlines at equal distances, joined to one another by hair-thin straight lines, a compact "
    "workbench of tools kept together. Everything stays inside the circle: nothing touches it from outside, no line "
    "crosses it, nothing sticks out of it, nothing sits on it. The circle and the lines are deep blue #0072a8, and "
    "two of the cubes have one face filled flat bright azure #1aa6df." + QUIET + ONLY)
# Ronda 2 de sobre: la ronda 1 (q2072) dio un solo círculo; el pedido pide dos solapados.
SOBRE2 = (DARK + CENTRE + "Around this clearing, the construction drawing of a mark made of exactly two circles of the "
    "same size, placed side by side horizontally so that they overlap by about one third of their width, forming a "
    "lens shape where they cross, like the two rings of a Venn diagram. Two separate circle outlines must be clearly "
    "visible, one on the left and one on the right, both bright azure #1aa6df and hair-thin, with a small round dot "
    "at each of the two points where the outlines cross. Behind them, a faint fine square grid and a few straight "
    "guide lines in deep blue #0072a8. No finished logo and no letter. Everything fades out well before the edges."
    + QUIET + ONLY)
ORDERS = [('gv15-og-servicios', 7801, SERVICIOS), ('gv15-og-productos', 7802, PRODUCTOS),
          ('gv15-og-sobre', 7803, SOBRE), ('gv15-og-taller', 7804, TALLER), ('gv15-og-contacto', 7805, CONTACTO),
          ('gv15-og-servicios-2', 7811, SERVICIOS2), ('gv15-og-productos-2', 7812, PRODUCTOS2), ('gv15-og-sobre-2', 7813, SOBRE2)]
sys.path.insert(0, REPO)
from gimg import schema
SCH = schema.load_schema('order')
for name, seed, prompt in ORDERS:
    if os.path.exists(ORD + name + '.json') and '--force' not in sys.argv:
        continue  # ya escrito: no se pisa
    o = {"$schema": "../../../../gimg/schemas/order.schema.json", "key": "marca/" + name, "profile": "social",
         "seed": seed, "draft": False, "count": 1, "prompt": prompt}
    errs = schema.validate(o, SCH)
    json.dump(o, open(ORD + name + '.json', 'w'), ensure_ascii=False, indent=2); open(ORD + name + '.json', 'a').write('\n')
    print(name, 'words', len(prompt.split()), 'schema errors', [str(e) for e in errs])
