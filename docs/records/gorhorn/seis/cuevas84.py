# h2b (#2311) al doble: quita dos motas, tine la grava gris, abre cuevas irregulares en la pared izquierda -> t84.png, init-84-izq/der.png y pedidos
import numpy as np, os, json
from PIL import Image, ImageFilter
G=os.path.expanduser('~/.cache/gvt/gorhorn2/'); R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
V=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/hondonada-h2-b/@panorama/attempts/q2311.raw.png')
f=np.asarray(Image.open(V).convert('RGB').resize((2688,1536),3)).astype(np.float32)
bl=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
Y,X=np.mgrid[0:1536,0:2688].astype(np.float32)
def tapa(x,y,rx,ry,dx,dy):
    m=np.clip(1.6-np.hypot((X-x)/rx,(Y-y)/ry),0,1)[...,None]; f[:]=f*(1-m)+np.roll(f,(-dy,-dx),(0,1))*m
tapa(404,1406,14,18,-60,0); tapa(2090,703,24,12,70,0)
# grava gris -> tono de la tierra de alrededor
fr=np.asarray(Image.open(G+'h82-frente.png').resize((2688,1536),3))[...,3].astype(np.float32)/255
sat=f.max(2)-f.min(2); zona=((Y>690)&(Y<1230)&(X<2200)).astype(np.float32)*(1-fr)
rel=bl(sat,5)/(bl(f.mean(2),5)+1); print('sat/luz', [round(float(rel[y,x]),2) for y,x in ((950,2100),(1140,1780),(800,760),(700,1500),(880,1900),(1100,1000))]); g=np.clip((.80-rel)/.22,0,1)*np.clip((128-bl(f.mean(2),5))/16,0,1)*zona*np.clip((f.mean(2)-42)/18,0,1); g=bl(g*255,3)[...,None]/255
L=f.mean(2,keepdims=True); f=f*(1-g)+L*np.array([1.42,.92,.66])*g
# cuevas: x, base, ancho, alto (coordenadas del doble)
rg=np.random.default_rng(84)
C=[(150,858,58,28),(385,842,36,42),(610,806,74,28),(770,742,30,38),(1010,748,52,34),(245,972,44,38),(405,930,64,34),(650,874,52,42),(885,868,30,22),(1062,876,62,42),(440,1046,78,48),(705,972,46,36),(868,976,76,38),(935,974,24,20),(352,1140,50,46)]
S=np.zeros((1536,2688),np.float32)
for x,b,w,h in C:
    th=np.linspace(0,np.pi,26); t_=th; r=1+sum(rg.normal(0,.13/k**.5)*np.sin(k*t_+rg.uniform(0,6.28)) for k in (1,2,3,5))+rg.normal(0,.025,26); sk=rg.uniform(-.3,.3)
    px=x-np.cos(th)*w/2*r+sk*np.sin(th)*w/3; py=b-np.sin(th)**.75*h*r+np.where((th<.1)|(th>3.04),rg.uniform(-2,3,26),0)
    from PIL import ImageDraw
    im=Image.new('L',(2688,1536)); ImageDraw.Draw(im).polygon(list(zip(px.tolist(),py.tolist())),fill=255)
    m=bl(np.asarray(im).astype(np.float32),1.3)/255
    halo=np.clip(bl(m*255,9)/255*1.5,0,1)*(1-m); f*=(1-.35*halo)[...,None]                       # borde hundido
    prof=np.clip((Y-(b-h))/h,0,1)[...,None]; col=np.array([30,19,14])+prof**3*np.array([46,24,14])   # suelo de la boca, con algo de luz
    m=m[...,None]*(1-fr[...,None]); f[:]=f*(1-m)+col*m; S=np.maximum(S,m[...,0])
wr=lambda a,p:Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p)
wr(f,G+'t84.png'); wr(f[640:1408,0:1344],R+'init-84-izq.png'); wr(f[640:1408,1000:2344],R+'init-84-der.png')
P="Live-action film still, real location, razor sharp. Close view of the inner wall of an immense sunken hollow in a red desert: sheer cliffs of hardened red clay in three tall storeys with narrow broken ledges, carved by wind erosion into thin eroded layers. A pale dusty ledge path runs along the cliff face past the cave mouths. Many dark cave mouths of irregular eroded shape and very different size at different heights, some wide and low, some tall and narrow, some just small holes, deep black inside with rough crumbling edges. The floor of the hollow is empty smooth bare red earth. Low veiled golden sun from the left, dusty warm haze, long soft shadows. Muted dark umber, ochre, dried-blood red. Natural geological detail, fine grit, fine film grain. No people, no animals, no buildings, no text."
for k,sd,s in (('izq',8141,.42),('der',8142,.34)):
    json.dump({"profile":"panorama","prompt":P,"params":{"steps":12},"key":f"video/hondonada-h3-{k}","seed":sd,"count":1,"initImage":f"entrega/referencias/init-84-{k}.png","strength":s},open(G+f'h3{k}.json','w'),indent=1)
h=Image.new('RGB',(1344,1140)); h.paste(Image.open(R+'init-84-izq.png'),(0,0)); h.paste(Image.open(R+'init-84-der.png').resize((644,368)),(0,772)); h.paste(Image.open(G+'t84.png').resize((644,368)),(700,772)); h.save(G+'z84.png')
