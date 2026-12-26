# une49.py : escena final de la hoguera: union 2253, colmillo lejano de la 2254 y cuello de la escena; compara y monta la hoja
exec(open("cara46.py").read().split("# fuera los colmillos")[0].replace("S=lee(E","S=0;0 and lee(E").replace("C=lee(","C=0;0 and lee("))
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-p5-union-')
a=lee(V+'a/@panorama/attempts/q2253.raw.png','null',W,H); b=lee(V+'b/@panorama/attempts/q2254.raw.png','null',W,H); i=lee('t48.png',f'scale={W}:{H}:flags=lanczos',W,H)
q=lambda L,ox=0:[((x-ox)/.9+220,y/.9+128) for x,y in L]
def m(P,r): return np.clip(caja(poli(P,H,W).astype(np.float64),r)*1.5,0,1)[...,None]
z=m(q([(236,392),(262,398),(285,432),(340,430),(372,410),(374,470),(300,482),(262,470),(238,430)]),5); bb=np.roll(b,(-4,8),(0,1))
a=a*(1-z)+bb*z
z=m(q([(520,430),(600,400),(612,470),(600,600),(505,600),(515,500)]),9); a=a*(1-z)+i*z
# barba: negra como en la referencia
z=m(q([(400,430),(450,400),(500,360),(540,380),(540,470),(480,505),(370,510),(345,470),(365,440)]),14); hueso=np.clip((a[...,0]-a[...,2]-28)/20,0,1)[...,None]; a=a*(1-z*(1-hueso)*.30)
W2,H2=2688,1536; T=lee('gorhorn-p3-v48.png','null',W2,H2); pon('a49.png',a); s=lee('a49.png','scale=1008:576:flags=area',1008,576)
t=T[40:616,1000:2008]; yy,xx=np.mgrid[0:576,0:1008]
s*=np.median(t[20:240,20:250],(0,1))/np.median(s[20:240,20:250],(0,1))*0+1
bor=np.clip(np.minimum.reduce([xx,1007-xx,575-yy])/70,0,1); bor=bor*bor*(3-2*bor)*np.clip(yy/40,0,1)
T[40:616,1000:2008]=t*(1-bor[...,None])+s*bor[...,None]; pon('gorhorn-hoguera-v49.png',T)
