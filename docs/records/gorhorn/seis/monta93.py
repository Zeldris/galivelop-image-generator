# 6: la grieta con ojos de o6a sobre la 3, por encima del hacha; el resto de la 3 queda igual
import glob, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
o=Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/o6a-ojos/@panorama/attempts/q*.raw.png'))[0]).convert('RGB').resize((788,450),1)
m=Image.new('L',o.size,0); ImageDraw.Draw(m).ellipse((232,-10,590,258),fill=255); m=m.filter(ImageFilter.GaussianBlur(18))
# igualar el tono de la pared generada al de la original en el borde
A=np.asarray(a.crop((1900,0,2688,450))).astype(np.float32); O=np.asarray(o).astype(np.float32); M=np.asarray(m).astype(np.float32)/255
borde=(M>.05)&(M<.5); O=np.clip(O*(A[borde].mean(0)/O[borde].mean(0)),0,255)
g=np.clip((O[...,0]-90)/80,0,1)[...,None]; O=O*(1-g)+np.asarray(o).astype(np.float32)*g
a.paste(Image.fromarray(np.rint(A*(1-M[...,None])+O*M[...,None]).astype(np.uint8)),(1900,0)); a.save(G+'mini93.png')
h=Image.new('RGB',(1344+340,768),'white'); h.paste(a.resize((1344,768),1),(0,0)); h.paste(a.resize((320,183),1),(1354,10)); h.save(G+'hoja93.png')
