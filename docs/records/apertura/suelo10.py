# P-hrfeqw: huellas detrás de Gorhorn (hacia la cámara), con el relieve de las de su imagen aprobada, y capa suelo.png.
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
B=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); O=B+'pendiente/apertura/'; S='/var/tmp/claude-1000/s/179152921972/scratchpad/'
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8)); s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
F=Image.open(O+'fondo-10.png').convert('RGB'); L=f32(F).copy(); r=f32(Image.open(B+'tarkor-2-gorhorn-nino.png').convert('RGB'))
def huella(x,y,lado,an,ang):   # pie descalzo: hueco con el borde lejano en sombra y el cercano levantado; an = ancho en px
    n=6; w,h=int(an*3*n),int(an*2.2*n); m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); u=an*n; cx,cy=w/2,h/2; al=.62   # al: escorzo
    el=lambda ex,ey,rx,ry:d.ellipse((cx+lado*ex*u-rx*u,cy+(ey*al-ry*al)*u,cx+lado*ex*u+rx*u,cy+(ey*al+ry*al)*u),fill=255)
    el(0,.62,.27,.33); el(.10,.1,.24,.5); el(0,-.42,.42,.34)
    for k,(ex,ey,q) in enumerate(((-.30,-.86,.15),(-.08,-.95,.11),(.11,-.92,.10),(.27,-.83,.09),(.40,-.70,.08))): el(ex,ey,q,q*1.25)
    m=m.rotate(ang,resample=Image.BICUBIC).resize((w//n,h//n),Image.LANCZOS)
    a=f32(m.filter(ImageFilter.GaussianBlur(an*.05)))/255; e=f32(m.filter(ImageFilter.GaussianBlur(an*.07)))/255; e2=f32(m.filter(ImageFilter.GaussianBlur(an*.2)))/255
    rg=np.random.default_rng(int(x)); ru=f32(im(rg.normal(128,60,a.shape)).filter(ImageFilter.GaussianBlur(1.6)))-128
    gy=np.gradient(e,axis=0)*an*.5; gx=np.gradient(e,axis=1)*an*.5
    gy/=max(np.abs(gy).max(),1e-6); gx/=max(np.abs(gx).max(),1e-6)
    luz=1-.13*a-.24*np.clip(gy,0,None)-.05*np.abs(gx)+.13*np.clip(-gy,0,None)+.05*(e2-e).clip(0)+ru*.0022*np.clip(e2*3,0,1); luz=np.clip(1+(luz-1)*1.8,.45,1.25)   # guia para la pasada huT
    x0,y0=int(x-a.shape[1]/2),int(y-a.shape[0]/2); y1=min(1536,y0+a.shape[0]); q=luz[:y1-y0]
    L[y0:y1,x0:x0+a.shape[1]]*=q[...,None]
# pasos hacia la cámara: mas grandes cuanto mas cerca (horizonte en y=808)
for x,y,l in ((1872,1388,1),(1782,1452,-1),(1918,1518,1)):
    huella(x,y,l,62*(y-808)/500,-6 if l>0 else 4)
N=im(L); al=s((np.arange(1536)-985)/60)*255; A=np.repeat(al[:,None],2688,1).astype(np.uint8); C=N.convert('RGBA'); C.putalpha(Image.fromarray(A)); C.save(O+'suelo.png')
N.save(O+'fondo-10-con-huellas.png')
SX=Image.new('L',F.size,0); D=ImageDraw.Draw(SX); D.ellipse((1665,1285,1775,1322),fill=150); D.ellipse((1785,1285,1880,1322),fill=150); D.ellipse((1640,1290,1960,1350),fill=70)
c=im(f32(N)*(1-f32(SX.filter(ImageFilter.GaussianBlur(9)))[...,None]/255*.75)).convert('RGBA'); c.alpha_composite(Image.open(O+'de-pie.png').convert('RGBA')); c=c.convert('RGB'); c.save(O+'fondo-10-con-gorhorn.png')
H=Image.new('RGB',(1344,772)); H.paste(c.resize((670,383),1),(0,0)); H.paste(im(r).crop((1500,1152,2170,1536)),(674,0)); H.paste(c.crop((1400,1152,2070,1536)),(0,388)); H.paste(c.crop((1640,1290,1975,1482)).resize((670,384),1),(674,388)); H.save(S+'hu.png')
# pasada de cerca con los pies dentro: la tierra pisada la pone el modelo
import json
c.crop((1100,768,2444,1536)).save('examples/tarkor/entrega/referencias/init-ap-huT.png')
P=("Live-action film still from a dark fantasy epic, shot on 35mm film, real location, sharp focus on the ground. Night falling, dim soft blue-grey light. Bare packed red-brown earth with dust, grit and a few straws. The wrapped shins and bare feet of a boy standing, seen from behind. "
"Behind his heels, coming towards us, a short line of three small bare footprints pressed into the dusty earth, shallow, each with a clear heel, ball and toes and a soft crumbled rim. A band of long dry yellow-grey grass beyond him. Muted colours: dark umber, dried-blood red, cold blue-grey. Soft low contrast shadows. No cracks, no sticks, no text.")
json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":"video/hut","seed":9301,"count":1,"initImage":"entrega/referencias/init-ap-huT.png","strength":.5},open(os.path.expanduser('~/.cache/gvt/gorhorn2/hut.json'),'w'),indent=1)
