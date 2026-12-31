# P-hrfeqw: poses seguidas a partir de de-pie.png (el niño aprobado) por piezas: tunica con cabeza y brazos, y cada pierna. Nada se vuelve a generar;
# lo unico que no existe en de-pie son las plantas de los pies (de #2416, igualadas de color). uso: muneco.py [pose...]
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from montap import f32, im, masc, B, O, P, S
W,H=2688,1536; dp=f32(Image.open(O+'de-pie.png').convert('RGBA')); X0,Y0,X1,Y1=1560,540,1980,1400; a=dp[Y0:Y1,X0:X1].copy(); h,w=a.shape[:2]
pm=lambda c,al:np.dstack([c*al[...,None],al])                          # color premultiplicado, alfa 0-1
def esc(q,sx,sy): return np.dstack([f32(Image.fromarray(q[...,i].astype(np.float32),'F').resize((max(1,round(q.shape[1]*sx)),max(1,round(q.shape[0]*sy))),Image.LANCZOS)) for i in range(4)])
def gira(q,g,cx,cy): return np.dstack([f32(Image.fromarray(q[...,i].astype(np.float32),'F').rotate(g,Image.BICUBIC,center=(cx,cy))) for i in range(4)])
def pon(L,q,x,y):
    x,y=round(x),round(y); ya,xa=max(0,-y),max(0,-x); q=q[ya:,xa:]; x+=xa;y+=ya; q=q[:L.shape[0]-y,:L.shape[1]-x]; al=np.clip(q[...,3:],0,1); z=L[y:y+q.shape[0],x:x+q.shape[1]]; z[:]=q*1+z*(1-al)
poly=lambda pts,d=.8:f32((lambda m:(ImageDraw.Draw(m).polygon([((x-X0)*4,(y-Y0)*4) for x,y in pts],fill=255),m.resize((w,h),Image.LANCZOS).filter(B(d)))[1])(Image.new('L',(w*4,h*4),0)))/255
rgb,A=a[...,:3],a[...,3]/255
# limpieza del recorte entregado: restos del fondo viejo entre brazos y tunica, bajo los hombros y junto a los pies
RESTOS=[[(1717,884),(1718,896),(1701,925),(1703,939),(1702,977),(1700,1023),(1698,1024),(1696,1003),(1694,986),(1690,975),(1693,960),(1698,938),(1700,922),(1708,900),(1710,886)],
 [(1838,868),(1844,868),(1846,900),(1846,918),(1843,922),(1839,900)],[(1880,905),(1875,907),(1870,943),(1862,974),(1861,993),(1858,1017),(1854,1028),(1900,1028),(1900,905)],
 [(1660,1257),(1680,1256),(1712,1243),(1711,1261),(1690,1261),(1680,1271),(1668,1280)],[(1660,1277),(1680,1280),(1693,1290),(1713,1296),(1733,1299),(1733,1315),(1660,1315)],
 [(1751,1244),(1765,1244),(1765,1315),(1755,1315),(1750,1287)],[(1788,1248),(1803,1248),(1805,1270),(1813,1283),(1822,1305),(1822,1315),(1788,1315)]]
