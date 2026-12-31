# depie.py <clave> <fuerza> [semilla]: de pie con el aspecto aprobado: pelo, cuello, cinturon y mancha de «de rodillas» (q2430) sobre el cuerpo de mad1 (q2432).
import json,sys
from PIL import Image
from grito import O,G,R,masc
from grande import madre
M=O.replace('hoj1/@panorama','mad1/@lateral').replace('q2430.raw','q2432')
def pega(g,q,caja,e,centro,arriba,p,b):   # recorte de q ampliado e veces; p, poligono en coordenadas de la caja
    c=q.crop(caja); c=c.resize((round(c.width*e),round(c.height*e)),1); g.paste(c,(round(centro-c.width/2),arriba),masc(c.size,lambda D:D.polygon([(x*e,y*e) for x,y in p],fill=255),b))
def guia():   # el cuerpo (brazos, torso, piernas) es el de mad1: «de rodillas» acorta el torso y, ampliada entera, alargaba los brazos un 13 %
    q=Image.open(O).convert('RGB'); g=Image.open(M).convert('RGB'); m=g.copy()
    pega(g,m,(300,665,372,880),1,417,672,[(8,8),(64,8),(64,205),(8,205)],5); pega(g,m,(330,655,395,740),1,312,652,[(6,6),(59,6),(59,78),(6,78)],5)   # fuera la costura y el cabo del nudo
    pega(g,q,(88,496,252,538),1.33,361,604,[(6,8),(158,8),(158,34),(6,34)],3)   # cinturon
    pega(g,q,(92,530,168,642),1.6,302,690,[(12,8),(40,4),(66,60),(66,100),(34,104),(12,60)],8)   # mancha
    pega(g,q,(22,212,322,475),1.51,369+(172-172)*1.51,108,[(6,120),(60,70),(66,20),(110,4),(190,4),(236,20),(240,70),(294,120),(294,190),(250,196),(236,166),(196,200),(180,256),(130,256),(110,200),(72,176),(56,196),(6,190)],5)   # pelo y cuello
    pega(g,m,(150,120,215,170),1,234,172,[(5,5),(60,5),(60,45),(5,45)],4)   # punta suelta de la oreja vieja
    return g
P=madre.replace(', a thin pale cord belt with a small knot',', a thin pale cord belt').replace('a faded red stain on the left hip','a long faded red stain on the left hip')
if __name__=='__main__':
    c,f=sys.argv[1],float(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 8001
    guia().save(R+'init-ap-%s.png'%c)
    json.dump({'profile':'lateral','prompt':P,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1,'initImage':R[len('examples/tarkor/'):]+'init-ap-%s.png'%c,'strength':f},open(G+c+'.json','w'))
