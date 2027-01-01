# alzando.py guia <fuerza> [semilla] | final <salida.png> | medida : «alzando» en grande, entre de-rodillas y grito (pedido alz3, 1024x1024; la primera, alz2, en git).
# Con los brazos abiertos y su largo de verdad la figura no cabe en 704: el lienzo es 1024x1344, a la misma escala y con 160 px mas por lado.
# guia: montaje medido con piezas de las poses aprobadas para UNA pasada. final: lo pintado, con la tunica, los pies y el pelo aprobados encima.
import glob,json,os,sys
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter
from acaba import MARCAS,largos,remap,PX
from grito import O,G,R
from rodillas import P as PR
from tres import tres
M0,W,H,ARR=160,1024,1344,320; B=ImageFilter.GaussianBlur   # coordenadas: las de las poses de 704 (x de -160 a 864); ARR, primera fila que se pinta
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-apertura-clave-%s-grande.png')
def T(n): c=Image.new('RGBA',(W,H),(0,0,0,0)); c.paste(Image.open(D%n).convert('RGBA'),(M0,0)); return c
def M(p,b): m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x+M0,y) for x,y in p],fill=255); return m.filter(B(b))
A=lambda i:np.asarray(i).astype(np.float32)
I=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
V=lambda *p:np.array(p,float)
def corta(im,m): c=im.copy(); c.putalpha(I(A(im.getchannel('A'))*A(m)/255)); return c
def sobre(f,c): a=A(c); k=a[...,3:]/255; return I(A(f)*(1-k)+a[...,:3]*k)
BR,AN=(v*PX['grito'] for v in largos('de-pie',MARCAS['de-pie'])); u=lambda g:V(np.cos(np.radians(g)),np.sin(np.radians(g)))
# origen (grito): muneca, codo ya corregido y hombro. Destino: hombro, angulo del brazo y del antebrazo (0 = derecha, 90 = abajo); el derecho va adelantado
_w=V(62,400); _c=lambda e:_w+(V(*e)-_w)*AN/np.hypot(*(V(*e)-_w)); MX=lambda p:V(704-p[0],p[1])
ORI={'izq':(_w,_c((142,570)),V(214,664)),'der':(MX(_w),MX(_c((144,570))),MX((212,664)))}
DES={'izq':((238,722),192,236),'der':((466,714),-29,-69)}
def puntos(l): F,a,b=DES[l]; F=V(*F); E=F+u(a)*BR; return dict(hombro=F,codo=E,muneca=E+u(b)*AN)
def gira(im,a0,a1,b0,b1):   # lleva el segmento a0-a1 al b0-b1, sin cambiar de tamano
    a=A(im).copy(); a[...,:3]*=a[...,3:]/255; t=np.arctan2(*(b1-b0)[::-1])-np.arctan2(*(a1-a0)[::-1]); c,s=np.cos(t),np.sin(t); Y,X=np.mgrid[0:H,0:W].astype(np.float32); X-=b0[0]+M0; Y-=b0[1]; x,y=a0[0]+M0+c*X+s*Y,a0[1]-s*X+c*Y
    k=A(remap(np.repeat(a[...,3:],3,2),x,y))[...,:1]; return I(np.dstack([A(remap(a[...,:3],x,y))/np.maximum(k/255,.02),k]))
def brazos(f):
    g=T('grito'); al=g.getchannel('A'); c=g.convert('RGB'); m=c.filter(ImageFilter.MedianFilter(9)); d=A(c.convert('L'))-A(m.convert('L')); c=Image.blend(c,m,.45)
    c.paste(m,(0,0),I((d-4)*40).filter(ImageFilter.MaxFilter(5)).filter(B(1))); c.putalpha(al)   # piel sin motas claras
    for l in ('izq','der'):
        w,e,h=ORI[l]; p=puntos(l); v=(w-e)/np.hypot(*(w-e)); q=(h-e)/np.hypot(*(h-e))
        for a1,b1,d,lar in ((h,p['hombro'],q,140),(w,p['muneca'],v,AN+110)):   # brazo y, encima, antebrazo con el puno; codo redondo en los dos
            n=V(-d[1],d[0]); k=M([tuple(x) for x in (e+n*25,e+n*60+d*40,e+d*lar+n*60,e+d*lar-n*60,e-n*60+d*40,e-n*25)],3); k=ImageChops.lighter(k,M([tuple(e+25*u(s)) for s in range(0,360,20)],3))
            f=sobre(f,gira(corta(c,k),e,a1,p['codo'],b1))
    return f
