# coloca.py <hoja.png>: recorta las tres poses grandes de su fondo liso, las reduce UNA vez y las pone en su sitio del lienzo 2688x1536 (transparencia).
# «alzando» (alzando.py) viene en un lienzo de 1024, con 160 px mas por lado; el programa principal solo rehace las tres primeras.
# Escala: de pie 1,66 px por unidad; de rodillas y grito 1,693; en la escena, de pie x1 y de rodillas x0,90. La sombra no va en la capa.
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); B=ImageFilter.GaussianBlur; W,H=2688,1536
DAT={'de-pie':(1/1.66,352,1314,1772,1311,1235,(120,95,600,1325)),'de-rodillas':(.90/1.693,341.5,1314,1762,1256,1196,(120,500,580,1325)),'grito':(.90/1.693,345,1314,1762,1256,1196,(2,300,702,1325)),
    'alzando':(.90/1.693,501.5,1314,1762,1256,1196,(60,380,900,1325))}   # factor, x e y en grande, x e y en la escena, bajo, caja
def conexa(sem,lim):
    while True:
        n=sem.sum()
        for _ in range(12):
            s=sem.copy(); s[1:]|=sem[:-1]; s[:-1]|=sem[1:]; s[:,1:]|=sem[:,:-1]; s[:,:-1]|=sem[:,1:]; sem=s&lim
        if sem.sum()==n: return sem
def bl(m,r):   # desenfoque gaussiano separable en decimales (Pillow no lo hace en modo F)
    k=np.exp(-.5*(np.arange(-3*r,3*r+1)/r)**2); k=(k/k.sum()).astype(np.float32); o=np.zeros_like(m,np.float32); P=np.pad(m,((3*r,3*r),(0,0)),mode='edge')
    for i,v in enumerate(k): o+=v*P[i:i+m.shape[0]]
    P=np.pad(o,((0,0),(3*r,3*r)),mode='edge'); q=np.zeros_like(o)
    for i,v in enumerate(k): q+=v*P[:,i:i+m.shape[1]]
    return q
