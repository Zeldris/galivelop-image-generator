# colmillos44.py : acorta los colmillos de p1 (escala sobre su raiz), limpia la hebilla y prepara el recorte 4x de la boca
import numpy as np, subprocess as sp, os
R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
def lee(p,vf,w,h): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3).astype(np.float32)
def pon(p,a): h,w=a.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',p],input=np.clip(a+.5,0,255).astype(np.uint8).tobytes(),check=True)
def blur(m,r):
    k=np.exp(-.5*(np.arange(-3*r,3*r+1)/r)**2); k/=k.sum()
    for ax in(0,1): m=np.apply_along_axis(lambda v:np.convolve(np.pad(v,3*r,'edge'),k,'valid'),ax,m)
    return m
def poli(pts,h,w):
    y,x=np.mgrid[0:h,0:w]; d=np.zeros((h,w),bool); n=len(pts)
    for i in range(n):
        (x1,y1),(x2,y2)=pts[i],pts[(i+1)%n]
        if y1!=y2: d^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
    return d
S=R+'gorhorn/p1-sentado-q2244.png'; W,H=1344,768; X0,Y0=500,44
A=lee(S,f'crop=336:192:{X0}:{Y0},scale={W}:{H}:flags=lanczos',W,H); O=A.copy()
f=lambda P:[(x+120,y-16) for x,y in P]   # coordenadas de la hoja z.png -> recorte
lej=f([(116,352),(100,372),(110,430),(140,490),(185,545),(245,585),(310,594),(370,584),(412,560),(416,512),(405,482),(370,500),(320,520),(265,518),(215,490),(165,440),(130,380)])
cer=f([(520,368),(498,398),(480,396),(464,425),(466,480),(490,520),(515,555),(550,572),(582,560),(580,520),(560,460),(540,400)])
ml,mc=poli(lej,H,W).astype(np.float32),poli(cer,H,W).astype(np.float32)
def tapa(A,m,dx,dy):
    g=np.clip(blur(m,6)*2.2,0,1)[...,None]; return A*(1-g)+np.roll(A,(-dy,-dx),(0,1))*g
A=tapa(A,ml,-20,-215); A=tapa(A,mc,105,0)
def mete(A,m,piv,sx,sy,to,tinte=None):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); u=(x-to[0])/sx+piv[0]; v=(y-to[1])/sy+piv[1]
    ok=(u>=0)&(u<W-1)&(v>=0)&(v<H-1); u=np.clip(u,0,W-2); v=np.clip(v,0,H-2); a,b=u.astype(int),v.astype(int); p,q=(u-a)[...,None],(v-b)[...,None]
    s=lambda I:(I[b,a]*(1-p)*(1-q)+I[b,a+1]*p*(1-q)+I[b+1,a]*(1-p)*q+I[b+1,a+1]*p*q)
    c=s(O); g=s(m[...,None])*ok[...,None]
    if tinte is not None: c=tinte(c,v)
    g=blur(g[...,0],2)[...,None]; return A*(1-g)+c*g
A=mete(A,ml,f([(405,520)])[0],.50,.55,f([(412,512)])[0])
def tinte(c,v):   # marfil abajo, hielo en la punta
    l=c.mean(-1,keepdims=True); t=np.clip((v-(368-16))/200,0,1)[...,None]; t=np.clip((t-.3)/.2,0,1)
    return l*(np.array([.86,1.02,1.12])*(1-t)+np.array([.98,.86,.66])*t)
A=mete(A,mc,f([(550,560)])[0],.70,.66,f([(530,512)])[0],tinte)
pon(R+'init-p2-boca.png',A); np.save('boca44.npy',A)
# hebilla: cuero liso, sin remaches ni gancho dentro del disco
B=lee(S,'null',1344,768); y,x=np.mgrid[0:768,0:1344]; cx,cy=705.,461.5; r=np.hypot(x-cx,y-cy); d=r<24
base=np.median(B[d],0); q=B[d]; lum=B.mean(-1); malo=(d&(np.abs(lum-np.median(lum[d]))>7)).astype(np.float32); g=np.clip(blur(malo,2)*3,0,1)*np.clip((25-r)/3,0,1)
rng=np.random.default_rng(1); n=blur(rng.normal(size=(768,1344)),1); n=n/n.std()*2.2; som=base*(1+.10*(cy-y)/24)[...,None]+n[...,None]
B=B*(1-g[...,None])+som*g[...,None]; np.save('p44.npy',B); pon('p44.png',B)
