# une maqueta + bruma + cielo pintado: ini81-cuenca.png (sin primer termino) e ini81-todo.png
import numpy as np, os, sys
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); W,H=1344,768
f=lambda n:np.asarray(Image.open(G+n)).astype(np.float32)
cu=f('hon-cuenca.png'); fr=f('hon-frente.png'); zi=Image.open(G+'hon-fondo-z.png'); print(zi.mode,zi.size)
z=np.asarray(zi).astype(np.float32); z=z[...,0] if z.ndim==3 else z; z=z/(65535. if z.max()>255 else 255.)*6000
Y,X=np.mgrid[0:H,0:W].astype(np.float32); sx,sy=210,112
d=np.hypot(X-sx,(Y-sy)*1.25)
t=np.clip(Y/272,0,1)[...,None]
alto=np.array([112,98,104.]); bajo=np.array([222,186,132.])
sky=alto*(1-t**1.3)+bajo*t**1.3
g=np.exp(-d/330)[...,None]; sky=sky*(1-g*.85)+np.array([250,222,168.])*g*.85
disco=np.clip((25-d)/3,0,1)[...,None]; sky=sky*(1-disco)+np.array([255,244,214.])*disco
br=sky[262:270].mean(0)[None]*.93      # color de la bruma por columna
k=(1-np.exp(-np.clip(z-250,0,None)/2600))[...,None]*.95
rgb=cu[...,:3]*1.15; a=cu[...,3:]/255
b=(rgb*(1-k)+br*k)*a+sky*(1-a)
Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save(G+'ini81-cuenca.png')
af=fr[...,3:]/255; b2=b*(1-af)+fr[...,:3]*1.1*af
Image.fromarray(np.clip(b2,0,255).astype(np.uint8)).save(G+'ini81-todo.png')
