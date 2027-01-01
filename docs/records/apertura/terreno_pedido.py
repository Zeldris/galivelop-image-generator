"""P-hrfeqw: el llano y el cielo del fondo nuevo, vacíos y cada uno en grande (ficha maktor-por-piezas). Escribe los pedidos en ~/.cache/gvt/gorhorn2/."""
import json
from pathlib import Path
FILM = ("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, natural textures, high contrast, fine film grain. Dusk, the sun is "
        "already down behind and to the left: a last faint warm glow low on the left, everything else in deep cold shadow. Muted colours: dark umber, ochre, "
        "dried-blood red earth, cold blue grey sky. ")
P = {
 "lla1": (9201, FILM + "Wide landscape from a very low camera at the height of a child's chest, 35mm lens, perfectly level. An immense flat red desert plain, empty. In the "
   "foreground, a bare clearing of dark red trampled earth with fine cracks, small stones and a few broken straws. Behind it, across the whole picture, a ragged belt of "
   "knee-high dry ochre grass in separate clumps, denser at both sides. Beyond the grass, a very wide bare ground of trampled red earth with worn paths, flat and empty, "
   "reaching far away to a straight clean horizon just below the middle of the picture, with one long low mesa very far on the left, pale in the haze. Plain calm darkening "
   "sky. No trees, no cactus, no buildings, no fire, no smoke, no people, no animals, no text."),
 "cie1": (9202, FILM + "Only sky, filling the whole picture, seen from a flat desert: a vast calm darkening dusk sky, cold blue grey, darker at the top, with a few long thin "
   "torn layers of dust cloud stretched by the wind from right to left, their lower edges touched by a very faint dull ember-red glow near the bottom left. Large quiet "
   "empty areas, soft natural gradients. No sun, no moon, no stars, no birds, no smoke, no land, no text."),
 # capas: fuego sobre negro (alfa = luz) y humo sobre claro liso (alfa = lo que oscurece)
 "fue1": (9203, "Photograph of a real fire at night, high-speed shutter, sharp flame tongues, on a completely black background. One wide low fire burning along a line, seen from the "
   "side and from far away, its flames leaning to the left in a steady wind, deep orange and dark red with small yellow hearts, many torn tongues of different heights, a few sparks "
   "drifting to the left. The fire sits in the lower half of the picture, centred, with wide pure black empty space around it on every side. No logs, no ground, no smoke, no text."),
 "fue2": (9204, "Photograph of three separate small real fires at night, high-speed shutter, sharp flame tongues, on a completely black background. Three fires side by side with wide "
   "black gaps between them, each one of a different shape and height, flames leaning to the left in a steady wind, deep orange and dark red with small yellow hearts, a few sparks. "
   "Wide pure black empty space around every fire. No logs, no ground, no smoke, no text."),
 "hum1": (9205, "Photograph of one single column of thick dark smoke from a distant burning building, on a completely plain pale grey sky without clouds. The column starts narrow and "
   "dense at the bottom right of the picture and leans strongly to the left as it rises, carried by a steady wind, slowly widening and thinning into soft torn shreds at the top "
   "left. Dark umber grey, soft volume, fine natural detail in the billows. Wide plain pale space on both sides. No fire, no land, no horizon, no birds, no text."),
}
for k, (s, t) in P.items():
    (Path.home() / f".cache/gvt/gorhorn2/{k}.json").write_text(json.dumps({"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}, ensure_ascii=False))
