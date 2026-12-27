exec(open('cara46.py').read().split("E=os.path")[0])
W2,H2=2*W,2*H; f4=np.float32; yy,xx=np.mgrid[0:H2,0:W2].astype(f4); lum=np.array([.3,.59,.11],f4)
def mu(I,u,v):
    u=np.clip(u,0,I.shape[1]-1.01); v=np.clip(v,0,I.shape[0]-1.01); i,j=u.astype(int),v.astype(int); f,g=u-i,v-j
    if I.ndim==3: f,g=f[...,None],g[...,None]
    return (I[j,i]*(1-f)*(1-g)+I[j,i+1]*f*(1-g)+I[j+1,i]*(1-f)*g+I[j+1,i+1]*f*g).astype(f4)
exec(open('cabeza63.py').read()); exec(open('cielo64.py').read())
K=np.load('capas63.npz'); N,M2,S,sc,Y,mg,fuS,M,fue,U=[K[k].astype(f4) for k in('N','M2','S','sc','Y','mg','fuS','M','fue','U')]
