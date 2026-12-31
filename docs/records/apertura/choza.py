# choza.py <clave> <semilla> <estado>: una choza sola y en grande (panorama, 1344x768), desde texto, para montarla luego en el fondo. Una pasada.
# Escala de la escena: horizonte y=808, camara a 502 px sobre los pies del niño (de pie mide 720 a escala 1, unos 1,3 m): camara a unos 0,9 m.
# Una choza de 2,8 m con la base en y=B mide (B-808)*3,09 px y el horizonte la corta a un tercio: el tejado SIEMPRE asoma por encima.
# En fondo-10 las de delante (base 950, alto 95) miden menos de la mitad que el niño: por eso parecen de maqueta.
import json,os,sys
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
E={'entera':'The hut is abandoned but still standing, its doorway a dark empty hole, soot stains around the opening.',
   'quemada':'Half of the roof has burned away and shows charred black poles, scorched hides hang in tatters, soot blackens the wall; the fire is already out, no flames, no smoke.'}
P=('Live-action film still from a dark fantasy epic, shot on 35mm film, real full-size film set construction, sharp focus. One single large orc clan hut, alone, seen straight on from a low camera one metre above the ground, so its heavy roof rises well above eye level. '
 'Low round wall of rough field stones packed with dried mud, a heavy crooked timber doorway tall enough for a big orc, a wide sagging domed roof of thick bent poles covered with old dark hides and bundles of dry thatch, lashed with rope and sinew, a few big weathered animal bones and tusks tied over the doorway. %s '
 'Real weathered materials: cracked mud, split wood grain, frayed rope, creased leather, individual straws. The whole hut is inside the frame with empty space on both sides, standing on a strip of flat bare red-brown earth. Behind it only a plain flat grey-blue studio backdrop. '
 'Dim cold blue-grey evening light, soft pale rim light from the sky on the roof edge, soft low contrast shadows, muted colours. No people, no other buildings, no text.')
if __name__=='__main__':
    c,n,e=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    json.dump({'profile':'panorama','prompt':P%E[e],'params':{'steps':12},'key':'video/'+c,'seed':n,'count':1},open(G+c+'.json','w'))
