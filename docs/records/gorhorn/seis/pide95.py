# P-p54apg, lo tapado de las capas: maqueta de la pared sin Gorhorn y del desierto sin la roca, para img2img
import json, os, numpy as np
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
W,H=a.size; f=np.asarray(a).astype(np.float32); k=W/2548
def img(x): return Image.fromarray(np.clip(x,0,255).astype(np.uint8))
def m(n,crece): return np.asarray(Image.open(G+f'masc95-{n}.png').filter(ImageFilter.MaxFilter(crece))).astype(np.float32)/255
def estira(c,d):   # caja de origen (vista) estirada sobre la de destino, sin repetir
    t=tex
    x0,y0,x1,y1=[int(v*k) for v in d]; x1=min(x1,W); y1=min(y1,H)
    t[y0:y1,x0:x1]=np.asarray(a.crop(tuple(int(v*k) for v in c)).resize((x1-x0,y1-y0),3))
# pared: hueco donde estaba Gorhorn, relleno con roca y arena de la derecha
orco=m('orco',25); roca=m('roca',1)
tex=f.copy(); fnd=f.copy(); estira((1862,0,2040,1000),(700,0,1900,1300)); estira((2200,1390,2520,1456),(700,1300,1900,1456))
pared=np.where(((orco>.02)&(roca>.5))[...,None],tex,f)
img(pared).resize((1344,768),1).save(R+'init-95-pared.png')
# desierto: la franja libre de la izquierda, en espejo, donde estan la roca y Gorhorn
tapa=np.maximum(m('roca',31),m('orco',31)*(np.arange(W)[None,:]>400*k))
x0,x1=int(540*k),W; fnd[:,x0:x1]=np.asarray(a.crop((int(420*k),0,int(540*k),H)).resize((x1-x0,H),3)); fondo=np.where((tapa>.02)[...,None],fnd,f)
img(fondo).resize((1344,768),1).save(R+'init-95-fondo.png')
FIN=" Live-action film still, 35mm, warm low evening sun from the left, natural film grain. No people, no creatures, no text."
P={'pared':("A tall red sandstone cliff wall in shade, cracked layered rock, a low flat rock ledge to sit on at its foot, red sand on the ground, empty. A broken axe and a small carved wooden post stand at the right.",'pared',9501,.6),
   'fondo':("Wide empty red desert at sunset, pale hazy golden sky, low distant mesas on a flat horizon, rippled sand and a few stones in the foreground.",'fondo',9502,.68)}
for n,(t,i,s,fz) in P.items():
    json.dump({"profile":"panorama","prompt":t+FIN,"params":{"steps":12},"key":"video/"+n+"95","seed":s,"count":1,"initImage":f"entrega/referencias/init-95-{i}.png","strength":fz},open(G+n+'95.json','w'),indent=1)
h=Image.new('RGB',(1344,768*2)); h.paste(Image.open(R+'init-95-pared.png'),(0,0)); h.paste(Image.open(R+'init-95-fondo.png'),(0,768)); h.resize((672,768),1).save(G+'hoja96.png')
