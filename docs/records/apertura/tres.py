# tres.py <carpeta>: las tres poses grandes acabadas y con el mismo cinturon (cuerda de una vuelta con nudo; en grito el nudo queda bajo el pelo).
# De rodillas es rod2 (q2441) con el bajo de grito y el desgaste del cuero de «de pie» en la espalda. Ninguna pasada mas del modelo.
import os,sys
import numpy as np
from PIL import Image,ImageFilter
from acaba import L,depie,grito,masc,pega,largos,MARCAS
from rodillas import acabada
MARCAS['de-rodillas']=dict(muneca=(193,1097),codo=(194,946),hombro=(205,768)); import acaba; acaba.PX['de-rodillas']=acaba.PX['grito']
def desgaste(g,p,caja,xy,forma,f=1.):   # solo la luz fina de un trozo de cuero de p, sobre el color de g
    c=p.crop(caja).convert('L'); r=np.asarray(c).astype(np.float32)/np.maximum(np.asarray(c.filter(ImageFilter.GaussianBlur(22))).astype(np.float32),8); r=1+(np.clip(r,.6,1.5)-1)*f
    x,y=xy; w,h=c.size; k=np.asarray(masc(c.size,lambda D:D.polygon(forma,fill=255),9)).astype(np.float32)/255; a=np.asarray(g).astype(np.float32).copy(); a[y:y+h,x:x+w]*=(1+(r-1)*k)[...,None]; return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def tres():
    d=depie(); r0=L('rod2','q2441'); r=acabada(r0)
    r=desgaste(r,d,(238,690,466,870),(236,790),[(14,30),(60,14),(80,66),(150,66),(170,14),(214,30),(212,160),(16,160)],1.15)
    c=r.copy(); pega(r,c,(192,848,226,884),1,210,812,[(3,4),(29,4),(29,32),(1,32)],3)   # hebra suelta del brazo
    pega(r,d,(362,612,416,656),1,384,937,[(6,8),(48,8),(48,34),(34,40),(6,34)],3)   # nudo
    g=grito(); c=g.copy()
    for x0,x1,y in ((250,336,944),(424,470,951)):   # cinturon doble fuera: tela de debajo y la cuerda de rodillas encima
        pega(g,c,(x0,952,x1,984),1,(x0+x1)/2,918,[(4,4),(x1-x0-4,4),(x1-x0-4,28),(4,28)],3)
        pega(g,r0,(x0-6,y,x1-6,y+28),1,(x0+x1)/2,922,[(3,6),(x1-x0-3,6),(x1-x0-3,22),(3,22)],2)
    pega(g,c,(494,930,526,972),1,485,930,[(4,3),(28,3),(28,39),(4,39)],2)   # cabo tieso del cinturon
    return {'de-pie':d,'de-rodillas':r,'grito':g}
if __name__=='__main__':
    for n,i in tres().items(): i.save(os.path.join(sys.argv[1],n+'-grande.png'))
    a,b=largos('de-pie',MARCAS['de-pie']); c,e=largos('de-rodillas',MARCAS['de-rodillas']); print('de-rodillas: brazo %+.0f%% antebrazo %+.0f%%'%((c/a-1)*100,(e/b-1)*100))
