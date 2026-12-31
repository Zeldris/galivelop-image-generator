# cabeza.py [nariz] : pone en grito.png (montada con muneco.py) la cabeza echada atras de #2427 (cabz3), solo coronilla y frente;
# el pelo largo, las cuentas y las orejas siguen siendo los de la figura aprobada. Ejecutar siempre despues de `muneco.py grito`.
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); Q=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/cabz3/@panorama/attempts/q2427.raw.png')
B=ImageFilter.GaussianBlur; f32=lambda i:np.asarray(i).astype(np.float32); E=1344/504*1344/644; OX=1440+420*644/1344; OY=664+230*644/1344   # recorte de #2427 -> lienzo
I=Image.open(Q).convert('RGB'); c=f32(I); yy,xx=np.mgrid[:768,:1344].astype(np.float32); g=Image.open(P+'grito.png').convert('RGBA'); G=f32(g)
def poli(*p,b=2):
    m=Image.new('L',I.size,0); ImageDraw.Draw(m).polygon(p,fill=255); return f32(m.filter(B(b)))/255
lado=lambda m,x0,x1:c[60:170,x0:x1].mean((0,1)); t=((xx-300)/760).clip(0,1)[...,None]; fondo=lado(c,250,400)*(1-t)+lado(c,960,1100)*t
d=np.abs(f32(I.filter(B(1)))-fondo).sum(-1); a=np.clip((d-20)/62,0,1); a=np.minimum(a,f32(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(B(1.5)))/255*1.1).clip(0,1)
arriba=0 if 'nariz' in sys.argv else 1; ceja=np.where(np.abs(xx-690)<95,226+((xx-690)/95)**2*3,0)
z=poli((430,170),(930,170),(950,400),(925,430),(925,500),(455,500),(455,430),(430,400)); z=z*np.clip((yy-ceja)/5,0,1) if arriba else z
n=np.interp(np.arange(1344),np.arange(0,1350,14),np.random.default_rng(4).uniform(-26,26,97)); fin=492-((np.arange(1344)-690)/235.)**2*62+n; z=z*np.clip((fin[None]-yy)/44+.5,0,1); c=np.clip((c-fondo*(1-a[...,None]))/np.maximum(a,.25)[...,None],0,255); a=a*z   # sin el gris del fondo liso en los bordes
piel=np.clip((c[...,0]-c[...,2]-14)/16,0,1)*np.clip((330-yy)/40,0,1); piel=f32(Image.fromarray((piel*255).astype(np.uint8)).filter(B(3)))/255
def caja(x0,y0,x1,y1): return G[int(OY+y0/E):int(OY+y1/E),int(OX+x0/E):int(OX+x1/E)]
pv=caja(560,430,800,640)[...,:3].reshape(-1,3); pv=pv[pv.max(1)<90]; pn=c[380:480,500:880].reshape(-1,3); pn=pn[pn.max(1)<130]
col=(c-pn.mean(0))*min(1.0,pv.std()/pn.std()*1.15)+pv.mean(0)
br=G[int(OY-60/E):,:][...,:]; br=G[720:800,1520:1640]; br=br[(br[...,3]>250)&(br[...,0]>br[...,2]+14)][:,:3]; fr=c[(piel>.9)&(z>.9)]; sk=(c-fr.mean(0))*.45+br.mean(0)*.86; bo=np.clip((f32(Image.fromarray((np.clip((d-20)/62,0,1)*255).astype(np.uint8)).filter(B(9)))/255-.5)*2.2,0,1); sk=sk*(.62+.38*bo[...,None])
col=col*(1-piel[...,None])+sk*piel[...,None]; s=np.clip((yy-215)/70,0,1)[...,None]; col=col*(1-piel[...,None]*(1-s)*.22)
print('pelo',pv.mean(0).round(),'piel',br.mean(0).round())
# quitar la coronilla vieja y poner la nueva
Y,X=np.mgrid[:G.shape[0],:G.shape[1]]; u,v=(X-OX)*E,(Y-OY)*E; q=((u>400)&(u<965)&(v>120)&(v<412)).astype(np.float32); q=f32(Image.fromarray((q*255).astype(np.uint8)).filter(B(.8)))/255; al=G[...,3]/255*(1-q)
W,H=round(1344/E),round(768/E); r=lambda m:f32(Image.fromarray(m.astype(np.float32),'F').transform((W+1,H+1),Image.AFFINE,(1,0,0,0,1,0)) if 0 else Image.fromarray(m.astype(np.float32),'F').resize((W,H),Image.LANCZOS))
A=r(a).clip(0,1); C=np.dstack([r(col[...,k]*a) for k in range(3)]); x0,y0=round(OX),round(OY); L=G[...,:3]*al[...,None]; L[y0:y0+H,x0:x0+W]=C+L[y0:y0+H,x0:x0+W]*(1-A[...,None]); al[y0:y0+H,x0:x0+W]=A+al[y0:y0+H,x0:x0+W]*(1-A)
o=np.where(al[...,None]>.004,L/np.maximum(al,.004)[...,None],0); Image.fromarray(np.dstack([o.clip(0,255),al*255]).round().astype(np.uint8),'RGBA').save(P+('grito-nariz.png' if not arriba else 'grito.png')); print('hecho')
