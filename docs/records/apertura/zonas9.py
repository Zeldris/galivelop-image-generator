# P-hrfeqw: tres pasadas de cerca, a tamaño real, sobre el montaje m9.png (fondo9.py); img2img a 0,35 para nitidez y unión.
import os, json
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'; a=Image.open(G+'m9.png').convert('RGB')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, sharp focus. Night falling, dim soft blue-grey light. A plain of dry pasture: long dry yellow-grey grass in tufts, every blade thin and natural, that ends at a clearing of bare red-brown earth with dust and a few small stones in the foreground. "
"Far behind the grass, small in the distance, an orc clan village of low round huts with mud and stone walls and wide sagging roofs of dark hides; {f} Thin dull grey smoke and haze between the huts. Muted colours: dark umber, dried-blood red, cold blue-grey. Soft low contrast shadows. No people, no text.")
Z={'zi9':(0,9101,"a few roofs burn with small flames."),'zd9':(1344,9102,"a few roofs burn with small flames."),'zc9':(672,9103,"one roof in the middle burns with a larger fire under a column of dark smoke.")}
for k,(x,s,f) in Z.items():
    a.crop((x,720,x+1344,1488)).save(R+f'init-ap-{k}.png')
    json.dump({"profile":"panorama","prompt":P.replace('{f}',f),"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1,"initImage":f"entrega/referencias/init-ap-{k}.png","strength":.35},open(G+k+'.json','w'),indent=1); print(k)
