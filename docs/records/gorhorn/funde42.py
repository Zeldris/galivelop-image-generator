# funde42.py : devuelve las pasadas v4a/b/c a r41, conservando el orco aprobado salvo en los contactos -> r42.npy, t42.png
import os; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/')
o=np.load(G+'r41.npy').astype(np.float32); al=np.load(G+'t10-orco.npy').astype(np.float32); k=np.load(G+'k40.npy').astype(np.float32)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
def rampa(v,a,b): return np.clip((v-a)/(b-a),0,1)
def bl3(a,s): # difuminado grande barato: a 1/8
    q=a[::8,::8]; q=np.stack([blur(q[...,i],s/8) for i in range(3)],-1); q=np.kron(q,np.ones((8,8,1),np.float32)); return q[:a.shape[0],:a.shape[1]]
hayb=None
for n,q,X,Y,baja in (('a',2231,60,768,0),('b',2232,760,420,1),('c',2233,1344,768,1)):
    p=V+f'gorhorn-v4-{n}/@panorama/attempts/q{q}.raw.png'
    if not os.path.exists(p): print('falta',n); continue
    r=rd(p,1344,768).astype(np.float32); sl=(slice(Y,Y+768),slice(X,X+1344)); b=o[sl]; xx=x[sl]; yy=y[sl]; g=al[sl]
    m=np.ones((768,1344),np.float32)
    if X>0: m*=rampa(xx,X,X+90)
    if X+1344<W: m*=rampa(xx,X+1344,X+1344-90)
    m*=rampa(yy,Y,Y+70)
    if Y+768<H: m*=rampa(yy,Y+768,Y+768-70)
    if baja: r=r+bl3(b-r,40)
    else:
        w=(m*(1-g))[...,None]; r=r+((b-r)*w).sum((0,1))/w.sum()
    guarda=np.clip(blur((g>.5).astype(np.float32),2),0,1)
    if n=='b': guarda*=1-np.clip(blur((k[sl]>.3).astype(np.float32),7)*1.6,0,1)     # contacto mano y mango
    if n=='b': m*=np.clip(blur((k[sl]>.2).astype(np.float32),6)*3,0,1)   # solo hacha, mango y manos
    if n=='c': guarda*=1-.8*rampa(yy,1370,1430)                                        # contacto pies y suelo
    if n=='a': # el recorte cortaba el hacha y el modelo dibujo otra cosa: hacha y su borde, de la base
        guarda=np.maximum(guarda,np.clip(blur((blur(k[sl],16)>.03).astype(np.float32),6),0,1)*(xx<1290)*(yy<1040))
    m*=1-guarda; print(n,'dif media',np.abs(r-b)[m>.5].mean().round(2)); o[sl]=b*(1-m[...,None])+r*m[...,None]
o=np.clip(o,0,255).astype(np.uint8); np.save(G+'r42.npy',o)
sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','2688x1536','-i','-',G+'t42.png'],input=o.tobytes(),check=True)

RE=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
sp.run(['ffmpeg','-v','error','-y','-i',G+'t42.png','-vf','crop=896:512:640:500,scale=1344:768:flags=lanczos',RE+'init-v5h.png'],check=True)
