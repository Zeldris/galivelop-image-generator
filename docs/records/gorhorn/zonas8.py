import numpy as np, subprocess as sp, os
G=os.path.expanduser('~/.cache/gvt/gorhorn/'); REF=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
w,h=1344,768; Y,X=np.mgrid[0:h,0:w].astype(np.float32)
def crop(c): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',G+'t8-base.png','-vf',f'crop={c},scale=1344:768:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3).astype(np.float32)
def save(a,n): sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1344x768','-i','-',REF+n],input=np.clip(a,0,255).astype(np.uint8).tobytes(),check=True)
# torso: mas relleno de luz
a=crop('700:400:1350:330'); save((a/255)**.85*255,'init-t8-torso.png')
# boca: punta del colmillo cercano en hielo, cuenta azul fuera
a=crop('336:192:1370:140'); L=a.mean(-1)
col=np.clip((a[...,0]-a[...,2]-28)/25,0,1)*np.clip((L-95)/25,0,1)*(X>395)*(X<500)*np.clip((392-Y)/22,0,1)*(Y>285)
ice=L[...,None]*np.array([.80,1.06,1.22],np.float32)+18; a=a*(1-col[...,None])+ice*col[...,None]
b=np.clip((a[...,2]-a[...,0]+5)/12,0,1)*(((X-376)/60)**2+((Y-560)/55)**2<1); a=a*(1-b[...,None])+np.array([52,42,36],np.float32)*b[...,None]
save(a,'init-t8-boca.png')
save(crop('798:456:1890:600'),'init-t8-cueva.png')
