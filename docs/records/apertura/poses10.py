# P-hrfeqw: poses del niño solo desde texto (como la aprobada, #2312): mismo bloque de identidad y semilla; cambia la postura.
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, practical creature make-up. 50mm lens, full body shot from slightly above, the whole figure in frame, in the centre, about two thirds of the frame height. Night falling, dim soft cold blue-grey light. "
"A ten-year-old orc boy, small and stocky, seen strictly from behind, his face not visible: long tangled black hair down to his shoulder blades with two thin braids and small bone beads, long narrow pointed ears sticking out on both sides of the hair and lying slightly back, reddish-brown skin caked in dried clay, a worn sleeveless hide tunic with a ragged fur collar tied with a cord belt, shins wrapped in cloth strips, bare dusty feet. {p} "
"Around him, nothing: a vast empty plain of bare packed red-brown earth under a plain dark blue-grey sky. Quiet, lonely, restrained. Muted colours: dark umber, dried-blood red, cold blue-grey. Soft low contrast shadows. No fire, no other people, no text.")
Z={'rodT':"He has fallen to his knees on the ground, sitting back on his heels, the dusty soles of his feet towards us, back bent, shoulders dropped, both arms reaching forward and down in grief.",
 'griT':"He is on his knees on the ground, the dusty soles of his feet towards us, back arched, head thrown far back towards the sky so that his long hair hangs straight down his back, both arms tense, held low and away from the body, fists clenched, crying out in grief.",
 'cayT':"His legs are giving way: knees bent and sinking towards the ground, body dropping, back bent, arms loose and slightly away from the body, about to fall to his knees.",
 'pasT':"He is taking one slow heavy step forward, away from us: the left foot flat ahead, the right heel lifted behind, arms hanging, shoulders dropped."}
for k,p in Z.items(): json.dump({"profile":"panorama","prompt":P.replace('{p}',p),"params":{"steps":8},"key":"video/"+k,"seed":8001,"count":1},open(G+k+'.json','w'),indent=1); print(k)
