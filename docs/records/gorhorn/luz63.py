# luz59.py : hoguera por relieve (izquierda y abajo) + penumbra fria; brazo de la rama y piernas de la pasada, igualados al color de la referencia
exec(open('cuerpo58.py').read()); exec(open('cabeza63.py').read()); C,M,rim=corta(C,M)
FR=1.0
def pz(P,r): return g2(gr(poli(P,H,W),r))
bra=pz([(628,325),(742,322),(742,440),(700,470),(660,520),(655,590),(545,590),(545,520),(585,450),(600,395)],2); pie=pz([(690,478),(1052,425),(1084,470),(1084,560),(1062,712),(925,716),(900,668),(690,682),(684,560)],2)
fuS=np.clip(mu(fu,xx/2,yy/2),0,1); que=np.maximum(bra,pie)
# normales: volumen de la silueta + relieve medio de la propia imagen (a 1/4)
Mt=np.maximum(M,que*fuS)[::4,::4]; Lc=(C@lum)[::4,::4]*M[::4,::4]+(U@lum)[::4,::4]*(1-M[::4,::4])
hz=70*caja(Mt,34)+38*caja(Mt,14)+14*caja(Mt,5); ll=np.log(np.maximum(Lc,4)); hz=hz+3.2*(caja(ll,3)-caja(ll,18))*Mt+2.2*(caja(ll,1)-caja(ll,5))*Mt
gy,gx=np.gradient(hz); nz=1/np.sqrt(1+gx**2+gy**2); nx,ny=-gx*nz,-gy*nz
yq,xq=yy[::4,::4],xx[::4,::4]; dx,dy,dz=930-xq,1090-yq,330.; di=np.sqrt(dx*dx+dy*dy+dz*dz); ndl=(nx*dx+ny*dy+nz*dz)/di
fue=np.clip(ndl-.12,0,1)**1.15*(640/di)**1.25; fri=np.clip(.45+.40*nx-.55*ny,0,1)
fue=mu(caja(fue.astype(f4),1),xx/4,yy/4); fri=mu(caja(fri.astype(f4),2),xx/4,yy/4)
def luz(I,kf=1.0,ka=1.0):
    a=I*np.array([.60,.70,.86],f4)*(.72+.52*fri)[...,None]*ka+fri[...,None]**2*np.array([2.,5.,10.],f4)
    return a+I*np.array([4.1,2.0,.88],f4)*fue[...,None]*kf
def hombro(I,t0=105.,t1=205.):
    L=np.maximum(I@lum,1e-3); n=np.where(L>t0,t0+(t1-t0)*np.tanh((L-t0)/(t1-t0)),L); return I*(n/L)[...,None]
N=hombro(luz(C))
# canto claro de la referencia = luz directa del fuego
Lr=C@lum; can=np.clip((caja(Lr,2)-80)/110,0,1)*np.clip((1660-xx)/160,0,1); N=N*(1-can[...,None])+can[...,None]*(40+.78*Lr)[...,None]*(.45*C/np.maximum(Lr,1)[...,None]+.55*np.array([1.36,.80,.42],f4))*np.array([1.12,.90,.72],f4)
hie=np.clip((C[...,2]-C[...,0]-8)/25,0,1)*np.clip((Lr-80)/40,0,1); N=N*(1-hie[...,None])+C*np.array([.92,.93,.95],f4)*hie[...,None]
# brazo y piernas: fuera el naranja, a la gama de la referencia, y menos planos
def iguala(I):
    L=(I@lum)[...,None]; ch=I/np.maximum(L,3); ob=np.array([1.58,.80,.60],f4); ch=ch*.42+ob*.58
    hiq=L-caja(L,3); return np.clip(L+.35*hiq,0,None)*ch
S=iguala(U); al=np.clip((U@lum)/120,0,1); dist=np.clip((xx-1180)/700,0,1); S=S*(1.0-.30*dist)[...,None]+fri[...,None]**2*np.array([1.,4.,8.],f4)
cal=caja(np.clip((B[...,0]-B[...,2]+6)/14,0,1),1); ext=np.clip(caja(fuS,9)*3,0,1)*cal; S=np.where((que>.5)[...,None],S,S*.72); sc=(ext*np.maximum(que,1-pz([(480,440),(760,440),(760,767),(480,767)],3)))[...,None]; Z=B*(1-sc)+S*sc; Z=Z*(1-M[...,None])+N*M[...,None]
if __name__=='__main__' and 'NOPON' not in globals():
    pon('p6-abajo-init.png',Z[650:1418,1080:2424]); np.save('m59.npy',Z.astype(np.float16)); pon('gorhorn-p6-m59.png',Z); pon("z.png",Z[150:1418:1,1080:2424:1][::1,::1])
