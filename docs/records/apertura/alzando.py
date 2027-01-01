# alzando.py guia <fuerza> [semilla] | final <carpeta> | hoja <hoja.png>: «alzando» en grande (704x1344), entre de-rodillas y grito.
# guia: montaje medido para UNA pasada (pedido alz2): tronco, cinturon, bajo y pies de las dos aprobadas; cabeza y cuello de pelo de la segunda
# figura de q2430; brazos del grito doblados por el codo, cada hueso con su largo. final: lo pintado, con la tunica y los pies aprobados encima.
import json,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from acaba import L,MARCAS,largos,remap,PX
from grito import O,G,R,W,H,masc
from rodillas import P as PR
from tres import tres
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-apertura-clave-%s-grande.png'); T=lambda n:Image.open(D%n).convert('RGBA')
BR,AN=(v*PX['grito'] for v in largos('de-pie',MARCAS['de-pie'])); u=lambda g:np.array([np.cos(np.radians(g)),np.sin(np.radians(g))])
# origen (grito): muneca, codo ya corregido y hombro; destino: hombro, angulo del brazo y del antebrazo (0 = derecha, 90 = abajo). No son espejo
_w,_e=np.array((62,400.)),np.array((142,570.)); COD=_w+(_e-_w)*AN/np.hypot(*(_e-_w)); MX=lambda p:np.array((704-p[0],p[1]))
ORI={'izq':(_w,COD,np.array((214,664.))),'der':(MX(_w),MX(_w+(np.array((144,570.))-_w)*AN/np.hypot(*(np.array((144,570.))-_w))),MX((212,664.)))}
DES={'izq':((238,738),151,263),'der':((466,736),24,275)}
def puntos(l): F,a,b=DES[l]; F=np.array(F,float); E=F+u(a)*BR; return dict(hombro=F,codo=E,muneca=E+u(b)*AN)
def gira(im,a0,a1,b0,b1):   # lleva el segmento a0-a1 de im al b0-b1, sin cambiar de tamano
    A=im.copy(); a=np.asarray(A).astype(np.float32); a[...,:3]*=a[...,3:]/255; t=np.arctan2(*(b1-b0)[::-1])-np.arctan2(*(a1-a0)[::-1]); c,s=np.cos(t),np.sin(t); Y,X=np.mgrid[0:H,0:W].astype(np.float32); X-=b0[0]; Y-=b0[1]
    o=np.asarray(remap4(a,a0[0]+c*X+s*Y,a0[1]-s*X+c*Y)); return o
def remap4(a,x,y):
    f=lambda b:np.asarray(remap(b,x,y)).astype(np.float32); return np.dstack([f(a[...,:3]),f(np.repeat(a[...,3:],3,2))[...,:1]])
def brazos(f):
    g=T('grito'); al=g.getchannel('A'); c=g.convert('RGB'); m=c.filter(ImageFilter.MedianFilter(9)); d=np.asarray(c.convert('L')).astype(np.float32)-np.asarray(m.convert('L')); g=c; g.paste(m,(0,0),Image.fromarray(np.clip((d-9)*25,0,255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))); g.putalpha(al)   # sin las gotas blancas de la piel
    for l in ('izq','der'):
        w,e,h=ORI[l]; p=puntos(l); v=(w-e)/np.hypot(*(w-e)); q=(h-e)/np.hypot(*(h-e)); n=lambda d:np.array((-d[1],d[0]))
        for a0,a1,b0,b1,d,lar in ((e,h,p['codo'],p['hombro'],q,185),(e,w,p['codo'],p['muneca'],v,AN+110)):   # brazo y, encima, antebrazo con el puno
            # cada hueso con el codo entero y redondo
            def forma(D):
                D.ellipse((*(e-25),*(e+25)),fill=255); D.polygon([tuple(x) for x in (e+n(d)*25,e+n(d)*60+d*40,e+d*lar+n(d)*60,e+d*lar-n(d)*60,e-n(d)*60+d*40,e-n(d)*25)],fill=255)
            c=g.copy(); c.putalpha(Image.fromarray((np.asarray(c.getchannel('A')).astype(np.float32)*np.asarray(masc(c.size,forma,4))/255).astype(np.uint8)))
            o=gira(c,a0,a1,b0,b1); z=np.asarray(f).astype(np.float32); f=Image.fromarray(np.clip(z*(1-o[...,3:]/255)+o[...,:3],0,255).astype(np.uint8))
    return f
