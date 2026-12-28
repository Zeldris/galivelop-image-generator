# 2 final: pasada suave (n3) devuelta a n88.png con borde difuminado -> nino88.png
import numpy as np, os, glob
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
f=np.asarray(Image.open(G+'n88.png').convert('RGB')).astype(np.float32)
c=np.asarray(Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-n3-nino/@panorama/attempts/q*.raw.png'))[0]).convert('RGB').resize((1344,768),1)).astype(np.float32)
X,Y=np.meshgrid(np.arange(1344),np.arange(768)); s=lambda v:(lambda u:u*u*(3-2*u))(np.clip(v,0,1))
a=(s(X/140)*s((1343-X)/140)*s(Y/100)*s((767-Y)/100))[...,None]
f[560:1328,1150:2494]=f[560:1328,1150:2494]*(1-a)+c*a
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(G+'nino88.png')