for z in RESTOS: A=A*(1-poly(z,.7))
azul=np.clip((rgb[...,2]/np.maximum(rgb[...,0],1)-1.12)/.1,0,1)*np.clip((rgb.mean(-1)-26)/8,0,1)
for z in ([(1630,800),(1688,800),(1688,830),(1630,830)],[(1866,795),(1910,795),(1910,830),(1866,830)],[(1712,680),(1738,680),(1738,718),(1712,718)]): A=A*(1-poly(z,1)*azul)
# tunica: todo lo de arriba hasta el dobladillo roto; por debajo, solo lo que no es piel (los jirones)
yy=np.arange(h)[:,None]+Y0; piel=(rgb[...,0]-rgb[...,1])/np.maximum(rgb.mean(-1),1); jiron=np.clip((.42-piel)/.12,0,1); jiron=f32(im(jiron*255).filter(ImageFilter.MedianFilter(5)))/255
xx=np.arange(w)[None]+X0; fuera=(xx<1708)|(xx>1862); m_t=np.where(yy<1052,1,np.where(yy<1096,np.where(fuera,1,jiron),0)); m_bi=poly([(1668,806),(1711,800),(1713,850),(1710,900),(1703,940),(1698,975),(1696,1005),(1697,1036),(1650,1042),(1645,960),(1655,870)]); m_bd=poly([(1847,806),(1895,806),(1895,1042),(1857,1042),(1853,985),(1848,900)])
A=A*np.clip((f32(im(A*255).filter(B(6)))/255-.10)/.08,0,1)                # motas sueltas
LIMPIA=np.dstack([rgb,A*255]).copy()                                      # de-pie: la figura aprobada tal cual, solo sin restos
# cabeza y pelo aparte; debajo se rellena la tunica entre los dos bordes del pelo
CB=poly([(1685,615),(1740,585),(1800,585),(1850,625),(1848,690),(1852,742),(1836,752),(1832,800),(1822,812),(1812,800),(1806,790),(1800,816),(1786,816),(1783,790),(1772,760),(1758,752),(1752,728),(1744,706),(1728,700)],1.2); CAB=pm(rgb,A*CB)
rn=np.random.default_rng(3); ru=f32(im(rn.normal(128,60,(h,w))).filter(B(1.2)))/128; rgb=rgb.copy(); A=A.copy()
for y in range(696-Y0,822-Y0):
    xs=np.where(CB[y]>.05)[0]
    if len(xs): l,k=xs[0]-3,xs[-1]+3; t=np.linspace(0,1,k-l)[:,None]; c=rgb[y-1:y+2,l-6:l].mean((0,1))*(1-t)+rgb[y-1:y+2,k:k+6].mean((0,1))*t; b=CB[y,l:k,None]; rgb[y,l:k]=rgb[y,l:k]*(1-b)+c*ru[y,l:k,None]*b
