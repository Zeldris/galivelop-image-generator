import json
BASE="Live-action film still from a dark fantasy epic, shot on 35mm film, real location, practical creature make-up. "
NINO=("a ten-year-old orc boy, small and stocky, seen strictly from behind, his face not visible: long tangled black hair down to his shoulder blades with two thin braids and small bone beads, "
 "long narrow pointed ears sticking out on both sides of the hair and lying slightly back, reddish-brown skin caked in dried clay, a worn sleeveless hide tunic with a ragged fur collar tied with a cord belt, shins wrapped in cloth strips, bare dusty feet. He stands completely still, arms hanging, shoulders a little dropped. ")
FUEGO="Far away on the horizon a single large fire burns, a low orange glow at the foot of a tall slanting column of dark smoke, a few tiny black tent poles in front of it. "
FIN="Between him and the fire, nothing: a vast empty plain of red sand with wind ripples and one line of small footprints ending at his feet. Quiet, lonely, restrained. Muted colours: dark umber, dried-blood red, cold blue-grey sky, one warm spot of orange. Soft low contrast shadows that stay readable, dust in the air, fine film grain. No other people, no text."
V={
 'a':(8101,"40mm lens, wide shot, camera at the height of the boy's back. Last light after sunset, cold blue-grey dusk, a faint pale band over the horizon. In the lower centre-right of the frame, small, about one quarter of the frame height: "),
 'b':(8102,"28mm lens, very wide shot, camera low near the ground. Deep dusk, heavy cold sky filling two thirds of the frame. On the right third, small, about one fifth of the frame height, on the crest of a low dune: "),
 'c':(8001,"50mm lens, wide shot from slightly above. Night falling, cold blue-grey sky with drifting smoke. On the left third, small, about one third of the frame height, a thin warm orange rim from the distant fire along the edges of his hair, ears and shoulders: "),
}
for k,(s,cam) in V.items():
    json.dump({"profile":"panorama","prompt":BASE+cam+NINO+FUEGO+FIN,"params":{"steps":8},"key":f"video/gorhorn-n1-nino-{k}","seed":s,"count":1},open(f'n1{k}.json','w'),indent=1,ensure_ascii=False)
