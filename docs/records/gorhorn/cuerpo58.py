# cuerpo58.py : mitad de arriba ORIGINAL de la referencia (2688) sobre la pasada #2258; luz de hoguera segun el relieve, sin tenir
exec(open('cara46.py').read().split("E=os.path")[0])
W2,H2=2*W,2*H; f4=np.float32
U=lee('p6u.png',f'scale={W2}:{H2}:flags=lanczos',W2,H2).astype(f4); R=lee('gorhorn-p1-colmillos.png',f'scale={W2}:{H2}',W2,H2).astype(f4)
F=np.load('fig50.npy').astype(f4)[...,3]/255; fu=np.load('fig54.npy').astype(f4)
s,p0,q0=.97,(717,205),(815,243); yy,xx=np.mgrid[0:H2,0:W2].astype(f4); lum=np.array([.3,.59,.11],f4)
def mu(I,u,v):
    u=np.clip(u,0,I.shape[1]-1.01); v=np.clip(v,0,I.shape[0]-1.01); i,j=u.astype(int),v.astype(int); f,g=u-i,v-j
    if I.ndim==3: f,g=f[...,None],g[...,None]
    return (I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g).astype(f4)
A=[(500,20),(1000,20),(1000,400),(948,430),(940,512),(900,512),(856,500),(826,492),(812,470),(800,486),(730,500),(680,492),(636,462),(628,420),(634,372),(620,318),(590,322),(540,318),(500,320)]
m0=F*np.clip(caja(poli(A,H,W).astype(np.float64),2),0,1).astype(f4)
u=(xx/2-q0[0])/s+p0[0]; v=(yy/2-q0[1])/s+p0[1]; C=mu(R,u*2,v*2); M=mu(m0,u,v); M=np.clip((M-.25)/.6,0,1)
def gr(m,r): return np.clip(caja(m.astype(f4),r),0,1)
def g2(m): return mu(m.astype(f4),xx/2,yy/2)
# colmillo lejano: solo marfil (fuera la roca de dentro de la curva)
def pw(P,r): return np.clip(caja(poli([(1300+x,130+y) for x,y in P],H2,W2).astype(f4),r),0,1)
col=pw([(94,242),(98,243),(102,256),(111,270),(127,281),(146,284),(164,276),(176,272),(176,292),(160,299),(142,303),(122,298),(106,283),(97,264)],1)
lx,ly=xx-1300,yy-130; zc=(lx<172)&(ly>236)&(ly<306)&(lx>60); M=np.where(zc,np.maximum(col,M*np.clip((lx-169)/4,0,1)),M)
# pieles, espalda y pelo de atras: el borde lo pone la pasada (que tiene pelo suelto de verdad)
atr=g2(gr(poli([(905,120),(1120,150),(1120,330),(1030,330),(960,215),(880,200),(850,150)],H,W),6)); izq=g2(gr(poli([(590,215),(722,215),(735,370),(590,370)],H,W),4))
Me=np.clip((caja(M,9)-.62)/.36,0,1); b=np.maximum(atr,izq); M=M*(1-b)+np.minimum(M,Me)*b
# fondo: la propia pasada; solo se limpia delante de la cara (colmillos y cristal inventados)
zf=pw([(88,235),(140,205),(150,60),(172,30),(186,225),(190,262),(176,300),(160,322),(120,318),(88,285)],4)[...,None]
B=U*(1-zf)+np.roll(U,95,1)*zf
