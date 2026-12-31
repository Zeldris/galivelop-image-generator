# choza.py <clave> <semilla>: la choza orca del juego, sola y en grande (panorama, 1344x768), desde texto, para montarla luego en el fondo. Una pasada.
# Referencia (solo lectura): World-Maker-Fantasy/backend/uploads/images/construccion/choza-basica-orco-llanuras-banner.png, y su receta en
# backend/src/services/construction.ts: huesos largos de gargantua clavados en tierra y atados con cuerda de tendon, mas alta que un orco de pie,
# pieles cosidas como paredes y techo, una abertura baja. cho1 (piedra, paja y calavera) era inventada: rechazada.
# Escala: horizonte y=808, camara a unos 0,9 m; una choza de 2,8 m con la base en y=B mide (B-808)*3,09 px.
import json,os,sys
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); REF=os.path.expanduser('~/Desktop/Desarrollos/World-Maker-Fantasy/backend/uploads/images/construccion/choza-basica-orco-llanuras-banner.png')
P=('Live-action film still from a dark fantasy epic, shot on 35mm film, real full-size film set construction, sharp focus. One single primitive orc hut, alone, seen straight on from a low camera one metre above the ground. '
 'The hut is a wide low dome, about twice as wide as it is tall, like the shell of a tortoise. Its whole frame is OUTSIDE and visible: a dozen enormous long leg bones and curved rib bones of a giant beast, thick as tree trunks, dirty ivory colour, cracked and weathered, planted in the ground all around, leaning inwards and curving up to cross at the top, where their knobbly ends stick out. Thick dark sinew cord is wound many times around every joint of the bones. '
 'Under the bone frame the walls and roof are one continuous skin of big irregular patches of old smooth leather, dark reddish brown, hairless, sewn together with coarse visible stitches, sagging between the bones, frayed and torn along the lower edges. '
 'In the front a low wide dark opening, framed by two thick upright bones and one long horizontal bone tied across them as a lintel, black inside. Along both sides a few shorter bones stand upright in the ground like stakes, tied with cord. A few small loose bones lie near the base. '
 'No stone, no straw, no thatch, no wooden beams, no horned skull. The whole hut is inside the frame with empty space on both sides, standing on flat bare red-brown earth with a few dry grass tufts. Behind it only a plain flat grey-blue sky without clouds. '
 'Dim cold blue-grey evening light, soft pale rim light from the sky on the upper bones, soft low contrast shadows, muted colours. No people, no other buildings, no fire, no text.')
if __name__=='__main__':
    c,n=sys.argv[1],int(sys.argv[2])
    json.dump({'profile':'panorama','prompt':P,'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1},open(G+c+'.json','w')); open(G+c+'.ref','w').write(REF+'\n')
