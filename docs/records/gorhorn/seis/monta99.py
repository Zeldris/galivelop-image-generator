# P-p54apg: las tres capas de la 3; de los rellenos (#2345, #2347) solo entra lo que estaba tapado, con el color igualado.
import os, glob, numpy as np
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/')
A=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/'); S=D+'pendiente/capas3/'; os.makedirs(S,exist_ok=True)
a=np.asarray(Image.open(D+'tarkor-3-gorhorn-hoy.png').convert('RGB')).astype(np.float32); H,W=a.shape[:2]
def img(x): return Image.fromarray(np.clip(np.rint(x),0,255).astype(np.uint8))
def gen(n): return np.asarray(Image.open(glob.glob(A+n+'/@panorama/attempts/q*.raw.png')[0]).convert('RGB').resize((W,H),1)).astype(np.float32)
def m(n,crece=1,dif=0): return np.asarray(Image.open(G+f'masc95-{n}.png').filter(ImageFilter.MaxFilter(crece)).filter(ImageFilter.GaussianBlur(dif))).astype(np.float32)/255
def borroso(x,r): return np.asarray(img(x).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
def caja(x,r):   # media de caja en coma flotante, tres pasadas (sin escalones de 8 bits)
    for _ in range(3):
        for eje in (0,1):
            p=[(0,0)]*x.ndim; p[eje]=(r+1,r); c=np.cumsum(np.pad(x,p,mode='edge'),axis=eje,dtype=np.float64)
            x=(np.take(c,range(2*r+1,c.shape[eje]),axis=eje)-np.take(c,range(c.shape[eje]-2*r-1),axis=eje))/(2*r+1)
    return x.astype(np.float32)
def iguala(g,hueco,r):   # lleva el color del relleno al del original junto al hueco
    s=(~hueco).astype(np.float32)[...,None]; d=caja(s,r); dif=caja((a-g)*s,r)/np.maximum(d,1e-6)
    peso=np.clip(d*8,0,1); media=(a-g)[~hueco].mean(0)
    return np.clip(g+dif*peso+media*(1-peso),0,255)
orco,roca=m('orco'),m('roca')
# pared: el hueco de Gorhorn
h1=(m('orco',25)>.02)&(roca>.02); al1=np.clip(m('orco',17,5),0,1)[...,None]
pared=a*(1-al1)+iguala(gen('pared95'),m('orco',41)>.02,90)*al1
# fondo: lo tapado por la roca y por Gorhorn; y por Gorhorn
tapa=np.maximum(m('roca',41),m('orco',41)*(np.arange(W)[None,:]>0.16*W))
f=gen('fondo95')
al2=np.clip(borroso(tapa*255,14)/255*1.6,0,1); al2=np.maximum(al2,np.maximum(m('roca',5),m('orco',5)))[...,None]
fondo=a*(1-al2)+iguala(f,tapa>.02,160)*al2
R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
if glob.glob(A+'fondo101/@panorama/attempts/q*.raw.png'):   # pasada suave que cose la junta: solo en lo tapado
    fondo=a*(1-al2)+iguala(gen('fondo101'),tapa>.02,160)*al2
else:
    img(fondo).resize((1344,768),1).save(R+'init-101-fondo.png')
img(fondo).save(S+'capa-1-fondo.png')
img(np.dstack([pared,roca*255])).save(S+'capa-2-pared.png')
img(np.dstack([a,orco*255])).save(S+'capa-3-gorhorn.png')
c=Image.open(S+'capa-1-fondo.png').convert('RGBA')
for n in ('2-pared','3-gorhorn'): c.alpha_composite(Image.open(S+f'capa-{n}.png'))
d=np.abs(np.asarray(c.convert('RGB')).astype(np.float32)-a).mean(2); print('dif media %.2f, pixeles >20: %.2f%%'%(d.mean(),(d>20).mean()*100))
# hoja: fondo, pared (verde = transparente), Gorhorn, apiladas con la pared y la figura desplazadas
def verde(p): t=Image.new('RGBA',(W,H),(0,255,0,255)); t.alpha_composite(Image.open(p).convert('RGBA')); return t.convert('RGB')
par=Image.open(S+'capa-1-fondo.png').convert('RGBA')
for n,x in (('2-pared',60),('3-gorhorn',130)):
    q=Image.new('RGBA',(W,H)); q.paste(Image.open(S+f'capa-{n}.png'),(x,0)); par.alpha_composite(q)
hoja=Image.new('RGB',(1344,768))
for i,im in enumerate((img(fondo),verde(S+'capa-2-pared.png'),verde(S+'capa-3-gorhorn.png'),par.convert('RGB'))): hoja.paste(im.resize((672,384),1),(672*(i%2),384*(i//2)))
hoja.save(G+'hoja100.png')
