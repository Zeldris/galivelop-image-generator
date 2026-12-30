# P-hrfeqw: plancha sin el niño (arena y cielo copiados de al lado) y el niño de pie recortado de la aprobada
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/'); O=D+'pendiente/apertura/'; os.makedirs(O,exist_ok=True)
a=Image.open(D+'tarkor-2-gorhorn-nino.png').convert('RGB'); A=np.asarray(a).astype(np.float32); H,W,_=A.shape
x0,x1,y0,y1=1605,1945,560,1345
S=A[y0:y1,x0+360:x1+360].copy()
# tono: se iguala fila a fila con los bordes izquierdo y derecho del hueco
def borde(cx): return A[y0:y1,cx-30:cx].mean(1) if cx else None
izq=A[y0:y1,x0-30:x0].mean(1); der=A[y0:y1,x1:x1+30].mean(1)
dl=izq-S[:,:30].mean(1); dr=der-S[:,-30:].mean(1)
k=np.ones(25)/25
sm=lambda v:np.stack([np.convolve(np.pad(v[:,i],12,mode='edge'),k,'valid') for i in range(3)],-1)
t=np.linspace(0,1,x1-x0)[None,:,None]
S+=sm(dl)[:,None,:]*(1-t)+sm(dr)[:,None,:]*t
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle((x0+22,y0+22,x1-22,y1-22),fill=255)
M=np.asarray(m.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)[y0:y1,x0:x1,None]/255
P=A.copy(); P[y0:y1,x0:x1]=A[y0:y1,x0:x1]*(1-M)+S*M
Image.fromarray(np.clip(P,0,255).astype(np.uint8)).save(O+'plancha.png')
# niño de pie: silueta a mano (coordenadas del recorte 1100x920 de 1300,500) afinada por diferencia con la plancha
pts=[(470,95),(505,100),(522,140),(543,130),(530,165),(550,215),(590,240),(605,300),(570,310),(578,400),(575,480),(560,520),(555,545),(565,585),(535,575),(548,660),(560,665),(550,720),(545,780),(552,805),(520,815),(500,770),(495,660),(490,575),(465,580),(458,660),(462,690),(450,765),(455,805),(415,800),(375,780),(380,760),(405,740),(405,650),(415,565),(390,590),(397,540),(398,525),(375,530),(365,490),(372,420),(385,300),(360,315),(362,290),(335,272),(385,235),(420,215),(428,185),(392,130),(425,145),(432,115)]
g=Image.new('L',(W,H),0); ImageDraw.Draw(g).polygon([(1300+x,500+y) for x,y in pts],fill=255)
dentro=np.asarray(g.filter(ImageFilter.MinFilter(9)))>0; fuera=np.asarray(g.filter(ImageFilter.MaxFilter(13)))>0
dif=np.sqrt(((A-P)**2).sum(-1))
al=np.where(dentro,1.0,np.where(fuera,np.clip((dif-10)/22,0,1),0.0))
al=Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
r=a.convert('RGBA'); r.putalpha(al); r.save(O+'de-pie.png')
v=Image.new('RGBA',(W,H),(255,0,255,255)); v.alpha_composite(r)
h=Image.new('RGB',(1500,920))
h.paste(Image.fromarray(np.clip(P,0,255).astype(np.uint8)).crop((1300,500,2400,1420)).resize((750,627),1),(0,0))
h.paste(v.crop((1550,540,2000,1340)).resize((517,920),1),(850,0)); h.save('/tmp/claude-1000/s/130121401280/scratchpad/hoja.png')
