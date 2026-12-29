# 6: sube el brillo de animal solo en los ojos de la variante o6e
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
P=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/')
a=Image.open(P+'tarkor-6-miniatura-e.png').convert('RGB')
A=np.asarray(a).astype(np.float32)
def disco(rx,ry,r):
    m=Image.new('L',a.size,0); d=ImageDraw.Draw(m)
    for x,y in((2267,168),(2349,168)): d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[...,None]/255
L=A.mean(2,keepdims=True)
ojo=disco(17,10,3)*np.clip((L-35)/50,0,1)   # solo el iris claro: pupila y parpado se quedan
A=A*(1-ojo)+np.clip(A*[2.6,2.1,.9]+[40,18,0],0,255)*ojo
A=np.clip(A+disco(30,20,14)*[38,17,0],0,255)
b=Image.fromarray(np.rint(A).astype(np.uint8)); b.save(P+'tarkor-6-miniatura-e-brillo.png')
h=Image.new('RGB',(1040,400),'white'); h.paste(b.crop((1900,0,2688,450)).resize((700,400),1),(0,0)); h.paste(b.resize((320,183),1),(720,100))
h.save('/tmp/claude-1000/s/130121401280/scratchpad/brillo.png')
