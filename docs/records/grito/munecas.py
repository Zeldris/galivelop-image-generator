# munecas.py GUIA SALIDA: tapa en la guia del aullador el corte entre pelo y piel de tres munecas (la izquierda de la imagen no lo tiene), con pelo del propio antebrazo
# llevado hacia los dedos en tres pasos, mas oscuro cuanto mas abajo. Solo toca la guia, antes de la unica pasada del modelo.
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
g=Image.open(sys.argv[1]).convert('RGB'); k=g.width/2688
# zona a tapar, desplazamiento desde donde sale el pelo, oscurecido (coordenadas de 2688x1536)
Z=[([(1540,1030),(1600,1015),(1700,1030),(1800,1060),(1845,1090),(1830,1150),(1740,1130),(1640,1110),(1560,1110),(1530,1070)],(10,-120),.72),
   ([(1975,850),(2030,835),(2075,880),(2085,935),(2045,945),(2000,900)],(-70,-90),.6),
   ([(2345,780),(2400,765),(2450,830),(2470,890),(2425,905),(2370,850)],(-90,-70),.6)]
for p,(dx,dy),o in Z:
    a=np.asarray(g).astype(np.float32); m=Image.new('L',g.size,0); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in p],fill=255)
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(11*k))).astype(np.float32)[...,None]/255; s=np.roll(a,(round(-dy*k),round(-dx*k)),(0,1))
    g=Image.fromarray(np.clip(a*(1-m)+s*o*m,0,255).astype(np.uint8))
g.save(sys.argv[2])
