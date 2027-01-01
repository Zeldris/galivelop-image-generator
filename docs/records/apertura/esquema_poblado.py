import sys
from PIL import Image,ImageDraw,ImageFont
W,H=1800,900;M=43;G=760
o=Image.new('RGB',(W,H),(226,218,204));d=ImageDraw.Draw(o)
def F(n):
    for p in('/usr/share/fonts/noto/NotoSans-Regular.ttf','/usr/share/fonts/TTF/DejaVuSans.ttf'):
        try:return ImageFont.truetype(p,n)
        except OSError:pass
    return ImageFont.load_default(n)
f,b=F(22),F(28);B=(206,190,158);K=(92,62,46);R=(128,44,34);T=(70,52,40);N=(40,32,28)
for m in range(0,13,2):
    y=G-m*M;d.line((70,y,W-20,y),fill=(196,186,170),width=2);d.text((12,y-14),f'{m} m',font=f,fill=N)
Z=1
P=lambda x,pts:[(x+a*M*Z,G-h*M*Z) for a,h in pts]
pol=lambda x,pts,c:d.polygon(P(x,pts),fill=c,outline=N)
lin=lambda x,pts,c,w:d.line(P(x,pts),fill=c,width=int(w*M*Z),joint='curve')
def orco(x):
    pol(x,[(-.45,0),(-.5,1.2),(-.62,1.9),(-.2,2.0),(.2,2.0),(.62,1.9),(.5,1.2),(.45,0),(.1,0),(0,.9),(-.1,0)],(60,70,56));d.ellipse((x-.22*M,G-2.4*M,x+.22*M,G-1.9*M),fill=(60,70,56))
def dome(x,w,h,n,door,c=K):
    pts=[(-w,0),(-w*.93,h*.4),(-w*.6,h*.72),(0,h*.9),(w*.6,h*.72),(w*.93,h*.4),(w,0)];pol(x,pts,c)
    for i in range(n):
        t=-1+2*i/(n-1);lin(x,[(w*t,0),(w*.93*t,h*.4),(w*.6*t,h*.72),(-.12*t*w,h)],B,.16)
    pol(x,[(-door,0),(-door*.8,door*1.9),(door*.8,door*1.9),(door,0)],(20,16,14))
orco(120)
Z=1.15;x=270;pol(x,[(-1.7,0),(0,2.3),(1.7,0)],K);lin(x,[(-1.8,0),(.25,2.6)],T,.14);lin(x,[(1.8,0),(-.25,2.6)],T,.14);pol(x,[(-.6,0),(0,1.6),(.6,0)],(20,16,14))
Z=1;dome(560,4.0,5.75,5,1.15)
Z=1.45;x=850
for a in(-.9,.9):lin(x,[(a*1.25,0),(a*.8,4.6)],T,.16)
lin(x,[(-1.05,.6),(.9,3.2)],T,.09);lin(x,[(1.05,.6),(-.9,3.2)],T,.09)
pol(x,[(-1.1,4.5),(1.1,4.5),(1.1,5.3),(-1.1,5.3)],T);lin(x,[(-.9,5.3),(-.9,6.1)],T,.1);lin(x,[(.9,5.3),(.9,6.1)],T,.1);pol(x,[(-1.35,6.0),(0,6.9),(1.35,6.0)],R)
Z=1.35;x=1045;pol(x,[(-.38,0),(-.34,5.1),(.34,5.1),(.38,0)],(96,70,50))
for h in(.5,2.2,4.3):pol(x,[(-.42,h),(-.42,h+.25),(.42,h+.25),(.42,h)],R)
lin(x,[(-.3,4.6),(-.8,5.2),(-.55,5.9)],B,.16);lin(x,[(.3,4.6),(.8,5.2),(.55,5.9)],B,.16)
Z=1;x=1440;dome(x,7.5,9.2,8,1.5)
for a,b2 in((-7.6,-1.7),(1.7,7.6)):pol(x,[(a,0),(a,1.2),(b2,1.2),(b2,0)],(140,70,52))
lin(x,[(0,9),(-.9,10),(-.4,11)],B,.3);lin(x,[(0,9),(.9,10),(.4,11)],B,.3)
d.line((60,G,W-20,G),fill=N,width=4)
for x,t in((120,'orco\n2,3 m'),(270,'1 tienda\n3 m'),(560,'choza aprobada\n5,75 m'),(850,'2 atalaya\n10 m'),(1045,'3 gran tótem\n8 m'),(1440,'4 gran salón\n11 m')):
    d.multiline_text((x,G+12),t,font=f,fill=N,anchor='ma',align='center')
d.text((60,20),'Poblado Maktor: alturas a escala (esquema, no es la imagen)',font=b,fill=N)
o.save(sys.argv[1])
