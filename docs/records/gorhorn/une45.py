# une45.py : p1 a 2688x1536 con los colmillos cortos: toma de la pasada 2245 solo la roca y el colmillo del hielo
import numpy as np, os, sys
src=open('colmillos44.py').read().split("S=R+")[0]; exec(src)
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/')
W,H=1344,768
O=lee(R+'gorhorn/p1-sentado-q2244.png',f'crop=336:192:500:44,scale={W}:{H}:flags=lanczos',W,H); I=np.load('boca44.npy').astype(np.float32)
G=lee(V+'gorhorn-p2-boca-a/@panorama/attempts/q2245.raw.png','null',W,H)
f=lambda P:[(x+120,y-16) for x,y in P]
lej=f([(116,340),(85,372),(95,440),(130,505),(180,560),(245,592),(310,600),(372,592),(420,560),(424,505),(405,470),(340,470),(265,500),(215,470),(165,420),(135,360)])
cer=[(572,350),(560,420),(580,500),(610,560),(660,585),(725,580),(728,510),(705,440),(670,370),(620,335)]
def suave(m,a,r): return np.clip(blur(m.astype(np.float32),r)*a,0,1)[...,None]
def tono(G,ref,m):
    r=m[...,0]>.05; return G*np.clip(np.median(ref[r],0)/np.maximum(np.median(G[r],0),1),.8,1.25)
mr=suave(poli(lej,H,W),2.0,8); mr[:,520:]*=np.clip((545-np.arange(520,W))/25,0,1)[None,:,None]
anillo=suave(blur(poli(lej,H,W).astype(np.float32),14)>.02,1,3)-suave(blur(poli(lej,H,W).astype(np.float32),6)>.02,1,3)
G1=tono(G,O,np.clip(anillo,0,1)); A=O*(1-mr)+G1*mr
# el colmillo lejano: de la version acortada a mano
d=np.abs(I-O).max(-1)
tus=(I.mean(-1)>95)&(I[...,0]-I[...,2]<130); y,x=np.mgrid[0:H,0:W]; tus&=(x>375)&(x<542)&(y>395)&(y<525)&poli([(378,392),(400,392),(425,440),(470,470),(520,466),(542,470),(545,525),(470,530),(420,510),(385,450)],H,W)
zona=suave(poli([(370,385),(402,385),(432,440),(470,468),(520,462),(548,466),(550,525),(470,532),(415,515),(376,450)],H,W),1.6,3); A=A*(1-zona)+I*zona
mc=suave(poli(cer,H,W),1.8,9); G2=tono(G,O,mc) if 0 else G; A=A*(1-mc)+G2*mc
np.save('boca45.npy',A)
T=lee('p44.png','scale=2688:1536:flags=lanczos',2688,1536)
sm=(A.reshape(H//2,2,W//2,2,3)).mean((1,3)); h,w=sm.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; borde=np.clip(np.minimum.reduce([xx,yy,w-1-xx,h-1-yy])/20,0,1)[...,None]
OB=(O.reshape(H//2,2,W//2,2,3)).mean((1,3)); dif=(np.abs(sm-OB).max(-1)>0.6).astype(np.float32); m=np.clip(blur(dif,2)*3,0,1)[...,None]*borde
T[88:88+h,1000:1000+w]=T[88:88+h,1000:1000+w]*(1-m)+sm*m
pon('gorhorn-p1-colmillos.png',T); pon('a45.png',A)
