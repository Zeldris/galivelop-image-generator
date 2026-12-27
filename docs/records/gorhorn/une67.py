# une67.py: hacha de q2261 con el cuerno partido del todo y mellas, y el totem de la entrega; sale la imagen inicial de la union
s=open('pon66.py').read(); i=s.index("HX,HY="); j=s.index("# totem"); k=s.index("np.save(")
exec(s[:i]); W0,H0,X0,Y0=704,1344,1984,130
Q=lee(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p7-objetos-a/@lateral/attempts/q2261.png'),f'scale={W0}:{H0}',W0,H0).astype(np.float32)
r=np.random.default_rng(7); yy,xx=np.mgrid[0:H0,0:W0]
def corta(P,dx,dy,brillo):
    global Q
    m=suave(poli(P,H0,W0).astype(np.float32),1); b=np.clip(suave(m,2)*2.2,0,1)*(1-m)      # borde vivo del hierro, por dentro
    osc=Q.mean(2)<Q[...,0].mean()*1.02; hoja=suave(poli(HOJA,H0,W0).astype(np.float32),1)
    n=.55+.45*np.repeat(np.repeat(r.random((H0//6+1,W0//6+1)),6,0),6,1)[:H0,:W0]; n=suave(n.astype(np.float32),1)
    M=B0[Y0:Y0+H0,X0:X0+W0]*.86; Q=Q*(1-m[...,None])+M*m[...,None]; b=(b*hoja*n*brillo)[...,None]; Q=Q*(1-b)+np.array([168,150,132],np.float32)*(esc/255)*b
HOJA=[(234,118),(195,200),(179,300),(184,390),(214,480),(268,550),(326,592),(296,500),(300,420),(340,350),(445,345),(470,220),(420,205),(405,165),(370,195),(335,165),(300,185)]
corta([(170,262),(200,248),(212,262),(236,226),(252,243),(275,205),(291,214),(312,176),(300,150),(250,95),(180,95),(160,200)],0,-140,.85)
corta([(165,322),(205,334),(214,346),(196,356),(200,368),(165,380)],-75,0,.7)
corta([(190,470),(238,470),(250,482),(240,497),(210,505)],-70,20,.7)
corta([(262,560),(279,533),(287,547),(280,566)],-60,30,.6)
# el hacha con su pared inmediata; lejos de ella, la pared original
Z=[(150,90),(500,90),(620,180),(600,420),(500,480),(470,900),(440,1100),(380,1343),(262,1343),(270,1000),(330,700),(280,620),(150,480)]
m=suave(suave(poli(Z,H0,W0).astype(np.float32),14),14)[...,None]; T0=B[Y0:Y0+H0,X0:X0+W0]; T0[:]=T0*(1-m)+Q*m
exec(s[j:k]); np.save('une67.npy',B); pon('une67.png',B)
