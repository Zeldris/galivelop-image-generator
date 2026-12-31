# medidas.py [salida.png] [pose…] : mide el cuerpo en cada pose de la serie, sin la escala de la camara, contra la primera.
# Un hueso no cambia de largo: si algo se sale de la tolerancia, sale con error y la serie no se ensena. Con salida.png dibuja las marcas.
import json,os,sys
import numpy as np
from PIL import Image,ImageDraw
P=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); TOL=.05; TOLG=.12
arg=sys.argv[1:]; sal=arg.pop(0) if arg and arg[0].endswith('.png') else None; N=arg or ['paso-1','paso-2','cayendo-1','cayendo-2','de-rodillas','alzando','grito']
D={n:json.load(open(P+n+'.marcas.json')) for n in N}; dist=lambda a,b:float(np.hypot(a[0]-b[0],a[1]-b[1]))
def med(m,l):
    h,c,f=m['brazos'][l]['puntos']; s=m['escala']; g=m['brazos'][l]['grueso']; return dict(hombro_codo=dist(h,c)/s,codo_mano=dist(c,f)/s,ancho_brazo=g[0],ancho_antebrazo=g[1])
ref=med(D[N[0]],'izq'); mal=0; print('%-12s %-4s'%('pose','lado'),*('%16s'%k for k in ref))
for n in N:
    for l in ('izq','der'):
        v=med(D[n],l); t=[]
        for k in ref:
            r=v[k]/ref[k]-1; f=abs(r)>(TOLG if 'ancho' in k else TOL); mal+=f; t.append('%16s'%('%.0f (%+.0f%%)%s'%(v[k],r*100,' MAL' if f else '')))
        print('%-12s %-4s'%(n,l),*t)
if sal:
    F=Image.open(P+'fondo-10.png').convert('RGBA'); g=Image.new('RGB',(336*len(N),420))
    for i,n in enumerate(N):
        f=F.copy(); f.alpha_composite(Image.open(P+n+'.png').convert('RGBA')); b=(1510,660,2030,1310); q=f.convert('RGB').crop(b).resize((336,420),1).point(lambda v:min(255,int((v/255)**.62*310))); d=ImageDraw.Draw(q)
        for l in ('izq','der'):
            t=[((x-b[0])*336/520,(y-b[1])*420/650) for x,y in D[n]['brazos'][l]['puntos']]; d.line(t,fill=(255,230,0),width=2)
            for x,y in t: d.ellipse((x-3,y-3,x+3,y+3),fill=(0,255,255))
        d.text((4,4),n,fill=(255,255,0)); g.paste(q,(i*336,0))
    g.save(sal)
print('FUERA DE MEDIDA: %d'%mal if mal else 'todo en su medida'); sys.exit(1 if mal else 0)
