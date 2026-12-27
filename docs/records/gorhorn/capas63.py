# monta60.py : brazo de la rama y piernas de #2259 (de cerca, tamano real) debajo del cuerpo original
NOPON=1; exec(open('luz63.py').read())
G=lee('p6-abajo.png','scale=1344:768',1344,768).astype(f4); gx0,gy0=1080,650
def pc(P,r): return np.clip(caja(poli([(gx0+x,gy0+y) for x,y in P],H2,W2).astype(f4),r),0,1)
br=pc([(225,85),(392,85),(392,240),(330,262),(215,400),(205,530),(15,530),(15,420),(55,330),(110,170)],8); pi=pc([(292,330),(480,330),(740,260),(990,225),(1088,215),(1092,520),(1045,600),(1048,764),(800,764),(775,600),(760,690),(600,700),(480,725),(290,725),(285,560)],8)
mal=pc([(122,160),(215,160),(215,262),(122,262)],9); br=br*(1-mal)
Y=Z*0; Y[gy0:gy0+768,gx0:gx0+1344]=G; cl=caja(np.clip((Y[...,0]-Y[...,2]-4)/16,0,1),3)[...,None]; Ly=(Y@lum)[...,None]; Yf=(Ly+(Y-Ly)*.80)*(1.08+.42*np.clip(fue,0,1)[...,None]*np.array([1.05,1.,.9],f4)); Y=hombro(Y*(1-cl)+Yf*cl,95.,190.)
mg=np.maximum(br,pi)[...,None]
# la mano original, sin el trozo de cuero de su rodilla
fu2=pc([(735,398),(850,408),(960,396),(985,300),(985,232),(1100,232),(1100,520),(735,520)],4); M2=M*(1-fu2)
br=br*np.maximum(cl[...,0],.0); br=np.clip(caja(br,1),0,1); mg=np.maximum(br,pi)[...,None]
vie=pc([(372,-60),(440,-60),(440,215),(372,215)],6)*can; Nv=N*(.56-.14*np.clip((xx-1460)/50,0,1))[...,None]*np.array([1.08,.92,.80],f4); N=N*(1-vie[...,None])+Nv*vie[...,None]
car=np.clip(1-np.hypot(xx-1510,(yy-400)*.9)/420,0,1)[...,None]; N=hombro(N*(1.08+.22*car*np.array([1.1,1.,.88],f4)),120.,212.)
tor=pc([(395,-120),(790,-120),(800,60),(760,275),(395,275)],25)[...,None]; Ln=(N@lum)[...,None]; N=N*(1-tor)+((Ln+(N-Ln)*.74)*np.array([1.,1.03,1.],f4))*tor
N=N+rim[...,None]*(np.array([92,48,20],f4)+C*np.array([1.5,.85,.4],f4))
base=B*(1-sc)+S*sc; base=base*(1-mg)+Y*mg; Z=base*(1-M2[...,None])+N*M2[...,None]
# cielo: menos grano duro del reescalado y bruma verde mas tenue
nof=1-np.clip(caja(np.maximum(np.maximum(M,sc[...,0]),fuS),4)*3,0,1); ci=nof*np.clip((880-yy)/20,0,1)
Zs=caja(Z,1); L=(Z@lum); est=np.clip((L-caja(L,5)-14)/20,0,1); k=(ci*(1-est)*.75)[...,None]; Z=Z*(1-k)+Zs*k
ver=np.clip((Z[...,1]-Z[...,2]*.92)/14,0,1)*ci; gm=(Z@lum)[...,None]*np.array([.42,1.02,1.22],f4); k=(ver*.85)[...,None]; Z=Z*(1-k)+gm*k
rng=np.random.default_rng(7); Z=Z+rng.normal(size=(H2,W2,1)).astype(f4)*1.3

np.savez('capas63.npz',N=N.astype(np.float16),M2=M2.astype(np.float16),S=S.astype(np.float16),sc=sc.astype(np.float16),Y=Y.astype(np.float16),mg=mg.astype(np.float16),fuS=fuS.astype(np.float16),M=M.astype(np.float16),fue=fue.astype(np.float16),U=U.astype(np.float16))
