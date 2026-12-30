# P-hrfeqw: fondo, segunda vuelta: las construcciones orcas de la enciclopedia, sin torres, cerca y con detalle
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, practical film set, razor sharp, richly detailed textures. 35mm lens, wide shot, eye slightly above the ground. Last warm low light of evening raking from the side. "
"The razed camp of a large orc clan in a red rock desert, the ruins close and big, filling the middle of the frame from edge to edge: large domed orc huts built of huge curved animal bones and tusks lashed with rope and covered in patched red-brown hides, now torn open, burned and collapsed, their bare bone ribs blackened; smaller ridge tents of dark hide on crossed wooden poles, fallen; low rings of stacked red stones; cold fire pits, broken racks and clay pots; a few stumps of a sharpened log stockade; a great carved clan totem toppled on its side. Glowing embers and a few uneven drifts of smoke. "
"Behind, tall red sandstone mesas and buttes. In front, a band of smooth untouched red sand. No towers, no metal structures, no people, no bodies, no animals, no text.")
for nom,s in(('mak2-a',9941),('mak2-b',9942)):
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+nom,"seed":s,"count":1},open(G+nom+'.json','w'),indent=1)
