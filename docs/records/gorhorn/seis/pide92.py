# segunda tanda: 4 con la cabeza entera del hacha y fuerza baja (conserva rotura y mellas); 5 mas tosca sobre t5c
import json, os, glob
from PIL import Image
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
c=a.crop((2040,250,2660,778)); w,h=c.size; W=round(h*1.75); o=Image.new('RGB',(W,h))
l=(W-w)//2; o.paste(c,(l,0))
from PIL import ImageDraw, ImageFilter
for x0,ancho,izq in((0,l,True),(l+w,W-w-l,False)):
    p=a.crop((2320,0,2660,250)).resize((ancho+40,h),1).filter(ImageFilter.GaussianBlur(3))
    m=Image.new('L',(ancho+40,h),255); d=ImageDraw.Draw(m)
    for k in range(40): d.line([(ancho+k,0),(ancho+k,h)] if izq else [(39-k,0),(39-k,h)],fill=int(255*(39-k)/39))
    o.paste(p,(x0 if izq else x0-40,0),m)
o.resize((1344,768),1).save(R+'init-92-hacha.png')
Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/t5c-totem/@panorama/attempts/q*.raw.png'))[0]).convert('RGB').save(R+'init-92-totem.png')
def saca(k,origen,s,f,init,extra=''):
    d=json.load(open(G+origen)); d.update(key='video/'+k,seed=s,strength=f,initImage='entrega/referencias/'+init); d['params']={'steps':12}
    d['prompt']=extra+d['prompt']; json.dump(d,open(G+k+'.json','w'),indent=1)
saca('h4c-hacha','h4a-hacha.json',9003,.3,'init-92-hacha.png','A jagged saw-toothed broken upper edge with sharp iron teeth. ')
saca('h4d-hacha','h4a-hacha.json',9004,.4,'init-92-hacha.png','A jagged saw-toothed broken upper edge with sharp iron teeth. ')
saca('t5d-totem','t5c-totem.json',9014,.55,'init-92-totem.png','Very crude primitive whittling: uneven gouged grooves, a lopsided asymmetric shape, chisel slips and splinters, rough hacked facets. ')
