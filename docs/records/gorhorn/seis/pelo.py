# pelo-a y pelo-b: viento de izquierda a derecha deformando la 3 solo en pelo, plumas y faldon; fuera de las zonas, pixeles identicos
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/')
a=np.asarray(Image.open(D+'tarkor-3-gorhorn-hoy.png').convert('RGB')).astype(np.float32)
H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
# (poligono, y del anclaje, y de la punta, empuje en px en la punta, levanta, fase)
Z=[([(1215,430),(1330,400),(1340,640),(1300,790),(1225,770),(1200,600)],420,790,11,2,0.),   # mechones izquierdos sobre el pecho
   ([(1420,330),(1535,300),(1550,520),(1525,790),(1450,780),(1425,560)],320,790,12,2,1.7),  # trenzas derechas
   ([(1010,480),(1100,360),(1215,380),(1210,500),(1130,620),(1000,570)],370,600,10,3,.8),   # plumas del hombro izquierdo
   ([(1590,300),(1720,260),(1900,370),(1950,540),(1820,540),(1690,470),(1590,430)],270,520,10,3,2.6), # plumas del hombro derecho
   ([(1275,1000),(1370,980),(1520,940),(1535,1100),(1470,1250),(1400,1450),(1330,1420),(1255,1240)],950,1440,16,2,.4)]  # faldon
DX=np.zeros((H,W),np.float32); DY=np.zeros((H,W),np.float32); U=np.zeros((H,W),bool)
for P,y0,y1,e,l,f in Z:
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(P,fill=255)
    m=np.asarray(m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(16))).astype(np.float32)/255; m[m<.01]=0
    t=np.clip((Y-y0)/(y1-y0),0,1)**1.2; onda=1+.3*np.sin(Y/55+X/90+f)
    DX+=m*t*e*onda; DY-=m*t*l*onda; U|=m>0
for n,k in(('pelo-a',1.),('pelo-b',1.9)):
    x=np.clip(X-DX*k,0,W-1); y=np.clip(Y-DY*k,0,H-1); x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); x1=np.minimum(x0+1,W-1); y1=np.minimum(y0+1,H-1)
    fx=(x-x0)[...,None]; fy=(y-y0)[...,None]
    b=a[y0,x0]*(1-fx)*(1-fy)+a[y0,x1]*fx*(1-fy)+a[y1,x0]*(1-fx)*fy+a[y1,x1]*fx*fy
    b=np.where(U[...,None],b,a); Image.fromarray(np.rint(b).astype(np.uint8)).save(n+'.png')
    d=np.abs(b-a).max(2); print(n,'pixeles cambiados fuera de zona:',int((d[~U]>0).sum()),'empuje max px:',round(float(DX.max()*k),1))
    Image.fromarray(np.rint(b).astype(np.uint8)).crop((940,230,2000,1470)).save('rec-'+n+'.png')
Image.open(D+'tarkor-3-gorhorn-hoy.png').convert('RGB').crop((940,230,2000,1470)).save('rec-base.png')
r=[Image.open(f'rec-{n}.png') for n in('base','pelo-a','pelo-b')]
h=Image.new('RGB',(3190,1240),'black'); [h.paste(im,(i*1065,0)) for i,im in enumerate(r)]; h.resize((2127,827),1).save('hoja.png')
