# P-hrfeqw: recorta una pose generada sobre llano y cielo lisos. Fondo de cada fila = mediana de los lados; la figura es lo que se aparta de el,
# mas su mancha conexa grande y los huecos rellenos. uso: recorta.py intento.png x0,y0,x1,y1 salida.png
import sys, numpy as np
from PIL import Image, ImageFilter
def recorta(ruta,caja,um=11,ch=.8):
    I=Image.open(ruta).convert('RGB'); a=np.asarray(I,np.float32); H,W,_=a.shape; x0,y0,x1,y1=caja
    g=np.asarray(I.filter(ImageFilter.GaussianBlur(1.2)),np.float32)
    lados=np.concatenate([a[:,max(0,x0-160):x0],a[:,x1:x1+160]],1); fo=np.median(lados,1); k=np.ones(5)/5
    fo=np.stack([np.convolve(np.pad(fo[:,i],2,mode='edge'),k,'valid') for i in range(3)],-1); sd=lados.std(1).mean(-1)
    d=np.abs(g-fo[:,None]).max(-1); n=np.clip((d-sd[:,None]*1.6)/um,0,1); z=np.zeros((H,W),np.float32); z[y0:y1,x0:x1]=n[y0:y1,x0:x1]
    duro=z>.5
    def crece(sem,lim):   # relleno por barridos hasta que no cambia
        while True:
            n0=sem.sum()
            for _ in range(12):
                s=sem.copy(); s[1:]|=sem[:-1]; s[:-1]|=sem[1:]; s[:,1:]|=sem[:,:-1]; s[:,:-1]|=sem[:,1:]; sem=s&lim
            if sem.sum()==n0: return sem
    c=np.zeros_like(duro); cx,cy=(x0+x1)//2,(y0+y1)//2; c[cy-20:cy+20,cx-20:cx+20]=True; fig=crece(c&duro,duro)
    b=np.zeros_like(duro); b[0]=b[-1]=True; b[:,0]=b[:,-1]=True; fuera=crece(b,~fig); lleno=~fuera
    m=Image.fromarray((lleno*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(ch))
    r=I.convert('RGBA'); r.putalpha(m); return r
if __name__=='__main__':
    recorta(sys.argv[1],tuple(map(int,sys.argv[2].split(','))) ).save(sys.argv[3])
