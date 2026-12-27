# cielo54.py : cielo de Helek Sirik (sin luna, estrellas, cinturon diagonal de polvo de cristal perlado) y su reflejo; piel del torso al tono del brazo
exec(open('monta53.py').read().split("if __name__")[0])
yy,xx=np.mgrid[0:H,0:W].astype(np.float64); rng=np.random.default_rng(11); M=np.load('m51.npy').astype(np.float64)
bra=poli([(640,325),(735,325),(735,430),(690,480),(645,520),(630,590),(555,590),(545,520),(590,450),(606,395)],H,W).astype(np.float64)
pie=poli([(700,470),(1050,430),(1078,560),(1060,700),(940,712),(900,660),(700,675),(690,560)],H,W).astype(np.float64)
fig=np.clip(np.maximum(np.maximum(M,caja(bra,1)),caja(pie,1)),0,1)[...,None]
# piel del torso y la cara al tono del brazo
def tono(P,W0): q=(poli(P,H,W)&(W0>.9)); return np.median(Z[q],0)
br=tono([(650,370),(700,370),(690,430),(640,470)],np.ones((H,W))); to=tono([(780,340),(900,340),(900,430),(780,430)],M); k=(br/br.sum())/(to/to.sum()); print('brazo',br,'torso',to,k)
sat=np.clip(((Z[...,0]-Z[...,2])/np.maximum(Z[...,0],1)-.35)/.25,0,1)[...,None]*M[...,None]; Z=Z*(1+(np.clip(k,.75,1.4)-1)*.8*sat)
# cielo base sin costuras
fila=np.median(Z[:,20:560],1); fila=np.dstack([caja(fila[:,[c]],6) for c in range(3)])[:,0]; hor=446.
base=np.repeat(fila[:,None],W,1)*np.array([.95,.95,1.0])
base=base*(1-.35*np.clip((xx-700)/640,0,1))[...,None]
cie=np.clip((430-yy)/14,0,1)*np.clip((xx-520)/90,0,1); cie=cie[...,None]
Z=Z*(1-cie*(1-fig))+(base+rng.normal(size=(H,W,1))*2)*cie*(1-fig)
# cinturon: franja de abajo-izquierda a arriba-derecha
def ruido(r,s): 
    n=caja(rng.normal(size=(H,W)),r); return n/n.std()*s
d=((yy-250)+(xx-560)*.42)/np.hypot(1,.42)            # distancia a la recta
d=d+ruido(40,16)+ruido(14,6); anc=78
f=np.exp(-.5*(d/anc)**2)*.55+np.exp(-.5*((d+8)/30)**2)*.55
f=f*np.clip(.8+ruido(26,.22)+ruido(9,.16)+ruido(3,.10),.1,2)
osc=np.exp(-.5*((d-22+ruido(18,7))/9)**2)*np.clip(.5+ruido(24,.5),0,1); f=f*(1-.55*osc)
grano=np.clip(rng.normal(size=(H,W)),1.4,None)-1.4; f2=f*(1+1.2*caja(grano,0))
est=(rng.random((H,W))<(.0009+.010*np.clip(f,0,1.2)))*rng.gamma(1.2,60,(H,W))
est=est+caja(est,1)*1.6
grande=np.zeros((H,W)); 
for _ in range(55):
    x,y=rng.integers(5,W-5),rng.integers(5,400); grande[y,x]=rng.uniform(900,2600)
est=est+caja(grande,1)*.55
alt=np.clip((425-yy)/90,0,1)
luz=(f2*62*alt)[...,None]*np.array([.86,.98,1.12])+(np.minimum(est,190)*np.clip((420-yy)/40,0,1))[...,None]*np.array([.92,.97,1.05])
Z=Z+luz*(1-fig)
# reflejo en el hielo negro
j=np.clip(hor-(yy-hor)*1.25,0,H-1).astype(int); ref=caja((f*62*np.clip((425-yy)/90,0,1)),5)[j,xx.astype(int)]
hie=np.clip((yy-455)/25,0,1)*np.clip((640-yy)/120,.15,1); hie=hie*(1-np.clip(caja(poli([(150,600),(330,480),(520,470),(700,640),(700,767),(150,767)],H,W).astype(np.float64),12)*1.3,0,1))
Z=Z+(ref*hie*.55)[...,None]*np.array([.86,.98,1.1])*(1-fig)
if __name__=='__main__': np.save('fig54.npy',fig[...,0].astype(np.float32)); pon('gorhorn-p6-m54.png',Z); pon('z.png',Z)
