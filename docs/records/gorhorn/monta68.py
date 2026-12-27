# monta68.py: union q2265 (hacha y totem) sobre la imagen del 9/10; figura intacta, pared original salvo junto a los objetos
s=open('pon66.py').read(); exec(s[:s.index("HX,HY=")]); W0,H0,X0,Y0=704,1344,1984,130
Q=lee(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p7-union-a/@lateral/attempts/q2265.png'),f'scale={W0}:{H0}',W0,H0).astype(np.float32)
A=[(165,240),(230,215),(310,145),(420,150),(460,165),(550,165),(575,220),(600,300),(605,430),(520,480),(480,600),(470,700),(425,940),(445,1010),(405,1060),(395,1240),(365,1343),(270,1343),(275,1290),(310,1130),(340,930),(385,650),(385,560),(410,440),(420,360),(350,380),(325,430),(320,520),(345,605),(320,605),(230,540),(165,380)]
T=[(45,1000),(90,978),(200,978),(250,1010),(262,1130),(270,1250),(250,1320),(215,1343),(70,1343),(48,1300)]
g=lambda P,n:suave(poli(P,H0,W0).astype(np.float32),n)
C=B[Y0:Y0+H0,X0:X0+W0]
# sombra propia de los objetos sobre pared y suelo (el sol, bajo y a la izquierda)
def sombra(P,dx,dy,r,k):
    m=np.roll(np.roll(poli(P,H0,W0).astype(np.float32),dy,0),dx,1); m[:max(dy,0)]=0; m[:,:max(dx,0)]=0; return suave(m,r)*k
S=np.maximum(sombra(A,40,20,20,.46),sombra(T,34,2,14,.50))
yy,xx=np.mgrid[0:H0,0:W0]
for cx,cy,rx,ry,k in((155,1326,120,17,.62),(318,1322,62,13,.62),(200,1330,170,26,.30),(350,1326,110,22,.28)): S=np.maximum(S,k*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**1.3))
C[:]=C*(1-S[...,None]*np.array([.84,.94,1.],np.float32))
# igualar la pared de la pasada a la original antes de fundir
m=np.maximum(g(A,9),g(T,7)); an=np.clip(np.maximum(g(A,40),g(T,30))-m,0,1); k=((C*an[...,None]).sum((0,1))/an.sum())/((Q*an[...,None]).sum((0,1))/an.sum()); print('ganancia',k)
Q=Q*(1+(k-1)*.6); C[:]=C*(1-m[...,None])+Q*m[...,None]
# mismo grano que la pared original
def det(I): L=I.mean(2); return (L-suave(L,2)).std()
z=(slice(1000,1300),slice(480,680)); o=B0[Y0:Y0+H0,X0:X0+W0]; print('grano pared',det(o[z]),'pasada',det(Q[z]))
gr=max(det(o[z])**2-det(Q[z])**2,0)**.5; C+= (np.random.default_rng(1).normal(size=(H0,W0,1))*gr*m[...,None]).astype(np.float32)
d=np.abs(B-B0).max(2)>1e-3; print('primera columna cambiada',np.where(d.any(0))[0].min())
np.save('m68.npy',B); pon('m68.png',B)
