# P-hrfeqw: devuelve las tres pasadas de cerca (zonas9.py) al montaje m9.png: tono de la base, borde suave y sin grano en lo liso.
import os, glob, numpy as np
from PIL import Image, ImageFilter
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); S='/var/tmp/claude-1000/s/179152921972/scratchpad/'
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
bl=lambda a,r:f32(im(a).filter(ImageFilter.GaussianBlur(r))); s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
L=f32(Image.open(G+'m9.png').convert('RGB')); Y0=720; w,h=1344,768
def limpia(a):
    b=bl(a,2); d=np.abs(bl(a,1)-bl(a,5)).max(-1); q=1-s((bl(np.repeat(d[...,None]*8,3,-1),4)[...,:1]/8-1.2)/2.5); q=q*np.where(np.arange(a.shape[0])[:,None,None]>430,.35,1); return a*(1-q)+b*q   # la tierra conserva su textura; el cielo, liso
X,Y=np.arange(w),np.arange(h)
for k,x,iz,de in (('zi9',0,0,1),('zd9',1344,1,0),('zc9',672,1,1)):
    z=limpia(f32(Image.open(glob.glob(os.path.expanduser(f'~/.local/share/gvig/projects/tarkor/orders/video/{k}/@panorama/attempts/q*.raw.png'))[0]).convert('RGB')))
    b=L[Y0:Y0+h,x:x+w].copy(); z=z+(bl(b,45)-bl(z,45))*.8
    f=260 if k=='zc9' else 24
    m=(s(X/f) if iz else np.ones(w))*(s((w-1-X)/f) if de else np.ones(w)); m=m[None]*(s((Y-10)/60)*s((h-1-Y)/60))[:,None]
    L[Y0:Y0+h,x:x+w]=b*(1-m[...,None])+z*m[...,None]
def tapa(x0,x1,y0,y1,dx,dy=0,f=10):   # copia de al lado, igualada en tono, sobre lo que nadie pidió
    a=L[y0+dy:y1+dy,x0+dx:x1+dx].copy(); h_,w_=y1-y0,x1-x0
    xs=np.linspace(0,1,w_)[None,:,None]; e=lambda A:A[:,:4].mean(1)[:,None]*(1-xs)+A[:,-4:].mean(1)[:,None]*xs
    a+=bl(np.clip(e(L[y0:y1,x0:x1])-e(a)+128,0,255),4)-128
    m=s(np.minimum(np.arange(w_),w_-1-np.arange(w_))/f)[None]*s(np.minimum(np.arange(h_),h_-1-np.arange(h_))/f)[:,None]; L[y0:y1,x0:x1]=L[y0:y1,x0:x1]*(1-m[...,None])+a*m[...,None]
ANTES=im(L)
tapa(2028,2100,850,896,0,46)          # dos figuras sentadas
tapa(0,100,886,930,105)               # figuras de la izquierda
tapa(2126,2222,890,948,-100,12)        # bulto amarillento
tapa(440,464,902,930,60,0,6); tapa(464,490,902,930,40,0,6)   # ventanas cuadradas de la choza de la izquierda
tapa(1100,1300,1296,1392,-230,0,28)    # piedra roja suelta
# bruma de los lados: gris y apagada, sin tocar las llamas
lum=L.mean(-1); fr=(L[...,0]-L[...,2]<25); yy=np.arange(1536); xx=np.arange(2688)
q=s((lum-62)/45)*fr*(s((yy-790)/30)*s((960-yy)/40))[:,None]*(.75+.25*(s((760-xx)/200)+s((xx-1500)/250)).clip(0,1))[None]
q=bl(np.repeat((q*255)[...,None],3,-1),3)[...,:1]/255; g=L.mean(-1,keepdims=True)*np.array([.93,1,1.09],np.float32); L[:]=(L*(1-q*.7)+g*q*.7)*(1-q*.38)   # gris azulado, no cian
F=im(L); F.save(O+'fondo-9.png'); c=f32(F); SX=Image.new('L',F.size,0)
from PIL import ImageDraw
D=ImageDraw.Draw(SX); D.ellipse((1665,1285,1775,1322),fill=150); D.ellipse((1785,1285,1880,1322),fill=150); D.ellipse((1640,1290,1960,1350),fill=70)
c=c*(1-f32(SX.filter(ImageFilter.GaussianBlur(9)))[...,None]/255*.75); c=im(c).convert('RGBA'); c.alpha_composite(Image.open(O+'de-pie.png').convert('RGBA')); c=c.convert('RGB'); c.save(O+'fondo-9-con-gorhorn.png')
H=Image.new('RGB',(1344,768+4+2*404)); H.paste(c.resize((1344,768),1),(0,0))
R=Image.open(os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/tarkor-3-gorhorn-hoy.png')).convert('RGB')
Q=[F.crop((370,850,705,1050)).resize((670,400),1),F.crop((830,740,1500,1140)),F.crop((880,1136,1550,1536)),R.crop((1500,300,2170,700))]
for n,i_ in enumerate(Q): H.paste(i_,((n%2)*674,772+(n//2)*404))
H.save(S+'f9v.png')
