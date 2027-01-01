"""P-ehs9ay («Grito mi nombre»): escribe los pedidos de la muestra en ~/.cache/gvt/gorhorn2/. Uso: pedidos.py
El Aullador se describe rasgo a rasgo desde su banner del juego (fauna/aullador-rojo-macho-banner.png), sin usarlo como entrada."""
import json
from pathlib import Path
FILM = ("Live-action film still from a dark fantasy epic, shot on 35mm film, real creature effects, natural textures, high contrast, fine film grain. ")
BEAST = ("one single lean predator with the head of a large red fox: narrow black-nosed muzzle, very big tall pointed ears with black backs, burning amber eyes, "
         "coarse rusty red fur, paler on the throat and belly, and two very long thin curved ivory fangs hanging from the upper jaw like a sabre-toothed cat. "
         "A ridge of overlapping black horn plates runs from the top of the head along the whole back to the tip of the tail, each plate with a dark red spike. "
         "Its body is extremely long and low like a weasel, with short strong legs, grey toes and black claws, and a very long thick tail")
P = {
 "aus1": (9101, FILM + "Low camera, 35mm lens, frozen instant. In mid-air, leaping straight at the camera: " + BEAST + ". The head is large and close, a little left of "
   "centre, mouth wide open in a howl with the tongue and teeth visible, ears pulled back; both front legs reach forward towards the camera with the toes spread; "
   "the very long body curves up and away behind the head to the upper right, the hind legs stretched out behind, the tail trailing far behind. The whole animal is "
   "inside the picture, all four paws in the air. Strong low backlight from behind: a thin bright orange-red rim along the fur, the ears and the spikes, the front "
   "in deep dark red shadow, the eyes glowing. Behind it only plain smooth dark red dust haze, empty, soft, no ground, no other animals, no people, no text."),
 "tor1": (9102, FILM + "Wide landscape, low camera, 35mm lens. A flat red desert of cracked earth in the middle of a violent red sandstorm, almost dark. Towering walls "
   "of dark red dust fill the sky from edge to edge, torn by the wind from right to left; long streaks of sand race low over the ground; a few dry grass tufts bent "
   "flat by the wind and some low stones in the foreground, in deep shadow. Far away, low on the horizon in the centre, one narrow clearing in the storm lets "
   "through a dim ember-red light, the only light of the picture, catching the edges of the dust and the ripples of sand. The middle of the picture is open and "
   "empty. Muted dark blood red, umber and black. No animals, no people, no buildings, no lightning, no fire, no sun disc, no text."),
}
for k, (s, t) in P.items():
    o = {"profile": "panorama", "prompt": t, "params": {"steps": 12}, "key": f"video/{k}", "seed": s, "count": 1}
    (Path.home() / f".cache/gvt/gorhorn2/{k}.json").write_text(json.dumps(o, ensure_ascii=False))
    print(k, len(t))