SAYA=[(246,948),(458,948),(461,966),(468,990),(480,1037),(494,1075),(503,1110),(508,1184),(204,1184),(211,1112),(229,1086),(232,1045),(238,1000)]
def tronco():   # de rodillas sin brazos, con su mismo fondo y su suelo; los costados de la falda, del grito (no los tapan las manos)
    r,g=T('de-rodillas'),T('grito'); o=tres()['de-rodillas']; a=np.asarray(o).astype(np.float32); t=np.linspace(0,1,W)[None,:,None]; k=np.ones(31)/31
    lado=lambda q:np.stack([np.convolve(np.pad(np.median(q,1)[:,i],15,mode='edge'),k,'valid') for i in range(3)],-1)[:,None]
    f=Image.fromarray(np.clip(lado(a[:,4:60])*(1-t)+lado(a[:,-60:-4])*t,0,255).astype(np.uint8)); f.paste(o,(0,0),masc(f.size,lambda D:D.polygon([(190,1158),(510,1158),(560,1200),(560,H),(150,H),(150,1200)],fill=255),5))
    f.paste(g.convert('RGB'),(0,0),recorte(g,masc(f.size,lambda D:D.polygon(SAYA,fill=255),2)))
    f.paste(r.convert('RGB'),(0,0),recorte(r,masc(f.size,lambda D:D.polygon([(238,700),(466,700),(468,800),(462,950),(456,985),(466,1030),(456,1120),(250,1120),(240,1030),(250,985),(242,950),(236,800)],fill=255),3))); return f
def recorte(im,m): return Image.fromarray((np.asarray(im.getchannel('A')).astype(np.float32)*np.asarray(m)/255).astype(np.uint8))
def cabeza(f):   # la cabeza baja 16 px (empieza a irse atras) y el pelo es el del grito, que cae desde la coronilla
    q=Image.open(O).convert('RGB').crop((310,140,780,540)).resize((705,600),1).crop((0,0,704,600)); c=Image.new('RGB',(W,H),(104,114,126)); c.paste(q,(-58,435)); a=np.asarray(c).astype(np.float32); Y,X=np.mgrid[0:H,0:W].astype(np.float32); s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    d=18*(1-s((Y-610)/110)); c=remap(a,X,Y-d); a=np.asarray(c).astype(np.float32)
    fo=np.median(a[520:600,120:190],(0,1)); dif=np.abs(np.asarray(c.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)-fo).max(-1); al=np.clip((dif-10)/16,0,1)
    al*=np.asarray(masc(f.size,lambda D:D.polygon([(200,530),(260,490),(350,470),(440,490),(500,530),(470,620),(500,660),(568,735),(560,790),(520,822),(470,812),(440,830),(312,830),(262,830),(236,800),(190,818),(150,775),(150,735),(215,660),(250,620)],fill=255),4)).astype(np.float32)/255
    piel=Image.fromarray(np.clip((a[...,0]-a[...,1]-9)*40,0,255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5)); al*=1-np.asarray(piel)/255.*(Y>715)*((X<236)|(X>468))   # fuera los brazos de esa figura
    y=a.mean(-1,keepdims=True); osc=np.clip((75-y)/25,0,1)*np.asarray(masc(f.size,lambda D:D.polygon([(270,470),(440,470),(470,700),(420,930),(300,930),(250,700)],fill=255),12))[...,None]/255; a=a*(1-osc)+y*np.array((.94,1.,1.07))*osc   # pelo negro, no verdoso
    z=np.asarray(f).astype(np.float32); f=Image.fromarray(np.clip(z*(1-al[...,None])+a*al[...,None],0,255).astype(np.uint8))
    r=T('de-rodillas'); f.paste(r.convert('RGB'),(6,-14),recorte(r,masc(r.size,lambda D:D.polygon([(130,700),(190,690),(262,700),(262,776),(206,784),(186,835),(140,840)],fill=255),7)))   # costado izquierdo del cuello, el de de-rodillas
    g=T('grito'); m=masc(g.size,lambda D:D.polygon([(296,604),(312,590),(346,584),(384,588),(410,604),(424,640),(432,700),(440,830),(425,880),(400,960),(385,1010),(340,960),(310,870),(286,800),(276,700),(280,640)],fill=255),5)
    c=g.convert('RGB'); n=c.convert('L').convert('RGB').point(lambda v:round(min(v,44)*.95)); c.paste(n,(0,0),masc(g.size,lambda D:D.line([(349,586),(351,690)],fill=255,width=7),2)); pelo=c.convert('L').point(lambda v:max(0,min(255,(95-v)*9))).filter(ImageFilter.GaussianBlur(1)); m2=masc(g.size,lambda D:D.polygon([(296,590),(410,590),(432,700),(430,850),(300,850),(280,700)],fill=255),9); m=Image.fromarray((np.asarray(m)/255.*np.maximum(np.asarray(pelo),np.asarray(m2))).astype(np.uint8)); f.paste(c,(0,-62),m); return f
