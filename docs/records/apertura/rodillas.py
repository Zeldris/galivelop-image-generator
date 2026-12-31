# rodillas.py <clave> <fuerza> [semilla]: de rodillas mirando al suelo, en grande, a la misma escala que «grito» (704/470 sobre q2430). Una sola pasada.
import json,sys
from PIL import Image
from grito import O,G,R,W,H,masc
from grito2 import P2
from acaba import grito,remap
import numpy as np
from depie import pega
def guia():
    q=Image.open(O).convert('RGB'); s=W/470; c=q.crop((0,0,344,768)); g=Image.new('RGB',(470,768)); b=q.crop((8,0,12,768)).resize((470,768)); g.paste(b,(0,0)); g.paste(c,(235-172,0),masc(c.size,lambda D:D.rectangle((14,0,310,768),fill=255),6))
    g=g.resize((W,round(768*s)),1); f=Image.new('RGB',(W,H)); f.paste(g.crop((0,0,W,4)).resize((W,H)),(0,0)); f.paste(g,(0,H-g.height))
    z=np.asarray(f).astype(np.float32); Y,X=np.mgrid[0:H,0:W].astype(np.float32); s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))   # brazos: antebrazo +11 % en la guia; se acortan un 9 % desde el hombro
    d=np.where(Y<1165,(Y-800)*.1,36.5*(1-s((Y-1165)/110)))*(Y>800); f=remap(z,X,Y+d*(1-s((X-222)/20)*s((482-X)/20)))
    a=grito(); c=a.copy(); pega(a,c,(300,965,350,1075),1,398,965,[(6,8),(44,8),(44,102),(6,102)],7); f.paste(a,(0,0),masc(f.size,lambda D:D.polygon([(238,988),(464,988),(474,1060),(470,1165),(486,1200),(480,1330),(214,1330),(214,1200),(230,1165),(228,1060)],fill=255),4)); return f   # bajo hasta el suelo y pies, los de grito
P=P2.replace('Both thin wiry child arms are thrown up in a wide V with clenched fists. His head is thrown completely back towards us, so we see only the crown of his head and his hair, which hangs straight down behind his back; his face is turned up to the sky and cannot be seen. ',
 'He sits on his heels, defeated, his head bowed forward looking at the ground, thin wiry child arms hanging limp at his sides, hands open near the ground; his face cannot be seen. ')
P=P.replace('a long worn sleeveless brown hide tunic with','a long sleeveless tunic of smooth worn brown tanned leather, hairless, matte and creased, with').replace('one unbroken piece of hide','one unbroken closed piece of leather').replace('coarse cracked hide, real fur','cracked bare leather, fur only on the collar').replace('the skin and the hide','the skin and the leather')   # rod1 (q2440): con «hide» y «real fur» la tunica salio de pelo y se abrio por abajo
assert 'hide' not in P and 'hairless' in P and 'closed piece' in P and 'only on the collar' in P
assert 'thrown' not in P and 'bowed' in P
def acabada(r):   # el bajo y los pies son siempre los de grito (misma escala): asi no puede quedar hueco bajo la tunica
    r=r.copy(); r.paste(guia(),(0,0),masc(r.size,lambda D:D.polygon([(238,988),(464,988),(474,1060),(470,1165),(486,1200),(480,1330),(214,1330),(214,1200),(230,1165),(228,1060)],fill=255),4)); return r
if __name__=='__main__':
    c,s=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 8001
    guia().save(R+'init-ap-%s.png'%c)
    json.dump({'profile':'lateral','prompt':P,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-ap-%s.png'%c,'strength':s},open(G+c+'.json','w'))
