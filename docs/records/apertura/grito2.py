# grito2.py <clave> <fuerza> [semilla]: corrige gri1 (q2436): tunica larga hasta el suelo que tapa del todo las piernas (el jiron oscuro de la guia
# acababa en una tira colgando), mancha en su sitio y pelo negro. Cabeza y brazos, los de q2436.
import json,sys
from PIL import Image,ImageChops
from grito import guia as g1,G,O,R,P,masc
Q=O.replace('hoj1/@panorama','gri1/@lateral').replace('q2430.raw','q2436')
def guia():
    a=g1(); f=Image.open(Q).convert('RGB')
    c=ImageChops.multiply(f.crop((590,1180,680,1280)),Image.new('RGB',(90,100),(186,188,194))); f.paste(c,(316,1172),masc((90,100),lambda D:D.rectangle((10,8,78,78),fill=255),7))   # suelo en sombra entre los pies
    t=a.crop((203,966,518,1112)); t=t.resize((330,252),1)
    z=[(62,4),(268,4),(292,60),(318,170),(324,226),(300,238),(282,224),(258,244),(236,228),(212,246),(190,230),(165,247),(140,229),(116,246),(92,228),(70,244),(46,226),(26,238),(8,224),(14,170),(38,60)]
    f.paste(t,(196,962),masc(t.size,lambda D:D.polygon(z,fill=255),3))
    m=masc(f.size,lambda D:D.polygon([(330,572),(390,572),(430,640),(436,900),(400,985),(330,985),(290,900),(282,640)],fill=255),14)
    f.paste(ImageChops.multiply(f,Image.new('RGB',f.size,(165,170,178))),(0,0),m); return f
P2=P.replace('a worn sleeveless brown hide tunic with a ragged hem and a faded red stain on the left hip','a long worn sleeveless brown hide tunic with a long faded red stain on the left hip; its ragged hem reaches the ground and covers his legs completely, one unbroken piece of hide, only the soles of his feet show below it').replace('Long tangled black hair','Long tangled jet black hair')
assert P2.count('reaches the ground')==1
if __name__=='__main__':
    c,s=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 8001
    guia().save(R+'init-ap-%s.png'%c)
    json.dump({'profile':'lateral','prompt':P2,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-ap-%s.png'%c,'strength':s},open(G+c+'.json','w'))
