# P-p54apg: mano y pie con movimiento dibujado de verdad: recorte de la 3 e img2img; luego se devuelve solo la zona
import json, os
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
a.crop((1500,720,2004,1008)).resize((1344,768),1).save(R+'init-94-mano.png')
a.crop((760,1248,1264,1536)).resize((1344,768),1).save(R+'init-94-pie.png')
FIN=" Live-action film still, 35mm, sharp, deep warm evening shade, practical creature make-up, reddish-brown skin caked in dried clay. Fine film grain. No text."
P={'mano-a':("Close view of a big orc hand resting on a knee, fingers curled inward, half closed into a loose fist, knuckles bent.",'init-94-mano.png',9031,.55),
   'mano-b':("Close view of a big orc hand resting on a knee, fingers curled inward, half closed into a loose fist, knuckles bent.",'init-94-mano.png',9032,.68),
   'pie-a':("Close view of a bare orc foot on red rock, the front of the foot and the toes lifted off the ground, heel planted, a small dark shadow under the raised toes.",'init-94-pie.png',9041,.55),
   'pie-b':("Close view of a bare orc foot on red rock, the front of the foot and the toes lifted off the ground, heel planted, a small dark shadow under the raised toes.",'init-94-pie.png',9042,.68)}
for k,(t,i,s,f) in P.items():
    json.dump({"profile":"panorama","prompt":t+FIN,"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1,"initImage":"entrega/referencias/"+i,"strength":f},open(G+k+'.json','w'),indent=1)
