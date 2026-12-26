# Escena fundida q2167 + cara q2156 + totem q2166. Todo nacido de GVIG.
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

S=load(V+'gorhorn-t7-escena/@panorama/attempts/q2167.raw.png'); I=load(G+'init-t7-escena-grande.png')
def tono(src,dst,m):   # iguala media y contraste de src a dst dentro de m
    w=m[...,None]/m.sum(); a=(src*w).sum((0,1)); b=(dst*w).sum((0,1))
    k=np.sqrt((((dst-b)**2)*w).sum((0,1))/(((src-a)**2)*w).sum((0,1))).clip(.85,1.15); return (src-a)*k+b
# cara (elipse alrededor de frente, ojo, nariz, colmillos, oreja)
cara=poly([(838,60),(880,44),(925,46),(965,66),(968,110),(940,150),(905,186),(858,190),(838,150)],7)
r=mix(S,tono(I,S,cara),cara)
# totem de cerca: recorte 560x320 en 1860,1180
q=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V+'gorhorn-t7-totem/@panorama/attempts/q2166.raw.png','-vf','scale=560:320:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(320,560,3).astype(np.float32)
Q=S.copy(); Q[1180:1500,1860:2420]=q
z=lambda x,y:((1860+x*560)/K,(1180+y*320)/K)
tz=poly([z(.27,.16),z(.62,.14),z(.80,.55),z(.90,.80),z(.86,.93),z(.30,.93),z(.24,.6)],9)
borde=np.clip(tz-poly([z(.36,.2),z(.58,.2),z(.6,.96),z(.36,.96)],4),0,1)
w=borde[...,None]/borde.sum(); r=mix(r,Q+((S*w).sum((0,1))-(Q*w).sum((0,1))),tz)
save(r,G+'t8-base.png')
