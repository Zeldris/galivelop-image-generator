# monta_choza.py <hoja.png>: la choza grande (cho1, q2442) recortada de su cielo liso, reducida una vez y puesta en fondo-10. Antes y despues, con el niño.
# Tamaño por perspectiva (ver choza.py): base en y=B -> alto (B-808)*3,09. Aire: mezcla con el color de la bruma a su distancia.
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from coloca import bl,O,escena
Q=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/cho1/@panorama/attempts/q2442.raw.png'); f=lambda i:np.asarray(i).astype(np.float32); HOR,BASE,ALTO=598,690,632
def choza():
    a=f(Image.open(Q).convert('RGB')); h,w=a.shape[:2]; iz=np.median(a[:,5:95],1); de=np.median(a[:,1250:1338],1); k=np.ones(31)/31
    sm=lambda v:np.stack([np.convolve(np.pad(v[:,i],15,mode='edge'),k,'valid') for i in range(3)],-1); iz[HOR-8:]=iz[HOR-9]; de[HOR-8:]=de[HOR-9]; t=(np.arange(w)/w)[None,:,None]; F=sm(iz)[:,None]*(1-t)+sm(de)[:,None]*t
    d=np.abs(a-F).max(-1); im8=lambda m:Image.fromarray((m*255).astype(np.uint8)); nuc=f(im8(d>30).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9)))>0
    k0=bl(nuc.astype(np.float32),6); N=np.dstack([bl(a[...,i]*nuc,6) for i in range(3)])/np.maximum(k0,1e-4)[...,None]; N=np.where((k0>.02)[...,None],N,a); D=N-F
    al=np.clip((((a-F)*D).sum(-1)/np.maximum((D*D).sum(-1),200)-.12)/.7,0,1); al=np.where(nuc,1,al*(k0>.02)); e=np.maximum(al,.25)[...,None]; c=np.where(nuc[...,None],a,np.minimum(np.clip((a-(1-e)*F)/e,0,255),N+15))
    s=Image.new('L',(w,h),0); ImageDraw.Draw(s).polygon([(100,655),(130,560),(230,440),(1110,440),(1190,560),(1250,655),(1190,694),(905,704),(700,692),(480,706),(190,694)],fill=255); s=f(s.filter(ImageFilter.GaussianBlur(5)))/255   # pie: a mano, con el borde fundido en la tierra
    al=np.where(np.arange(h)[:,None]>560,al*s,al); return c,al
def pon(fondo,x,B,aire=.2,luz=.86,k=None):
    c,al=choza(); k=k or (B-808)*3.09/ALTO; h,w=al.shape; n=(round(w*k),round(h*k)); R=lambda m:np.asarray(Image.fromarray(m.astype(np.float32)).resize(n,Image.LANCZOS)); A=np.clip(R(al),0,1); P=np.dstack([R(c[...,i]*al) for i in range(3)])
    L=f(fondo).copy(); bruma=np.median(L[790:806,1000:1500].reshape(-1,3),0); x0=round(x-672*k); y0=round(B-BASE*k); z=L[y0:y0+n[1],x0:x0+n[0]]
    P=P*luz*(1-aire)+bruma*aire*A[...,None]; yy,xx=np.mgrid[0:n[1],0:n[0]]; som=np.exp(-(((xx-672*k)/(600*k))**4+((yy-692*k)/(22*k))**2)); z*=1-.45*som[...,None]*(1-A[...,None]); z[:]=z*(1-A[...,None])+P; return Image.fromarray(np.clip(L,0,255).astype(np.uint8))
def tapa(fondo,sube=62,y=938,x0=880,x1=1660):   # solo para la prueba: sube la hierba para esconder las chozas viejas de delante
    L=f(fondo); q=L.copy(); al=150; tr=L[y:y+al,x0:x1]; m=np.ones((al,x1-x0),np.float32); rn=np.random.default_rng(3); bo=np.convolve(rn.normal(0,1,x1-x0+8),np.ones(9)/9,'valid')*14
    yy=np.arange(al)[:,None]; m*=np.clip((yy-6-bo[None])/14,0,1)*np.clip((al-yy)/50,0,1); xx=np.arange(x1-x0)[None]; m*=np.clip(xx/50,0,1)*np.clip((x1-x0-xx)/50,0,1)
    z=q[y-sube:y-sube+al,x0:x1]; z[:]=z*(1-m[...,None])+tr*m[...,None]; return Image.fromarray(q.astype(np.uint8))
if __name__=='__main__':
    a=Image.open(O+'fondo-10.png').convert('RGB'); X=1225; igual=pon(a,X,943,aire=.12,k=205/1080); cerca=tapa(pon(a,1330,900)); cerca.save(O+'prueba-choza-fondo.png'); p=Image.open(O+'de-pie-escena.png')
    v=lambda i:i.point(lambda v:min(255,int((v/255)**.8*265))); G=Image.new('RGB',(1300,1130),(255,0,255)); c=(X-125,820,X+125,980)
    G.paste(v(a.crop(c)).resize((648,415),1),(0,0)); G.paste(v(igual.crop(c)).resize((648,415),1),(652,0)); G.paste(v(escena(p,'suelo.png',False,'prueba-choza-fondo.png').crop((900,540,2200,1251))),(0,419)); G.save(sys.argv[1])
