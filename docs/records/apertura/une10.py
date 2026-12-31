# P-hrfeqw: pone el suelo de cerca (suelo9.py) en fondo-9.png, solo desde y≈1000, y saca fondo-10.png con y sin Gorhorn.
import os, glob, numpy as np
from PIL import Image, ImageFilter, ImageDraw
B=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); O=B+'pendiente/apertura/'; S='/var/tmp/claude-1000/s/179152921972/scratchpad/'
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
bl=lambda a,r:f32(im(a).filter(ImageFilter.GaussianBlur(r))); s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
V=Image.open(O+'fondo-9.png').convert('RGB'); L=f32(V).copy(); base=L.copy(); Y0=768; w,h=1344,768; X,Y=np.arange(w),np.arange(h)
Z=[]
for k,x,iz,de in (('si9',0,0,1),('sd9',1344,1,0),('sc9',672,1,1)):
    i=Image.open(glob.glob(os.path.expanduser(f'~/.local/share/gvig/projects/tarkor/orders/video/{k}/@panorama/attempts/q*.raw.png'))[0]).convert('RGB'); Z.append(i)
    z=f32(i); b=base[Y0:Y0+h,x:x+w]; z=z+(bl(b,60)-bl(z,60))*.85
    f=90 if k=='sc9' else 24
    m=((s((X-40)/f) if iz and k=='sc9' else np.ones(w))*(s((w-41-X)/f) if de and k=='sc9' else np.ones(w)))[None]*s((Y-225)/70)[:,None]
    if k=='sc9':   # la pasada central trae una grieta: de ella, solo la hierba y una tira que tapa la junta de las otras dos
        ar=1-s((Y-470)/60); ti=s((X-(1290-x))/30)*(1-s((X-(1365-x))/30)); m=m*np.maximum(ar[:,None],ti[None])
    L[Y0:Y0+h,x:x+w]=L[Y0:Y0+h,x:x+w]*(1-m[...,None])+z*m[...,None]
g=L[1230:].copy(); d=(g-bl(g,14)).mean(-1); q=s((d-9)/14)*s((np.arange(306))/60)[:,None]; L[1230:]=g-(np.clip(d,0,None)*q*.72)[...,None]   # pajas, sin blanco
def tapa(x0,x1,y0,y1,dx,dy=0,f=24):   # tierra de al lado, igualada en tono; si llega al borde de abajo, sin fundido ahi
    n=L[y0+dy:y1+dy,x0+dx:x1+dx].copy(); h_,w_=y1-y0,x1-x0; xs=np.linspace(0,1,w_)[None,:,None]
    e=lambda A:np.median(A[:,:14],1)[:,None]*(1-xs)+np.median(A[:,-14:],1)[:,None]*xs
    n+=bl(np.clip(e(L[y0:y1,x0:x1])-e(n)+128,0,255),12)-128; yy=np.arange(h_); fy=yy if y1==1536 else np.minimum(yy,h_-1-yy)
    m=(s(np.minimum(np.arange(w_),w_-1-np.arange(w_))/f)[None]*s(fy/f)[:,None])[...,None]; L[y0:y1,x0:x1]=L[y0:y1,x0:x1]*(1-m)+n*m
tapa(756,788,900,928,34,0,7)               # hueco cuadrado en la tercera choza
tapa(1500,1862,1338,1536,-665)             # palo y grieta
tapa(1810,2140,1326,1366,0,42,9)           # tabla
tapa(1608,1684,1280,1328,72,0,10)          # terron junto al pie
tapa(1180,1284,1318,1412,-130,0,18)        # terron redondo
F=im(L); F.save(O+'fondo-10.png')
SX=Image.new('L',F.size,0); D=ImageDraw.Draw(SX); D.ellipse((1665,1285,1775,1322),fill=150); D.ellipse((1785,1285,1880,1322),fill=150); D.ellipse((1640,1290,1960,1350),fill=70)
c=im(f32(F)*(1-f32(SX.filter(ImageFilter.GaussianBlur(9)))[...,None]/255*.75)).convert('RGBA'); c.alpha_composite(Image.open(O+'de-pie.png').convert('RGBA')); c=c.convert('RGB'); c.save(O+'fondo-10-con-gorhorn.png')
R=Image.open(B+'tarkor-3-gorhorn-hoy.png').convert('RGB')
H=Image.new('RGB',(1344,768+4+3*404)); H.paste(c.resize((1344,768),1),(0,0))
Q=[F.crop((1010,1136,1680,1536)),F.crop((1600,1136,2270,1536)),F.crop((400,740,1070,1140)),F.crop((1000,740,1670,1140)),c.crop((1450,1050,2120,1450)),R.crop((0,1100,670,1500))]
for n,i_ in enumerate(Q): H.paste(i_,((n%2)*674,772+(n//2)*404))
H.save(S+'f10v.png')
x=Image.new('RGB',(1344,404)); x.paste(F.crop((640,850,975,1050)).resize((670,400),1),(0,0)); x.paste(Image.open(B+'pendiente/apertura/plancha.png').convert('RGB').resize((2688,1536),1).crop((1450,1050,2120,1450)),(674,0)); x.save(S+'f10h.png')
