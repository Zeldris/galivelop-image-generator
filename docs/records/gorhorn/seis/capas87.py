# capas de la 1 desde hon86.png y las mascaras h82: cielo (opaca), montanas, hondonada, primer plano -> capa1-*.png
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); W,H=2688,1536
f=np.asarray(Image.open(G+'hon86.png').convert('RGB')).astype(np.float32)
al=lambda n:np.asarray(Image.open(G+n).convert('RGBA').resize((W,H),3).split()[3]).astype(np.float32)/255
tierra,frente=al('h82-cuenca.png'),al('h82-frente.png')
def img(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def mx(m,n): return np.asarray(img(m*255).filter(ImageFilter.MaxFilter(n))).astype(np.float32)/255
def rellena(rgb,hueco):   # tapa el hueco con el color de alrededor, del borde hacia dentro
    k=(1-mx(hueco,9))[...,None]; out=rgb.copy(); falta=hueco>0.01
    for r in (6,16,40,100,260):
        n=np.asarray(img(rgb*k).filter(ImageFilter.GaussianBlur(r))).astype(np.float32); d=np.asarray(img(np.repeat(k,3,2)*255).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
        ok=falta&(d[...,0]>.08); out[ok]=(n/np.maximum(d,.01))[ok]; falta&=~ok
    return out
def guarda(n,rgb,a): img(np.dstack([rgb,a*255])).save(G+f'capa1-{n}.png')
borde=Image.new('L',(W,H)); P=[(0,385),(150,355),(300,345),(450,340),(600,342),(750,345),(900,345),(1000,362),(1100,355),(1344,355)]
ImageDraw.Draw(borde).polygon([(2*x,2*y) for x,y in P]+[(W,H),(0,H)],fill=255); borde=np.asarray(borde.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255
sinfr=rellena(f,mx(frente,7))
horiz=np.argmax(tierra>.5,0)   # fila donde empieza la tierra, por columna
cielo=f.copy(); libre=(1-mx(np.maximum(tierra,frente),15))
ref=np.array([ (f[max(h-40,0):max(h-20,1),x][libre[max(h-40,0):max(h-20,1),x]>.5].mean(0) if (libre[max(h-40,0):max(h-20,1),x]>.5).any() else [np.nan]*3) for x,h in enumerate(horiz)])
for c in range(3): ok=~np.isnan(ref[:,c]); ref[:,c]=np.interp(np.arange(W),np.arange(W)[ok],ref[ok,c])
ref=np.asarray(img(ref[None].repeat(3,0)).filter(ImageFilter.GaussianBlur(20)))[1].astype(np.float32)
cielo=np.where((libre>.99)[...,None],f,ref[None])
cielo=np.asarray(img(cielo)).astype(np.float32)
img(cielo).save(G+'capa1-1-cielo.png')
guarda('2-montanas',sinfr,tierra*(1-mx(borde,121)*(np.arange(H)[:,None]>2*345+60)))
guarda('3-hondonada',sinfr,tierra*borde)
guarda('4-primer-plano',f,frente)
# comprobacion: apiladas dan la imagen montada
c=Image.open(G+'capa1-1-cielo.png').convert('RGBA')
for n in ('2-montanas','3-hondonada','4-primer-plano'): c.alpha_composite(Image.open(G+f'capa1-{n}.png'))
d=np.abs(np.asarray(c.convert('RGB')).astype(np.float32)-f).mean(2); print('dif media %.2f, pixeles >20: %.3f%%'%(d.mean(),(d>20).mean()*100))
h=Image.new('RGB',(1344,1540),(0,255,0))
for k,n in enumerate(('1-cielo','2-montanas','3-hondonada','4-primer-plano')):
    i=Image.open(G+f'capa1-{n}.png').convert('RGBA').resize((672,384),1); t=Image.new('RGBA',(672,384),(0,255,0,255)); t.alpha_composite(i); h.paste(t,(672*(k%2),388*(k//2)))
h.crop((0,0,1344,772)).save(G+'hoja88.png')
