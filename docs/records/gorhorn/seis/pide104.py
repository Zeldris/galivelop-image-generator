# 6: los ojos de o6a se veian de dibujo; grieta irregular con la cabeza de una fiera en sombra
import json, os
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
c=a.crop((1900,0,2688,450)).resize((1344,768),1)
def pinta(color,formas,r):
    global c
    m=Image.new('L',c.size,0); d=ImageDraw.Draw(m)
    for f in formas: d.polygon(f,fill=255)
    c=Image.composite(Image.new('RGB',c.size,color),c,m.filter(ImageFilter.GaussianBlur(r)))
pinta((14,8,6),[[(430,90),(560,60),(640,95),(780,55),(850,130),(960,170),(930,260),(1010,370),(900,400),(860,480),(720,450),(600,500),(540,420),(440,400),(480,300),(400,220),(470,180)]],9)
# cabeza: orejas, craneo y hocico, apenas mas claros que el hueco
pinta((48,26,17),[[(560,170),(585,105),(645,185),(760,180),(825,100),(850,200),(880,290),(800,350),(760,440),(660,440),(620,350),(540,280)]],14)
pinta((66,38,25),[[(690,270),(730,270),(765,400),(710,430),(655,400)]],12)
for x in(635,785):
    pinta((196,112,26),[[(x-27,258),(x-4,246),(x+25,254),(x+6,270),(x-15,269)]],1.5)
    pinta((12,6,2),[[(x-5,250),(x+4,250),(x+4,267),(x-5,267)]],1)
    pinta((255,232,180),[[(x+7,252),(x+12,252),(x+12,257),(x+7,257)]],.8)
c.save(R+'init-104-fiera.png')
P=("Live-action wildlife photograph at dusk, 35mm film, sharp. A jagged natural fissure in a red sandstone wall, deep black shadow inside. Barely visible in the darkness, the head of a large wild desert predator lurking and watching: coarse reddish-brown fur, pointed ears, wet nose, two small amber eyes with real animal eye-shine, dark pupils and tiny catchlights. Most of the head is lost in shadow. Photorealistic, fine film grain. No text.")
for k,s,f in(('o6c-ojos',9041,.45),('o6d-ojos',9042,.55),('o6e-ojos',9043,.65)):
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/"+k,"seed":s,"count":1,"initImage":"entrega/referencias/init-104-fiera.png","strength":f},open(G+k+'.json','w'),indent=1)
