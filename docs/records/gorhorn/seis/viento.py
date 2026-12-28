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
COGE={'tela':.15,'plumas':.05,'pelo':.04}
# (material, poligono, y del anclaje, y de la punta, fase en vueltas)
SUELTO=[('pelo',[(1215,430),(1330,400),(1340,640),(1300,790),(1225,770),(1200,600)],420,790,0.),
        ('pelo',[(1420,330),(1535,300),(1550,520),(1525,790),(1450,780),(1425,560)],320,790,.27),
        ('plumas',[(1010,480),(1100,360),(1215,380),(1210,500),(1130,620),(1000,570)],370,600,.13),
        ('plumas',[(1590,300),(1720,260),(1900,370),(1950,540),(1820,540),(1690,470),(1590,430)],270,520,.41)]
FALDON=[(1340,975),(1510,970),(1508,1020),(1502,1110),(1495,1200),(1500,1280),(1480,1345),(1482,1388),(1500,1455),(1462,1462),(1448,1390),(1450,1360),(1420,1355),(1405,1370),(1398,1420),(1400,1462),(1360,1466),(1352,1400),(1350,1360),(1335,1320),(1308,1310),(1315,1270),(1312,1220),(1322,1130),(1328,1045)]
y0,y1=975,1448; AMP=COGE['tela']*(y1-y0)
alfa=mascara(FALDON,3,1.2)
# lo que hay detras del faldon: se rellena fila a fila entre lo de la izquierda y lo de la derecha, con su grano
placa=a.copy(); hueco=(mascara(FALDON,9,0)>.5)&~((X<1312)&(Y<1345)); rng=np.random.default_rng(3)
for y in np.where(hueco.any(1))[0]:
    xs=np.where(hueco[y])[0]; i,j=xs[0],xs[-1]+1; n=j-i
    iz=a[y,i-n:i][::-1]; de=a[y,j:j+n][::-1]; t=np.linspace(0,1,n)[:,None]; t=t*t*(3-2*t); placa[y,i:j]=a[y,j:j+n] if y>1270 else iz*(1-t)+de*t
def muestra(img,x,y):
    x=np.clip(x,0,W-1); y=np.clip(y,0,H-1); xa=x.astype(int); ya=y.astype(int); xb=np.minimum(xa+1,W-1); yb=np.minimum(ya+1,H-1)
    fx=x-xa; fy=y-ya
    if img.ndim==3: fx=fx[...,None]; fy=fy[...,None]
    return img[ya,xa]*(1-fx)*(1-fy)+img[ya,xb]*fx*(1-fy)+img[yb,xa]*(1-fx)*fy+img[yb,xb]*fx*fy
# pelo izq. (de cara: sube), trenzas (resguardadas: vaiven), plumas izq. (de cara), plumas der. (aire libre: se van)
RUMBO=[(.35,-1.,1.,.35),(.6,-.2,.5,.9),(.4,-.9,1.,.35),(1.,-.15,1.,.35)]
piezas=[]
for mat,P,p0,p1,f in SUELTO:
    m=mascara(P,21,16); m[m<.01]=0; t=np.clip((Y-p0)/(p1-p0),0,1)**1.2
    piezas.append((m*t*COGE[mat]*(p1-p0),f,RUMBO[len(piezas)]))
# caja que contiene todo lo que se mueve
B=(slice(250,1500),slice(980,1980)); bx,by=X[B],Y[B]
def fase(t):
    dx=np.zeros_like(bx); dy=np.zeros_like(bx); U=np.zeros(bx.shape,bool)
    for m,f,(vx,vy,g,v) in piezas:
        o=g*(1-v+v*np.sin(2*np.pi*(t-f)-(bx-1000)/250+(by-400)/90)); dx+=m[B]*o*vx; dy+=m[B]*o*vy; U|=m[B]>0
    r=np.where(U[...,None],muestra(a,bx-dx,by-dy),a[B])
    # faldon: cintura quieta, onda que baja hasta la punta
    s=np.clip((by-y0)/(y1-y0),0,1); w=2*np.pi*(t-1.1*s-.25*(bx-1410)/200)
    tx=AMP*s**1.4*(.6+.4*np.sin(w)); ty=-.45*AMP*s**2*(.55+.45*np.sin(w-1.2))
    sx,sy=bx-tx,by-ty; al=muestra(alfa,sx,sy); tela=muestra(a,sx,sy)*(1+.30*np.clip(s*2,0,1)*np.cos(w))[...,None]
    zona=(mascara(FALDON,9,0)[B]>.5)|(al>.003)
    fondo=np.where((mascara(FALDON,9,2)[B])[...,None]>0,placa[B]*mascara(FALDON,9,2)[B][...,None]+r*(1-mascara(FALDON,9,2)[B][...,None]),r)
    r=np.where(zona[...,None],fondo*(1-al[...,None])+np.clip(tela,0,255)*al[...,None],r)
    out=a.copy(); out[B]=r; return np.rint(out).astype(np.uint8)
for n,t in(('pelo-a',0.),('pelo-b',1/3),('pelo-c',2/3)): Image.fromarray(fase(t)).save(S+n+'.png')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','loop=loop=4:size=48','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',S+'viento.mp4'],stdin=subprocess.PIPE)
for i in range(48): p.stdin.write(fase(i/48).tobytes())
p.stdin.close(); print('ffmpeg',p.wait())
C=(slice(900,1500),slice(1180,1680))
Image.fromarray(np.hstack([a[C].astype(np.uint8)]+[fase(t)[C] for t in(0,1/3,2/3)])).save(os.path.expanduser('~/.cache/gvt/gorhorn2/viento/hoja-faldon.png'))
