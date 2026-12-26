# escena40.py : base = escena aprobada (t9) SIN recortar la figura; cuenca en espejo con su bruma, hacha y totem a contraluz -> t40.png, r40.npy
import os; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
b=rd(G+'gorhorn-t9-final.png',W,H).astype(np.float32); r=np.load(G+'r24.npy').astype(np.float32); f=rd(G+'f34.png',W,H).astype(np.float32); orco=np.load(G+'t10-orco.npy').astype(np.float32)
y,x=np.mgrid[0:H,0:W].astype(np.float32); o=b.copy(); rng=np.random.default_rng(5)
# 1 cielo: fuera la hacha vieja, interpolando el cielo liso por filas
ys=slice(600,912); xa,xb=885,1100; u=np.linspace(0,1,xb-xa)[None,:,None]; ci=b[ys,xa-12:xa].mean(1,keepdims=True)*(1-u)+b[ys,xb:xb+12].mean(1,keepdims=True)*u
gz=blur(rng.normal(0,1,ci.shape[:2]).astype(np.float32),.8)[...,None]*3.2; D=b[ys,xa:xb]; md=np.clip(blur(((ci.mean(-1)-D.mean(-1))>9).astype(np.float32),4)*4,0,1)[...,None]; o[ys,xa:xb]=D*(1-md)+(ci+gz)*md
# 2 cuenca en espejo, borde a la altura del horizonte de la escena
XM=1420; dy=150; src=np.zeros_like(b); src[dy:,:XM]=f[:H-dy,:XM][:,::-1]
rx=[0,230,460,790,1037,1230,1344,1420]; ry=[753,753,743,740,691,662,643,630]; rim=np.interp(XM-1-np.arange(W),rx,ry)+dy; rim=np.where(np.arange(W)<XM,rim,908)
foot=dy+720+np.interp(XM-1-np.arange(W),[0,170,420,640,820,960,1060,1130,1180,1240,1344],[291,296,304,322,352,374,394,424,480,520,556])
g=src.mean(-1,keepdims=True); t=(src*.55+g*.45)*np.array([1.12,1.02,.92],np.float32)     # tierra de la escena: ocre rojizo, no carmin
lej=np.clip(np.arange(W)/1000,0,1)[None,:]                                             # 0 pared cercana (izq.), 1 fondo (dcha.)
dep=np.clip((y-foot[None])/(H-foot[None]),0,1); T=np.where(y<foot[None],.80-.42*lej,.80-.42*lej+(.88-(.80-.42*lej))*dep**.6)
sol=np.exp(-((x-820)/620)**2)*np.clip(1-(y-880)/420,0,1); neb=np.array([172,138,98],np.float32)*(.80+.32*sol)[...,None]; t=t*T[...,None]*1.15+neb*(1-T)[...,None]
z=np.stack([blur(t[600:,:XM,i],.9) for i in range(3)],-1); t[600:,:XM]=z+(blur(rng.normal(0,1,z.shape[:2]).astype(np.float32),.8)*3)[...,None]
m=np.clip((y-rim[None])/7+.5,0,1); m*=1-np.clip((x-1225)/95,0,1)          # se apaga antes de la pierna: el contorno no se toca
# losa de la escena: delante
P=[(860,1536),(866,1450),(885,1425),(955,1405),(985,1385),(1030,1372),(1100,1364),(1200,1362),(1290,1356),(1420,1340),(1420,1536)]; lo=np.zeros((H,W),bool)
for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
    if y1!=y2: lo^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
m*=1-blur(lo.astype(np.float32),1.5); o=o*(1-m[...,None])+t*m[...,None]; base=o.copy()
# 3 hacha y mango a contraluz
k=np.zeros((H,W),np.float32); k[470:1046,700:2030]=np.load(G+'k22.npy'); k=np.clip((k-.12)/.8,0,1)
c=r; cg=c.mean(-1,keepdims=True); c=(c*.6+cg*.4)*np.array([1.0,.93,.80],np.float32); c=c*.60+np.array([9,8,6],np.float32)
lb=np.stack([blur(base[440:1060,680:2050,i]*(1-k[440:1060,680:2050]),9) for i in range(3)],-1); wr=np.zeros_like(b); wr[440:1060,680:2050]=lb
c=c+wr*.16*(1-np.clip(blur(k,5)*1.0-.0,0,1))[...,None]*2; o=o*(1-k[...,None])+c*k[...,None]
np.save(G+'k40.npy',k.astype(np.float16))
# 4 totem: caja de la version nueva, oscurecido
tm=np.load(G+'tm14.npy'); print('tm14',tm.shape,tm.dtype,np.argwhere(tm.reshape(H,W,-1)[...,0]>.5).min(0),np.argwhere(tm.reshape(H,W,-1)[...,0]>.5).max(0))
o=np.clip(o,0,255).astype(np.uint8); np.save(G+'r40.npy',o)
sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','2688x1536','-i','-',G+'t40.png'],input=o.tobytes(),check=True)
sp.run(['ffmpeg','-v','error','-y','-i',G+'t40.png','-i',G+'gorhorn-t24-final.png','-filter_complex','[0]split[a][b];[a]scale=1400:-2[a1];[b]crop=1400:700:0:760[b1];[1]crop=467:400:1900:1130,scale=934:800[c];[0]crop=467:400:1900:1130[d];[c]scale=467:400[c2];[c2][d]hstack,pad=1400:400[e];[a1][b1][e]vstack=3',G+'z.png'],check=True)
