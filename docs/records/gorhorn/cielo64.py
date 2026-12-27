# cielo64.py : cielo de Helek Sirik a tamano real: base suave de la escena (sin la figura), polvo de cristal y estrellas nitidas
def cielo(U,fig,horiz=905):
    fig=np.maximum(fig,((xx>1370)&(xx<1500)&(yy>250)&(yy<470)).astype(f4)); q=4; u=U[::q,::q]; ok=(1-np.clip(caja(fig[::q,::q],8)*4,0,1))*(yy[::q,::q]<horiz-130); ok=ok.astype(f4)
    n=np.zeros_like(u); d=np.zeros_like(ok)
    for r,w in((5,1.),(14,.05),(45,.002),(110,.0001)):
        n+=w*caja(caja(u*ok[...,None],r),r); d+=w*caja(caja(ok,r),r)
    b=n/np.maximum(d,1e-9)[...,None]; b=mu(b.astype(f4),xx/q,yy/q); b=caja(b,30)
    # forma de la franja: la de la escena, sin grano; el color, el ancho
    lj=np.clip(caja(fig,10)*4,0,1); Lu=caja(caja(U@lum,3),3); Lb=b@lum; det=np.clip(Lu/np.maximum(Lb,3),.45,1.9)*(1-lj)+lj; Lf=Lb*det; ch=b/np.maximum(Lb,3)[...,None]; ch=.35*ch+.65*np.array([.72,.99,1.27],f4); b=Lf[...,None]*ch; L=Lf
    # menos verde, azul noche; el horizonte se aclara un poco en frio
    v=np.clip((b[...,1]-.86*b[...,2])/10,0,1)[...,None]; b=b*(1-.8*v)+L[...,None]*np.array([.42,.98,1.36],f4)*.8*v
    r_=np.random.default_rng(11); f=np.zeros((H2,W2),f4)
    for c,w in((60,.25),(24,.3),(11,.3),(5,.25)):
        g=r_.normal(size=(H2//c+3,W2//c+3)).astype(f4); f+=w*mu(g,xx/c,yy/c)
    cin=np.clip((caja(L,20)-34)/45,0,1); b=b*(1+.16*f[...,None]*(.35+cin[...,None]))
    st=np.zeros((H2,W2,3),f4); n=90000; X=r_.uniform(2,W2-3,n); Y_=r_.uniform(2,horiz,n); pr=.035+.80*cin[Y_.astype(int),X.astype(int)]**1.3; s=r_.random(n)<pr; X,Y_=X[s],Y_[s]
    m=np.minimum(8*r_.pareto(1.55,len(X))+5,215); tn=np.array([[.86,.95,1.1],[1,1,1],[1.08,1.,.88]],f4)[r_.integers(0,3,len(X))]
    for x,y,a,c in zip(X,Y_,m,tn):
        i,j=int(x),int(y); rr=np.exp(-((xx[j-2:j+3,i-2:i+3]-x)**2+(yy[j-2:j+3,i-2:i+3]-y)**2)/(2*(.62 if a<90 else .95)**2)); h=min(rr.shape[0],5)
        if rr.shape==(5,5): st[j-2:j+3,i-2:i+3]+=a*rr[...,None]*c
    ext=np.clip((horiz-20-yy)/170,0,1)[...,None]; return b+st*ext
