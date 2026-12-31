# choza_i2i.py <render de choza3d.py> : pinta la choza del juego sobre la maqueta 3D propia, img2img con dos fuerzas (cho3a 0,60 y cho3b 0,72).
# Desde solo texto (cho2, q2443) salia otra choza: huesos sueltos apoyados en una carpa de cuero nuevo. La maqueta fija forma y armazon.
import json,os,sys
from PIL import Image
from choza import G,REF
R='examples/tarkor/entrega/referencias/'; Image.open(sys.argv[1]).convert('RGB').point(lambda v:min(255,int((v/255)**.85*262))).save(R+'init-choza.png')
P=('Live-action film still from a dark fantasy epic, shot on 35mm film, real full-size film set construction, razor sharp focus. One single primitive orc hut, alone, seen straight on from a low camera one metre above the ground. '
 'A dome-shaped hut whose frame is OUTSIDE and visible: enormous old leg bones and ribs of a giant beast curving up from the ground and crossing at the top, weathered real bone, yellowed and brown with dirt, dry, deeply cracked along the grain, chipped ends, dark grime in the pores. Every joint is lashed with many turns of old frayed dark brown sinew cord, uneven and knotted, with loose hanging ends. '
 'Under the frame, walls and roof of very old raw animal hides, dark reddish brown, stiff, dry and wrinkled, matt, stained, big irregular pieces sewn together with thick crude stitches, sagging between the bones, holed and ragged, hanging strips along the torn edges. '
 'In front a low wide dark opening, black inside, framed by two thick upright bones and a long bone lashed across them as a lintel, with torn strips of hide hanging from it. At both sides a few bones stand in the ground like stakes, wrapped with cord. Small old bones lie half buried near the base. '
 'Cracked bare red-brown earth with dust, small stones and a few dry grass tufts at the foot of the hut. Behind it only a plain flat grey-blue sky without clouds. Dim cold blue-grey evening light, soft pale rim light on the upper bones, soft shadows, muted colours. No people, no other buildings, no fire, no text.')
for c,s,f in (('cho3a',8301,.60),('cho3b',8302,.72)):
    json.dump({'profile':'panorama','prompt':P,'params':{'steps':12},'key':'video/'+c,'seed':s,'count':1,'initImage':'entrega/referencias/init-choza.png','strength':f},open(G+c+'.json','w')); open(G+c+'.ref','w').write(REF+'\n')
