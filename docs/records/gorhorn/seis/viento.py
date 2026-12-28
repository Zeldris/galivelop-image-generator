# viento por pieza (docs/metodo-fluidos.md): empuje en la punta = largo libre x coge; la tela grande va en capa propia y ondea.
# Sale pelo-a/b/c (tres fases) y viento.mp4; fuera de las zonas, los pixeles de la 3.
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); S=D+'pendiente/viento/'
a=np.asarray(Image.open(D+'tarkor-3-gorhorn-hoy.png').convert('RGB')).astype(np.float32)
H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def mascara(P,crece,difumina):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(P,fill=255)
    if crece: m=m.filter(ImageFilter.MaxFilter(crece))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(difumina))).astype(np.float32)/255
COGE={'tela':.15}
FALDON=[(1340,975),(1510,970),(1508,1020),(1502,1110),(1495,1200),(1500,1280),(1480,1345),(1482,1388),(1500,1455),(1462,1462),(1448,1390),(1450,1360),(1420,1355),(1405,1370),(1398,1420),(1400,1462),(1360,1466),(1352,1400),(1350,1360),(1335,1320),(1308,1310),(1315,1270),(1312,1220),(1322,1130),(1328,1045)]
y0,y1=975,1448; AMP=COGE['tela']*(y1-y0)
alfa=mascara(FALDON,3,1.2)
# lo que hay detras del faldon: se rellena fila a fila entre lo de la izquierda y lo de la derecha, con su grano
placa=a.copy(); hueco=(mascara(FALDON,9,0)>.5)&~((X<1312)&(Y<1345))
# color de alrededor por difusion (de gruesa a fina) y el grano de la roca de la derecha
Z=(slice(940,1500),slice(1260,1580)); h=hueco[Z][...,None]; z=a[Z].copy(); z[h[...,0]]=z[~h[...,0]].mean(0)
def borroso(x,r): return np.asarray(Image.fromarray(np.clip(x,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
for r in (32,16,8,4,2):
    for _ in range(25): z=np.where(h,borroso(z,r),z)
otro=a[Z[0],slice(Z[1].start+230,Z[1].stop+230)]
placa[Z]=np.where(h,np.clip(z+np.clip(otro-borroso(otro,3),-9,9),0,255),a[Z])
# bajo la tela, solo se mueve lo que se distingue de la roca (los flecos, no rectangulos de suelo)
dif=np.clip((np.abs(a-placa).sum(2)-18)/30,0,1)
# el contorno original de la tela queda entero
propio=mascara([(1340,975),(1510,970),(1508,1020),(1502,1110),(1495,1200),(1500,1280),(1480,1345),(1482,1388),(1465,1390),(1450,1360),(1420,1355),(1405,1370),(1398,1420),(1380,1420),(1360,1448),(1352,1400),(1350,1360),(1335,1320),(1308,1310),(1315,1270),(1312,1220),(1322,1130),(1328,1045)],3,1.2)
alfa=np.where(Y>1385,np.maximum(propio,alfa*dif),alfa)
def muestra(img,x,y):
    x=np.clip(x,0,W-1); y=np.clip(y,0,H-1); xa=x.astype(int); ya=y.astype(int); xb=np.minimum(xa+1,W-1); yb=np.minimum(ya+1,H-1)
    fx=x-xa; fy=y-ya
    if img.ndim==3: fx=fx[...,None]; fy=fy[...,None]
    return img[ya,xa]*(1-fx)*(1-fy)+img[ya,xb]*fx*(1-fy)+img[yb,xa]*(1-fx)*fy+img[yb,xb]*fx*fy
# cada pieza pequeña, recortada en su capa: (contorno, sujecion, punta, empuje en la punta (x,y), fase en vueltas)
CAPAS=[([(1243,425),(1285,425),(1292,500),(1298,600),(1312,678),(1290,684),(1260,662),(1222,678),(1225,620),(1240,540)],(1265,430),(1265,678),(5,-12),0.),
       ([(1425,330),(1500,322),(1518,420),(1524,520),(1526,640),(1510,700),(1502,772),(1490,776),(1478,730),(1462,700),(1456,620),(1440,540),(1422,470)],(1465,330),(1492,772),(11,-2),.22),
       ([(1022,512),(1080,455),(1125,430),(1150,450),(1140,520),(1120,592),(1108,606),(1095,560),(1065,540),(1025,546)],(1145,450),(1025,540),(3,-11),.1),
       ([(1690,350),(1760,355),(1830,370),(1870,420),(1905,455),(1936,528),(1915,536),(1870,490),(1842,542),(1808,562),(1795,510),(1760,480),(1700,470),(1672,420)],(1680,380),(1930,520),(8,-11),.35)]
def capa(P,A,T,empuje,f):
    xs=[q[0] for q in P]; ys=[q[1] for q in P]
    K=(slice(min(ys)-45,max(ys)+45),slice(min(xs)-45,max(xs)+45))
    hu=(mascara(P,7,0)[K]>.5)[...,None]; z=a[K].copy(); z[hu[...,0]]=z[~hu[...,0]].mean(0)
    for r in (16,8,4,2):
        for _ in range(25): z=np.where(hu,borroso(z,r),z)
    fondo=np.where(hu,z,a[K])
    # solo lo que se distingue de lo que hay detras: la piel se queda fuera
    al=mascara(P,3,1.5)[K]*np.clip((np.abs(a[K]-fondo).sum(2)-12)/30,0,1)
    ux,uy=T[0]-A[0],T[1]-A[1]; s=np.clip(((X[K]-A[0])*ux+(Y[K]-A[1])*uy)/(ux*ux+uy*uy),0,1)**1.6
    return K,fondo,al,s,empuje,f
def pon(out,c,t):
    K,fondo,al,s,(ex,ey),f=c
    g=.6+.4*np.sin(2*np.pi*(t-f))
    h,w=al.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); sx=xx-ex*g*s; sy=yy-ey*g*s
    def m(img):
        x=np.clip(sx,0,w-1); y=np.clip(sy,0,h-1); xa=x.astype(int); ya=y.astype(int); xb=np.minimum(xa+1,w-1); yb=np.minimum(ya+1,h-1)
        fx=x-xa; fy=y-ya
        if img.ndim==3: fx=fx[...,None]; fy=fy[...,None]
        return img[ya,xa]*(1-fx)*(1-fy)+img[ya,xb]*fx*(1-fy)+img[yb,xa]*(1-fx)*fy+img[yb,xb]*fx*fy
    nal=m(al); col=m(a[K]); base=out[K]*(1-al[...,None])+fondo*al[...,None]
    out[K]=base*(1-nal[...,None])+col*nal[...,None]
def borroso(x,r): return np.asarray(Image.fromarray(np.clip(x,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
CAPAS=[capa(*c) for c in CAPAS]
# caja que contiene todo lo que se mueve
B=(slice(250,1500),slice(980,1980)); bx,by=X[B],Y[B]
def fase(t):
    r=a[B].copy()
    # faldon: cintura quieta, onda que baja hasta la punta
    s=np.clip((by-y0)/(y1-y0),0,1); w=2*np.pi*(t-1.1*s-.25*(bx-1410)/200)
    tx=AMP*s**1.4*(.6+.4*np.sin(w)); ty=-.45*AMP*s**2*(.55+.45*np.sin(w-1.2))
    sx,sy=bx-tx,by-ty; al=muestra(alfa,sx,sy); tela=muestra(a,sx,sy)*(1+.30*np.clip(s*2,0,1)*np.cos(w))[...,None]
    zona=(mascara(FALDON,9,0)[B]>.5)|(al>.003)
    fondo=np.where((mascara(FALDON,9,2)[B])[...,None]>0,placa[B]*mascara(FALDON,9,2)[B][...,None]+r*(1-mascara(FALDON,9,2)[B][...,None]),r)
    r=np.where(zona[...,None],fondo*(1-al[...,None])+np.clip(tela,0,255)*al[...,None],r)
    out=a.copy(); out[B]=r
    for c in CAPAS: pon(out,c,t)
    return np.rint(np.clip(out,0,255)).astype(np.uint8)
for n,t in(('pelo-a',0.),('pelo-b',1/3),('pelo-c',2/3)): Image.fromarray(fase(t)).save(S+n+'.png')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','loop=loop=4:size=48','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',S+'viento.mp4'],stdin=subprocess.PIPE)
for i in range(48): p.stdin.write(fase(i/48).tobytes())
p.stdin.close(); print('ffmpeg',p.wait())
C=(slice(900,1500),slice(1180,1680))
Image.fromarray(np.hstack([a[C].astype(np.uint8)]+[fase(t)[C] for t in(0,1/3,2/3)])).save(os.path.expanduser('~/.cache/gvt/gorhorn2/viento/hoja-faldon.png'))
