# Figura de q2154 (con la cara q2156) ante la Hondonada de q2162. Todo nacido de GVIG.
import numpy as np, subprocess as sp, os
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/')
G=os.path.expanduser('~/.cache/gvt/gorhorn/')
W,H=2688,1536; K=W/1600
def load(p): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(H,W,3).astype(np.float32)
def save(a,p,vf='null'):
    h,w=a.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf',vf,p],input=np.clip(a,0,255).astype(np.uint8).tobytes(),check=True)
def blur(m,s,ejes=(0,1)):
    r=int(3*s)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)).astype(np.float32); k/=k.sum()
    for ax in ejes:
        q=np.pad(m,[(r,r) if a==ax else (0,0) for a in(0,1)],mode='edge'); o=np.zeros_like(m)
        for i,c in enumerate(k): o+=c*(q[i:i+m.shape[0]] if ax==0 else q[:,i:i+m.shape[1]])
        m=o
    return m
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=K; Y/=K   # coordenadas en escala 1600x914
def poly(p,soft):
    m=np.zeros((H,W),bool)
    for (x1,y1),(x2,y2) in zip(p,p[1:]+p[:1]):
        if y1!=y2: m^=((y1>Y)!=(y2>Y))&(X<(x2-x1)*(Y-y1)/(y2-y1)+x1)
    return blur(m.astype(np.float32),soft*K)
mix=lambda a,b,m:a*(1-m[...,None])+b*m[...,None]
A=load(G+'prueba-cara-en-escena.png'); B=load(V+'gorhorn-t6-a/@panorama/attempts/q2162.raw.png')
# q2154 mide 914 de alto a esta escala; q2162 tambien (1344x768)
# luz de relleno, en toda q2154
A=((A/255)**.88*255*np.array([1.02,1.,.96],np.float32)).astype(np.float32)
# 1) alfa de la figura: dentro seguro + clave de cielo en el borde
lum=A.mean(-1); sat=A.max(-1)-A.min(-1)
dark=blur(np.clip((122-lum)/22,0,1),.5)
outer=poly([(840,40),(960,40),(1060,110),(1150,150),(1192,300),(1203,520),(1203,640),(1199,672),(1176,690),(1172,738),(1150,750),(1150,800),(1000,800),(800,800),(780,560),(700,520),(530,560),(530,350),(650,350),(720,430),(790,300),(800,200),(835,120)],1)
inner=poly([(868,75),(930,62),(975,110),(1040,140),(1120,175),(1155,280),(1172,420),(1185,560),(1186,650),(1150,720),(1080,730),(900,740),(830,640),(880,440),(870,290),(850,180)],3)
fig=np.maximum(outer*dark,inner*outer)
save(np.repeat((fig*255)[...,None],3,2),G+'m7-alfa.png','scale=800:-1')
np.save(G+'m7-fig.npy',fig.astype(np.float16))
# 2) fondo
bg=A.copy()
far=poly([(-20,494),(120,500),(240,514),(262,528),(480,545),(840,556),(840,700),(640,712),(-20,712)],3)
far=far*np.clip((735-Y)/50,0,1)
bg=mix(bg,B,far)
# charcos de q2154 (izquierda): suelo de mas abajo
C=np.roll(A,-int(70*K),axis=0); w=poly([(-20,700),(520,700),(520,752),(-20,790)],10)*np.clip((A.mean(-1)-88)/20,0,1)
bg=mix(bg,C,blur(w,2*K)*.9)
B2=mix(B,np.roll(B,-int(100*K),axis=1),poly([(1085,600),(1206,600),(1206,900),(1085,900)],3))   # quita la botella
B2=mix(B2,np.roll(B,-int(60*K),axis=1),poly([(1180,500),(1226,500),(1226,560),(1180,560)],3))      # y la punta del mango
wall=poly([(1196,-20),(1172,40),(1128,110),(1122,180),(1134,300),(1120,420),(1100,520),(1100,1000),(1640,1000),(1640,-20)],2)
bg=mix(bg,B2,wall)
gr=np.clip((1205-X+18*np.sin(Y/17)+9*np.sin(Y/6.1))/70,0,1)*np.clip((Y-745-10*np.sin(X/21))/50,0,1)
bg=mix(bg,A,gr*(X>500))
# luz de relleno en la figura
r=mix(bg,A,fig)
# hacha rota: cielo interpolado por filas donde falta hierro
def cielo(x0,x1):
    i,j=int(x0*K),int(x1*K); L=blur(A[:,i-14:i+1].mean(1),4,(0,)); R=blur(A[:,j:j+15].mean(1),4,(0,))
    t=np.clip((X-x0)/(x1-x0),0,1)[...,None]; return L[:,None]*(1-t)+R[:,None]*t
rng=np.random.default_rng(7); n=rng.normal(0,1.6,(H,W,1)).astype(np.float32)
up=poly([(545,355),(650,355),(650,381),(622,383),(613,379),(606,391),(598,393),(594,405),(583,402),(577,412),(568,407),(545,409)],.5)
r=mix(r,cielo(545,652)+n,up)
lo=poly([(528,545),(528,505),(551,501),(560,509),(557,518),(572,521),(577,534),(585,545)],.5)+poly([(607,545),(612,529),(604,517),(618,522),(623,512),(631,522),(655,512),(655,545)],.5)
r=mix(r,cielo(526,657)+n,np.clip(lo,0,1))
# 3) totem de madera: mitad inferior de la "botella" de q2162
dx=int(100*K); T=np.roll(B,dx,axis=1)
tm=poly([(1232,765),(1238,756),(1247,759),(1256,748),(1267,752),(1277,745),(1286,757),(1290,768),(1294,870),(1282,877),(1244,877),(1232,870)],1)
sh=poly([(1240,872),(1290,862),(1390,886),(1366,898),(1262,884)],5); r*=(1-.5*sh)[...,None]
r=mix(r,T*np.array([.86,.80,.74],np.float32),tm)
save(r,G+'init-t7-escena-grande.png'); save(r,G+'init-t7-escena.png','scale=1344:768:flags=lanczos')
