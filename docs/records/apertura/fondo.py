# P-hrfeqw: fondo nuevo, el gran campamento Maktor arrasado, sin el niño ni huellas (pedido de la persona, 30-12)
import os, json, random
from PIL import Image, ImageDraw, ImageFilter
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/')
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'
random.seed(7)
c=Image.open(O+'plancha.png').convert('RGB').resize((1344,768),1)
# arena lisa (sin huellas) y cielo sin la hoguera: degradados tomados del lado derecho
tira=c.crop((1150,0,1344,768)).resize((1,768),1).resize((1344,768))
c=Image.blend(tira,c,.12); d=ImageDraw.Draw(c); H=392
for x in range(20,1340,9):  # empalizada rota
    if 560<x<720 or random.random()<.22: continue
    h=random.randint(12,40); d.line((x,H+8,x+random.randint(-7,7),H+8-h),fill=(34,24,22),width=5)
for _ in range(55):  # chozas redondas quemadas, más grandes cuanto más cerca
    y=random.randint(H-6,H+62); s=(y-H+26)*.55; x=random.randint(30,1310)
    d.chord((x-s,y-s*.55,x+s,y+s*.55),180,360,fill=(52,34,28))
    for k in range(-2,3): d.line((x+k*s*.45,y,x+random.randint(-4,4),y-s*random.uniform(.7,1.1)),fill=(20,14,13),width=2)
humo=Image.new('L',c.size,0); hd=ImageDraw.Draw(humo)
for x0,alto in((150,330),(430,230),(690,380),(960,260),(1220,300)):
    for i in range(30):
        t=i/30; y=H-t*alto; x=x0-t*t*170+random.randint(-9,9); r=9+t*46
        hd.ellipse((x-r,y-r,x+r,y+r),fill=int(190*(1-t*.6)))
c=Image.composite(Image.new('RGB',c.size,(30,30,34)),c,humo.filter(ImageFilter.GaussianBlur(9))); d=ImageDraw.Draw(c)
for x in(120,300,455,700,940,1190):
    y=H+random.randint(0,30); d.polygon([(x-20,y),(x-6,y-30),(x,y-12),(x+9,y-36),(x+22,y)],fill=(228,108,30))
d.line((640,H+30,668,H-70),fill=(38,26,20),width=13); d.line((652,H-30,700,H-46),fill=(38,26,20),width=8)  # tótem caído
c.save(R+'init-ap-fondo.png')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location. 35mm lens, very wide shot from slightly above. Nightfall, cold blue-grey sky. "
"Across the whole horizon, from edge to edge, the smoking ruins of a huge orc war camp of a large clan: a long broken stockade of sharpened tree trunks, dozens and dozens of burned round huts with low stone walls and charred bone and wooden roof ribs, collapsed watchtowers, torn red banners, a great carved clan totem fallen in the middle, many separate fires and many tall columns of dark smoke. "
"In front, a wide empty plain of red sand with wind ripples, smooth and untouched, no footprints. Muted dark umber, dried-blood red, cold blue-grey, warm orange only from the fires. Fine film grain. No people, no bodies, no animals, no text.")
for nom,f,s in(('mak-t1',None,9931),('mak-t2',None,9932),('mak-58',.58,9933),('mak-70',.7,9934)):
    d={"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+nom,"seed":s,"count":1}
    if f: d.update(initImage="entrega/referencias/init-ap-fondo.png",strength=f)
    json.dump(d,open(G+nom+'.json','w'),indent=1)
c.resize((672,384),1).save('/tmp/claude-1000/s/130121401280/scratchpad/boceto.png')
