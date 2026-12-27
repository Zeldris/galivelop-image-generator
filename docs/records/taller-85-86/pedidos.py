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
# Segunda tanda, img2img sobre las bases de bases.py. El fondo se nombra como fondo: «papel» salió como una hoja encima de la mesa (q2278).
TRAZO = ("Fine steel engraving in the manner of an old nautical chart, drawn with a burin: thin parallel hatching lines that model every form, "
         "crisp thin outlines, few large shapes, strong contrast.")
NO = "No photographic rendering, no 3D, no smoke, no text, no letters, no numbers, no signs, no logo, no screens, no watermark."
FIGURA = ("One single {q}, full body from cap to boots, seen from the side, walking pose at rest, turned to the right, standing alone, the whole figure "
          "inside the picture with clear space around. {o} The near hand holds the ring of a small lit oil lantern low in front, five "
          "fingers closed around the ring. Plain old working clothes: {r}. One warm light from the right: gold #b8862b on the face, the chest and "
          "every edge that faces right; the back and all the left side in deep shadow, very dark blue black #0d171e with thin cerulean #0072a8 and "
          "off-white #e6eef3 hatching lines. Calm face with natural features, skin shaded with hatching, not white. Behind the figure, one flat plain "
          "pure green background #00ff00, the same green everywhere, with no floor, no shadow on the ground, nothing else.")
F = {
 "voz": (8511, "middle-aged woman, a herald", "A big brass speaking horn with a wide bell hangs from a strap at the hip.", "a flat cap, a leather apron, rolled sleeves, knee breeches, boots"),
 "pintura": (8512, "young man, a painter", "A large blank stretched canvas, plain and empty, is strapped upright on the back with two leather straps.", "a soft beret, a short smock, rolled sleeves, knee breeches, boots"),
 "musica": (8513, "old man with a short grey beard, a musician", "A lute with a round pear-shaped body, a round sound hole and a slim neck with strings hangs on the back.", "a knitted cap, a long pale apron, rolled sleeves, knee breeches, boots"),
 "imagen": (8514, "young woman with her hair tied back, a lanternist", "A wooden magic lantern is strapped on the back: a box projector with a round brass lens tube pointing left and a small metal chimney on top.", "a cap, a long dark waistcoat, rolled sleeves, knee breeches, boots"),
}
P = {n: (sem, "portada", " ".join((ESTILO, t, TINTAS, CIERRE)), None, None) for n, (sem, t) in P.items()}
P["85-taller-encendido"] = (8510, "portada", " ".join((TRAZO,
   "The inside of an old stone craftsmen's workshop at night, empty, with nobody in it, wide frontal view, eye level, filling the picture to every "
   "edge: a plain back wall of large stones, thick wooden roof beams, a flat floor of wide stone slabs. On the right, one large brick forge with a "
   "wide hood and a bright fire in its open hearth, an anvil on a wooden block in front of it. In the back wall, one small arched window with the "
   "dark sea outside, and a long low workbench under it. The whole left half is a wide clear floor before a plain stone wall, quiet and dark. "
   "The fire is the only light, warm gold #b8862b on the bricks, the anvil, the beams and the slabs near it, fading to the left into very dark blue "
   "black #0d171e, where only thin cerulean #0072a8 and off-white #e6eef3 lines draw the stones.", NO)), "85-taller-encendido-base", .5)
for k, (sem, q, o, r) in F.items():
    P["85-artesano-" + k] = (sem, "vertical", " ".join((TRAZO, FIGURA.format(q=q, o=o, r=r), NO)), f"85-artesano-{k}-base", .55)
