# P-hrfeqw: el suelo de delante de fondo-9.png, de cerca y a 0,5 (con 0,35 se quedaba blando: la base venía alisada y ampliada al doble).
import os, json
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/fondo-9.png')).convert('RGB')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, sharp focus on the ground. Night falling, dim soft blue-grey light. In the foreground, bare red-brown earth seen close: packed dry dirt with fine cracks, crumbs of soil, dust, grit and a few broken straws, every grain crisp and natural. "
"Behind it, a band of long dry yellow-grey grass in tufts, every blade thin and sharp. Far behind, small and dim, low round huts. Muted colours: dark umber, dried-blood red, cold blue-grey. Soft low contrast shadows. No people, no footprints, no text.")
for k,x,s in (('si9',0,9201),('sd9',1344,9202),('sc9',672,9203)):
    a.crop((x,768,x+1344,1536)).save(R+f'init-ap-{k}.png')
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1,"initImage":f"entrega/referencias/init-ap-{k}.png","strength":.5},open(G+k+'.json','w'),indent=1); print(k)
