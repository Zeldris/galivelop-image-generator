# 6: en vez de ojos, gesgurios que salen y entran por varios agujeros de la pared (pedido de la persona, 30-12)
import json, os, math
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
c=a.crop((1900,0,2688,450)).resize((1344,768),1)
def capa(color,dibuja,r):
    global c
    m=Image.new('L',c.size,0); dibuja(ImageDraw.Draw(m))
    c=Image.composite(Image.new('RGB',c.size,color),c,m.filter(ImageFilter.GaussianBlur(r)))
HUECOS=[(330,130,85,65),(720,90,70,55),(1070,180,95,72),(520,340,75,58),(900,390,80,60)]
for x,y,rx,ry in HUECOS:
    capa((18,9,6),lambda d:d.polygon([(x+rx*(1+.22*math.sin(3*t+x))*math.cos(t),y+ry*(1+.22*math.cos(4*t+y))*math.sin(t)) for t in [i*math.pi/12 for i in range(24)]],fill=255),3)
def bicho(x,y,g,L=170):
    u,v=math.cos(g),math.sin(g)
    P=lambda p,q:(x+u*p-v*q,y+v*p+u*q)
    def patas(d):
        for p in(-.22,.02,.24):
            for s in(-1,1): d.line([P(p*L,0),P(p*L+.05*L,s*.27*L),P(p*L-.1*L,s*.42*L)],fill=255,width=8)
    capa((92,38,22),patas,1)
    capa((140,58,32),lambda d:(d.polygon([P(L*.45*math.cos(t),L*.18*math.sin(t)) for t in [i*math.pi/12 for i in range(24)]],fill=255),d.polygon([P(.4*L,-.09*L),P(.58*L,0),P(.4*L,.09*L)],fill=255)),1.5)
    capa((64,24,14),lambda d:[d.polygon([P(p*L,-.07*L),P(p*L-.09*L,0),P(p*L,.07*L)],fill=255) for p in(-.25,-.08,.09,.25)],1)
bicho(420,185,.6); bicho(690,150,2.4); bicho(960,215,3.0); bicho(640,330,-.35); bicho(880,310,1.9)
c.save(R+'init-107-gesgurios.png')
BICHO="large insect-like creature the size of a hand, hard chitinous carapace of clay-red colour with darker sharp spines along the back, six serrated clawed legs gripping the rock"
FIN=" Photorealistic live-action film still, 35mm, warm low evening light, sharp, fine film grain. No text."
for k,p,f,s in(('ges-a',"Close-up of a single "+BICHO+", camouflaged on a red sandstone wall, seen from above and slightly to the side.",None,9801),
               ('ges-b',"Close-up of a single "+BICHO+", half out of a round burrow hole in a red sandstone wall.",None,9802),
               ('gp-a',"A red sandstone wall pierced by several small dark burrow holes. Five "+BICHO+" crawl out of some holes and into others.",.5,9811),
               ('gp-b',"A red sandstone wall pierced by several small dark burrow holes. Five "+BICHO+" crawl out of some holes and into others.",.62,9812)):
    d={"profile":"panorama","prompt":p+FIN,"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1}
    if f: d.update(initImage="entrega/referencias/init-107-gesgurios.png",strength=f)
    json.dump(d,open(G+k+'.json','w'),indent=1)
