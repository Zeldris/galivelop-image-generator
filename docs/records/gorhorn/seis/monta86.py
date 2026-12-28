# monta h3-izq (q2319) y h3-der (q2320) sobre t84.png (2688x1536): detalle de cerca, color y luz de la base -> hon86.png
import numpy as np, os, glob
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/')
f=np.asarray(Image.open(G+'t84.png').convert('RGB')).astype(np.float32)
bl=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
s=lambda v:(lambda u:u*u*(3-2*u))(np.clip(v,0,1))
for k,x0,l,r in (('izq',0,1,200),('der',1000,340,200)):
    c=np.asarray(Image.open(glob.glob(V+f'hondonada-h3-{k}/@panorama/attempts/q*.raw.png')[0]).convert('RGB')).astype(np.float32)
    h,w=c.shape[:2]; z=f[640:640+h,x0:x0+w]
    c=np.clip(c-bl(c,40)+bl(z,40),0,255)
    X,Y=np.meshgrid(np.arange(w),np.arange(h))
    a=s(Y/120)*s((h-1-Y)/60)*s(X/l if k=='der' else X*0+1)*s((w-1-X)/r); a=a[...,None]
    f[640:640+h,x0:x0+w]=z*(1-a)+c*a
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(G+'hon86.png')
