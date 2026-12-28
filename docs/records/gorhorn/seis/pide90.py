# 4 (hacha) y 5 (totem): la 4 parte del recorte de la 3 entregada; la 5, mas tosca, desde texto y sobre el recorte
import json, os
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
a.crop((1960,270,2688,686)).resize((1344,768),1).save(R+'init-90-hacha.png')
a.crop((1780,1070,2460,1459)).resize((1344,768),1).save(R+'init-90-totem.png')
BASE="Live-action film still from a dark fantasy epic, shot on 35mm film, real location, razor sharp close detail shot. "
FIN="Late afternoon in a red desert, low warm sun grazing from the left, deep readable shadows, muted earthy colours: dark umber, ochre, dried-blood red. Shallow dust, fine film grain. No people, no hands, no text."
HACHA=("Close view of the head of a huge broken orc war axe leaning against a layered red sandstone wall. One single heavy crescent blade of thick hand forged black iron on the left of the haft: the lower horn is whole and curves down, the upper horn has snapped off and is missing, leaving a jagged fracture. Chipped notches in the cutting edge; the blunt back and the flat of the blade are battered, dented and scuffed from being used as a club, ground-in red dust. Riveted iron socket, thick weathered dark oak haft wrapped in worn dark red-brown leather straps. ")
TOTEM=("A small crude totem about the height of a forearm stands on red sand against a red sandstone wall: a short round block of black bog oak, split and uneven on top, clumsily whittled from memory by someone who is not a carver, visible flat knife cuts and slips, slightly crooked. In the middle a single lopsided oval carved by hand with a rough leaf-shaped claw inside it, uneven lines. A coarse twisted rope is tied twice around it with a simple knot, one small grey feather hanging from the rope on the right. Matte dry wood, no metal, no fine relief, no paint, no glow. ")
P={'h4a-hacha':(HACHA,9001,'init-90-hacha.png',.45,12),'h4b-hacha':(HACHA,9002,'init-90-hacha.png',.58,12),
   't5a-totem':(TOTEM,9011,None,None,8),'t5b-totem':(TOTEM,9012,None,None,8),'t5c-totem':(TOTEM,9013,'init-90-totem.png',.72,12)}
for k,(t,s,i,f,p) in P.items():
    d={"profile":"panorama","prompt":BASE+t+FIN,"params":{"steps":p},"key":"video/"+k,"seed":s,"count":1}
    if i: d["initImage"]="entrega/referencias/"+i; d["strength"]=f
    json.dump(d,open(G+k+'.json','w'),indent=1)
