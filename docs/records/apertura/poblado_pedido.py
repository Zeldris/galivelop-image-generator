"""poblado_pedido.py tienda|atalaya|totem|salon <render de poblado.py>: una sola pasada sobre la maqueta aprobada (docs/metodo/fichas/).
Mismo camino y mismas frases de luz que la choza aprobada (choza_llanuras_pedido.py, cho8). El tótem, a 0,42: con 0,60 cambiaba los animales."""
import json
import sys
from pathlib import Path

from PIL import Image

LIGHT = ("Live-action film still from a dark fantasy epic, shot on 35mm film with a 50mm lens, real location, full-size practical set built by hand from "
         "{stuff}. Dusk in a red desert. The last low sun is behind and to the left of it: strong backlight, a thin bright warm rim along the edges, "
         "the front in deep brown shadow with faint raking firelight from the left that picks out the texture, dust floating in the light. Muted colours: "
         "dark umber, ochre, dried-blood red, dirty ivory, cold grey sky. High contrast, fine film grain. ")
HIDE = ("real thick old hide, dry, stiff, matte and dusty, dark brown, umber and faded blood red, with visible grain, deep creases, scuffs, holes, torn "
        "curling edges and patches of short coarse fur, crudely stitched together with thick cord")
MARK = ("one single simple mark: a pale crescent shaped like a curved tusk with three short parallel claw scratches beside it, a flat faded stain of ash "
        "pigment rubbed into the hide by hand, cracked and worn, nothing sewn or tied onto it")
END = (" Bare cracked brown earth, dust, a few dry grass tufts. Behind it only a plain dark grey sky and a flat dark plain. No visible fire, no people, "
       "no skulls, no other buildings, no text.")
# Los animales del tótem, dichos uno a uno: nada de «skull», «axe» ni animales de nuestro mundo, que la pasada los pinta tal cual (tot1).
GARGANTUA = ("At the bottom, a carved horned beast with its head hung low: a thick pale ash-coated crust with a broken edge and short spikes covers the forehead; "
             "below it a dark wrinkled broad muzzle with two big nostrils, a wide mouth with a few short teeth, a small deep-set amber eye, one thick ivory horn "
             "on the nose, two ivory tusks rising from the jaw and two hanging at the cheeks; all around, big overlapping jagged pale plates with a spike each.")
RUNNER = ("a dark red carved lizard head, broad, blunt and scaly, with heavy eyelids, round black stone eyes, big nostrils, a closed straight mouth, small round "
          "ears and thin drooping whiskers, its clawed legs carved around the trunk.")
BIRD = ("a carved bird of prey looking down, its pale scaly forehead running into one very long hooked beak that points down against its chest, a fierce slanted "
        "brow over a small amber eye, a crest of many long pale spikes swept back, a neck of pale pointed wooden scales, black talons, and two hanging open wings "
        "of long carved planks, almost black, with faded blood-red tips.")
WHAT = {
    "tienda": ("tie1", "panorama", 8811, "real wood and real hide",
               "One single small orc ridge tent, alone, seen from a low camera, sturdy, crude and asymmetrical. Two pairs of crossed rough wooden poles with the "
               "bark still on, one pair at each end, lashed where they cross with blackened sinew cord, carry one long ridge pole. Over it hang two slopes of "
               + HIDE + ", overlapping, pulled tight to the ground, where a row of heavy red desert stones pins down the edge. Twisted sinew ropes run from the "
               "poles to the ground. The front is open and black inside, with two hide flaps pulled aside. From the crossed poles hang a few yellowed fangs, long "
               "grey feathers and pale blue beads. In front, a small ring of red stones with cold charred firewood."),
    "atalaya": ("ata2", "lateral", 8812, "real logs and real hide",
                "One single tall orc watchtower, alone, seen whole from a low camera, heavy, crude and slightly crooked. Four thick axe-hewn logs, each one a single "
                "trunk from the ground to the platform, lean inwards, braced by crossed poles and horizontal beams, every joint bound with many turns of "
                "blackened sinew cord. On top, on a platform of round poles, stands a closed "
                "lookout cabin: all its sides are solid walls, chest-high, without gaps, made of " + HIDE + ", with only a narrow dark slit under the eaves. Above it a low four-sided roof of overlapping ragged hides "
                "on rough rafters that cross at the top. A rough ladder of poles leans on the front. One narrow blood-red hide banner hangs from the front wall with "
                + MARK + ". Bunches of long grey feathers with pale blue beads hang from a corner. Earth and stones are piled around the foot of every log."),
    "salon": ("sal1", "panorama", 8813, "real bone, real stone and real hide",
              "One single gigantic orc great hall, alone, seen from a low camera, massive, heavy and imposing, crude and asymmetrical. Its frame is eight colossal "
              "raw ribs of a giant beast, each one a single unbroken curved bone as thick as a man is tall, running from the ground to the top, lumpy and "
              "uncarved, dirty weathered ivory and brown, dry and porous, with long cracks and black grime in the pores. They meet at the top under a thick "
              "lashing of blackened sinew, crowned by four great upright curved tusks. Two rings of thick twisted sinew rope bind rib to rib. Between the ribs "
              "the wall is " + HIDE + ", in overlapping rows, above a low dry-stone wall of red desert rock. The doorway is tall and black inside, framed by two "
              "huge leaning tusks, and across it hangs a leather thong with eight curved yellowed fangs. At each side of the door hangs a blood-red hide banner "
              "with " + MARK + ". A few long grey feathers with pale blue beads hang from the lashings."),
    "totem": ("tot2", "portrait", 8814, "carved wood",
              "One single huge orc totem pole, alone, seen whole from a low camera: one massive old swamp trunk, deeply carved by hand into three stacked animals "
              "and rubbed with flaking pigment, long cracks and tool marks in the wood. " + GARGANTUA + " In the middle: " + RUNNER + " At the top: " + BIRD +
              " Bands of red hide studded with bone separate the animals. Red desert stones are wedged around its foot."),
}
key, profile, seed, stuff, text = WHAT[sys.argv[1]]
root = Path(__file__).resolve().parents[3]
name = f"init-{sys.argv[1]}-1.png"
Image.open(sys.argv[2]).convert("RGB").save(root / "examples/tarkor/entrega/referencias" / name)
order = {"profile": profile, "prompt": LIGHT.format(stuff=stuff) + text + END, "params": {"steps": 12}, "key": f"video/{key}", "seed": seed, "count": 1,
         "initImage": f"entrega/referencias/{name}", "strength": {"totem": .42}.get(sys.argv[1], .60)}
(Path.home() / f".cache/gvt/gorhorn2/{key}.json").write_text(json.dumps(order))
print(key, len(order["prompt"]))
