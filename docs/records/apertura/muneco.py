# P-hrfeqw: poses seguidas a partir de de-pie.png (el niño aprobado) por piezas: tunica con cabeza y brazos, y cada pierna. Nada se vuelve a generar;
# lo unico que no existe en de-pie son las plantas de los pies (de #2416, igualadas de color). uso: muneco.py [pose...]
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from montap import f32, im, masc, B, O, P, S
W,H=2688,1536; dp=f32(Image.open(O+'de-pie.png').convert('RGBA')); X0,Y0,X1,Y1=1440,540,2100,1400; a=dp[Y0:Y1,X0:X1].copy(); h,w=a.shape[:2]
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
 [(1751,1244),(1765,1244),(1765,1315),(1740,1315),(1746,1305),(1751,1293)],[(1788,1248),(1803,1248),(1805,1270),(1813,1283),(1822,1305),(1822,1315),(1788,1315)]]
for z in RESTOS: A=A*(1-poly(z,.7))
azul=np.clip((rgb[...,2]/np.maximum(rgb[...,0],1)-1.12)/.1,0,1)*np.clip((rgb.mean(-1)-26)/8,0,1)
for z in ([(1630,800),(1688,800),(1688,830),(1630,830)],[(1864,822),(1870,809),(1876,816),(1882,804),(1888,811),(1893,800),(1899,808),(1904,797),(1912,800),(1912,835),(1864,835)],[(1712,680),(1738,680),(1738,718),(1712,718)]): A=A*(1-poly(z,1)*azul)
# tunica: todo lo de arriba hasta el dobladillo roto; por debajo, solo lo que no es piel (los jirones)
yy=np.arange(h)[:,None]+Y0; piel=(rgb[...,0]-rgb[...,1])/np.maximum(rgb.mean(-1),1); jiron=np.clip((.42-piel)/.12,0,1); jiron=f32(im(jiron*255).filter(ImageFilter.MedianFilter(5)))/255
xx=np.arange(w)[None]+X0; fuera=(xx<1708)|(xx>1862); m_t=np.where(yy<1052,1,np.where(yy<1096,np.where(fuera,1,jiron),0)); m_bi=poly([(1668,806),(1711,800),(1713,850),(1710,900),(1703,940),(1698,975),(1696,1005),(1697,1036),(1650,1042),(1645,960),(1655,870)]); m_bd=poly([(1847,806),(1895,806),(1895,1042),(1857,1042),(1853,985),(1848,900)])
A=A*np.clip((f32(im(A*255).filter(B(6)))/255-.10)/.08,0,1)                # motas sueltas
LIMPIA=np.dstack([rgb,A*255]).copy()                                      # de-pie: la figura aprobada tal cual, solo sin restos
# cabeza y pelo aparte; debajo se rellena la tunica entre los dos bordes del pelo
CB=poly([(1685,615),(1740,585),(1800,585),(1850,625),(1848,690),(1852,742),(1836,752),(1832,800),(1822,812),(1812,800),(1806,790),(1800,816),(1786,816),(1783,790),(1772,760),(1758,752),(1752,728),(1744,706),(1728,700)],1.2); OIm=poly([(1684,620),(1700,622),(1728,641),(1733,652),(1735,684),(1726,682),(1706,656)],.8); ODm=poly([(1850,625),(1838,630),(1822,645),(1820,680),(1828,676),(1846,640)],.8)
OI,OD=pm(rgb,A*OIm),pm(rgb,A*ODm); CAB=pm(rgb,A*CB*(1-OIm)*(1-ODm))      # orejas aparte: con la cabeza atras, las puntas caen
rn=np.random.default_rng(3); ru=f32(im(rn.normal(128,60,(h,w))).filter(B(1.2)))/128; rgb=rgb.copy(); A=A.copy()
for y in range(696-Y0,822-Y0):
    xs=np.where(CB[y]>.05)[0]
    if len(xs): l,k=xs[0]-3,xs[-1]+3; t=np.linspace(0,1,k-l)[:,None]; c=rgb[y-1:y+2,l-6:l].mean((0,1))*(1-t)+rgb[y-1:y+2,k:k+6].mean((0,1))*t; b=CB[y,l:k,None]; rgb[y,l:k]=rgb[y,l:k]*(1-b)+c*ru[y,l:k,None]*b