P["86-banco-trabajo-b"] = (8611, "portada", " ".join((TRAZO,
   "An old wooden workbench seen from directly above, straight down: dark worn planks with a clear grain fill the whole picture to every edge. In the "
   "centre, one wide empty space of bare wood in a warm gold #b8862b pool of lamplight, with nothing on it, fading softly into very dark blue black "
   "#0d171e wood towards the edges. Around it, near the edges, a few half-finished things from different crafts, each large and apart from the others, all "
   "engraved in off-white #e6eef3 hatching with cerulean #0072a8 shadows: on the upper left, a small unpainted wooden toy horse lying on its side, "
   "one wheel still loose beside it; on the upper right, an open sketchbook with one loose pencil drawing of a bird and otherwise blank pages, a pencil "
   "across it; on the right, a small bare circuit board with a few plain parts and a loose wire; on the lower left, an unfired clay bowl, slightly "
   "uneven, with a wooden modelling tool; at the bottom, a piece of cloth half stitched with one needle and thread; on the lower right, a wooden "
   "spool of thread. A few curled wood shavings. Inviting, lived in, neither tidy nor dirty.", NO)), "86-banco-trabajo-base", .6)
# Tercera tanda, sobre bases3.py
for k, (sem, q, o, r) in F.items():
    if k == "imagen": o = o.replace("a round brass lens tube", "a short straight brass lens barrel with a round glass lens")
    P[f"85-artesano-{k}-3"] = (sem + 10, "vertical", " ".join((TRAZO, FIGURA.format(q=q, o=o, r=r), NO)), f"85-artesano-{k}-base3", .38)
P["85-taller-apagado"] = (8530, "portada", " ".join((TRAZO,
   "The inside of an old stone craftsmen's workshop late at night, empty, with nobody in it, wide frontal view, filling the picture to every edge. "
   "On the right, one large brick forge with a wide hood, its hearth cold and dark: no fire, no flame, no embers, only a few black burnt logs on "
   "grey ash. An anvil and stools near it. No lamp is lit. The whole room is in quiet, even, dim night light, very dark blue black #0d171e, drawn "
   "only with thin cerulean #0072a8 and off-white #e6eef3 lines. A small arched window with the dark sea outside.", NO)), "85-taller-apagado-base3", .35)
BANCO = " ".join((TRAZO, "Everything is drawn with visible parallel burin lines, like a banknote engraving.",
   "Flat lay: a dark wooden workbench seen exactly from above, the camera looking straight down, planks running from side to side and filling the whole "
   "picture to every edge, every object lying flat. In the centre, one wide empty space of bare wood in a warm gold #b8862b pool of lamplight, "
   "with nothing on it, fading smoothly into very dark blue black #0d171e wood. Near the edges, a few half-finished things from different crafts, "
   "off-white #e6eef3 with hatching: on the upper left, a rough unpainted wooden toy horse, just sawn out of a flat board, lying on its side, no "
   "eyes, no saddle, with one plain wheel on and another wheel loose beside it; on the upper right, an open sketchbook with one unfinished pencil "
   "drawing of a bird, the other page blank, and a pencil; on the right, a small bare blue #0072a8 circuit board with a few plain blank parts and "
   "one loose wire; on the left, a round unfired clay bowl seen from above as circles, with a wooden modelling stick beside it; at the bottom, a "
   "piece of plain cloth with one half sewn seam in blue thread and one thin steel needle; on the lower right, a wooden spool of blue thread. "
   "Three curled wood shavings. Inviting, lived in, neither tidy nor dirty.", NO))
P["86-banco-trabajo-c"] = (8621, "portada", BANCO, "86-banco-trabajo-base3", .62)
P["86-banco-trabajo-d"] = (8622, "portada", BANCO, "86-banco-trabajo-base3", .72)
for n, (sem, perfil, txt, base, fuerza) in P.items():
    d = {"$schema": "../../../../gvig/schemas/order.schema.json", "key": "marca/" + n, "profile": perfil, "seed": sem, "count": 1, "prompt": txt}
    if base: d |= {"initImage": f"referencias/{base}.png", "strength": fuerza}
    (RAIZ / "examples/portal/orders/marca" / (n + ".json")).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
