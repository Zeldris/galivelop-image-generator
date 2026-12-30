# compara.py REFERENCIA CANDIDATA... --out hoja.png [--zona x,y ...]: ruido y tamaño contra la referencia, y hoja al 100 %.
# Método: docs/metodo-notas-imagenes.md. Con ~/.cache/gvig-taller/venv/bin/python (numpy y Pillow). Sale con 1 si algo no pasa.
import argparse, numpy as np
from PIL import Image, ImageFilter
LADO=2688; TOPE=0.60   # aprobadas de Tarkor 0,31-0,41; bocetos FLUX 1,64-2,15; fondo-7 1,87 (2026-12-30)
def abre(p):
    i=Image.open(p).convert('RGB'); w=i.width
    return w,(i if w==LADO else i.resize((LADO,round(LADO*i.height/w)),Image.LANCZOS))
def ruido(i):
    g=i.convert('RGB'); d=(np.asarray(g,np.float32)-np.asarray(g.filter(ImageFilter.GaussianBlur(3)),np.float32))@np.array([.299,.587,.114],np.float32)
    n=64; H,W=d.shape[0]//n*n,d.shape[1]//n*n; s=np.sort(d[:H,:W].reshape(H//n,n,W//n,n).std((1,3)).ravel())
    return float(s[:max(1,len(s)//10)].mean())
def zonas(i):   # la más lisa, la mediana y la de más detalle, en baldosas de 448x300
    g=np.asarray(i.convert('L').filter(ImageFilter.GaussianBlur(1)),np.float32); v=[]
    for y in range(0,i.height-299,300):
        for x in range(0,i.width-447,448):
            t=g[y:y+300,x:x+448]; v.append((float(np.abs(np.diff(t)).mean()),x,y))
    v.sort(); return [v[0][1:],v[len(v)//2][1:],v[-1][1:]]
a=argparse.ArgumentParser(); a.add_argument('imagenes',nargs='+'); a.add_argument('--out',required=True); a.add_argument('--zona',action='append',default=[])
o=a.parse_args(); mal=0; h=Image.new('RGB',(448*4+12,304*len(o.imagenes)))
for k,p in enumerate(o.imagenes):
    w,i=abre(p); r=ruido(i); f=[]
    if r>TOPE: f.append(f'ruido {r:.2f} > {TOPE}')
    if w<LADO: f.append(f'ancho {w} < {LADO}')
    mal|=bool(f) and k>0; print(f"{'REF ' if k==0 else ''}{p.split('/')[-1]}: ruido {r:.2f}, ancho {w}: {'; '.join(f) or 'pasa'}")
    m=i.resize((448,256),Image.LANCZOS); h.paste(m,(0,304*k))
    z=[tuple(map(int,q.split(','))) for q in o.zona][:3] if o.zona and k>0 else zonas(i)
    for j,(x,y) in enumerate(z): h.paste(i.crop((x,y,x+448,y+300)),(452*(j+1),304*k))
h.save(o.out); raise SystemExit(mal)
