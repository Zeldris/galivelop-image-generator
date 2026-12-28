# P-p54apg: primeros planos de la cara y de la mano, sobre recortes ampliados de la 3 (mismo Gorhorn, luz y pose)
import json, os
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
a.crop((960,90,1800,570)).resize((1344,768),1).save(R+'init-102-cara.png')
a.crop((1500,720,2004,1008)).resize((1344,768),1).save(R+'init-102-mano.png')
FIN=" Live-action film still from a dark fantasy epic, 35mm, sharp focus, shallow depth of field, warm low evening sun from behind on the left, practical creature make-up. Fine film grain. No text."
CARA="Close-up of the face of a young orc warrior in three-quarter profile looking left, calm, heavy brow, long high-bridged nose, two short ivory tusks from the lower jaw, the nearer tip capped with pale-blue ice, short black beard, long pointed ear, long black hair with grey strands and thin braids, reddish-brown skin with pores, sweat and dried clay, red rock wall behind."
MANO="Close-up of a big orc hand resting relaxed on a bent knee, thick fingers hanging loosely, reddish-brown skin caked in cracked dried grey clay, dirt under the nails, old scars, red rock behind."
for n,t,i,s,f in(('cara-a',CARA,'cara',9601,.42),('cara-b',CARA,'cara',9602,.55),('manop-a',MANO,'mano',9611,.42),('manop-b',MANO,'mano',9612,.55)):
    json.dump({"profile":"panorama","prompt":t+FIN,"params":{"steps":12},"key":"video/"+n,"seed":s,"count":1,"initImage":f"entrega/referencias/init-102-{i}.png","strength":f},open(G+n+'.json','w'),indent=1)
