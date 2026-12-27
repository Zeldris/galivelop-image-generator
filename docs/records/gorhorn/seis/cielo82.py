# une maqueta + bruma + cielo pintado: ini82-cuenca.png (sin primer termino) e ini82-todo.png
import numpy as np, os, sys
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); W,H=1344,768
f=lambda n:np.asarray(Image.open(G+n)).astype(np.float32)
cu=f('h82-cuenca.png'); fr=f('h82-frente.png'); zi=Image.open(G+'h82-fondo-z.png'); print(zi.mode,zi.size)
z=np.asarray(zi).astype(np.float32); z=z[...,0] if z.ndim==3 else z; z=z/(65535. if z.max()>255 else 255.)*6000
Y,X=np.mgrid[0:H,0:W].astype(np.float32); sx,sy=210,112
d=np.hypot(X-sx,(Y-sy)*1.25)
t=np.clip(Y/272,0,1)[...,None]
alto=np.array([112,98,104.]); bajo=np.array([222,186,132.])
sky=alto*(1-t**1.3)+bajo*t**1.3
g=np.exp(-d/330)[...,None]; sky=sky*(1-g*.85)+np.array([250,222,168.])*g*.85
disco=(1/(1+np.exp(np.clip((d-24)/7,-50,50))))[...,None]*.7; sky=sky*(1-disco)+np.array([255,240,204.])*disco   # sol velado, sin borde
br=sky[262:270].mean(0)[None]*.93      # color de la bruma por columna
k=(1-np.exp(-np.clip(z-250,0,None)/2600))[...,None]*.95
rgb=cu[...,:3]*1.15; a=cu[...,3:]/255
b=(rgb*(1-k)+br*k)*a+sky*(1-a)
Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save(G+'ini82-cuenca.png')
af=fr[...,3:]/255; b2=b*(1-af)+fr[...,:3]*1.1*af
Image.fromarray(np.clip(b2,0,255).astype(np.uint8)).save(G+'ini82-todo.png')
# chorretones de luz de la pared del fondo a la derecha: fuera (parecerian una cascada)
for n in ('ini82-cuenca.png','ini82-todo.png'):
    im=Image.open(G+n).convert('RGB'); a=np.asarray(im).astype(np.float32); caja=(780,322,1092,470); x0,y0,x1,y1=caja
    med=np.asarray(im.filter(ImageFilter.MedianFilter(41))).astype(np.float32); l=a.mean(-1); m=np.zeros(l.shape,np.float32); m[y0:y1,x0:x1]=(l[y0:y1,x0:x1]>118)*(a[y0:y1,x0:x1,0]>175)
    tierra=(Y>np.interp(X[0],[780,900,1000,1092],[340,346,356,364])).astype(np.float32); m*=tierra; print(n,int(m.sum()))
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
    Image.fromarray(np.clip(a*(1-m)+med*m,0,255).astype(np.uint8)).save(G+n)
# el arranque del camino, borrado con los chorretones: se traza otra vez hasta el borde
from PIL import ImageDraw
for n in ('ini82-cuenca.png','ini82-todo.png'):
    im=Image.open(G+n).convert('RGB'); m=Image.new('L',(W*4,H*4)); ImageDraw.Draw(m).line([(4*x,4*y) for x,y in ((828,362),(880,365),(940,366),(990,364),(1030,360),(1062,355))],fill=235,width=13,joint='curve')
    im.paste((178,128,92),(0,0),m.resize((W,H),Image.LANCZOS)); im.save(G+n)
