# hoja.py <clave> <fuerza> [semilla] : junta en una sola imagen las tres poses de rodillas (montaje de muneco.py)
# para que Z-Image las pinte a la vez. El montaje es solo la guia de postura y medidas; el acabado lo pone el modelo.
import glob,json,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
Q=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/cabz2/@panorama/attempts/q*.raw.png')
LISO=(104,114,126); E=1.13; SUELO=748; B=ImageFilter.GaussianBlur
CX={'de-rodillas':165,'alzando':575,'grito':1090}   # sin que se toquen
def cabeza():   # cabeza y pelo de #2426, generada entera; sin su fondo liso
    I=Image.open(glob.glob(Q)[0]).convert('RGB'); c=np.asarray(I).astype(np.float32); f=c[40:140,250:450].mean((0,1)); d=np.abs(np.asarray(I.filter(B(1))).astype(np.float32)-f).sum(-1)
    m=Image.new('L',I.size,0); ImageDraw.Draw(m).polygon([(620,165),(760,165),(800,240),(828,285),(815,335),(790,420),(790,560),(770,640),(620,640),(600,560),(585,420),(570,335),(560,285),(600,240)],fill=255)
    a=np.clip((d-30)/60,0,1)*np.asarray(m.filter(B(5)))/255; return Image.fromarray(np.dstack([c,a*255]).astype(np.uint8),'RGBA').crop((540,160,850,660))
def guia():
    g=Image.new('RGBA',(1344,768),LISO+(255,))
    for n,x in CX.items():
        p=Image.open(P+n+'.png').convert('RGBA'); b=p.getchannel('A').point(lambda v:255*(v>40)).getbbox(); s=E/.90; cx=1762; q=p.crop((cx-300,b[1]-60,cx+300,b[3])); q=q.resize((round(q.width*s),round(q.height*s)),1)
        if n=='grito':
            k=cabeza(); e=.50*s; k=k.resize((round(k.width*e),round(k.height*e)),1); q.alpha_composite(k,(q.width//2-k.width//2+round(4*s),round((862-(b[1]-60))*s-150*e)))
        L=Image.new('RGBA',g.size,(0,0,0,0)); L.paste(q,(x-q.width//2,SUELO-q.height)); g.alpha_composite(L)
    return g.convert('RGB')
if __name__=='__main__':
    clave,f=sys.argv[1],float(sys.argv[2]); sem=int(sys.argv[3]) if len(sys.argv)>3 else 8001; n='init-ap-'+clave+'.png'; guia().save(R+n)
    t=('Live-action film still from a dark fantasy epic, shot on 35mm film, practical creature make-up: three views in a row of the very same ten-year-old orc boy, same clothes, same size, all seen strictly from behind, full body, in front of a plain flat grey-blue studio backdrop. '
     'First: kneeling on the ground, sitting on his heels, soles of his bare feet towards us, head bowed, arms hanging. Second: kneeling, both bare arms rising in rage, elbows bent, fists clenched. '
     'Third: kneeling, both arms thrown up in a wide V with clenched fists, head thrown completely back howling at the sky, forehead at the top, hair falling straight down from the crown. '
     'Thin wiry child arms with natural elbows and wrists, reddish-brown skin. Long tangled black hair with thin braids and small white bone beads, long narrow pointed reddish ears, a worn sleeveless brown hide tunic with a ragged hem and a faded red stain on the left hip, a ragged grey-brown fur collar over both shoulders, a thin pale cord belt. '
     'Detailed coarse hide, individual strands of hair, real skin texture. Dim soft cold blue-grey evening light, muted colours, soft shadows. No text.')
    json.dump({'profile':'panorama','prompt':t,'params':{'steps':12},'key':'video/'+clave,'seed':sem,'count':1,'initImage':'entrega/referencias/'+n,'strength':f},open(G+clave+'.json','w'),ensure_ascii=False); print(clave,'listo')
