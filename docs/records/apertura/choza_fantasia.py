# choza_fantasia.py <render de choza3d.py ... f> : cho4, la choza del juego con luz y formas de fantasia (la persona: cho3a parecia una foto del mundo real,
# y Gorhorn es realista tirando a fantastico). Mismos materiales que choza_i2i.py; cambian luz, color y densidad del armazon.
import json,sys
from PIL import Image
from choza import G,REF
R='examples/tarkor/entrega/referencias/'; Image.open(sys.argv[1]).convert('RGB').save(R+'init-choza-f.png')
P=('Epic dark fantasy film still, dramatic cinematic lighting, rich deep colour, painterly chiaroscuro, highly detailed, sharp focus. One single savage orc hut, alone, seen straight on from a low camera. '
 'A massive dome built from the bones of giant beasts: a dense, irregular, overlapping frame of thick twisted leg bones and ribs OUTSIDE, curving up from the ground and crossing at the top, ancient, dark ivory and brown, stained, cracked along the grain, grime in every pore. Every joint is lashed with many turns of old frayed dark sinew cord, knotted, with loose hanging ends. '
 'Under the frame, walls and roof of old raw hides, deep dried-blood red and dark umber, stiff and wrinkled, big irregular pieces sewn with thick crude stitches, sagging between the bones, torn, with ragged hanging strips. '
 'In front a low wide opening, pitch black inside, framed by two thick upright bones and a long bone lashed across them as a lintel, torn strips of hide hanging from it. At both sides bones stand in the ground like stakes, wrapped with cord. Small old bones half buried near the base. Cracked red-brown earth, dust, a few dry grass tufts. '
 'Night is falling. Low warm orange firelight from far outside the frame on the left rakes across the bones and hides, carving every volume; cold blue light from the dusk sky on the right edges; deep dark readable shadows between the bones. Strong contrast of warm and cold. Behind it only a plain dark blue-grey sky without clouds. No visible fire, no people, no other buildings, no text.')
json.dump({'profile':'panorama','prompt':P,'params':{'steps':12},'key':'video/cho4','seed':8401,'count':1,'initImage':'entrega/referencias/init-choza-f.png','strength':.60},open(G+'cho4.json','w')); open(G+'cho4.ref','w').write(REF+'\n')