SAYA=[(246,948),(458,948),(461,966),(468,990),(480,1037),(494,1075),(503,1110),(508,1184),(204,1184),(211,1112),(229,1086),(232,1045),(238,1000)]
def tronco():   # de rodillas sin brazos, con su mismo fondo y su suelo; los costados de la falda, del grito (no los tapan las manos)
    o=tres()['de-rodillas']; a=A(o); t=np.clip((np.arange(W)-M0)/704,0,1)[None,:,None]; k=np.ones(31)/31
    lado=lambda q:np.stack([np.convolve(np.pad(np.median(q,1)[:,i],15,mode='edge'),k,'valid') for i in range(3)],-1)[:,None]
    f=I(lado(a[:,4:60])*(1-t)+lado(a[:,-60:-4])*t); c=Image.new('RGB',(W,H)); c.paste(o,(M0,0)); f.paste(c,(0,0),M([(190,1158),(510,1158),(560,1200),(560,H),(150,H),(150,1200)],5))
    f=sobre(f,corta(T('grito'),M(SAYA,2)))
    return sobre(f,corta(T('de-rodillas'),M([(238,700),(466,700),(468,800),(462,950),(456,985),(466,1030),(456,1120),(250,1120),(240,1030),(250,985),(242,950),(236,800)],2)))
def cuello(f):   # las dos solapas de de-rodillas, giradas hacia arriba con cada hombro
    r=T('de-rodillas')
    for p,n0,n1,d0,g in (([(130,700),(190,672),(262,670),(300,700),(300,800),(262,786),(206,784),(186,835),(140,840)],V(262,700),V(150,752),V(252,690),30),([(576,700),(520,672),(450,670),(410,700),(410,800),(452,786),(500,790),(520,835),(580,840)],V(450,700),V(560,752),V(458,686),-44)):
        t=np.degrees(np.arctan2(*(n1-n0)[::-1]))+g; f=sobre(f,gira(corta(r,M(p,6)),n0,n1,d0,d0+u(t)*100))
    return f
SUBE=40   # lo que sube el pelo del grito: a medio camino entre mirar al frente y al cielo
def pelo(f,sombra=True):   # pelo, raya, trenzas y cuentas del grito, tal cual, cayendo rectos y separados de la espalda
    g=T('grito'); c=g.convert('RGB'); m=A(M([(296,604),(312,590),(346,584),(384,588),(410,604),(424,640),(432,700),(440,830),(425,880),(412,960),(398,1012),(340,1000),(310,870),(286,800),(276,700),(280,640)],4))/255
    osc=np.clip((95-A(c.convert('L')))*9,0,255); cla=255*(A(c).min(-1)>120)*(A(M([(270,590),(440,590),(445,860),(270,860)],1))>99); k=np.maximum(A(I(np.maximum(osc,cla)).filter(B(1))),A(M([(300,590),(405,590),(428,700),(420,850),(312,850),(284,700)],9))); m=I(m*k)
    Y,X=np.mgrid[0:H,0:W].astype(np.float32); yy=np.interp(Y[:,0],[0,640-SUBE,960,H],[SUBE,640,932,H-28])   # de la nuca para abajo se estira hasta que el cinturon que asoma entre el pelo cae sobre el de verdad
    def sube(i): o=I(np.stack([A(remap(np.repeat(A(j)[...,None],3,2),X,Y*0+yy[:,None]))[...,0] for j in i.split()],-1).squeeze()); return o
    if sombra: s=A(sube(m).filter(ImageFilter.MaxFilter(9)).filter(B(9)))/255*(np.arange(H)[:,None]>700); f=I(A(f)*(1-.45*s[...,None]))
    f=f.copy(); f.paste(sube(c),(0,0),sube(m)); return f
