# cara55.py : cara, colmillos y bigote de la referencia (2688) sobre la pasada #2258, con la luz de baja frecuencia de la propia pasada
exec(open('cara46.py').read().split("E=os.path")[0])
W2,H2=2*W,2*H; X0,Y0,X1,Y1=1300,130,1860,640            # ventana de trabajo, en 2688
U=lee('p6u.png',f'scale={W2}:{H2}:flags=lanczos',W2,H2).astype(np.float64); R=lee('gorhorn-p1-colmillos.png',f'scale={W2}:{H2}',W2,H2).astype(np.float64); F=np.load('fig50.npy').astype(np.float64)[...,3]/255
s,p0,q0=.97,(717,205),(815,243); h,w=Y1-Y0,X1-X0; yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float64)
def muestra(I,u,v):
    u=np.clip(u,0,I.shape[1]-2); v=np.clip(v,0,I.shape[0]-2); i,j=u.astype(int),v.astype(int); f,g=(u-i),(v-j)
    if I.ndim==3: f,g=f[...,None],g[...,None]
    return I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g
u=(xx/2-q0[0])/s+p0[0]; v=(yy/2-q0[1])/s+p0[1]
C=muestra(R,u*2,v*2); mf=muestra(F,u,v); V=U[Y0:Y1,X0:X1].copy()
def pol(P,r): return np.clip(caja(poli([(2*x-X0,2*y-Y0) for x,y in P],h,w).astype(np.float64),r),0,1)

lp=lambda P,r: np.clip(caja(poli(P,h,w).astype(np.float64),r),0,1)
ly,lx=np.mgrid[0:h,0:w]; lum=np.array([.3,.59,.11]); Lc=C@lum; Lu=V@lum
# colmillo lejano: solo marfil (fuera el resto de la roca que quedo dentro de la curva)
zc=(lx<172)&(ly>236)&(ly<306-(lx-120)*0); sat=(C[...,0]-C[...,2])/np.maximum(C[...,0],1); marf=caja(((sat<.60)&(Lc>58)).astype(np.float64),1)
col=lp([(94,242),(98,243),(102,256),(111,270),(127,281),(146,284),(164,276),(176,272),(176,292),(160,299),(142,303),(122,298),(106,283),(97,264)],1); mm=np.where(zc,np.maximum(col,mf*np.clip((lx-169)/4,0,1)),mf)
Mz=lp([(80,230),(160,215),(158,120),(175,50),(262,25),(400,55),(450,110),(420,205),(352,222),(338,300),(332,375),(262,372),(215,392),(150,388),(135,330),(80,320)],7)*mm
# fondo limpio donde estaban los colmillos y el cristal inventado
zf=lp([(88,235),(140,205),(172,205),(186,225),(190,262),(176,300),(160,322),(120,318),(88,285)],4)[...,None]
cie=U[Y0:Y1,X0-95:X1-95]; B=V*(1-zf)+cie*zf
# luz de la pasada: solo cabeza, en baja frecuencia; sin colmillos ni collar
cab=lp([(170,110),(215,70),(290,58),(360,85),(400,135),(425,125),(400,195),(350,215),(340,380),(200,385),(150,360),(160,300),(178,270),(178,200),(165,160)],2)
wu=cab*np.clip((190-Lu)/40,0,1); wc=cab*mf*np.clip((150-Lc)/40,0,1)
def bl(I,q,r): return caja(I*q[...,None],r)/np.maximum(caja(q,r),1e-3)[...,None]
Gu=.5*bl(V,wu,14)+.5*bl(V,wu,45); Gc=.5*bl(C,wc,14)+.5*bl(C,wc,45); G=Gu/np.maximum(Gc,5); G=np.clip(G,.35,3.2)
# el hielo y el pelo negro no toman todo el naranja del fuego
g0=(G@lum)[...,None]; pelo=np.clip((C[...,2]-C[...,0]*.82)/14,0,1); pelo=caja(pelo,2)[...,None]; G=g0+(G-g0)*(1-.22*pelo)
hie=lp([(196,222),(214,220),(222,238),(216,260),(196,258)],2)[...,None]*np.clip((C[...,2:3]-C[...,0:1])/30,0,1); G=G*(1-hie)+hie*np.array([.95,.95,.95])
N=C*G; ln=(N@lum)[...,None]; t=150.; k=np.where(ln>t,(t+(235-t)*np.tanh((ln-t)/(235-t)))/np.maximum(ln,1),1); N=N*k
# el canto claro de la izquierda pasa a luz de hoguera
can=np.clip((Lc-105)/60,0,1)*np.clip((200-lx)/30,0,1)*(1-zc)*(ly<232); N=N*(1-can[...,None])+(np.minimum(N,200)@lum)[...,None]*np.array([1.28,.80,.42])*can[...,None]*.85+0
# fondo de la nota: grano de la pasada
bar=lp([(125,296),(172,296),(188,335),(176,385),(120,385)],5)[...,None]; ln=(N@lum)[...,None]; cu=Gu/np.maximum((Gu@lum)[...,None],1); cu=1+(cu-1)*.55; N=N*(1-bar)+bar*np.where(ln>45,45+(ln-45)*.42,ln)*cu
mar=np.clip((Lc-85)/40,0,1)*lp([(90,238),(100,238),(130,280),(168,272),(172,295),(140,306),(95,280)],1); mar=np.maximum(mar,np.clip((Lc-85)/40,0,1)*lp([(196,250),(236,250),(238,292),(205,290)],2)*(1-hie[...,0])); ln=(N@lum)[...,None]; N=N*(1-mar[...,None])+np.minimum(ln*.86,178)*np.array([1.17,.98,.68])*mar[...,None]
N=N+np.random.default_rng(5).normal(size=(h,w,1))*2.2
Z=B*(1-Mz[...,None])+N*Mz[...,None]; T=U.copy(); T[Y0:Y1,X0:X1]=Z
if __name__=='__main__':
    np.save('m55.npy',T.astype(np.float32)); pon('gorhorn-p6-m55.png',T); pon('z.png',np.clip(np.hstack([V,Z,C]),0,255))
    print('NaN',np.isnan(T).sum())
