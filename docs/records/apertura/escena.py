# suelo-pasos.png (suelo + las dos huellas que deja al echar a andar) y la secuencia entera en su sitio. uso: escena.py salida.png
import os,sys,numpy as np
from PIL import Image, ImageFilter, ImageDraw
B=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); O=B+'pendiente/apertura/'; G=ImageFilter.GaussianBlur; f=lambda i:np.asarray(i,np.float32)
im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8)); lu=Image.open(B+'tarkor-2-gorhorn-nino.png').convert('L'); x0,y0,x1,y1=1870,1415,2035,1536
R=np.clip(f(lu)/np.maximum(f(lu.filter(G(70))),1),.35,1.45)[y0:y1,x0:x1]; m=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(m).ellipse((14,12,x1-x0-14,y1-y0-12),fill=255); q=1+(R-1)*f(m.filter(G(9)))/255
Su=Image.open(O+'suelo.png').convert('RGBA'); L=f(Su).copy()
for cx,cy,k,e in ((1722,1304,.44,True),(1828,1308,.44,False)):   # donde pisaba en de-pie
    r=f(Image.fromarray((q[:,::-1] if e else q).astype(np.float32),'F').resize((int(q.shape[1]*k),int(q.shape[0]*k*.8)),Image.BICUBIC)); a,b=cx-r.shape[1]//2,cy-r.shape[0]//2; L[b:b+r.shape[0],a:a+r.shape[1],:3]*=r[...,None]
Sp=im(L); Sp.save(O+'suelo-pasos.png'); F=Image.open(O+'fondo-10.png').convert('RGBA')
P=[('de-pie-limpio',Su,0),('paso-1',Sp,0),('paso-2',Sp,0),('cayendo-1',Sp,0),('cayendo-2',Sp,0),('de-rodillas',Sp,1),('mirando-arriba',Sp,1),('grito',Sp,1)]
H=Image.new('RGB',(1344,2*465+4)); d=ImageDraw.Draw(H)
for i,(n,su,rod) in enumerate(P):
    p=Image.open(O+n+'.png').convert('RGBA'); x0,_,x1,y1=p.getchannel('A').point(lambda v:255*(v>120)).getbbox(); c=F.copy(); c.alpha_composite(su); s=Image.new('L',F.size,0); D=ImageDraw.Draw(s); cx=(x0+x1)//2
    D.ellipse((cx-125,y1-(75 if rod else 30),cx+130,y1+22),fill=110); D.ellipse((cx-75,y1-(65 if rod else 18),cx+80,y1+6),fill=190); c=im(f(c.convert('RGB'))*(1-f(s.filter(G(11)))[...,None]/255*.75)).convert('RGBA'); c.alpha_composite(p)
    c=c.convert('RGB').crop((1500,585,2060,1360)).resize((336,465),1).point(lambda v:min(255,int((v/255)**.8*265))); H.paste(c,(i%4*336,i//4*469)); d.text((i%4*336+5,i//4*469+4),n,fill=(255,255,0))
H.save(sys.argv[1])