A[:704-Y0]*=(1-CB[:704-Y0]); A*=np.clip((np.arange(h)+Y0-704)/6,0,1)[:,None]
ps=f32(im(np.clip(((rgb[...,0]-rgb[...,1])/np.maximum(rgb.mean(-1),1)-.38)/.1,0,1)*255).filter(ImageFilter.MedianFilter(5)))/255; yy=np.arange(h)[:,None]+Y0; xx=np.arange(w)[None]+X0; al=(yy>800)&(yy<1042)
m_bd=np.maximum(m_bd,ps*al*(xx>1834)*(xx<1870)); m_bi=np.maximum(m_bi,ps*al*(xx<np.where(yy>925,1699,1709))*(xx>1660)); m_bd,m_bi=[f32(im(m*255).filter(ImageFilter.MaxFilter(3)).filter(B(.7)))/255 for m in (m_bd,m_bi)]
def bz(m):   # solo el brazo: sin flecos (apertura) y con la parte de arriba prolongada con su piel, que va bajo el cuello de piel
    ab=f32(im(A*m*255).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(13)).filter(B(1)))/255; q=pm(rgb,A*m*ab); y1=836-Y0
    for i in range(1,75): q[y1-i]=q[y1+(i%30 if (i//30)%2==0 else 30-i%30)]
    q[:y1-74]=0; return q
mano=bz(m_bi)[:,::-1]                                               # solo la mano (nada puesto) sale de la izquierda; en de-pie la tapa la tunica
BI,BD=bz(m_bi),bz(m_bd)
BD0=BD.copy()   # en los pasos, su brazo derecho tal cual; cuando se separa del cuerpo, el izquierdo reflejado (piel desnuda) con el tono de su lado
_v=lambda q:(lambda t:(q[...,:3]*t).sum((0,1))/t.sum())((q[...,3:]>.95)*((np.arange(h)[:,None,None]+Y0>850)&(np.arange(h)[:,None,None]+Y0<950)))
_e=BI[:,::-1]; BD=np.zeros_like(BI); pon(BD,_e,3546-2*X0-(w-1),0); _k=_v(BD0)/_v(BI); print('tono brazo derecho',_k.round(2),end=' '); BD[...,:3]*=(.25+.75*_k)
tun=pm(rgb,A*m_t*(1-m_bi)*(1-m_bd))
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
MARCAS={}
def arma(nom,s,piezas,cx=1772):
    L=np.zeros((h+160,w,4),np.float32)
    for q,x,y in piezas: pon(L,q,x,y)
    q=esc(L,s,s); C=np.zeros((H,W,4),np.float32); pie=808+502*s; pon(C,q,cx-(1770-X0)*s,pie-(1310-Y0)*s); al=np.clip(C[...,3:],0,1); c=np.where(al>.004,C[...,:3]/np.maximum(al,.004),0)
    Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8),'RGBA').save(O+nom+'.png'); print(nom,'escala',s)
def corta(P_,sv,g=0,cx=0):   # pierna que se dobla: la espinilla se acorta, el pie no se mueve
    yt=YT-Y0; q=np.zeros((h,w,4),np.float32); v=esc(P_[:yt],1,sv); pon(q,P_[yt:],0,yt); pon(q,v,0,yt-v.shape[0]); return gira(q,g,cx,yt) if g else q
def punto(p,g,c):   # donde acaba un punto tras gira(); mismo sentido que PIL
    a=np.deg2rad(g); dx,dy=p[0]-c[0],p[1]-c[1]; return (c[0]+np.cos(a)*dx+np.sin(a)*dy,c[1]-np.sin(a)*dx+np.cos(a)*dy)
def grueso(al,a,b,t):   # ancho de la pieza, perpendicular al tramo a-b, a la altura t
    dx,dy=b[0]-a[0],b[1]-a[1]; n=np.hypot(dx,dy); u=np.arange(-40,40.01,.25); x=a[0]+dx*t-dy/n*u; y=a[1]+dy*t+dx/n*u; v=al[y.round().astype(int).clip(0,al.shape[0]-1),x.round().astype(int).clip(0,al.shape[1]-1)]>.5
    i=len(u)//2; k=np.where(v)[0]
    if not len(k): return 0.
    i=k[np.abs(k-i).argmin()]; j=i
    while i>0 and v[i-1]: i-=1
    while j<len(u)-1 and v[j+1]: j+=1
    return (j-i+1)*.25
def largo_mano(P_):   # punta de los dedos de la pieza del brazo caido
    al=P_[...,3]>.5; y=np.where(al.any(1))[0].max(); x=np.where(al[y])[0].mean(); return (x+X0,y+Y0)
def brazo(P_,hom,codo,cx,cc,gr=1.0):   # hombro y codo: giros en grados; el antebrazo es la misma pieza cortada en el codo (y=912)
    if gr!=1: q=esc(P_,gr,1); Z=np.zeros_like(P_); pon(Z,q,(cx-X0)*(1-gr),0); P_=Z
    if codo:
        yc=912-Y0; t=np.clip((np.arange(h)-yc+7)/14,0,1)[:,None,None]; ar=P_*(1-np.clip((np.arange(h)-yc-6)/10,0,1)[:,None,None]); an=gira(P_*t,codo,cc-X0,yc); P_=an+ar*(1-an[...,3:])
    if abs(hom)>30:   # brazo alzado: el hombro acaba redondo, sin punta bajo la axila
        gy,gx=np.mgrid[:h,:w]; P_=P_*np.where(gy>802-Y0,1,np.clip((20*gr-np.hypot(gx-(cx-X0),gy-(802-Y0)))/3,0,1))[...,None]
    H2=np.zeros((h+400,w+400,4),np.float32); H2[200:200+h,200:200+w]=P_; return gira(H2,hom,cx-X0+200,802-Y0+200)
ALZ=.90   # con 1.06 el brazo en alto media un 18 % mas que el suyo (medidas.py)
def alzado(der,hom,codo,esca=None):   # brazo en alto con el puño cerrado, de #2425 (solo piel desnuda), con el tono de su propio brazo; pivote en el hombro
    esca=esca or ALZ; I=Image.open(P+'grit4/@panorama/attempts/q2425.raw.png').convert('RGB'); c=f32(I); H0,W0=c.shape[:2]
    pol=[(870,45),(925,45),(925,110),(850,235),(792,318),(770,300),(768,262),(800,235),(850,120)] if der else [(455,50),(520,50),(520,110),(575,215),(612,262),(612,300),(598,312),(545,245),(480,130)]
    z=Image.new('L',I.size,0); ImageDraw.Draw(z).polygon(pol,fill=255); z=f32(z.filter(B(1.5)))/255
    q=f32(I.filter(B(.6))); lum=q.sum(-1)/3+6; a=np.clip(((q[...,0]-q[...,2])/lum+.10)/.22,0,1)*z
    t=a>.97; cie=c[60:300,300:440].mean((0,1)); col=np.where(a[...,None]>.05,(c-cie*(1-a[...,None]))/np.maximum(a[...,None],.05),c); m=c[t].mean(0)
    v=lambda u:(lambda k:u[k][:,:3].mean(0))(u[...,3]>.95); obj=v(BI)*((.25+.75*_k) if der else 1); col=np.clip((col-m)*(obj.mean()/m.mean())+obj,0,255)
    L=np.zeros((H0+800,W0+800,4),np.float32); L[400:400+H0,400:400+W0]=pm(col,a); hx,hy=((782,285) if der else (598,285)); ex,ey=((836,208) if der else (549,222))
    if codo:
        dx,dy=ex-hx,ey-hy; n=np.hypot(dx,dy); gy,gx=np.mgrid[:H0+800,:W0+800]; d=((gx-400-ex)*dx+(gy-400-ey)*dy)/n; an=gira(L*np.clip((d+8)/14,0,1)[...,None],codo,ex+400,ey+400); L=an+L*(1-np.clip((d-7)/10,0,1))[...,None]*(1-an[...,3:])
    L=gira(L,hom,hx+400,hy+400); L=L[hy+400-330:hy+400+330,hx+400-330:hx+400+330]; return esc(L,esca,esca),330*esca
def pose(nom,s,piernas,d=0,falda=1.0,vuelo=1.0,cab=1.0,bi=0,bd=0,g=0,cx=1772,pelo=110,mano=True,bajo=0,ci_=0,cd=0,oi=0,od=0,hunde=0,torso=1.0,gr=1.0,alza=0,junta=0,alto=None):
    # d: cuanto baja el cuerpo; falda: pliegue de cintura a dobladillo; cab: alto de la cabeza (atras < 1); bi/bd: giro de cada brazo
    top=591; cu=760; ci=915; do=1100; e=(ci-cu)*(1-torso); T=filas(tun,[(top-20,top-20+d+e,1.0),(cu,cu+d+e,1.0),(ci,ci+d,1.0),(do,ci+d+(do-ci)*falda,vuelo)])
    b1=brazo(BI,bi,ci_,1692,1682,gr); b2=brazo(BD if mano else BD0,bd,cd,1862,1866,gr*(1.12 if gr>1 else 1)); dh=d+e+hunde; piv=730
    M=[(top-20,piv+dh-(piv-top+20)*cab,1.0+max(0,1-cab)*.12),(piv,piv+dh,1.0+max(0,1-cab)*.12),(822,822+d+e+(1-cab)*pelo,1.0)]; C=filas(CAB,M); fy=lambda y:np.interp(y,[m[0] for m in M],[m[1] for m in M])-y; k=1+(1-cab)*.12
    fino=lambda q:q*(np.minimum(1,f32(Image.fromarray(q[...,3].clip(0,1).astype(np.float32)*255).convert('L').filter(ImageFilter.MinFilter(3)).filter(B(.6)))/255/np.maximum(q[...,3],.01))[...,None] if alto else 1)   # orejas sin el filo claro del fondo
    o1,o2=gira(fino(OI),oi,1732-X0,664-Y0),gira(fino(OD),od,1823-X0,662-Y0)
    z1,z2=(b1,-200+junta,d+e-200-alza),(b2,-200-junta,d+e-200-alza)
    if alto:   # con el brazo arriba, el cuello de piel queda suelto: su borde de abajo acaba en mechones, no en un corte recto
        xx=np.arange(w); rr=np.random.default_rng(5); f=sum(np.interp(xx,np.arange(0,w+p,p),rr.uniform(0,m,len(np.arange(0,w+p,p)))) for p,m in ((11,13),(3,9),(1.7,5))); low=T[...,3]>.5; gy=np.arange(T.shape[0])[:,None]
        fu=(xx<1706-X0)|(xx>1846-X0); yc=int(822-Y0+d+e); zona=np.zeros_like(low); zona[:yc]=True; bajo_=np.where((low&zona).any(0),T.shape[0]-1-(low&zona)[::-1].argmax(0),0)
        T=T*np.where(fu[None]&(gy<yc+6),np.clip((bajo_-f-gy)/5,0,1),1)[...,None]
    if alto: (b1,o),(b2,_)=alzado(False,*alto[:2]),alzado(True,*alto[2:]); z1,z2=(b1,1692-X0+junta-o,802-Y0+d+e-alza-o),(b2,1862-X0-junta-o,802-Y0+d+e-alza-o)
    cue=lienzo(z1,z2,(T,0,0),(o1,-(k-1)*38,fy(664)),(o2,(k-1)*53,fy(662)),(C,0,0))
    # marcas de los brazos en el lienzo de trabajo, para medidas.py
    LE=lienzo(z1,z2)[...,3]; mk={}
    for lado,(P_,cxh,cc,hom,cod,sg) in {'izq':(BI,1692,1682,bi,ci_,1),'der':(BD if mano else BD0,1862,1866,bd,cd,-1)}.items():
        if alto:
            hx,hy,ex,ey,fx,fy_=(782,285,836,208,893,55) if lado=='der' else (598,285,549,222,482,60); hm,co=alto[2:] if lado=='der' else alto[:2]
            H_,E_,F_=(hx,hy),(ex,ey),punto((fx,fy_),co,(ex,ey)); E_,F_=(punto(q,hm,H_) for q in (E_,F_)); H_,E_,F_=(((q[0]-hx)*ALZ+cxh+sg*junta,(q[1]-hy)*ALZ+802+d+e-alza) for q in (H_,E_,F_))
        else:
            H_,E_,F_=(cxh,802),(cc,912),punto(largo_mano(P_),cod,(cc,912)); E_,F_=(punto(q,hom,H_) for q in (E_,F_)); H_,E_,F_=((q[0]+sg*junta,q[1]+d+e-alza) for q in (H_,E_,F_))
        lo=lambda q:(q[0]-X0,q[1]-Y0); G_=[grueso(LE,lo(H_),lo(E_),.75),grueso(LE,lo(E_),lo(F_),.35)]
        if g: H_,E_,F_=(punto(q,g,(1770,1050+d)) for q in (H_,E_,F_))
        mk[lado]=dict(puntos=[[cx+(q[0]-1770)*s,808+502*s+(q[1]-1310)*s] for q in (H_,E_,F_)],grueso=G_)
    MARCAS[nom]=dict(escala=s,brazos=mk)
    if bajo:   # de rodillas: el interior oscuro de la falda cierra el hueco entre las piernas
        y0=round(ci+d+(do-ci)*falda-Y0)-22; m=Image.new('L',(w,h+160),0); ImageDraw.Draw(m).polygon([(1712-X0,y0),(1836-X0,y0),(1822-X0,y0+bajo),(1728-X0,y0+bajo)],fill=255); m=f32(m.filter(B(3)))/255; L=pm(np.ones((h+160,w,3),np.float32)*np.array([15,11,11],np.float32),m); piernas=[(L,0,0)]+list(piernas)
    if g: cue=gira(cue,g,1770-X0,1050-Y0+d)
    arma(nom,s,[(sombra(lienzo(*piernas),cue),0,0),(cue,0,0)],cx)
def depie():
    c=np.asarray(Image.open(O+'de-pie.png').convert('RGBA')).copy(); c[Y0:Y1,X0:X1,3]=np.clip(LIMPIA[...,3],0,255); Image.fromarray(c,'RGBA').save(O+'de-pie-limpio.png')
POSES={'de-pie':depie,
 'paso-1':lambda:pose('paso-1',.97,[(IZ,0,-4),(trasera(DE,True),0,0)],g=-.7,bi=-2,mano=False),
 'paso-2':lambda:pose('paso-2',.94,[(DE,0,-4),(trasera(IZ,False),0,0)],g=.7,bi=1,mano=False,cx=1768),
 'cayendo-1':lambda:pose('cayendo-1',.92,[(corta(IZ,.93,-3,1737-X0),-4,0),(corta(DE,.93,3,1825-X0),4,0)],d=58,falda=.93,vuelo=1.03,cab=.99,bi=-6,bd=6,g=-1,cx=1765),
 'cayendo-2':lambda:pose('cayendo-2',.905,[(corta(IZ,.85,-6,1737-X0),-10,0),(corta(DE,.85,6,1825-X0),10,0)],d=118,falda=.78,vuelo=1.07,cab=.97,bi=-11,bd=10,g=1,cx=1763),
 # la persona (31-12): cae mirando al suelo; dos segundos; alza los brazos de rabia y grita al cielo
 'de-rodillas':lambda:pose('de-rodillas',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=192,falda=.62,vuelo=1.14,torso=.93,cab=.80,hunde=26,pelo=-60,oi=-14,od=14,bi=2,bd=-2,cx=1762),
 'alzando':lambda:pose('alzando',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=186,falda=.63,vuelo=1.14,torso=.98,cab=.92,hunde=4,pelo=60,oi=12,od=-12,bi=-84,bd=79,ci_=-58,cd=62,gr=1.22,alza=22,junta=4,alto=(52,-48,-49,45),cx=1762),
 'grito':lambda:pose('grito',.90,[(plegada(IZ,False,-4),0,0),(plegada(DE,True,4),0,0)],bajo=62,d=178,falda=.65,vuelo=1.14,torso=1.03,cab=.70,hunde=6,pelo=110,oi=58,od=-62,bi=-146,bd=143,ci_=-22,cd=26,gr=1.25,alza=52,junta=4,alto=(0,0,0,0),cx=1762)}
for n in [x for x in sys.argv[1:] if x in POSES] or POSES: POSES[n]()
import json   # cada pose guarda sus marcas junto a su imagen
for n,m in MARCAS.items(): json.dump(m,open(O+n+'.marcas.json','w'))