def recorta(n):
    I=Image.open(O+n+'-grande.png').convert('RGB'); a=np.asarray(I).astype(np.float32); h,w=a.shape[:2]; m=(w-704)//2; x0,y0,x1,y1=DAT[n][6]; bajo=DAT[n][5]; X=np.arange(w)
    f0=a.copy(); g=np.asarray(I.filter(B(.7))).astype(np.float32)
    lad=(slice(max(0,x0-70),max(6,x0)),slice(min(w-6,x1),min(w,x1+70))); iz=np.median(a[:,lad[0]],1); de=np.median(a[:,lad[1]],1)
    if n=='grito':   # los puños llegan al borde: el fondo se toma de la fila limpia de al lado
        iz=np.where(((np.arange(h)>300)&(np.arange(h)<420))[:,None],iz[295],iz); de=np.where(((np.arange(h)>300)&(np.arange(h)<420))[:,None],de[295],de)
    k=np.ones(41)/41; sm=lambda v:np.stack([np.convolve(np.pad(v[:,i],20,mode='edge'),k,'valid') for i in range(3)],-1); iz,de=sm(iz),sm(de); t=(X/w)[None,:,None]; F=iz[:,None]*(1-t)+de[:,None]*t
    cal=lambda c:c[...,0]-c[...,2]; Y=np.arange(h)[:,None]
    luz=np.abs(g-F).max(-1); rojo=cal(g)-cal(F); d=np.where(Y<bajo,np.maximum(luz,rojo*1.1),rojo*1.15-4); al=np.clip((d-9)/17,0,1); al[:y0]=0; al[y1:]=0; al[:,:x0]=0; al[:,x1:]=0
    duro=al>.45; s=np.zeros_like(duro); s[(y0+y1)//2+60:(y0+y1)//2+90,335+m:365+m]=True; fig=conexa(s&duro,duro); b=np.zeros_like(duro); b[0]=b[-1]=True; b[:,0]=b[:,-1]=True; fuera=conexa(b,~fig)
    cerca=np.asarray(Image.fromarray((fig*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)))>0; dentro=np.asarray(Image.fromarray(((~fuera)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)))>0
    # huecos cerrados (entre brazo y tunica): fondo claro y liso, por semilla de 7 px
    im8=lambda m:Image.fromarray((m*255).astype(np.uint8)); liso=(luz<34)&(rojo<16)&(Y<bajo)&~fuera
    sem=np.asarray(im8(liso).filter(ImageFilter.MinFilter(7)))>0; hueco=conexa(sem,liso)
    # motas: huecos de 3 px o mas cerca del borde (axila, flecos); mas claras que lo de alrededor
    orilla=np.asarray(im8(fuera|hueco).filter(ImageFilter.MaxFilter(45)))>0; l2=(luz<40)&(rojo<14)&(Y<bajo)&~fuera&orilla&(a.mean(-1)>F.mean(-1)-30); hueco|=conexa((np.asarray(im8(l2).filter(ImageFilter.MinFilter(3)))>0),l2); fig=fig&~hueco
    # transparencia de verdad: cada pixel del borde es mezcla del fondo F y del color de la figura de al lado (N)
    nuc=np.asarray(im8(~fuera&~hueco).filter(ImageFilter.MinFilter(9)))>0; N=np.zeros_like(a); hay=np.zeros((h,w),bool)
    for r in (3,8,20):
        k0=bl(nuc.astype(np.float32),r); v=np.dstack([bl(a[...,i]*nuc,r) for i in range(3)])/np.maximum(k0,1e-4)[...,None]; q=(k0>.02)&~hay; N[q]=v[q]; hay|=q
    D=N-F; al2=np.clip(((a-F)*D).sum(-1)/np.maximum((D*D).sum(-1),60),0,1); al2=np.clip((al2-.12)/.76,0,1)
    al=np.where(nuc,1,al2*(cerca|hueco)*hay); al=np.where((Y>=bajo)&~nuc,np.minimum(al,np.clip((d-9)/17,0,1)*cerca),al)
    al[:y0]=0; al[y1:]=0; al[:,:x0]=0; al[:,x1:]=0; e=np.maximum(al,.2)[...,None]; c=np.clip((a-(1-e)*F)/e,0,255)
    c=np.where((al<.75)[...,None],np.minimum(c,N+18),c); c=np.where(nuc[...,None],a,c); return c,al
def pon(n):
    c,al=recorta(n); k,gx,gy,sx,sy=DAT[n][:5]; h,w=al.shape; nw,nh=round(w*k),round(h*k); pm=[Image.fromarray(c[...,i]*al).resize((nw,nh),Image.LANCZOS) for i in range(3)]; A=np.clip(np.asarray(Image.fromarray(al.astype(np.float32)).resize((nw,nh),Image.LANCZOS)),0,1)
    q=np.dstack([np.clip(np.asarray(p)/np.maximum(A,.02),0,255) for p in pm]+[A*255]).astype(np.uint8); L=Image.new('RGBA',(W,H),(0,0,0,0)); L.paste(Image.fromarray(q,'RGBA'),(round(sx-gx*k),round(sy-gy*k))); return L
def limpia(L,mapa=lambda x,y:(x,y)):
    # grito: restos del recorte en los dos costados de la tunica; el borde sigue la linea de la tela de arriba a la de abajo y se rellena con tela
    a=np.asarray(L).copy()
    for y0,y1,x0,x1,l in ((1113,1133,1698,1694,-1),(1086,1109,1833,1838,1)):
        (x0,y0),(x1,y1)=mapa(x0,y0),mapa(x1,y1)
        for y in range(y0,y1):
            x=round(x0+(y-y0)*(x1-x0)/(y1-y0)); f=x+(np.arange(1,31) if l>0 else -np.arange(1,31)); d=x-l*np.arange(0,9); a[y,f,3]=0; a[y,d,:3]=a[y,x-l*(9+np.arange(0,9)),:3] if l>0 else a[2*y0-y-1,d+9,:3]; a[y,d,3]=255; a[y,x,3]=130
    return Image.fromarray(a)
def grande(n):
    # el recorte a su tamano de origen, en su propio lienzo, para un plano cercano
    c,al=recorta(n); k,gx,gy,sx,sy=DAT[n][:5]; L=Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype(np.uint8),'RGBA')
    return limpia(L,lambda x,y:(round(gx+(x-sx)/k),round(gy+(y-sy)/k))) if n=='grito' else L
def escena(p,suelo,rod,fondo='fondo-10.png'):
    c=Image.open(O+fondo).convert('RGBA'); c.alpha_composite(Image.open(O+suelo).convert('RGBA')); x0,_,x1,y1=p.getchannel('A').point(lambda v:255*(v>120)).getbbox(); cx=1772 if not rod else 1762
    s=Image.new('L',c.size,0); D=ImageDraw.Draw(s); D.ellipse((cx-125,y1-(75 if rod else 30),cx+130,y1+22),fill=110); D.ellipse((cx-75,y1-(65 if rod else 18),cx+80,y1+6),fill=190); a=np.asarray(c.convert('RGB')).astype(np.float32)*(1-np.asarray(s.filter(B(11))).astype(np.float32)[...,None]/255*.75)
    c=Image.fromarray(a.astype(np.uint8)).convert('RGBA'); c.alpha_composite(p); return c.convert('RGB')
if __name__=='__main__':
    G=Image.new('RGB',(3*640+8,880),(255,0,255)); G2=Image.new('RGB',(3*640+8,880),(200,60,200))
    for i,(n,s) in enumerate((('de-pie','suelo.png'),('de-rodillas','suelo-pasos.png'),('grito','suelo-pasos.png'))):
        p=limpia(pon(n)) if n=='grito' else pon(n); p.save(O+n+'-escena.png'); print(n,p.getchannel('A').point(lambda v:255*(v>120)).getbbox()); G.paste(escena(p,s,i>0).crop((1450,560,2090,1440)).point(lambda v:min(255,int((v/255)**.75*290))),(i*644,0))
        m=Image.new('RGBA',p.size,(200,60,200,255)); m.alpha_composite(p); G2.paste(m.convert('RGB').crop((1450,560,2090,1440)),(i*644,0))
    G.save(sys.argv[1]); G2.save(sys.argv[1].replace('.png','-m.png'))
