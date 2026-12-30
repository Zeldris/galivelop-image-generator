# P-hrfeqw: fondo, tercera vuelta. El poblado Maktor arde LEJOS y solo tiene que reconocerse; el detalle, cerca de Gorhorn.
# Aun hay pasto y vida: la dan los orcos; se pierde cuando la tribu desaparece. Modelo de lejania: campamento Serhu de la enciclopedia.
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, razor sharp, richly detailed textures. 35mm lens, wide shot from a low hill, warm low sunset light raking from the side, golden dusk sky. "
"Foreground and middle ground, highly detailed: red earth plain still alive, tufts of tall golden dry grass, thorny shrubs, red rocks and pebbles, an open patch of bare red soil in the lower centre. "
"Far away in the distance, a large orc clan village is burning: a long circular palisade of sharpened wooden stakes, many low domed and conical huts of hides and curved bones, several of them in flames, thick columns of black smoke rising and merging into a big cloud, orange glow. The village is small in frame because of distance but clearly readable. "
"Behind it, tall red sandstone mesas. No people, no animals, no text, no modern structures.")
for nom,s in(('mak3-a',9951),('mak3-b',9952)):
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+nom,"seed":s,"count":1},open(G+nom+'.json','w'),indent=1)
