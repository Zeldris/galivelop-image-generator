# nino-c (#2312): misma figura, mas pequena; se amplia la escena alrededor -> t85.png (2688x1536) e init-85-nino.png
import numpy as np, os, json, glob
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
c0=Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-n1-nino-c/@panorama/attempts/q*.raw.png'))[0]).convert('RGB')
K=1.3; w,h=int(1344*K),int(768*K); c=np.asarray(c0.resize((w,h),3)).astype(np.float32); OX,OY=880,390   # sitio en el lienzo de 2688x1536
W,H=2688,1536
# placa: el lado derecho de c (sin figura ni fuego), en espejo, estirado a lo alto sin mover el horizonte
d=c[:,int(840*K):]; n=d.shape[1]; t=np.concatenate([d,d[:,::-1]],1); xx=np.arange(W)-(OX+int(840*K)); xx=np.where(xx<-(int(840*K)),-(int(840*K))+(xx+int(840*K))*.55+240*np.clip((-xx-840*K)/900,0,1)**2,xx).astype(int); xs=xx%(2*n); P=t[:,xs]
hz=int(325*K); ys=np.arange(H)-OY; yy=np.where(ys<hz,np.interp(ys,[-OY,hz],[0,hz]),np.interp(ys,[hz,H-OY],[hz,h-1])); i=np.floor(yy).astype(int).clip(0,h-2); q=(yy-i)[:,None,None]
B=P[i]*(1-q)+P[i+1]*q
bl=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
sk=bl(np.repeat(B.mean(1,keepdims=True),W,1),12)+(np.linspace(1,-1,W)[None,:,None]*np.array([7,6,3])); m=np.clip((OY+hz-60-np.arange(H))/60,0,1)[:,None,None]; B=B*(1-m)+sk*m
# c encima con borde muy suave; dentro, luz de baja frecuencia igualada en la costura
X,Y=np.meshgrid(np.arange(w),np.arange(h)); s=lambda v:v*v*(3-2*v)
a=s(np.clip(X/260,0,1))*s(np.clip((w-1-X)/260,0,1))*s(np.clip(Y/190,0,1))*s(np.clip((h-1-Y)/70,0,1)); a=a[...,None]
o=B.copy(); z=o[OY:OY+h,OX:OX+w]; z=z[:h]; o[OY:OY+h,OX:OX+w]=z*(1-a[:z.shape[0],:z.shape[1]])+c[:z.shape[0],:z.shape[1]]*a[:z.shape[0],:z.shape[1]]
rg=np.random.default_rng(85); D=np.zeros((H//4,W//4),np.float32); yy2,xx2=np.mgrid[0:H//4,0:W//4]   # columna de humo inclinada, hasta salir por arriba
for k in range(260):
    u=rg.random()**.8; x=(1215-820*u**1.15+rg.normal(0,14+75*u))/4; y=(610-640*u+rg.normal(0,8+34*u))/4; r=(16+88*u)/4*rg.uniform(.6,1.3)
    D+=np.exp(-((xx2-x)**2+(yy2-y)**2)/(2*(r*.55)**2))*(.30-.20*u)
D=1-np.exp(-D*.9); D=np.asarray(Image.fromarray((D*255).astype(np.uint8)).resize((W,H),3)).astype(np.float32)[...,None]/255*.78*np.clip((700-np.arange(H))/90,0,1)[:,None,None]
o=o*(1-D)+np.array([30,38,43])*D
im=Image.fromarray(np.clip(o,0,255).astype(np.uint8)); im.save(G+'t85.png'); im.resize((1344,768),1).save(R+'init-85-nino.png')

P=json.load(open(G+'n1c.json'))['prompt']; x="On the left third, small, about one third of the frame height, a thin"; assert x in P
P=P.replace(x,"On the right third, small in a vast landscape, less than half of the frame height, a thin")
json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/gorhorn-n2-nino","seed":8151,"count":1,"initImage":"entrega/referencias/init-85-nino.png","strength":.5},open(G+'n2.json','w'),indent=1)
