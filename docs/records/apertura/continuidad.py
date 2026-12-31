# control de continuidad: toda la serie a la misma escala (se deshace la distancia), aclarada, por zonas. uso: continuidad.py salida.png pose...
import os,sys
from PIL import Image, ImageDraw
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); E={'paso-1':.97,'paso-2':.94,'cayendo-1':.92,'cayendo-2':.905,'de-rodillas':.9,'mirando-arriba':.9,'grito':.9}
ns=sys.argv[2:]; an=168; H=Image.new('RGB',(an*len(ns),20+350+320),(95,95,105)); d=ImageDraw.Draw(H)
for i,n in enumerate(ns):
    p=Image.open(O+n+'.png').convert('RGBA'); x0,y0,x1,y1=p.getchannel('A').point(lambda v:255*(v>120)).getbbox(); f=1/E.get(n,1); cx=(x0+x1)//2; c=lambda r:r.point(lambda v:min(255,int((v/255)**.6*300)))
    z=lambda X0,Y0,X1,Y1,k:(lambda q:Image.merge('RGBA',[c(v) for v in q.split()[:3]]+[q.getchannel('A')]))(p.crop((int(X0),int(Y0),int(X1),int(Y1))).resize((int((X1-X0)*k),int((Y1-Y0)*k)),1))
    k=.6*f; a=z(cx-140/f,y0-4,cx+140/f,y0+580/f,k); H.paste(a,(i*an,20),a); k=.75*f; b=z(cx-112/f,y1-400/f,cx+112/f,y1+4,k); H.paste(b,(i*an,378),b); d.text((i*an+6,4),n,fill=(255,255,0))
H.save(sys.argv[1])
