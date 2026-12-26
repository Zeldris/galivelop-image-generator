# funde47.py : hoguera a 2688x1536: pasada 2250 (pelo, hombros, luz) + rasgos y colmillos de la referencia, fundidas en la escena
exec(open('cara46.py').read().split("# B :")[0])
G=lee(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p4-cara-a/@panorama/attempts/q2250.raw.png'),'null',W,H)
def lum(I): return I.mean(-1)
rasgos=[(338,150),(362,118),(420,100),(490,110),(515,160),(520,240),(515,300),(470,330),(440,370),(430,410),(400,432),(330,440),(302,418),(308,365),(320,320),(326,268),(320,205),(325,170)]
mf=np.clip(lleva(mk(rasgos,9),**K),0,1)
w=np.clip(lleva(mk(rasgos,2),**K),0,1); den=w*(lum(A)<150)*(lum(G)<150)
R1=np.clip(baja(G,den,34)/np.maximum(baja(A,den,34),4),.4,2.2)
X=G*(1-mf[...,None])+A*R1*mf[...,None]
# colmillos: tapar los de la pasada y poner los de la referencia
q=lambda P:[(60+x*1000/850,y*1000/850) for x,y in P]     # hoja z.png (panel de 850) -> lienzo
X=tapa(X,q([(255,495),(300,495),(345,522),(372,500),(392,500),(400,560),(370,585),(300,570),(265,530)]),20,75,4)
X=tapa(X,q([(410,408),(440,412),(470,460),(500,480),(498,512),(465,522),(430,490),(415,450)]),75,40,4)
Y=X*(1-mf[...,None])+A*R1*mf[...,None]; X=Y
for M in(Ml,Mn):
    n=lleva(M,**K)[...,None]; X=X*(1-n)+c*np.array([.80,.72,.66])*n
np.save('cara47.npy',X); pon('a47.png',X)
# escena a 2x
T=lee(E,'scale=2688:1536:flags=lanczos',2688,1536); T0=T.copy()
sm=lambda I:lee(I,'scale=896:512:flags=area',896,512)
s=sm('a47.png'); X0,Y0=1120,80; t=T[Y0:Y0+512,X0:X0+896]
yy2,xx2=np.mgrid[0:512,0:896]
P=lambda L:[(x*1000/850*.6667+40,y*1000/850*.6667) for x,y in L]
z=poli(P([(150,-5),(640,-5),(720,120),(740,240),(720,420),(640,560),(560,600),(400,640),(330,600),(230,560),(175,430),(140,250)]),512,896).astype(np.float64)
z=np.clip(caja(z,14),0,1)*np.clip(yy2/24,0,1)
g=np.median(t[20:200,20:90],(0,1))/np.median(s[20:200,20:90],(0,1)); cielo=np.clip((s[...,2]-s[...,0]-25)/25,0,1)[...,None]*np.clip((330-yy2)/60,0,1)[...,None]
s=s*(1-cielo)+s*g*cielo
T[Y0:Y0+512,X0:X0+896]=t*(1-z[...,None])+s*z[...,None]
pon('gorhorn-p3-v47.png',T)
