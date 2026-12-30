# P-hrfeqw: base propia sobre el boceto elegido (fx6-b, #2400) y acabado Z-Image: más focos, humo y chozas caídas; sin postes ni animal.
import os, glob, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'
a=np.asarray(Image.open(glob.glob(os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/fx6-b/@panorama/attempts/q*.raw.png'))[0]).convert('RGB')).astype(np.float32)
rng=np.random.default_rng(6); W,H=1344,768; B=ImageFilter.GaussianBlur
def tapa(x0,y0,x1,y1,dx):   # copia el terreno de al lado con borde suave
    global a
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).rectangle((x0,y0,x1,y1),fill=255)
    m=np.asarray(m.filter(B(3)),np.float32)[...,None]/255; a=a*(1-m)+np.roll(a,(0,dx),(0,1))*m
for x,y0,y1 in((742,460,508),(843,456,508),(992,450,482),(1145,450,490),(1338,450,512),(262,494,530),(72,520,560),(271,470,500),(211,480,508),(160,484,510),(112,486,510),(66,490,512),(14,494,520),(328,468,494),(384,466,490),(456,462,488),(510,460,482),(603,456,480),(548,460,484),(696,456,480)): tapa(x-6,y0-4,x+6,y1+2,24 if x<1300 else -24 if x<20 else 24)
tapa(40,454,72,470,40)
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
FOCOS=[(168,388,1.0),(232,400,.8),(345,392,.9),(402,346,.8),(500,338,1.5),(575,345,1.6),(668,392,.8),(752,366,.9),(805,352,1.0),(880,382,.9),(985,372,.7),(1100,372,.6)]
CAIDAS=[(232,412,30),(345,392,30),(668,390,26),(752,384,25),(880,380,24),(1100,370,17)]
d=ImageDraw.Draw(im)
for x,y,r in CAIDAS:        # techo hundido: mancha quemada y costillas de madera
    d.polygon([(x-r,y+8),(x-r*.7,y-6),(x-r*.1,y+1),(x+r*.4,y-9),(x+r,y+8)],fill=(20,15,15))
    for k in range(6): X=x-r*.8+k*r*.32; d.line((X,y+6,X+rng.uniform(-8,8),y-rng.uniform(10,20)),fill=(14,10,10),width=2)
humo=Image.new('L',(W,H)); h=ImageDraw.Draw(humo)
for x,y,f in FOCOS:         # el viento lo lleva a la izquierda, como el grande del boceto
    alto=90+130*f
    for i in range(40):
        t=i/39; X=x-(t**1.5)*alto*1.05+rng.normal(0,3+9*t); Y=y-6-t*alto; r=3+t*26*f+rng.uniform(0,5)
        h.ellipse((X-r,Y-r*.8,X+r,Y+r*.8),fill=int(205*(1-.75*t)))
humo=humo.filter(B(5)); ru=Image.fromarray(rng.integers(90,255,(48,84),dtype=np.uint8)).resize((W,H),3)
hm=np.asarray(humo,np.float32)/255*np.asarray(ru,np.float32)/255
b=np.asarray(im,np.float32); b=b*(1-hm[...,None])+np.array([25,26,31],np.float32)*hm[...,None]
luz=Image.new('RGB',(W,H)); l=ImageDraw.Draw(luz)
for x,y,f in FOCOS: l.ellipse((x-46*f,y-30*f,x+46*f,y+22*f),fill=(120,48,10))
b=b+np.asarray(luz.filter(B(16)),np.float32)*.8
fu=Image.new('RGB',(W,H)); q=ImageDraw.Draw(fu)
for x,y,f in FOCOS:
    for k in range(7):
        X=x+rng.uniform(-17,17)*f; al=rng.uniform(9,27)*f; w=rng.uniform(3,6)*f
        q.polygon([(X-w,y+3),(X-w*.5-2,y-al*.5),(X-4*f,y-al),(X+w*.6,y-al*.45),(X+w,y+3)],fill=(255,int(rng.uniform(110,190)),40))
fu=np.asarray(fu.filter(B(1.2)),np.float32); b=np.maximum(b,fu)
Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save(R+'init-ap-fondo7.png')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, razor sharp, richly detailed natural textures. Dusk just after sunset, cold blue-grey sky with a thin dull orange glow at the horizon, soft dim light. "
"View from a low rise over a wide plain of dry pasture. Far away a large orc clan village is being destroyed by fire: many low round huts of different sizes with walls of stacked stone and red mud and wide sagging roofs of dark patched hides, a great round hall on a low mound, a broken stockade of sharpened logs. "
"Many separate fires, roofs burning, huts collapsed into black charred beams, glowing embers, many plumes of thick black smoke leaning to the left and merging into one enormous dark cloud lit orange from below. Beside the village a pond with reeds reflects the fire. Flat-topped red mesas far behind in haze. "
"Foreground: a wide open clearing of bare red-brown earth, dry and cracked, with fine gravel, small pebbles and sparse dust, tufts of long dry yellow grass and weathered red sandstone rocks at the edges. Muted dark umber, dried-blood red, cold blue-grey, orange only from the fires. Fine film grain. No people, no animals, no text.")
json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/fz7","seed":9991,"count":1,"initImage":"entrega/referencias/init-ap-fondo7.png","strength":.55},open(G+'fz7.json','w'),indent=1)
