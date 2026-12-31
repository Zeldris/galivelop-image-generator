# cerca.py <pose> <clave> <fuerza> [semilla] : prepara la pasada de cerca (imagen sobre imagen) de los brazos y hombros de una pose
# ya montada con muneco.py, sobre un fondo liso para poder recortarla despues. Deja la base y el pedido listos para turno.sh.
import json,os,sys
from PIL import Image
P=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
ZONA=(1440,664,2084,1032); LISO=(104,114,126)   # 644x368, a 1344x768
ACC={'alzando':'He has just begun to throw both bare arms up in rage: elbows bent, forearms rising, both hands clenched into tight fists at the height of his head. His head is starting to tip back.',
 'grito':'Both bare arms are thrown high in the air in rage in a wide V, both hands clenched into tight fists above his head, the fur collar pushed up by his raised shoulders. His head has fallen back: we look at the top of his skull, the tips of his ears point down.'}
if __name__=='__main__':
    pose,clave,f=sys.argv[1],sys.argv[2],float(sys.argv[3]); sem=int(sys.argv[4]) if len(sys.argv)>4 else 8001
    p=Image.open(P+pose+'.png').convert('RGBA').crop(ZONA); b=Image.new('RGBA',p.size,LISO+(255,)); b.alpha_composite(p); n='init-ap-'+clave+'.png'
    b.convert('RGB').resize((1344,768),1).save(R+n)
    t='Live-action film still from a dark fantasy epic, shot on 35mm film, practical creature make-up. Close view of the back of a ten-year-old orc boy, small, strictly from behind, his face not visible, dim soft cold blue-grey evening light. '+ACC[pose]+' Thin but strong child arms with natural elbows, wrists and shoulders, reddish-brown skin caked in dried clay. Long tangled black hair with thin braids and small white bone beads, long narrow pointed reddish ears, a worn sleeveless brown hide tunic with a ragged grey-brown fur collar, a cord belt. Behind him only a plain empty flat grey-blue backdrop, out of focus. Muted colours, soft low contrast shadows. No other people, no text.'
    json.dump({'profile':'panorama','prompt':t,'params':{'steps':12},'key':'video/'+clave,'seed':sem,'count':1,'initImage':'entrega/referencias/'+n,'strength':f},open(G+clave+'.json','w'),ensure_ascii=False); print(clave,'listo')
