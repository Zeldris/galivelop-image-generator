# Quita la mancha gris de bordes rectos del dorso: conserva la textura y toma el tono de la piel de alrededor
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
F=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/tarkor-3-primer-plano-mano.png')
a=Image.open(F).convert('RGB'); A=np.asarray(a).astype(np.float32)
m=Image.new('L',a.size,0)
ImageDraw.Draw(m).polygon([(1325,230),(1420,180),(1490,170),(1500,95),(1650,100),(1670,210),(1760,250),(1830,350),(1815,470),(1720,460),(1680,330),(1620,330),(1600,440),(1490,430),(1480,340),(1360,330)],fill=255)
dur=np.asarray(m.filter(ImageFilter.MaxFilter(21))).astype(np.float32)/255
def gauss(X,r):  # desenfoque en coma flotante (PIL no lo hace con modo F en todas las versiones)
    for eje in(0,1):
        for _ in range(3):
            w=2*r+1; p=np.pad(X,[(r+1,r) if e==eje else (0,0) for e in range(X.ndim)],mode='edge'); c=np.cumsum(p,axis=eje,dtype=np.float64)
            X=((np.take(c,range(w,c.shape[eje]),axis=eje)-np.take(c,range(0,c.shape[eje]-w),axis=eje))/w).astype(np.float32)
    return X
y0,y1,x0,x1=0,640,1150,2000
Z=A[y0:y1,x0:x1]; f=1-dur[y0:y1,x0:x1,None]
piel=gauss(Z*f,45)/np.maximum(gauss(np.repeat(f,3,2),45),1e-3)
Mz=np.asarray(m.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)[y0:y1,x0:x1,None]/255
A[y0:y1,x0:x1]=Z+Mz*(piel-gauss(Z,14))
Image.fromarray(np.clip(np.rint(A),0,255).astype(np.uint8)).save(F)
Image.open(F).crop((1200,40,1900,480)).resize((1400,880),1).save('/tmp/claude-1000/s/130121401280/scratchpad/mancha.png')
