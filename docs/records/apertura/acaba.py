# acaba.py <carpeta>: las dos figuras grandes acabadas SIN otra pasada del modelo. Cada pasada sobre una pasada endurece los detalles
# (los hilos del bajo de mad1 son ramas en dep2): la base es siempre la primera imagen limpia y de las otras solo entra la zona que hace falta.
import os,sys
import numpy as np
from PIL import Image,ImageChops,ImageFilter
os.chdir(os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator'))
from depie import O,masc,pega,guia as base
L=lambda k,q:Image.open(O.replace('hoj1/@panorama',k+'/@lateral').replace('q2430.raw',q)).convert('RGB')
PX={'de-pie':1.66,'grito':1.13*704/470}   # pixeles por unidad de cuerpo (escala de camara 1)
MARCAS={'de-pie':dict(muneca=(199,752),codo=(191,612),hombro=(205,428)),'grito':dict(muneca=(62,400),codo=(142,570),hombro=(236,690))}
def oscuro(g,p,c,b): g.paste(ImageChops.multiply(g,Image.new('RGB',g.size,c)),(0,0),ImageChops.multiply(masc(g.size,lambda D:D.polygon(p,fill=255),b),g.convert('L').filter(ImageFilter.GaussianBlur(3)).point(lambda v:max(0,min(255,(88-v)*12)))))   # solo pelo, no el fondo
def depie():   # cuerpo, tunica, bajo y piernas de mad1; pelo y cuello de dep1
    g=base(); d=L('dep1','q2437')
    g.paste(d,(0,0),masc(g.size,lambda D:D.polygon([(240,100),(470,100),(520,280),(600,330),(600,480),(500,486),(440,470),(430,545),(330,545),(322,455),(200,486),(130,480),(130,330),(215,280)],fill=255),6))
    oscuro(g,[(300,128),(430,128),(452,230),(440,330),(420,500),(330,500),(300,330),(286,230)],(185,192,202),12); return g
def codo(im,W,E,F,largo):   # sube el codo E hasta que el antebrazo W-E mida `largo`; mano y hombro no se mueven; se conserva el ancho
    a=np.asarray(im).astype(np.float32); h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); W,E,F=(np.array(p,np.float32) for p in (W,E,F)); N=W+(E-W)*largo/np.hypot(*(E-W))
    def seg(a0,a1,b0,b1):
        da=a1-a0; l=np.hypot(*da); u=((X-a0[0])*da[0]+(Y-a0[1])*da[1])/l**2; v=(-(X-a0[0])*da[1]+(Y-a0[1])*da[0])/l; db=b1-b0; m=np.hypot(*db); return u,v,b0[0]+u*db[0]-v*db[1]/m,b0[1]+u*db[1]+v*db[0]/m
    s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); u1,v1,x1,y1=seg(W,N,W,E); u2,v2,x2,y2=seg(N,F,E,F)
    k=s(((u1-1)*largo+22)/44); dx=(x1-X)*(1-k)+(x2-X)*k; dy=(y1-Y)*(1-k)+(y2-Y)*k; v=np.abs(v1)*(1-k)+np.abs(v2)*k
    q=s(u1*8)*(1-s((u2-.8)/.2))*(1-s((v-45)/75)); return remap(a,X+dx*q,Y+dy*q)
def remap(a,x,y):
    h,w=a.shape[:2]   # bicubica de Catmull-Rom
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0; P=lambda f:(-.5*f**3+f**2-.5*f,1.5*f**3-2.5*f**2+1,-1.5*f**3+2*f**2+.5*f,.5*f**3-.5*f**2); o=0
    for j,wy in enumerate(P(fy)):
        for i,wx in enumerate(P(fx)): o=o+a[np.clip(y0+j-1,0,h-1),np.clip(x0+i-1,0,w-1)]*(wy*wx)[...,None]
    return Image.fromarray(np.clip(o,0,255).astype(np.uint8))
def largos(n,m): d=lambda a,b:float(np.hypot(a[0]-b[0],a[1]-b[1]))/PX[n]; return d(m['hombro'],m['codo']),d(m['codo'],m['muneca'])
def grito():
    g=L('gri2','q2438'); ante=largos('de-pie',MARCAS['de-pie'])[1]*PX['grito']; m=MARCAS['grito']; f=704
    g=codo(g,m['muneca'],m['codo'],(214,664),ante); g=codo(g.transpose(0),(704-642,400),(704-560,570),(704-492,664),ante).transpose(0)
    r=g.copy(); pega(g,r,(300,1080,350,1130),1,382,1105,[(8,8),(42,8),(42,42),(8,42)],6)   # punto rosado
    pega(g,r,(110,692,160,732),1,166,684,[(6,6),(42,6),(42,32),(6,32)],3); k=masc(g.size,lambda D:D.polygon([(236,672),(282,690),(284,750),(240,752)],fill=255),8); g.paste(ImageChops.multiply(g.convert('L').convert('RGB'),Image.new('RGB',g.size,(235,226,214))),(0,0),k)   # pincho blanco y mechon amarillo
    z=np.asarray(g).astype(np.float32); k=np.asarray(masc(g.size,lambda D:D.polygon([(236,1030),(285,1040),(312,1165),(240,1165),(222,1100)],fill=255),12)).astype(np.float32)[...,None]/255   # mancha morada a rojo
    y=z.copy(); y[...,2]-=np.clip(z[...,2]-z[...,1]*.96,0,99); y[...,0]*=1.10; return Image.fromarray(np.clip(z*(1-k)+y*k,0,255).astype(np.uint8))
if __name__=='__main__':
    for n,f in (('de-pie',depie),('grito',grito)): f().save(os.path.join(sys.argv[1],n+'-grande.png'))
    a,b=largos('de-pie',MARCAS['de-pie']); c,d=largos('grito',MARCAS['grito']); print('antes: brazo %+.0f%% antebrazo %+.0f%% entero %+.0f%%'%((c/a-1)*100,(d/b-1)*100,((c+d)/(a+b)-1)*100))
    W,E,F=(np.array(MARCAS['grito'][k]) for k in ('muneca','codo','hombro')); N=W+(E-W)*b*PX['grito']/np.hypot(*(E-W)); e,h=largos('grito',dict(muneca=W,codo=N,hombro=F)); print('despues: brazo %+.0f%% antebrazo %+.0f%% entero %+.0f%%, codo en'%((e/a-1)*100,(h/b-1)*100,((e+h)/(a+b)-1)*100),N.round())
