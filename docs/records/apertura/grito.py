# grito.py <clave> <fuerza> [semilla]: guia del grito desde el aspecto aprobado (q2430): cuerpo y pelo de «brazos en alto», brazos de la tercera figura.
# Cabeza echada atras y vista de espaldas: baja, acortada, sin ningun rasgo de la cara (con una nariz en la guia el modelo la pinta de frente).
import json,os,sys
from PIL import Image,ImageDraw,ImageFilter
O=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/hoj1/@panorama/attempts/q2430.raw.png')
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'; W,H=704,1344
def masc(t,forma,b): m=Image.new('L',t,0); forma(ImageDraw.Draw(m)); return m.filter(ImageFilter.GaussianBlur(b))
def guia():
    q=Image.open(O).convert('RGB'); X=860; g=q.crop((X,0,1330,768)); d=515
    liso=q.crop((720,20,860,160)).resize((250,260)); g.paste(liso,(120,150),masc((250,260),lambda D:D.polygon([(40,10),(205,10),(205,150),(232,250),(18,250),(40,150)],fill=255),4))   # fuera la cabeza de frente
    c=q.crop((440,290,728,768)); g.paste(c,(440+d-X,290),masc(c.size,lambda D:D.polygon([(22,30),(100,8),(190,8),(262,30),(268,84),(226,100),(262,350),(250,478),(30,478),(24,350),(64,100),(18,84)],fill=255),4))   # cuerpo de espaldas
    k=q.crop((485,165,675,425)); a=k.resize((190,285),1); g.paste(a,(485+d-X,232),masc(a.size,lambda D:(D.ellipse((38,8,152,150),fill=255),D.rectangle((46,80,144,274),fill=255),D.polygon([(8,42),(60,62),(60,98),(20,86)],fill=255),D.polygon([(182,42),(130,62),(130,98),(170,86)],fill=255)),3))
    s=W/g.width; g=g.resize((W,round(768*s)),1); f=Image.new('RGB',(W,H)); f.paste(g.crop((0,0,W,4)).resize((W,H)),(0,0)); f.paste(g,(0,H-g.height))
    for (x,y,a,b),p in (((206,560,50,54),[(4,4),(46,4),(46,40),(22,50),(10,34)]),((156,716,86,62),[(4,14),(30,20),(60,20),(80,30),(80,58),(4,58)])):   # restos junto al brazo y bajo el cuello
        f.paste(f.crop((300,430,300+a,430+b)),(x,y),masc((a,b),lambda D:D.polygon(p,fill=255),3))
    return f
P=('Live-action film still from a dark fantasy epic, shot on 35mm film, practical creature make-up. Full body rear view of a ten-year-old orc boy kneeling on the ground, seen strictly from behind, the soles of his bare feet towards us. '
 'Both thin wiry child arms are thrown up in a wide V with clenched fists. His head is thrown completely back towards us, so we see only the crown of his head and his hair, which hangs straight down behind his back; his face is turned up to the sky and cannot be seen. '
 'Long tangled black hair with thin braids and small white bone beads, narrow pointed reddish ears, reddish-brown skin with dust and real pores, a ragged grey-brown fur collar over both shoulders, a worn sleeveless brown hide tunic with a ragged hem and a faded red stain on the left hip, a thin pale cord belt. '
 'Individual strands of hair, coarse cracked hide, real fur. Dim cold blue-grey evening light, with a soft pale rim light from the sky outlining his hair, ears, shoulders and arms and giving volume to the skin and the hide. Behind him only a plain flat grey-blue studio backdrop. Muted colours. No text.')
if __name__=='__main__':
    c,f=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 8001
    guia().save(R+'init-ap-%s.png'%c)
    json.dump({'profile':'lateral','prompt':P,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-ap-%s.png'%c,'strength':f},open(G+c+'.json','w'))
