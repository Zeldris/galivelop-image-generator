# 6: sobre la 3 entregada, una grieta oscura con dos ojos en la pared de detras; recorte para img2img
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
c=a.crop((1900,0,2688,450)).resize((1344,768),1)
def mancha(forma,r):
    m=Image.new('L',c.size,0); forma(ImageDraw.Draw(m)); return m.filter(ImageFilter.GaussianBlur(r))
hueco=mancha(lambda d:d.polygon([(560,40),(760,70),(900,190),(960,330),(880,440),(720,470),(560,420),(470,300),(490,150)],fill=245),22)
c=Image.composite(Image.new('RGB',c.size,(12,7,6)),c,hueco)
halo=mancha(lambda d:[d.ellipse((x-60,235-40,x+60,235+40),fill=150) for x in(630,800)],30)
c=Image.composite(Image.new('RGB',c.size,(150,60,8)),c,halo)
ojo=mancha(lambda d:[d.polygon(p,fill=255) for p in([(585,222),(640,218),(682,248),(625,256)],[(748,248),(790,218),(845,222),(805,256)])],2)
c=Image.composite(Image.new('RGB',c.size,(255,176,40)),c,ojo); c.save(R+'init-91-ojos.png')
P=("Live-action film still from a dark fantasy epic, 35mm film, sharp. A red layered sandstone wall in deep evening shade with a narrow dark cave crevice in it. Deep inside the black crevice, two glowing amber predator eyes, slanted and menacing, watching; nothing else of the creature is visible, only a faint warm glow on the rim of the rock. Muted dried-blood red and dark umber, fine film grain. No text.")
for k,s,f in(('o6a-ojos',9021,.42),('o6b-ojos',9022,.55)):
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1,"initImage":"entrega/referencias/init-91-ojos.png","strength":f},open(G+k+'.json','w'),indent=1)