def cabeza(f):   # contorno de la cabeza de q2430, mas baja y mas cerca de los hombros; orejas de de-rodillas, caidas
    q=Image.open(O).convert('RGB').crop((310,140,780,540)).resize((705,600),1); c=Image.new('RGB',(W,H),(104,114,126)); c.paste(q,(M0-58,435)); Y,X=np.mgrid[0:H,0:W].astype(np.float32); s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    a=A(remap(A(c),X,Y-38*(1-s((Y-620)/130)))); fo=np.median(a[540:600,M0+120:M0+190],(0,1)); al=np.clip((np.abs(a-fo).max(-1)-10)/16,0,1)*A(M([(266,575),(290,515),(350,505),(412,515),(434,570),(438,655),(470,690),(470,800),(240,800),(240,690),(254,640)],4))/255
    y=a.mean(-1,keepdims=True); al*=np.clip((95-y[...,0])/18,0,1); f=I(A(f)*(1-al[...,None])+y*V(.80,.86,.92)*al[...,None]); r=T('de-rodillas')
    for p,b,t,d,g in (([(236,600),(262,606),(280,630),(278,662),(262,655),(240,622)],V(276,645),V(243,610),V(277,640),200),([(470,596),(444,606),(430,630),(432,662),(446,650),(466,620)],V(434,642),V(463,607),V(433,638),-18)): f=sobre(f,gira(corta(r,M(p,1.5)),b,t,d,d+u(g)*40))
    return pelo(f)
def guia(): return cabeza(cuello(brazos(tronco())))
VIEJO='He sits on his heels, defeated, his head bowed forward looking at the ground, thin wiry child arms hanging limp at his sides, hands open near the ground; his face cannot be seen. '
NUEVO=('He is caught in mid-motion, flinging both arms up towards the sky in fury: thin wiry child arms opening into a wide uneven V, elbows lifted to shoulder height and still bent, forearms slanting outwards, clenched fists above his head, the right arm higher and ahead of the left. '
 'His head is tipping back towards us, low between his raised shoulders, so we look at the top of his head, with a clear parting down the middle and tight thin braids on both sides of it; his hair falls straight down and hangs free of his back. ')
def texto():
    assert PR.count(VIEJO)==1 and PR.count('reddish-brown skin with dust and real pores')==1; return PR.replace(VIEJO,NUEVO).replace('reddish-brown skin with dust and real pores','smooth matte reddish-brown skin with real pores')
def final(im):   # de la espalda a los pies, lo aprobado; el suelo, con el borde muy blando
    f=guia(); f.paste(im,(0,ARR)); m=M([(230,845),(474,845)]+SAYA[1:-1]+[(238,960)],4); a=A(m)*np.clip((np.arange(H)[:,None]-825)/45,0,1)
    m=ImageChops.lighter(I(a),ImageChops.lighter(M([(222,1150),(480,1150),(478,1318),(222,1318)],8),M([(190,1185),(520,1185),(530,1320),(180,1320)],28))); f.paste(tronco(),(0,0),m); return pelo(f)
def medida(Q=None):
    for l in ('izq','der'):
        p={k:V(*v) for k,v in (Q[l] if Q else puntos(l)).items()}; d=lambda i,j:float(np.hypot(*(p[i]-p[j]))); print(l,{k:tuple(v.round().astype(int).tolist()) for k,v in p.items()},'brazo %.0f px %+.0f%%, antebrazo %.0f px %+.0f%%'%(d('hombro','codo'),(d('hombro','codo')/BR-1)*100,d('codo','muneca'),(d('codo','muneca')/AN-1)*100))
if __name__=='__main__':
    o=sys.argv[1]
    if o=='guia':
        guia().crop((0,ARR,W,H)).save(R+'init-alz3.png'); medida()
        json.dump({'profile':'emblema','prompt':texto(),'params':{'steps':12},'key':'video/alz3','seed':int(sys.argv[3]) if len(sys.argv)>3 else 8001,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-alz3.png','strength':float(sys.argv[2])},open(G+'alz3.json','w'))
    elif o=='final': final(Image.open(sorted(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/alz3/@emblema/attempts/q*.png')))[-1]).convert('RGB')).save(sys.argv[2])
