# P-p54apg, tres capas de la 3: siluetas a mano (coordenadas de la vista 2548x1456) y borde afinado por color.
# Sale masc95-{orco,roca}.png y hoja95.png para revisar el recorte.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
a=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
W,H=a.size; f=np.asarray(a).astype(np.float32); k=W/2548
def P(s): return [tuple(int(v)*k for v in p.split(',')) for p in s.split()]
ORCO=P("1212,165 1228,128 1262,100 1300,86 1340,88 1385,108 1410,140 1420,162 1450,158 1430,195 1412,215 1430,225 1470,238 1520,248 1545,262 1575,245 1610,258 1650,265 1692,275 1700,310 1735,325 1765,355 1790,385 1802,410 1765,402 1800,440 1826,490 1790,470 1760,465 1775,510 1810,560 1845,610 1872,660 1868,700 1840,740 1795,770 1800,830 1815,880 1820,960 1815,1000 1850,1030 1868,1075 1855,1100 1815,1095 1808,1130 1790,1170 1775,1240 1760,1300 1765,1360 1770,1400 1795,1430 1800,1456 1605,1456 1598,1420 1590,1370 1578,1345 1582,1300 1598,1270 1600,1200 1590,1150 1565,1100 1558,1050 1545,1030 1500,1050 1455,1070 1445,1100 1450,1140 1438,1180 1420,1185 1415,1230 1405,1310 1380,1300 1372,1340 1355,1330 1338,1300 1320,1352 1300,1345 1290,1370 1283,1290 1262,1270 1240,1262 1222,1265 1212,1240 1222,1190 1195,1190 1190,1150 1180,1135 1150,1110 1100,1095 1095,1120 1085,1150 1088,1210 1095,1300 1110,1360 1115,1400 1090,1425 1010,1430 940,1450 830,1456 790,1440 800,1420 850,1390 920,1340 942,1300 935,1240 900,1170 850,1170 835,1100 850,1040 880,1025 870,990 850,985 820,975 805,930 800,880 812,850 825,825 820,790 830,760 860,730 885,690 920,660 965,625 1000,590 1020,570 990,545 968,520 970,480 1000,465 975,475 1010,440 1040,420 1050,395 1075,360 1110,348 1140,362 1175,355 1180,340 1150,332 1130,300 1128,278 1145,290 1165,312 1190,310 1185,290 1198,250 1200,215 1195,185")
ROCA=P("885,0 2548,0 2548,1456 0,1456 60,1425 190,1405 250,1330 330,1305 400,1320 440,1360 540,1335 555,1260 590,1225 600,1180 625,1090 665,1030 690,960 712,870 735,800 750,720 775,650 790,590 830,520 850,450 870,400 885,320 905,240 935,170 915,150 895,120 880,80 878,45")
def borroso(x,r): return np.asarray(Image.fromarray(np.clip(x,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
def media(peso,r):   # color medio cercano de la zona segura
    d=borroso(peso*255,r)/255; return borroso(f*peso[...,None],r)/np.maximum(d,.004)[...,None]
def mascara(P,banda):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(P,fill=255)
    duro=np.asarray(m)>127
    dentro=np.asarray(m.filter(ImageFilter.MinFilter(2*banda+1)))>127; fuera=np.asarray(m.filter(ImageFilter.MaxFilter(2*banda+1)))<128
    F=media(dentro.astype(np.float32),banda*2); B=media(fuera.astype(np.float32),banda*2); d=F-B; n=(d*d).sum(2)
    al=np.clip(((f-B)*d).sum(2)/np.maximum(n,1),0,1); al=np.clip((al-.15)/.7,0,1)
    fiable=np.clip((np.sqrt(n)-18)/30,0,1)   # sin contraste manda el trazo
    suave=np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    al=al*fiable+suave*(1-fiable)
    return np.where(dentro,1,np.where(fuera,0,al))
for n,p,b in(('orco',ORCO,7),('roca',ROCA,5)):
    m=mascara(p,b)
    if n=='orco':   # roca entre el brazo izquierdo y el vientre
        h=Image.new('L',(W,H),0); ImageDraw.Draw(h).polygon(P('1047,807 1083,763 1117,717 1157,650 1173,660 1183,723 1200,763 1197,790 1183,827 1133,827'),fill=255)
        m=m*(1-np.asarray(h.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255)
    Image.fromarray((m*255).astype(np.uint8)).save(G+f'masc95-{n}.png')
o=np.asarray(Image.open(G+'masc95-orco.png'))[...,None]/255; v=np.array([0,255,0],np.float32)
h=Image.new('RGB',(2688,768))
h.paste(Image.fromarray((f*o+v*(1-o)).astype(np.uint8)).resize((1344,768),1),(0,0))
h.paste(Image.fromarray((f*(1-o)+v*o).astype(np.uint8)).resize((1344,768),1),(1344,0)); h.save(G+'hoja95.png')
