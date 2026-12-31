# depie2.py <clave> <fuerza> [semilla]: retoque de dep1: fuera las costuras (las pedia el texto: «coarse stitching»), cinturon y mancha aprobados (q2430),
# pelo negro. Montaje y pasada suave, para que no reinvente detalles.
import glob,json,sys
from PIL import Image,ImageChops
from depie import P,O,G,R,masc,pega
D=glob.glob(O.replace('hoj1/@panorama','dep1/@lateral').replace('q2430.raw','q*'))[0]
def guia():
    q=Image.open(O).convert('RGB'); g=Image.open(D).convert('RGB'); m=g.copy()
    for cx,b,h in ((408,640,232),(449,634,236),(290,640,70)): pega(g,m,(318,640,372,640+h),1,cx,b,[(8,6),(46,6),(46,h-8),(8,h-8)],5)
    pega(g,m,(345,560,390,598),1,409,580,[(6,5),(39,5),(39,33),(6,33)],4)
    pega(g,q,(88,496,252,538),1.33,361,604,[(6,8),(158,8),(158,34),(6,34)],3); pega(g,q,(92,530,168,642),1.6,302,690,[(12,8),(40,4),(66,60),(66,100),(34,104),(12,60)],8)
    k=masc(g.size,lambda D:D.polygon([(300,128),(430,128),(452,230),(440,330),(420,500),(330,500),(300,330),(286,230)],fill=255),12)
    g.paste(ImageChops.multiply(g,Image.new('RGB',g.size,(185,192,202))),(0,0),k); return g
P2=P.replace('coarse stitching and ','').replace(', coarse stitching','').replace('Long tangled black hair','Long tangled jet black hair')
assert 'stitching' not in P2
if __name__=='__main__':
    c,s=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 8001
    guia().save(R+'init-ap-%s.png'%c)
    json.dump({'profile':'lateral','prompt':P2,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-ap-%s.png'%c,'strength':s},open(G+c+'.json','w'))
