# P-hrfeqw: montaje 1: el poblado (pob8b, #2404, y a los lados pob8, #2402) sobre plancha.png a 2688, con su luz.
import os, glob, numpy as np
from PIL import Image, ImageFilter
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); G=os.path.expanduser('~/.cache/gvt/gorhorn2/')
A=lambda k:Image.open(glob.glob(os.path.expanduser(f'~/.local/share/gvig/projects/tarkor/orders/video/{k}/@panorama/attempts/q*.raw.png'))[0]).convert('RGB')
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
bl=lambda a,r:f32(im(a).filter(ImageFilter.GaussianBlur(r)))
s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
P=f32(Image.open(O+'plancha.png').convert('RGB')); H,W,_=P.shape; HZ=808
# plancha sin su hoguera ni su humo: cielo por filas tomado de la derecha, arena copiada de la derecha del fuego
C=P.copy(); cielo=bl(np.repeat(P[:HZ,2050:2600].mean(1,keepdims=True),W,1),8); m=s((HZ-10-np.arange(HZ))/40)[:,None,None]; C[:HZ]=cielo*m+P[:HZ]*(1-m)
def limpia(a):   # quita grano solo donde no hay detalle
    b=bl(a,2.2); d=np.abs(bl(a,1)-bl(a,5)).max(-1); q=1-s((bl(np.repeat(d[...,None]*8,3,-1),4)[...,:1]/8-1.2)/2.5); return a*(1-q)+b*q
def pon(L,k,esc,x0,hz,yb,izq,der,arriba,abajo,neb,flip=False):   # arriba<0: la pieza empieza en su horizonte, sin su humo
    # hz: horizonte de la pieza (px suyos); yb: ultima fila util; izq/der: ancho de fundido; neb: bruma hacia el cielo
    i=A(k); i=i.transpose(Image.FLIP_LEFT_RIGHT) if flip else i
    a=limpia(f32(i)); hz_=int(hz*esc); a=f32(im(a).resize((int(1344*esc),int(768*esc)),Image.LANCZOS)); h,w,_=a.shape
    y0=HZ-hz_; ys=np.arange(h); X=np.arange(w)
    ref=np.median(a[:max(4,hz_-30)],axis=(0,1)); cs=a[:hz_-20, int(w*.72):int(w*.97)].mean(1); cs=np.concatenate([cs,np.repeat(cs[-1:],h-len(cs),0)]); cs=bl(np.repeat(cs[:,None],8,1),1)[:,0] if 0 else cs
    dest=C[np.clip(y0+ys,0,H-1),2300]; gan=(dest/np.maximum(cs,1)); gm=gan[max(0,hz_-60):hz_-20].mean(0); gm=gm.mean()*(.55+.45*gm/gm.mean()); u=s((ys-hz_+50)/45)[:,None]; sk=a*(gan*(1-u)+gm*u)[:,None]
    g0=a[int(yb*esc)-20:int(yb*esc),:].mean((0,1)); gd=C[HZ+90:HZ+130,900:1700].mean((0,1)); gr=a*(gd/g0)
    t=s((ys-hz_-20*esc)/(90*esc))[:,None,None]; a=sk*(1-t)+gr*t
    a=a*(1-neb*s(1-(ys-hz_)/(70*esc+1))[:,None,None]*(ys>hz_-40*esc)[:,None,None])+dest.mean(0)*0+C[HZ-40,2300]*(neb*s(1-(ys-hz_)/(70*esc+1))[:,None,None]*(ys>hz_-40*esc)[:,None,None])
    M=s(X/izq)[None]*s((w-1-X)/der)[None]*(s((ys-(0 if arriba>0 else hz_-14*esc))/abs(arriba))*s((yb*esc-ys)/abajo))[:,None]
    xa,xb=max(0,x0),min(W,x0+w); ya,yb_=max(0,y0),min(H,y0+h)
    Q=M[ya-y0:yb_-y0,xa-x0:xb-x0,None]; L[ya:yb_,xa:xb]=L[ya:yb_,xa:xb]*(1-Q)+a[ya-y0:yb_-y0,xa-x0:xb-x0]*Q
C[:HZ-60]=bl(C,40)[:HZ-60]*(1-s((np.arange(HZ-60)-HZ+160)/100)[:,None,None])+C[:HZ-60]*s((np.arange(HZ-60)-HZ+160)/100)[:,None,None]
def tapa(x0,x1,y0,y1,dx):   # arena de al lado, igualada en tono
    a=C[y0:y1,x0+dx:x1+dx].copy(); a+=bl(C[y0:y1,x0:x1],60)-bl(a,60); h,w=y1-y0,x1-x0
    m=(s(np.minimum(np.arange(w),w-1-np.arange(w))/70)[None]*s(np.minimum(np.arange(h),h-1-np.arange(h))/50)[:,None])[...,None]; C[y0:y1,x0:x1]=C[y0:y1,x0:x1]*(1-m)+a*m
tapa(1400,1900,1010,1240,-560); tapa(1740,2180,1290,1536,-620)
L=C.copy()
E1=1.25; FX=1180
pon(L,'pob8',.80,-330,345,560,40,330,-16,50,.45)
pon(L,'pob8',.80,1400,345,560,330,220,-16,50,.45,True)   # la choza que arde queda tras el niño: sin espejo a la vista
pon(L,'pob8b',E1,int(FX-655*E1),418,640,260,260,150,90,.10)
im(L).save(G+'m9.png'); im(L).resize((1344,768),1).save('/var/tmp/claude-1000/s/179152921972/scratchpad/m9.jpg',quality=92)
