# cabeza63.py : contorno exacto de la cabeza (sin roca ni pelusa del canon), borde sin color ajeno, canto de fuego propio y pelo suelto
def corta(C,M):
    P=[(1030,575),(1000,532),(955,462),(908,398),(912,360),(908,314),(890,304),(850,304),(838,285),(805,240),(762,192),(715,150),(665,116),(610,96),(545,88),(470,94),(415,108),(368,130),(335,150),(300,158),(270,185),(262,232),(243,268),(219,303),(199,338),(176,364),(164,388),(168,414),(180,440),(196,468),(194,500),(191,530),(203,549),(188,577),(168,612),(153,650),(149,688),(154,705),(154,740),(152,780),(154,812),(142,838),(116,868),(94,895),(80,925),(74,960),(74,1000),(1030,1000)]
    mk=poli([(1420+a/3,150+b/3) for a,b in P],H2,W2).astype(f4)
    Mh=np.maximum(np.clip(caja(mk,1),0,1),col); t=np.clip((1765-xx)/50,0,1)*np.clip((484-yy)/22,0,1); t=t*np.where(yy>440,np.clip((xx-1405)/20,0,1),np.clip((xx-1335)/4,0,1))
    M=M*(1-t)+Mh*t
    # color del borde: el de dentro hacia fuera
    I=np.clip((caja(M,3)-.86)/.12,0,1); den=caja(I,4); Ce=caja(C*I[...,None],4)/np.maximum(den,.02)[...,None]; k=(np.clip(t*3,0,1)*(1-I)*(den>.03)*(1-np.clip(col*1.5,0,1)))[...,None]
    zona=np.s_[140:500,1330:1800]; Cn=C.copy(); Cn[zona]=(C*(1-k)+Ce*k)[zona]
    e=caja(M,2); gx_=np.gradient(caja(M,3),axis=1); rim=np.clip(gx_*9,0,1)*np.clip(M*1.2,0,1)*np.clip((1505-xx)/50,0,1)*t*(1-col)
    return Cn,M,rim
def pelos(Z,n=90,semilla=5):
    # pelo suelto fino en la coronilla y la nuca, con un hilo de luz
    r=np.random.default_rng(semilla); A_=np.zeros((H2,W2),f4); cur=np.array([(1545,190),(1580,181),(1605,178),(1640,187),(1672,212),(1700,247),(1725,285),(1748,322),(1775,352)],float); lz=np.zeros((H2,W2),f4)
    for _ in range(n):
        a=r.uniform(0,4.2) if r.random()<.75 else r.uniform(7,len(cur)-1.01); i=int(a); p=cur[i]*(1-(a-i))+cur[i+1]*(a-i); d=cur[i+1]-cur[i]; d/=np.hypot(*d); no=np.array([d[1],-d[0]]); p=p-no*4; L_=r.uniform(18,46); ab=r.uniform(.12,.42); cu=r.uniform(-.25,.25); al=r.uniform(.25,.6); b=r.random()<.35
        for q in np.linspace(0,1,int(L_*2)):
            v=p+d*L_*q+no*(L_*ab*q*(1-.65*q)+cu*4*q*q); X,Y_=v; x0,y0=int(X),int(Y_); f,g=X-x0,Y_-y0; w=al*(1-q)**.6
            for ax,ay,ww in((0,0,(1-f)*(1-g)),(1,0,f*(1-g)),(0,1,(1-f)*g),(1,1,f*g)):
                A_[y0+ay,x0+ax]=max(A_[y0+ay,x0+ax],w*ww); 
                if b: lz[y0+ay,x0+ax]=max(lz[y0+ay,x0+ax],w*ww)
    c_=np.array([15,19,25],f4)+lz[...,None]*np.array([70,84,104],f4); a=A_[...,None]; return Z*(1-a)+c_*a
