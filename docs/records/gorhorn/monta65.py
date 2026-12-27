# monta65.py : cielo a tamano real + tramos de suelo y horizonte de cerca + figura; una sola luz y una sola curva para todo
exec(open('monta64.py').read()); import os
Q=np.load('cielo64.npy').astype(f4); T=np.zeros((768,W2,3),f4); wT=np.zeros((768,W2,1),f4)
for n,x in(('a',0),('b',672),('c',1344)):
    p=f'p6-fondo-{n}.png'; p=p if os.path.exists(p) else f'init-p6-fondo-{n}.png'; g=lee(p,'scale=1344:768',1344,768).astype(f4)
    X=np.arange(1344,dtype=f4); w=np.minimum(1 if n=='a' else np.clip((X-300)/70,0,1),1 if n=='c' else np.clip((1040-X)/70,0,1))
    w=w+np.zeros(1344,f4); T[:,x:x+1344]+=g*w[None,:,None]; wT[:,x:x+1344]+=w[None,:,None]
T/=np.maximum(wT,1e-3)
fig=np.clip(np.maximum(fuS,M),0,1)
# cresta por columnas: de la orilla hacia arriba mientras sea roca oscura; bajo los cristales y la figura se interpola
Lt=caja(T@lum,2); UM=25.; col_=[]; Y0=896-768
for x in range(0,W2,8):
    c=Lt[:Y0-14,x]; bad=(fig[768:896,x].max()>.05) or Lt[Y0-60:Y0-14,x].max()>60
    k=np.where(c[::-1]>UM)[0]; col_.append(np.nan if bad else (Y0-14-(k[0] if len(k) else Y0-14)))
col_=np.array(col_); ix=np.arange(len(col_)); ok=~np.isnan(col_); cr=np.interp(ix,ix[ok],col_[ok]); cr=np.array([np.median(cr[max(0,i-1):i+2]) for i in ix]); cr=768+np.interp(np.arange(W2),ix*8+4,cr)
mon=np.clip((yy-cr[None]+1)/2,0,1)
B=Q*(1-mon[...,None]); G=np.zeros_like(Q); G[768:]=T; G[:768]=Q[:768]; B=B+G*mon[...,None]
# bruma fria al pie de las montanas: la transicion entre cielo y suelo
bru=np.exp(-((yy-(cr[None]+902)/2-14)/34)**2)*mon*(yy<930); B=B*(1-.16*bru[...,None])+np.array([44,62,80],f4)*.16*bru[...,None]
# pieles sueltas: figura de la pasada solo en su borde
cab=np.clip((1775-xx)/8,0,1)*np.clip((xx-1335)/5,0,1)*np.clip((455-yy)/12,0,1); sc=sc*(1-cab[...,None]); ver_=np.clip((U[...,1]-U[...,0]-2)/8,0,1); fe=np.clip((caja(fuS,1)-.5)/.4,0,1)*(yy<900)*(1-cab)*(1-ver_*(1-np.clip(caja(fuS,7)*3-2,0,1))); sc=np.where((yy<900)[...,None],np.minimum(sc,np.maximum(fe,mg[...,0])[...,None]),sc); B=B*(1-fe[...,None])+U*fe[...,None]
# el fuego alumbra el hielo; la figura le hace sombra
sue=np.clip((yy-910)/40,0,1); r2=((xx-930)/520)**2+((yy-1290)/190)**2; lf=1/(1+2.2*r2)*sue
B=B*(1+lf[...,None]*np.array([1.15,.42,.05],f4)*np.clip(1.2-B.max(2)/170,0,1)[...,None])
base=B*(1-sc)+S*sc; base=base*(1-mg)+Y*mg
# figura: negros y frio de la noche en lo que no da el fuego
def noche(I):
    L=(I@lum)[...,None]; ca=np.clip((I[...,0]-I[...,2])/np.maximum(I[...,0],8)*1.5,0,1)[...,None]*np.clip(L/45,0,1); fr=1-ca
    return I*(1-.45*fr)+L*np.array([.74,.98,1.34],f4)*.45*fr
b2=noche(base); q=np.maximum(mg,sc); base=base*(1-q)+b2*q; Nn=noche(N); Z=base*(1-M2[...,None])+Nn*M2[...,None]
# contorno: el cielo claro se come un poco el borde lejano
al=np.maximum(M2,np.maximum(q[...,0],fe)); en=np.clip(al-caja(al,5),0,1)*(xx>1560)*(yy<900); Z=Z+en[...,None]*np.array([16,26,40],f4)
# curva comun: mismos negros, medios algo mas claros, un solo grano
Lz=np.maximum(Z@lum,1e-3); n_=255*np.clip(Lz/255,0,1)**.93; n_=n_-3.0*np.exp(-n_/14); Z=Z*(np.maximum(n_,0)/Lz)[...,None]
L=(Z@lum)[...,None]; so=np.exp(-L/38); Z=Z+so*np.array([-1.5,.6,3.2],f4)*np.clip(L/6,0,1); vi=1-.20*np.clip((((xx-1500)/1500)**2+((yy-800)/900)**2)-.45,0,1); Z=Z*vi[...,None]
Z=pelos(Z); gr_=np.random.default_rng(7).normal(size=(H2,W2)).astype(f4); gr_=gr_*.6+caja(gr_,1)*1.6; Z=Z+gr_[...,None]*1.5
if __name__=='__main__':
    pon('gorhorn-p6-m65.png',Z); pon('z.png',np.vstack([Z[::2,::2],np.hstack([np.repeat(np.repeat(Z[150:534,1360:1696],2,0),2,1),Z[534:1302,1500:2172]])]))
