# 2: quita la huella suelta, sube a 2688x1536 y deja el recorte de nino y fuego para la pasada suave
import numpy as np, os, glob, json
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=np.asarray(Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/gorhorn-n2-nino/@panorama/attempts/q*.raw.png'))[0]).convert('RGB')).astype(np.float32)
Y,X=np.mgrid[0:768,0:1344].astype(np.float32)
m=np.clip((1.5-np.hypot((X-601)/62,(Y-701)/44))*2,0,1)[...,None]
a=a*(1-m)+np.roll(a,(0,175),(0,1))*m      # arena de 175 px a la izquierda
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((2688,1536),1); im.save(G+'n88.png'); im.crop((1150,560,2494,1328)).save(R+'init-88-nino.png')
json.dump({"profile":"panorama","prompt":"Live-action film still from a dark fantasy epic, 35mm film, razor sharp. Night falling, cold blue-grey sky. A ten-year-old orc boy seen strictly from behind: long tangled black hair with two thin braids and small bone beads, long pointed ears, reddish-brown skin caked in dried clay, worn sleeveless hide tunic with ragged fur collar and cord belt, shins wrapped in cloth strips, bare dusty feet. Far away a fire burns at the foot of a column of dark smoke among a few black tent poles. Rippled red sand with a line of small footprints. Muted dark umber, dried-blood red, cold blue-grey, one warm orange spot. Fine film grain. No other people, no text.","params":{"steps":12},"key":"video/gorhorn-n3-nino","seed":8188,"count":1,"initImage":"entrega/referencias/init-88-nino.png","strength":.22},open(G+'n3.json','w'),indent=1)
