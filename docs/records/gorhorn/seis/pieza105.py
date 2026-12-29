# Quita la pieza clara pegada al colmillo en el primer plano de la cara: se rellena con la piel de su izquierda
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
F=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/tarkor-3-primer-plano-cara.png')
a=Image.open(F).convert('RGB')
m=Image.new('L',a.size,0)
ImageDraw.Draw(m).polygon([(1088,610),(1108,612),(1107,650),(1108,694),(1096,694),(1083,682),(1085,668),(1072,648),(1073,636),(1080,620)],fill=255)
m=np.asarray(m.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32)/255
# nada a la derecha del canto del colmillo
m*=np.clip((1108-np.arange(a.width))/3,0,1)[None,:]
A=np.asarray(a).astype(np.float32); S=np.roll(A,36,axis=1)
Image.fromarray(np.rint(A*(1-m[...,None])+S*m[...,None]).astype(np.uint8)).save(F)
a=Image.open(F).crop((1040,580,1200,720)).resize((960,840),1).save('/tmp/claude-1000/s/130121401280/scratchpad/pieza.png')
