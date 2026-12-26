# t8-base + torso q2168 + boca q2169 + cueva q2170. Todo nacido de GVIG.
import numpy as np, subprocess as sp, os
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/')
G=os.path.expanduser('~/.cache/gvt/gorhorn/')
W,H=2688,1536; K=W/1600
def load(p): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(H,W,3).astype(np.float32)
def save(a,p,vf='null'):
    h,w=a.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf',vf,p],input=np.clip(a,0,255).astype(np.uint8).tobytes(),check=True)
def blur(m,s,ejes=(0,1)):
    r=int(3*s)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)).astype(np.float32); k/=k.sum()
    for ax in ejes:
        q=np.pad(m,[(r,r) if a==ax else (0,0) for a in(0,1)],mode='edge'); o=np.zeros_like(m)
        for i,c in enumerate(k): o+=c*(q[i:i+m.shape[0]] if ax==0 else q[:,i:i+m.shape[1]])
        m=o
    return m
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=K; Y/=K   # coordenadas en escala 1600x914
def poly(p,soft):
    m=np.zeros((H,W),bool)
    for (x1,y1),(x2,y2) in zip(p,p[1:]+p[:1]):
        if y1!=y2: m^=((y1>Y)!=(y2>Y))&(X<(x2-x1)*(Y-y1)/(y2-y1)+x1)
    return blur(m.astype(np.float32),soft*K)
mix=lambda a,b,m:a*(1-m[...,None])+b*m[...,None]

def tono(src,dst,m):   # iguala media y contraste de src a dst dentro de m
    w=m[...,None]/m.sum(); a=(src*w).sum((0,1)); b=(dst*w).sum((0,1))
    k=np.sqrt((((dst-b)**2)*w).sum((0,1))/(((src-a)**2)*w).sum((0,1))).clip(.85,1.15); return (src-a)*k+b

r=load(G+'t8-base.png'); base=r.copy()
def zona(n,q,x,y,w,h,pts,soft,gan=1.0):
    global r
    p=V+f'gorhorn-t8-{n}/@panorama/attempts/{q}.raw.png'
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3).astype(np.float32)
    Q=r.copy(); Q[y:y+h,x:x+w]=a
    m=poly([((x+u/760*w)/K,(y+v/434*h)/K) for u,v in pts],soft)
    lim=np.zeros((H,W),np.float32); lim[y:y+h,x:x+w]=1; m=m*lim
    r=mix(r,tono(Q,r,m)*gan,m)
zona('torso','q2168',1350,330,700,400,[(118,95),(175,55),(330,50),(410,95),(500,75),(580,95),(618,200),(650,300),(655,425),(560,425),(520,280),(470,335),(300,342),(160,350),(140,290),(112,250)],6,1.07)
zona('boca','q2169',1370,140,336,192,[(170,165),(215,150),(300,170),(350,250),(370,330),(300,390),(170,400),(80,340),(85,215)],3)
zona('cueva','q2170',1890,600,798,456,[(540,14),(900,14),(900,405),(300,405),(292,340),(370,240),(430,210),(520,190),(545,150)],7)
save(r,G+'t9.png')
