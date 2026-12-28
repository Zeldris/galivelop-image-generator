# P-p54apg: mano y pie movidos con la propia 3 (como el pelo): dos pasos cada uno; fuera de la zona, pixeles identicos.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); S=D+'pendiente/manopie/'; os.makedirs(S,exist_ok=True)
a=np.asarray(Image.open(D+'tarkor-3-gorhorn-hoy.png').convert('RGB')).astype(np.float32)
H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); k=W/2548
def mascara(P,crece,dif):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in P],fill=255)
    return np.asarray(m.filter(ImageFilter.MaxFilter(crece)).filter(ImageFilter.GaussianBlur(dif))).astype(np.float32)/255
def muestra(x,y):
    x=np.clip(x,0,W-1); y=np.clip(y,0,H-1); xa=x.astype(int); ya=y.astype(int); xb=np.minimum(xa+1,W-1); yb=np.minimum(ya+1,H-1); fx=(x-xa)[...,None]; fy=(y-ya)[...,None]
    return a[ya,xa]*(1-fx)*(1-fy)+a[ya,xb]*fx*(1-fy)+a[yb,xa]*(1-fx)*fy+a[yb,xb]*fx*fy
# mano: los dedos se recogen desde los nudillos (la punta sube y va hacia la palma)
DEDOS=[(1548,850),(1600,832),(1700,835),(1765,858),(1750,910),(1705,962),(1640,968),(1590,960),(1545,915)]
def mano(t):
    m=mascara(DEDOS,21,6); s=np.clip((Y-848*k)/(105*k),0,1)**1.3*np.clip((1075*k-Y)/(115*k),0,1)
    return muestra(X-m*s*7*t, Y+m*s*26*t)
# pie: la punta gira hacia arriba sobre el talon
PIE=[(785,1456),(795,1420),(850,1385),(915,1345),(960,1330),(1040,1340),(1100,1380),(1105,1425),(1010,1440),(940,1456)]
def pie(t):
    m=mascara(PIE,41,14); cx,cy=1095*k,1400*k; w=np.clip((cx-X)/(290*k),0,1)
    ang=np.radians(4.0*t)*m*np.clip(w*2.2,0,1); dx,dy=X-cx,Y-cy
    sx,sy=cx+dx*np.cos(ang)+dy*np.sin(ang), cy-dx*np.sin(ang)+dy*np.cos(ang)
    # bajo la punta levantada no hay imagen: arena de al lado, en sombra
    fuera=np.clip(sy-(H-10),0,10)[...,None]/10*(ang>1e-4)[...,None]; arena=muestra(X-250*k,Y-40)*.68
    return muestra(sx,sy)*(1-fuera)+arena*fuera
hoja=[]
for n,f,C in(('mano',mano,(1500,780,1810,1000)),('pie',pie,(760,1236,1140,1456))):
    fila=[a]
    for i,t in((1,.5),(2,1.)):
        r=np.rint(f(t)).astype(np.uint8); Image.fromarray(r).save(S+f'{n}-{i}.png'); fila.append(r)
        d=np.abs(r.astype(float)-a).max(2); ys,xs=np.nonzero(d); print(n,i,'cambia en',xs.min(),ys.min(),xs.max(),ys.max())
    box=tuple(int(v*k) for v in C); hoja.append([Image.fromarray(np.asarray(x).astype(np.uint8)).crop(box).resize((448,int(448*(C[3]-C[1])/(C[2]-C[0]))),1) for x in fila])
h=Image.new('RGB',(1344,sum(f[0].height for f in hoja))); y=0
for f in hoja:
    for i,im in enumerate(f): h.paste(im,(448*i,y))
    y+=f[0].height
h.save(os.path.expanduser('~/.cache/gvt/gorhorn2/hoja98.png'))
