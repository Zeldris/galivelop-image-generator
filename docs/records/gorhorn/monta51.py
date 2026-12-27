# monta51.py : mitad de arriba de la referencia (fig50.npy) sobre la escena p6a (#2256), que pone la pierna arrodillada, el brazo de la rama y el sitio
exec(open('cara46.py').read().split("E=os.path")[0])
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
S=lee('p6a.png',f'scale={W}:{H}',W,H).astype(np.float64); F=np.load('fig50.npy').astype(np.float64)
s,p0,q0=.97,(717,205),(815,243)
def lleva(I):
    u=np.clip((xx-q0[0])/s+p0[0],0,W-2); v=np.clip((yy-q0[1])/s+p0[1],0,H-2); i,j=u.astype(int),v.astype(int); f,g=(u-i)[...,None],(v-j)[...,None]
    return I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g
A=[(500,20),(1000,20),(1000,400),(948,430),(940,512),(900,512),(856,500),(826,492),(812,470),(800,486),(730,500),(680,492),(636,462),(628,420),(634,372),(620,318),(590,322),(540,318),(500,320)]
m=F[...,3]/255*np.clip(caja(poli(A,H,W).astype(np.float64),2),0,1)
C=np.clip(lleva(np.dstack([F[...,:3],m*255])),0,255); M=C[...,3]/255; C=C[...,:3]
# luz: la de la escena sobre su propio cuerpo (baja frecuencia), con el relieve de la referencia encima
cu=poli([(735,130),(790,95),(840,125),(870,140),(960,140),(1045,200),(1040,240),(1100,340),(1090,400),(1010,440),(1060,560),(1040,690),(940,690),(915,600),(850,650),(700,660),(700,540),(770,470),(745,390),(700,420),(640,420),(640,330),(625,280),(690,200),(735,190)],H,W).astype(np.float64)
cu=np.clip(cu,0,1); lum=np.array([.3,.59,.11])
def bl(I,w,r): return caja(I*w[...,None],r)/np.maximum(caja(w,r),2e-3)[...,None]
S2=np.minimum(S,205); Bs=.65*bl(S2,cu,16)+.35*bl(S2,cu,45)
Lr=(C@lum)[...,None]; Br=.45*bl(Lr,M,16)+.55*bl(Lr,M,60)
rel=(np.maximum(Lr,2)/np.maximum(Br,6)); rel=np.maximum(rel,.12); rel=np.where(rel>1.2,1.2+.75*np.tanh((rel-1.2)/1.1),rel)**1.25
ch=C/np.maximum(C.mean(-1,keepdims=True),1); ch=1+(ch/np.maximum(bl(ch,M,40),.2)-1)*(.8-.6*np.clip((rel-1.1)/.6,0,1))
gan=1.12+.35*np.clip(1-np.hypot(xx-800,(yy-210)*1.0)/260,0,1)[...,None]   # la cara, algo mas viva
N=Bs*rel*ch*gan; N=np.where(N>190,190+(N-190)*.35,N)
# sobras de la escena (brazalete y pelaje cercanos, pelo) -> fondo de al lado
Q=np.clip(caja(poli([(610,70),(1060,70),(1125,250),(1125,425),(1062,432),(1040,400),(900,330),(700,250),(600,240)],H,W).astype(np.float64),5)*1.5,0,1)[...,None]
B=np.where((xx>880)[...,None],np.roll(S,-215,1),np.roll(S,250,1)); w=np.clip((xx-840)/80,0,1)[...,None]
B=np.roll(S,250,1)*(1-w)+np.roll(S,-215,1)*w
Z=S*(1-Q)+B*Q; Z=Z*(1-M[...,None])+N*M[...,None]
if __name__=='__main__': np.save('m51.npy',M.astype(np.float32)); pon('gorhorn-p6-m51.png',Z); pon('z.png',Z)
