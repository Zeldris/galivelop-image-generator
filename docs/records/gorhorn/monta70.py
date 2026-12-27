# monta70.py: de la pasada del suelo (q2268) solo la tierra y el arranque de las bases, sobre monta69
s=open('pon66.py').read(); exec(s[:s.index("HX,HY=")]); B=np.load('m69.npy'); A=B.copy()
Q=lee(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p7-suelo-a/@panorama/attempts/q2268.raw.png'),'scale=1344:768',1344,768).astype(np.float32)
C=B[768:1536,1344:2688]
p=lambda x,y:(x/1600*1344+0*y, 7*0+(y+7)/914*768)
Z=[(778,752),(826,742),(1050,742),(1075,738),(1088,752),(1100,790),(1090,812),(1000,838),(880,838),(800,815),(775,785)]
H=[(1085,786),(1110,800),(1190,806),(1235,780),(1260,800),(1235,826),(1160,836),(1085,826)]
m=np.maximum(suave(poli([p(*q) for q in Z],768,1344).astype(np.float32),4),suave(poli([p(*q) for q in H],768,1344).astype(np.float32),4))
an=np.clip(suave(m,16)*2,0,1)*(1-m); an[:640]=0; k=((C*an[...,None]).sum((0,1))/an.sum())/((Q*an[...,None]).sum((0,1))/an.sum()); print('ganancia',k)
g=np.random.default_rng(2).normal(size=(768,1344,1))*.75
C[:]=C*(1-m[...,None])+(Q*k+g)*m[...,None]
e=suave(poli([(2332,290),(2378,288),(2402,282),(2404,330),(2380,345),(2332,335)],H2,W2).astype(np.float32),5); l=B.mean(2); br=np.clip((l-.24*esc)/(.2*esc),0,1)*e; B*=(1-.5*br)[...,None]
f=np.abs(B-B0).max(2)>1e-3; print('primera columna cambiada',np.where(f.any(0))[0].min(),'de 2688; figura acaba en x~1975')
np.save('m70.npy',B); pon('gorhorn-reposo.png',B)
