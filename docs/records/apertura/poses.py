# P-hrfeqw: bocetos de de-rodillas y grito sobre la plancha, montados con las piezas del niño aprobado
import os, json
from PIL import Image, ImageDraw
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/')
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R='examples/tarkor/entrega/referencias/'
P=Image.open(O+'plancha.png').convert('RGBA'); n=Image.open(O+'de-pie.png')
CAJA=(1070,560,2470,1360); BAJA=200
def torso(): 
    t=n.copy(); t.paste((0,0,0,0),(0,1085,t.width,t.height)); return t
def piernas(c):
    d=ImageDraw.Draw(c)
    d.ellipse((1680,1200,1880,1315),fill=(48,32,28))
    for x in(1690,1800): d.ellipse((x,1255,x+75,1300),fill=(96,80,66))
def rodillas():
    c=P.copy(); piernas(c); t=torso(); c.alpha_composite(t,(0,BAJA)); return c
def grito():
    c=P.copy(); piernas(c); t=torso()
    cabeza=t.crop((1680,590,1850,780)); t.paste((0,0,0,0),(1680,590,1850,765))
    for x,ang in(((1655,800,1710,1070),-22),((1830,800,1885,1070),22)):
        br=t.crop(x); t.paste((0,0,0,0),x)
        br=br.rotate(ang,expand=True,resample=Image.BICUBIC); c.alpha_composite(br,((x[0]+x[2])//2-br.width//2+(-45 if ang<0 else 45),x[1]+BAJA-10))
    c.alpha_composite(t,(0,BAJA))
    cabeza=cabeza.resize((170,160)).rotate(180*0,resample=Image.BICUBIC); c.alpha_composite(cabeza,(1682,590+BAJA+75))
    return c
BASE="Live-action film still from a dark fantasy epic, 35mm film, sharp. Night falling, cold blue-grey light, rippled red sand. A ten-year-old orc boy seen strictly from behind, face not visible: long tangled black hair with two thin braids and small bone beads, long pointed ears, reddish-brown skin caked in dried clay, worn sleeveless hide tunic with ragged fur collar and cord belt, shins wrapped in cloth strips, bare dusty feet. "
FIN=" Muted dark umber, dried-blood red, cold blue-grey. Fine film grain. No other people, no text."
POSES=(('rod',rodillas,"He is kneeling on the sand, seen from behind, the soles of his bare feet showing, shoulders dropped, both arms reaching forward low as if pleading."),
       ('gri',grito,"He is kneeling on the sand, seen from behind, his head thrown far back looking up at the sky, screaming, long hair falling down his back, arms tense and held out to the sides with clenched fists."))
for k,f,texto in POSES:
    f().convert('RGB').crop(CAJA).resize((1344,768),1).save(R+'init-ap-'+k+'.png')
    for s,sem in((.45,9901),(.58,9902)):
        nom=f'{k}-{int(s*100)}'
        json.dump({"profile":"panorama","prompt":BASE+texto+FIN,"params":{"steps":12},"key":"video/"+nom,"seed":sem,"count":1,"initImage":"entrega/referencias/init-ap-"+k+".png","strength":s},open(G+nom+'.json','w'),indent=1)
h=Image.new('RGB',(1344,384))
for i,k in enumerate(('rod','gri')): h.paste(Image.open(R+'init-ap-'+k+'.png').resize((672,384),1),(i*672,0))
h.save('/tmp/claude-1000/s/130121401280/scratchpad/hoja.png')