A[:704-Y0]*=(1-CB[:704-Y0]); A[:676-Y0]=0
mano=pm(rgb,A*m_bi)[:,::-1]                                               # solo la mano (nada puesto) sale de la izquierda; en de-pie la tapa la tunica
BI,BD=pm(rgb,A*m_bi),pm(rgb,A*m_bd)
BD0=BD.copy(); BD[1000-Y0:]=0; _m=np.zeros_like(BD); _d=(1859-X0)-(w-1-(1685-X0)); pon(_m,mano,_d,0); _r=np.clip((np.arange(h)+Y0-988)/14,0,1)[:,None,None]; BD=BD*(1-_r)+_m*_r; tun=pm(rgb,A*m_t*(1-m_bi)*(1-m_bd))
def pierna(x0,x1):   # pierna entera desde la rodilla; hacia arriba se prolonga la piel para que quede bajo la tunica
    q=np.zeros((h,w,4),np.float32); al=A*((xx>=x0)&(xx<x1)); y1=1118-Y0; q[y1:]=pm(rgb,al)[y1:]
    for i in range(1,113): q[y1-i]=q[y1+(i%30 if (i//30)%2==0 else 30-i%30)]
    return q
IZ,DE=pierna(1600,1777),pierna(1777,1925); YR,YV,YT=1100,1153,1268    # piel, vendas (arriba), tobillo
if '--zonas' in sys.argv:
    G=Image.new('RGB',(1260,860),(110,110,120))
    for i,q in enumerate((tun,IZ,DE)):
        z=im(np.where(q[...,3:]>.01,q[...,:3]/np.maximum(q[...,3:],.01)*2.6,0)); G.paste(z,(i*420,0),im(q[...,3]*255))
    G.save(S+'zo.png'); sys.exit()
PL=[(706,632),(712,622),(725,617),(736,620),(745,632),(748,660),(753,685),(758,700),(755,715),(745,725),(735,728),(718,722),(713,712),(710,695),(712,675),(708,660),(704,645)]
def planta(esp=False):
    I=Image.open(P+'past/@panorama/attempts/q2416.raw.png').convert('RGB'); q=masc(I.size,[PL])[610:735,695:768]; c=f32(I)[610:735,695:768]; t=q>.9; ref=dp[1275:1300,1700:1750]; r=ref[ref[...,3]>240][:,:3]
    c=(c-c[t].mean(0))*.85+c[t].mean(0)*.35+r.mean(0)*.65*.95; o=pm(np.clip(c,0,255),q); return o[:,::-1] if esp else o
def filas(q,pts):   # deforma por filas: (y origen, y destino, ancho); cabeza que se echa atras, falda que se pliega
    ys,yd,sx=(np.array(v,np.float32) for v in zip(*pts)); hh=h+160; d=np.arange(hh)+Y0; o=np.interp(d,yd,ys,left=-1,right=-1)-Y0; k=np.interp(d,yd,sx); out=np.zeros((hh,w,4),np.float32); c=1770-X0; x=np.arange(w)
    for i in range(hh):
        if o[i]<0 or o[i]>=h-1: continue
        a0=int(o[i]); t=o[i]-a0; r=q[a0]*(1-t)+q[a0+1]*t; u=(x-c)/k[i]+c
        out[i]=np.stack([np.interp(u,x,r[:,n],left=0,right=0) for n in range(4)],-1)
    return out
def sombra(piernas,falda,dy=22,f=.78):   # la tunica oscurece las piernas justo debajo del dobladillo, siga donde siga
    al=falda[...,3]; m=np.zeros_like(al)
    for g in range(0,dy+1,3): m[g:]=np.maximum(m[g:],al[:al.shape[0]-g]*(1-g/(dy+14)))
    m=f32(im(m*255).filter(B(5)))/255; o=piernas.copy(); o[...,:3]*=(1-f*m)[...,None]; return o
def lienzo(*z):
    L=np.zeros((h+160,w,4),np.float32)
    for q,x,y in z: pon(L,q,x,y)
    return L
FP=.98
def venda(P_,der,sx,sv):
    v=P_[YV-Y0:YT-Y0].copy(); c=(1829 if der else 1735)-X0; v[:,:c-34]=0; v[:,c+34:]=0; v=esc(v,sx,sv); n=v.shape[0]; yy=np.arange(n)[:,None]; xx=(np.arange(v.shape[1])-c*sx)/(31*sx)
    return v*np.clip((n-1-14*np.abs(xx)[None]**3-yy)/3,0,1)[...,None]
def trasera(P_,der,sv=.72,ab=6):   # pierna de atras: talon levantado; sus propias vendas en escorzo y la planta vista
    cx=(1823 if der else 1737)-X0; yv,yt=YV-Y0,YT-Y0; pl=esc(planta(not der),FP,FP); v=venda(P_,der,1,sv); fin=yv+v.shape[0]
    return lienzo((P_[:yv+3],0,0),(v,0,yv),(pl,cx-pl.shape[1]/2,fin-20))
def plegada(P_,der,g=0):   # de rodillas: la planta mira a camara; encima asoman sus mismas vendas
    cx=(1826 if der else 1722)-X0; pl=esc(planta(not der),FP,FP); v=venda(P_,der,1.05,.42); ox=(1823 if der else 1737)-X0; y=1312-Y0-pl.shape[0]
    L=lienzo((v,cx-ox*1.05,y-v.shape[0]+22),(pl,cx-pl.shape[1]/2,y)); return gira(L,g,cx,1312-Y0) if g else L
def arma(nom,s,piezas,cx=1772):
    L=np.zeros((h+160,w,4),np.float32)
    for q,x,y in piezas: pon(L,q,x,y)
    q=esc(L,s,s); C=np.zeros((H,W,4),np.float32); pie=808+502*s; pon(C,q,cx-(1770-X0)*s,pie-(1310-Y0)*s); al=np.clip(C[...,3:],0,1); c=np.where(al>.004,C[...,:3]/np.maximum(al,.004),0)
    Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8),'RGBA').save(O+nom+'.png'); print(nom,'escala',s)
def corta(P_,sv,g=0,cx=0):   # pierna que se dobla: la espinilla se acorta, el pie no se mueve
    yt=YT-Y0; q=np.zeros((h,w,4),np.float32); v=esc(P_[:yt],1,sv); pon(q,P_[yt:],0,yt); pon(q,v,0,yt-v.shape[0]); return gira(q,g,cx,yt) if g else q
def pose(nom,s,piernas,d=0,falda=1.0,vuelo=1.0,cab=1.0,bi=0,bd=0,g=0,cx=1772,pelo=110,mano=True,bajo=0):
    # d: cuanto baja el cuerpo; falda: pliegue de cintura a dobladillo; cab: alto de la cabeza (atras < 1); bi/bd: giro de cada brazo
    top=591; cu=760; ci=915; do=1100; T=filas(tun,[(top-20,top-20+d,1.0),(cu,cu+d,1.0),(ci,ci+d,1.0),(do,ci+d+(do-ci)*falda,vuelo)])
    b1=gira(BI,bi,1692-X0,806-Y0); b2=gira(BD if mano else BD0,bd,1862-X0,806-Y0); C=filas(CAB,[(top-20,730+d-(730-top+20)*cab,1.0+(1-cab)*.12),(730,730+d,1.0+(1-cab)*.12),(822,822+d+(1-cab)*pelo,1.0)]); cue=lienzo((b1,0,d),(b2,0,d),(T,0,0),(C,0,0))
    if bajo:   # de rodillas: el interior oscuro de la falda cierra el hueco entre las piernas
        y0=round(ci+d+(do-ci)*falda-Y0)-22; m=Image.new('L',(w,h+160),0); ImageDraw.Draw(m).polygon([(1712-X0,y0),(1836-X0,y0),(1822-X0,y0+bajo),(1728-X0,y0+bajo)],fill=255); m=f32(m.filter(B(3)))/255; L=pm(np.ones((h+160,w,3),np.float32)*np.array([15,11,11],np.float32),m); piernas=[(L,0,0)]+list(piernas)
    if g: cue=gira(cue,g,1770-X0,1050-Y0+d)
    arma(nom,s,[(sombra(lienzo(*piernas),cue),0,0),(cue,0,0)],cx)
def depie():
    c=np.asarray(Image.open(O+'de-pie.png').convert('RGBA')).copy(); c[Y0:Y1,X0:X1,3]=np.clip(LIMPIA[...,3],0,255); Image.fromarray(c,'RGBA').save(O+'de-pie-limpio.png')
POSES={'de-pie':depie,
 'paso-1':lambda:pose('paso-1',.97,[(IZ,0,-4),(trasera(DE,True),0,0)],g=-.7,bi=-2,mano=False),
 'paso-2':lambda:pose('paso-2',.94,[(DE,0,-4),(trasera(IZ,False),0,0)],g=.7,bi=1,mano=False,cx=1768),
 'cayendo-1':lambda:pose('cayendo-1',.92,[(corta(IZ,.93,-3,177),-4,0),(corta(DE,.93,3,265),4,0)],d=58,falda=.93,vuelo=1.03,cab=.99,bi=-6,bd=6,g=-1,cx=1765),
 'cayendo-2':lambda:pose('cayendo-2',.905,[(corta(IZ,.85,-6,177),-10,0),(corta(DE,.85,6,265),10,0)],d=118,falda=.78,vuelo=1.07,cab=.97,bi=-11,bd=10,g=1,cx=1763),
 'de-rodillas':lambda:pose('de-rodillas',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=190,falda=.62,vuelo=1.14,cab=.95,bi=-3,bd=3,cx=1762),
 'mirando-arriba':lambda:pose('mirando-arriba',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=184,falda=.64,vuelo=1.14,cab=.80,bi=-6,bd=6,cx=1762),
 'grito':lambda:pose('grito',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=180,falda=.65,vuelo=1.14,cab=.66,bi=-20,bd=18,cx=1762)}
for n in [x for x in sys.argv[1:] if x in POSES] or POSES: POSES[n]()
