# P-hrfeqw: fondo, intento 2 de la escalera (fondo-4 = 6,5/10): cupulas de hueso, sin tipis, huellas del cuidado orco
import os, json
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
d=json.load(open(G+'mak3-a.json'))
p=d['prompt'].replace("many low domed and conical huts of hides and curved bones","many large low round dome huts, wide flat domes built of curved animal tusks and ribs covered with patched dark red-brown hides")
p+=" Beside the village a small waterhole with green reeds and low wooden animal pens, the tended land of the clan. No tipis, no pointed cone tents, no white arches."
d.update(prompt=p,key='video/mak4-a',seed=9961)
json.dump(d,open(G+'mak4-a.json','w'),indent=1)
