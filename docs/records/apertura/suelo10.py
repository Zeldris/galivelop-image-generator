# P-hrfeqw: huellas detrás de Gorhorn y capa suelo.png. El relieve (solo luz) sale de las huellas de su imagen aprobada (#2312), en su mismo sitio:
# mismo lienzo, mismos pies. Descartado: dibujarlas (manchas) y una pasada de cerca a 0,5 (`hut`, #2412: costras levantadas).
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
B=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); O=B+'pendiente/apertura/'; S='/var/tmp/claude-1000/s/179152921972/scratchpad/'
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8)); s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
F=Image.open(O+'fondo-10.png').convert('RGB'); L=f32(F).copy(); r=Image.open(B+'tarkor-2-gorhorn-nino.png').convert('RGB')
lu=f32(r.convert('L')); base=f32(r.convert('L').filter(ImageFilter.GaussianBlur(70))); R=np.clip(lu/np.maximum(base,1),.35,1.45)
def pon(caja,dx,dy,k=1.0,f=1.0,espejo=False):   # caja del relieve, desplazamiento, fuerza, escala
    x0,y0,x1,y1=caja; m=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(m).ellipse((14,12,x1-x0-14,y1-y0-12),fill=255); m=f32(m.filter(ImageFilter.GaussianBlur(9)))/255
    q=1+(R[y0:y1,x0:x1]-1)*m*k
    if espejo: q=q[:,::-1]
    if f!=1: q=f32(Image.fromarray(q.astype(np.float32),'F').resize((int(q.shape[1]*f),int(q.shape[0]*f)),Image.BICUBIC))
    X,Y=x0+dx,y0+dy; h=min(q.shape[0],1536-Y); L[Y:Y+h,X:X+q.shape[1]]*=q[:h,:,None]
A2=(1870,1415,2035,1536)   # la honda; la otra (1845,1325) solo se distingue por el color y aqui no se veia
pon(A2,0,0,1.15); pon(A2,-125,-55,1.0,.74,True)   # paso anterior a la derecha; el ultimo, mas lejos y pequeño, a la izquierda
N=im(L); al=s((np.arange(1536)-985)/60)*255; A=np.repeat(al[:,None],2688,1).astype(np.uint8); C=N.convert('RGBA'); C.putalpha(Image.fromarray(A)); C.save(O+'suelo.png')
N.save(O+'fondo-10-con-huellas.png')
SX=Image.new('L',F.size,0); D=ImageDraw.Draw(SX); D.ellipse((1665,1285,1775,1322),fill=150); D.ellipse((1785,1285,1880,1322),fill=150); D.ellipse((1640,1290,1960,1350),fill=70)
c=im(f32(N)*(1-f32(SX.filter(ImageFilter.GaussianBlur(9)))[...,None]/255*.75)).convert('RGBA'); c.alpha_composite(Image.open(O+'de-pie.png').convert('RGBA')); c=c.convert('RGB'); c.save(O+'fondo-10-con-gorhorn.png')
H=Image.new('RGB',(1344,772)); H.paste(c.resize((670,383),1),(0,0)); H.paste(r.crop((1500,1152,2170,1536)),(674,0)); H.paste(c.crop((1500,1152,2170,1536)),(674,388)); H.paste(c.crop((1165,768,2505,1536)).resize((670,384),1),(0,388)); H.save(S+'hu.png')
