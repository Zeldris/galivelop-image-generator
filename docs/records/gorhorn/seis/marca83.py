# marca los pisos y el camino en la base (contraste local solo en la cuenca) -> ini83-todo.png ; y el pedido h2b.json, mas pegado a la maqueta
import numpy as np, os, json, re
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
c=Image.open(G+'ini82-cuenca.png').convert('RGB'); t=np.asarray(Image.open(G+'ini82-todo.png').convert('RGB')).astype(np.float32); fr=np.asarray(Image.open(G+'h82-frente.png'))[...,3:].astype(np.float32)/255
a=np.asarray(c).astype(np.float32); s=a.copy()
for r,k in ((3,.9),(14,.8)): s+=k*(a-np.asarray(c.filter(ImageFilter.GaussianBlur(r))).astype(np.float32))
Y=np.mgrid[0:768,0:1344][0].astype(np.float32); z=np.clip((Y-332)/14,0,1)[...,None]
s=a*(1-z)+s*z; o=s*(1-fr)+t*fr
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(G+'ini83-todo.png'); Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(G+'ini83-cuenca.png')
j=json.load(open(G+'h2a.json')); p=j['prompt']
x="A single pale, dusty footpath worn into the cliff starts at the far rim on the right, descends along the wall, winds around the whole hollow and comes down to the floor; it passes the mouths of the caves."
assert x in p
p=p.replace(x,"A pale dusty ledge path is cut into the face of the cliffs: a long, gently sloping line that crosses the whole far wall from the upper right down to the left, and lower down a second turn of the same path crosses the wall again and reaches the bottom on the left; cave mouths open right onto it.")
x="is completely empty and open: bare pale red cracked earth and wind ripples, nothing in the middle."
assert x in p
p=p.replace(x,"is completely empty and open: smooth bare red earth with faint wind ripples, untouched, no tracks and no paths on the floor, nothing in the middle.")
j.update(prompt=p,key='video/hondonada-h2-b',seed=8131,strength=.46,initImage='entrega/referencias/init-83-todo.png'); j['params']={'steps':12}
json.dump(j,open(G+'h2b.json','w'),indent=1)
