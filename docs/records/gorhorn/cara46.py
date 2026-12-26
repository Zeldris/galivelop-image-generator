# cara46.py : dos imagenes iniciales para la cara de la hoguera (q2247): A, cara de referencia girada y reiluminada; B, solo los colmillos
import numpy as np, os
exec(open('colmillos44.py').read().split("S=R+")[0])
W,H=1344,768
def caja(m,r):
    for _ in range(3):
        for ax in(0,1):
            p=[(0,0)]*m.ndim; p[ax]=(r+1,r); c=np.cumsum(np.pad(m,p,'edge'),ax); n=m.shape[ax]
            m=(np.take(c,np.arange(2*r+1,2*r+1+n),ax)-np.take(c,np.arange(n),ax))/(2*r+1)
    return m
E=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p3-hoguera-a/@panorama/attempts/q2247.raw.png')
S=lee(E,f'crop=448:256:560:40,scale={W}:{H}:flags=lanczos',W,H)
C=lee('gorhorn-p1-colmillos.png','crop=520:520:1060:70,scale=780:780:flags=lanczos',780,780)   # panel de referencia
pan=lambda P:[(x+150,y+15) for x,y in P]     # panel (260 px desde 610,45 a 3x) -> lienzo (560,40 a 3x)
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
def lleva(I,p0,q0,ang,s,espejo=1):
    a=np.deg2rad(ang); dx,dy=(xx-q0[0])/s,(yy-q0[1])/s
    u=(np.cos(a)*dx+np.sin(a)*dy)*espejo+p0[0]; v=-np.sin(a)*dx+np.cos(a)*dy+p0[1]
    ok=(u>=0)&(u<778)&(v>=0)&(v<778); u=np.clip(u,0,777); v=np.clip(v,0,777); i,j=u.astype(int),v.astype(int); f,g=u-i,v-j
    if I.ndim==3: f,g=f[...,None],g[...,None]
    r=I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g
    return r*(ok[...,None] if I.ndim==3 else ok)
def tapa(A,P,dx,dy,r=5):
    g=np.clip(caja(poli(P,H,W).astype(np.float64),r)*2,0,1)[...,None]; return A*(1-g)+np.roll(A,(-dy,-dx),(0,1))*g
# fuera los colmillos de la escena (el lejano, con pelaje de la izquierda; el cercano, con barba)
F=S.copy()
F=tapa(F,pan([(95,645),(215,640),(215,705),(95,705)]),30,-75,4)
F=tapa(F,pan([(290,515),(228,560),(165,630),(85,640),(75,700),(180,715),(270,700),(308,620),(306,540)]),-150,-10,6)
F=tapa(F,pan([(388,500),(425,493),(475,560),(503,610),(485,672),(408,675),(405,630),(415,600),(393,560)]),82,-20)
lej=[(192,325),(205,322),(228,375),(262,398),(312,385),(315,412),(285,432),(240,422),(210,395)]
cer=[(378,302),(395,312),(412,352),(418,392),(400,403),(372,385),(352,358),(350,335)]
mk=lambda P,r:np.clip(caja(poli(P,780,780).astype(np.float64),r),0,1)
Ml,Mn=mk(lej,1),mk(cer,1); t=np.array([.78,.76,.78])
def baja(I,w,r): return caja(I*w[...,None],r)/np.maximum(caja(w,r),1e-3)[...,None]
rng=np.random.default_rng(2)
# A : cabeza entera de la referencia, girada hacia el fuego
cab=[(335,140),(330,85),(400,45),(500,32),(590,52),(660,100),(705,142),(745,215),(735,330),(690,430),(650,560),(600,640),(540,560),(490,500),(400,525),(315,525),(283,475),(300,415),(306,365),(322,315),(326,265),(316,205),(320,165)]
fila=np.median(S[:,:150],1); fila=caja(fila[:,None],12); cielo=np.repeat(fila,W,1)+caja(rng.normal(size=(H,W,1)),1)*5
Q=np.clip(caja(poli(pan([(150,400),(140,230),(190,90),(290,30),(400,12),(500,45),(560,120),(610,190),(600,400)]),H,W).astype(np.float64),4)*1.6,0,1)[...,None]
Z=F*(1-Q)+cielo*Q
Z=tapa(Z,pan([(185,500),(345,500),(345,700),(185,700)]),-175,0,8); Z=tapa(Z,pan([(175,425),(230,400),(345,385),(345,530),(180,530)]),-60,150,6)
K=dict(p0=(430,190),q0=pan([(400,335)])[0],ang=-24,s=1.14)
c=lleva(C,**K); m=np.clip(lleva(mk(cab,5),**K),0,1)
lp=C[poli([(350,130),(500,120),(500,260),(350,290)],780,780)]; ls=S[poli(pan([(230,220),(420,230),(440,400),(260,420)]),H,W)]
g=np.median(ls,0)/np.median(lp,0); h=np.clip((yy-160)/420,0,1)[...,None]   # frio y oscuro arriba, fuego abajo
c2=c*g*((1-h)*np.array([.62,.85,1.05])+h*np.array([1.25,1.0,.80])); c2=np.minimum(c2,150+.2*c2)
A=Z*(1-m[...,None])+c2*m[...,None]
for M in(Ml,Mn): n=lleva(M,**K)[...,None]; A=A*(1-n)+c*t*n
pon(R+'init-p4-cara-a.png',A)
# B : la cara de la escena con los colmillos de la referencia
B=F.copy()
for M,p0,q0,an,s in((Ml,(308,400),pan([(290,592)])[0],14,.72),(Mn,(398,395),pan([(412,592)])[0],-2,1.0)):
    k=dict(p0=p0,q0=q0,ang=an,s=s); x=lleva(C,**k); n=lleva(M,**k)[...,None]; B=B*(1-n)+x*t*n
pon(R+'init-p4-cara-b.png',B)
