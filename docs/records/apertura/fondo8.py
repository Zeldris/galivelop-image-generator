# P-hrfeqw: fondo por la receta de tarkor-3 (docs/metodo-notas-imagenes.md): la base es la plancha aprobada y cada
# elemento sale solo de texto, sin boceto FLUX (fx6-b tenía ruido 2,15 y fz7 heredó 1,87; las aprobadas, 0,31-0,41).
# Piezas: el poblado de lejos (pob8) y el pasto cercano (pas8). Después se montan en la plancha y se funden por zonas.
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
CINE="Live-action film still from a dark fantasy epic, shot on 35mm film, real location, practical film set. "
LUZ=" Night falling, cold blue-grey sky, dim soft light, haze that swallows the distance. Muted colours: dark umber, dried-blood red, cold blue-grey, one warm accent of orange. Soft low contrast shadows that stay readable, dust in the air, fine film grain. No people, no text."
P={
 'pob8':(8301,CINE+"200mm long lens, seen from a kilometre away across an empty plain, slightly from above. A very large orc clan settlement spreads over the whole width of the frame: dozens of low round huts of different sizes, scattered in loose clusters one behind another, thick walls of mud and rough stone, wide low sagging roofs of dark hides. Part of it burns: a few separate fires among the huts, some roofs fallen in, slow dark smoke rising from them and joining in one leaning column. The nearest huts are dark shapes, the farthest almost lost in smoke and haze. Bare red earth in front, empty sky above."+LUZ),
 # pob8 (#2402): materia buena, pero unas 14 chozas; pob8b va detrás, más lejos y más denso
 'pob8b':(8303,CINE+"300mm long lens, seen from two kilometres away across an empty plain, from a low rise. The far side of a huge orc clan settlement: more than a hundred small low round huts crowded together, roof behind roof, thick mud and stone walls, wide low sagging roofs of dark hides, all of them small in the frame and none close to the camera. They fill a long band across the whole width of the frame and climb a gentle slope. In the middle of the band several roofs burn together in one glow, and one broad column of dark smoke leans to the left. Thick smoke and haze between the rows of huts. Bare red earth in front, empty sky above."+LUZ),
 'pas8':(8302,CINE+"50mm lens, wide shot from standing height. The edge of a dry pasture: a wide clearing of bare red earth, soft dust and a few small stones in the middle, and around it low tufts of long dry yellow-grey grass that grow denser toward the distance until they become a single dull ochre plain. A flat empty horizon, nothing on it."+LUZ),
 # pas8 (#2403): buena hierba, pero una bola naranja (LUZ pedía un acento naranja sin fuego) y ruido 0,93; pas8b, sin acento ni grano
 'pas8b':(8304,CINE+"50mm lens, wide shot from standing height. The edge of a dry pasture: a wide clearing of bare pale red-brown earth, soft dust and a few small stones in the middle, and around it low tufts of long dry yellow-grey grass that grow denser toward the distance until they become a single dull ochre plain. A flat empty horizon, nothing on it."+LUZ.replace(", one warm accent of orange","").replace(", dust in the air, fine film grain",", clean smooth sky")),
}
for k,(s,p) in P.items():
    json.dump({"profile":"panorama","prompt":p,"params":{"steps":8},"key":"video/"+k,"seed":s,"count":1},open(G+k+'.json','w'),indent=1); print(k)
