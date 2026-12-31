# OJO: kle1 no corre, el perfil de esta maquina admite 1 referencia (31-12).
# grande.py : una sola figura por imagen, en grande (perfil lateral, 704x1344). Dos pedidos:
#  mad1 = la madre (de-pie) ampliada y repintada con Z-Image; kle1 = FLUX.2 klein con dos referencias: 1 personaje y ropa, 2 postura (montaje medido).
import json,os
from PIL import Image
from hoja import P,G,R,LISO,cabeza
W,H=704,1344; REF='entrega/referencias/'
def sola(n,cx,ancho):   # la figura centrada, a todo lo que cabe, sobre fondo liso
    p=Image.open(P+n+'.png').convert('RGBA'); b=p.getchannel('A').point(lambda v:255*(v>40)).getbbox(); m=60; q=p.crop((cx-ancho,b[1]-m,cx+ancho,b[3]))
    if n=='grito':
        k=cabeza(); e=.5; k=k.resize((round(k.width*e),round(k.height*e)),1); q.alpha_composite(k,(ancho-k.width//2+4,862-(b[1]-m)-75))
    s=min(W/q.width,(H-50)/q.height); q=q.resize((round(q.width*s),round(q.height*s)),1); g=Image.new('RGBA',(W,H),LISO+(255,)); L=Image.new('RGBA',g.size,(0,0,0,0)); L.paste(q,((W-q.width)//2,H-30-q.height)); g.alpha_composite(L); print(n,'x%.2f'%s); return g.convert('RGB')
LUZ='Dim cold blue-grey evening light, with a soft pale rim light from the sky outlining his hair, ears, shoulders and arms and giving volume to the skin and the hide. Behind him only a plain flat grey-blue studio backdrop. Muted colours. No text.'
ROPA='a worn sleeveless brown hide tunic with a ragged hem, coarse stitching and a faded red stain on the left hip, a ragged grey-brown fur collar over both shoulders, a thin pale cord belt with a small knot'
madre=('Live-action film still from a dark fantasy epic, shot on 35mm film, practical creature make-up. Full body rear view of a ten-year-old orc boy standing still, seen strictly from behind, his face not visible, thin wiry child arms hanging at his sides. '
 'Long tangled black hair to the middle of his back with two thin braids and small white bone beads, long narrow pointed reddish ears, reddish-brown skin with dust and real pores, '+ROPA+', beige cloth wraps on both shins, bare feet. Individual strands of hair, coarse cracked hide, real fur. '+LUZ)
kle=('Match the exact pose from image 2: kneeling on the ground seen strictly from behind, soles of the bare feet towards us, both arms thrown up in a wide V with clenched fists, head thrown completely back looking at the sky, same arm length and same body angle. '
 'Use the orc boy and the clothing from image 1: same long black hair with braids and white bone beads, same pointed reddish ears, same reddish-brown skin, same ragged fur collar, same brown hide tunic with the faded red stain on the left hip, same cord belt. '
 'Live-action film still, 35mm film, detailed hair, hide and skin texture. '+LUZ)
if __name__=='__main__':
    sola('de-pie-limpio',1772,180).save(R+'init-ap-madre.png'); sola('grito',1762,245).save(R+'init-ap-postura-grito.png')
    json.dump({'profile':'lateral','prompt':madre,'params':{'steps':12},'key':'video/mad1','seed':8001,'count':1,'initImage':REF+'init-ap-madre.png','strength':.5},open(G+'mad1.json','w'))
    json.dump({'profile':'lateral','prompt':kle,'params':{'steps':6},'key':'video/kle1','seed':8001,'count':1,'references':[REF+'init-ap-madre.png',REF+'init-ap-postura-grito.png']},open(G+'kle1.json','w'))
