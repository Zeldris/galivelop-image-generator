# P-p54apg: cara-a y manop-a a 2688x1536. Sin argumentos encarga 9 recortes solapados por imagen (img2img 0,22);
# con `monta` los funde y deja las dos piezas en pendiente/.
import glob, json, os, sys
import numpy as np
from PIL import Image
H=os.path.expanduser
G=H('~/.cache/gvt/gorhorn2/'); R=H('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
B=H('~/.local/share/gvig/projects/tarkor/orders/video/'); P=H('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/')
FIN=" Live-action film still, 35mm, warm low evening sun, shallow depth of field, fine film grain. No text."
PIEZAS={'cara':('cara-a',"Detail of a bearded orc warrior: reddish-brown skin with pores, ivory tusks, black beard, hair with thin braids, fur and bone necklace, red rock."),
        'mano':('manop-a',"Detail of a big orc hand on a knee: reddish-brown skin with pores, cracked dried clay, dirty nails, old scars, red rock.")}
POS=[(x,y) for y in(0,384,768) for x in(0,672,1344)]
def ultimo(k): return sorted(glob.glob(B+k+'/@panorama/attempts/*.raw.png'),key=os.path.getmtime)[-1]
def grande(k): return Image.open(ultimo(k)).convert('RGB').resize((2688,1536),1)
def peso(n,a,b):
    w=np.ones(n,np.float32); r=np.linspace(0,1,n//2,dtype=np.float32)
    if a: w[:n//2]=r
    if b: w[n//2:]=r[::-1]
    return w
for j,(nom,(k,t)) in enumerate(PIEZAS.items()):
    base=grande(k)
    if sys.argv[1:2]==['monta']:
        if len(sys.argv)>2 and nom!=sys.argv[2]: continue
        s=np.zeros((1536,2688,3),np.float32); p=np.zeros((1536,2688,1),np.float32)
        for i,(x,y) in enumerate(POS):
            a=np.asarray(Image.open(ultimo(f'{nom}103-{i}')).convert('RGB'),np.float32)
            w=(peso(768,y>0,y<768)[:,None]*peso(1344,x>0,x<1344)[None,:])[...,None]+1e-4
            s[y:y+768,x:x+1344]+=a*w; p[y:y+768,x:x+1344]+=w
        Image.fromarray(np.clip(s/p+.5,0,255).astype(np.uint8)).save(P+f'tarkor-3-primer-plano-{nom}.png')
        continue
    for i,(x,y) in enumerate(POS):
        base.crop((x,y,x+1344,y+768)).save(R+f'init-103-{nom}{i}.png')
        json.dump({"profile":"panorama","prompt":t+FIN,"params":{"steps":12},"key":f"video/{nom}103-{i}","seed":9700+10*j+i,"count":1,"initImage":f"entrega/referencias/init-103-{nom}{i}.png","strength":.22},open(G+f'{nom}103-{i}.json','w'),indent=1)
