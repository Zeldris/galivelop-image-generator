"""P-9nygag: escribe los pedidos de «El taller y la cola» (85) y «El banco de trabajo» (86) en examples/portal/orders/marca/.
Estilo: el grabado de noche aprobado en P-wf1y7h (papel #0d171e, tinta clara y azul) y el oro #b8862b para la luz de la fragua."""
import json
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]
ESTILO = ("Fine steel engraving in the manner of an old nautical chart, drawn with a burin on very dark blue black paper #0d171e: "
          "thin parallel hatching lines that model every form, crisp thin outlines, few large shapes, strong contrast, large areas of plain dark paper.")
TINTAS = ("Printed in three flat inks on dark paper #0d171e: off-white #e6eef3 lines, medium cerulean ocean blue #0072a8 lines for the cold "
          "night side, and one warm gold ink #b8862b only for the firelight.")
CIERRE = ("No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark, "
          "full-bleed edge to edge, no border, no frame.")
P = {
 "85-taller-conjunto": (8501, "The inside of an old stone craftsmen's workshop at night, wide frontal view, eye level, the whole room visible like a "
   "theatre stage: a plain back wall of large stones, thick wooden roof beams, a flat floor of stone slabs. On the right, one large brick forge "
   "with a wide hood and a bright fire burning in its open hearth, an anvil on a wooden block in front of it: the only strong light of the room, "
   "warm, coming from the right and fading to the left. In the back wall, one small window with the dark sea and a horizon outside. On the left "
   "half, four craftspeople stand in a line one behind the other, full body, all turned to the right towards the forge, waiting their turn, calm, "
   "with clear space between them, the same height, each holding a small lit lantern low in one hand. The first carries a big brass speaking "
   "horn under the arm. The second is a painter with a large blank stretched canvas strapped on the back. The third is a musician with a lute "
   "on the back. The fourth carries a wooden magic lantern, a box projector with a brass lens and a small chimney. Plain old working clothes: "
   "aprons, rolled sleeves, boots, caps. Gold light on the side of each body that faces the fire, cold blue lines on their backs."),
 "86-banco-trabajo": (8601, "An old wooden workbench seen from directly above, straight down, filling the whole picture, thick planks with a "
   "clear grain, worn and warm. In the centre, one wide empty space of bare wood, brightly lit by a warm pool of lamplight: nothing on it. "
   "Around that empty centre, near the edges, a few half-finished things from different crafts, each one large, clearly apart from the others: "
   "on the upper left, a small unpainted wooden toy horse on wheels with one wheel still loose beside it; on the upper right, an open "
   "sketchbook with loose pencil sketches of a bird and a pencil across it; on the right, a small bare circuit board with a few parts soldered "
   "and a coil of solder wire; on the lower left, an unfired clay bowl, slightly uneven, with a wooden modelling tool; at the bottom, a piece "
   "of cloth half stitched, with needle, thread and a wooden spool. A few wood shavings. Inviting, lived in, neither tidy nor dirty."),
}
for n, (sem, txt) in P.items():
    d = {"$schema": "../../../../gvig/schemas/order.schema.json", "key": "marca/" + n, "profile": "portada", "seed": sem, "count": 1,
         "prompt": " ".join((ESTILO, txt, TINTAS, CIERRE))}
    (RAIZ / "examples/portal/orders/marca" / (n + ".json")).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