def guia(): return cabeza(brazos(tronco()))
VIEJO='He sits on his heels, defeated, his head bowed forward looking at the ground, thin wiry child arms hanging limp at his sides, hands open near the ground; his face cannot be seen. '
NUEVO='He sits on his heels and is starting to raise both arms in rage: thin wiry child arms held out from his body, elbows bent sharply and pointing down and outwards, forearms upright, clenched fists level with his ears. His head is lifting and starting to tip back towards us, so we see only the crown and back of his head, covered by hair that hangs straight down his back. '
def texto(): assert PR.count(VIEJO)==1; return PR.replace(VIEJO,NUEVO)
def final(im):   # de cintura para abajo, y los pies, lo aprobado sin repintar; tres motas fuera y el pelo, negro
    f=im.copy(); t=tronco(); f.paste(t,(0,0),masc(f.size,lambda D:D.polygon([(252,930),(456,930)]+SAYA[1:-4]+[(590,1190),(590,H),(110,H),(110,1190)]+SAYA[-4:]+[SAYA[0]],fill=255),4))
    c=f.copy()
    for (x0,y0,x1,y1),(x,y),p in (((336,528,388,574),(300,575),[(16,3),(38,3),(46,22),(34,42),(18,42),(8,22)]),((188,780,240,814),(178,850),[(4,14),(22,6),(48,6),(48,28),(4,28)]),((284,818,308,848),(262,856),[(4,4),(20,4),(20,26),(4,26)])):   # calva, hebra de la axila, mota roja
        q=c.crop((x,y,x+x1-x0,y+y1-y0)); f.paste(q,(x0,y0),masc(q.size,lambda D:D.polygon(p,fill=255),2.5))
    o=np.asarray(f).astype(np.float32); l=np.asarray(f.convert('L').filter(ImageFilter.GaussianBlur(2))).astype(np.float32); m=np.asarray(masc(f.size,lambda D:D.polygon([(300,495),(400,495),(438,560),(436,700),(440,900),(425,945),(330,945),(290,800),(280,700),(262,620),(270,545)],fill=255),8)).astype(np.float32)/255*np.clip((94-l)/14,0,1)
    return Image.fromarray(np.clip(o*(1-m[...,None]*(1-np.array((.72,.76,.80)))),0,255).astype(np.uint8))
PINTADO={'izq':dict(hombro=(238,738),codo=(72,831),muneca=(55,687)),'der':dict(hombro=(466,736),codo=(641,812),muneca=(652,670))}   # a ojo sobre la imagen ampliada; el hombro, bajo el cuello
def medida(M=None):
    a,b=BR,AN
    for l in ('izq','der'):
        p={k:np.array(v,float) for k,v in (M[l] if M else puntos(l)).items()}; d=lambda i,j:float(np.hypot(*(p[i]-p[j]))); print(l,{k:tuple(v.round().astype(int).tolist()) for k,v in p.items()},'brazo %.0f px %+.0f%%, antebrazo %.0f px %+.0f%%'%(d('hombro','codo'),(d('hombro','codo')/a-1)*100,d('codo','muneca'),(d('codo','muneca')/b-1)*100))
if __name__=='__main__':
    o=sys.argv[1]
    if o=='guia':
        guia().save(R+'init-alz2.png'); medida()
        json.dump({'profile':'lateral','prompt':texto(),'params':{'steps':12},'key':'video/alz2','seed':int(sys.argv[3]) if len(sys.argv)>3 else 8001,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-alz2.png','strength':float(sys.argv[2])},open(G+'alz2.json','w'))
    elif o=='final':
        import glob; im=Image.open(sorted(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/alz2/@lateral/attempts/q*.png')))[-1]).convert('RGB'); final(im).save(os.path.join(sys.argv[2],'alzando-grande.png')); medida(PINTADO)
    elif o=='hoja':   # hoja <hoja.png> <alzando-grande.png>: las tres juntas a la misma escala y, debajo, recortes al 100 %
        q=Image.open(sys.argv[3]).convert('RGB'); t=tres(); g=Image.new('RGB',(2112,1064+660),(20,20,20))
        for i,x in enumerate((t['de-rodillas'],q,t['grito'])): g.paste(x.crop((0,280,704,1344)),(i*704,0))
        x=0
        for c in ((0,590,300,890),(400,590,704,890),(190,470,510,790)): g.paste(q.crop(c),(x,1072)); x+=c[2]-c[0]+8   # puños, codos y cabeza
        g.paste(q.crop((120,680,590,960)),(0,1072+328)); g.paste(q.crop((170,900,540,1344)),(x,1072)); g.paste(Image.open(R+'init-alz2.png').crop((0,470,704,1110)),(1408,1072)); g.point(lambda v:min(255,int((v/255)**.8*295))).save(sys.argv[2])
