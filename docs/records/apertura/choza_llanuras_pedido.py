# choza_llanuras_pedido.py <render de choza_llanuras.py>: cho6, una sola pasada sobre la maqueta del diseño aprobado
# (docs/metodo/fichas/choza-llanuras.json). El texto dice lo mismo que la ficha: seis huesos, cuatro cuerdas y diez pieles; nada suelto.
import json,sys
from pathlib import Path
from PIL import Image
G=Path.home()/'.cache/gvt/gorhorn2'; R=Path(__file__).resolve().parents[3]/'examples/tarkor/entrega/referencias'
Image.open(sys.argv[1]).convert('RGB').save(R/'init-choza-llanuras.png')
P=('Frame from the cinematic trailer of an epic fantasy video game, high-end pre-rendered CGI, heroic bulky proportions, rich real material detail, razor sharp focus, dramatic light and shadow, deep saturated colour. One single big orc hut, alone, seen from a low camera, tall, massive and solidly built. '
 'Its frame is exactly six enormous curved bones of a giant beast, planted in the ground in a circle, thick at the foot and thinner at the tip, bending inwards and meeting at the top, where their six knobbed ends stick out above a heavy lashing of blackened sinew cord. The bone is ancient ivory yellow and ochre, dry, with long cracks along the grain, chips, dark grime in the pores, polished where the cords rub, stained with red earth at the foot. '
 'Two taut braided sinew ropes run around the dome from bone to bone, wrapped and knotted on every bone, single fibres fraying at the knots. '
 'Between the bones the wall is thick old animal hide, dark blood red and umber, stiff, creased, scuffed, muddy at the bottom, made of several skins sewn together with crude cord stitches through puckered holes and stitched to the bones. Over it a second row of thinner, lighter, sun-burnt tan and rust hides overlaps like roof tiles, with ragged lower edges and a fringe of short coarse fur, sooty near the top. The front one hangs over the doorway as an awning. '
 'The doorway is a tall opening, black inside, with the two hides folded back at its sides. Big stones and packed earth wedge the foot of every bone. Bare cracked red-brown earth, dust, pebbles, a few dry grass tufts. '
 'Dusk. Warm orange firelight from outside the frame on the left rakes across bones and hides and reveals every crack, crease and stitch; cold blue rim light from the sky on the right edges; deep shadows between. Behind it only a plain dark blue-grey sky without clouds and a flat dark plain. No visible fire, no people, no loose bones, no skulls, no spikes, no wood, no other buildings, no text.')
json.dump({'profile':'panorama','prompt':P,'params':{'steps':12},'key':'video/cho6','seed':8601,'count':1,'initImage':'entrega/referencias/init-choza-llanuras.png','strength':.60},open(G/'cho6.json','w'))
