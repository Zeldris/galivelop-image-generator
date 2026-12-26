# ini41.py : totem nuevo a la luz de la escena -> r41.npy, t41.png y tres recortes para las pasadas
import os,json; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
RE=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
def wr(im,p): h,w=im.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',p],input=im.tobytes(),check=True)
o=np.load(G+'r40.npy').astype(np.float32); r=np.load(G+'r24.npy').astype(np.float32); sl=(slice(1180,1510),slice(2010,2230)); y,x=np.mgrid[1180:1510,2010:2230].astype(np.float32)
cp=lambda P:[(1900+a,1130+b) for a,b in P]
def pg(P,s):
    m=np.zeros(x.shape,bool)
    for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
        if y1!=y2: m^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
    return blur(m.astype(np.float32),s)
c=r[sl]; m=pg(cp([(146,80),(190,73),(250,74),(296,82),(298,200),(297,320),(294,352),(220,358),(146,346),(143,200)]),.8)
g=c.mean(-1); s_=c.max(-1)-c.min(-1); pl=np.maximum(pg(cp([(124,200),(146,200),(146,300),(124,300)]),1.5),pg(cp([(268,195),(306,195),(304,350),(284,352),(268,300)]),1.5)); m=np.maximum(m,pl*np.clip((60-s_)/22,0,1))
cg=c.mean(-1,keepdims=True); t=(c*.62+cg*.38)*np.array([.98,.98,.88],np.float32)*.92+np.array([5,4,3],np.float32); lz=np.clip((2120-x)/160,-.5,.5)[...,None]; t=t*(1+.45*lz)
b=o[sl]; so=np.clip(1.15-((x-2150)/115)**2-((y-1484)/20)**2,0,1); b=b*(1-.55*blur(so,5))[...,None]; o[sl]=b*(1-m[...,None])+t*m[...,None]
o=np.clip(o,0,255).astype(np.uint8); np.save(G+'r41.npy',o); wr(o,G+'t41.png')
Q={'a':((60,768),.42,7301,"Cinematic film still, 35mm anamorphic, shallow depth of field, heavy golden dust haze, backlit by a low hazy sun. The inside of an immense sunken desert basin at dusk: a colossal curved cliff wall of ochre red clay in two tiers, a ledge path between them, many dark natural cave mouths in both tiers fading away in the dust with the distance, a vast dry stony floor far below with a cluster of eroded rocks. Pale hazy golden sky. At the right edge the hairy muscular leg of an orc standing on a dark red rock ledge. Soft atmospheric perspective, muted earthy ochre and rust, natural film grain, realistic, photographic. Dry, empty, no people."),
'b':((760,420),.30,7302,"Cinematic film still, 35mm anamorphic, backlit by a low hazy sun. A huge broken ancient war axe with a chipped crescent blade of dark rusted iron, almost in silhouette against a pale golden hazy sky, held firmly in the big hairy green brown fist of an orc, fingers wrapped tightly around the thick worn wooden haft bound with leather. Fur, worn leather belt, muscular belly. Soft light wrapping around the edges, golden dust haze, muted earthy colors, natural film grain, realistic, photographic."),
'c':((1344,768),.30,7303,"Cinematic film still, 35mm anamorphic, backlit by a low hazy sun. The hairy bare feet and fur wrapped legs of an orc standing on dusty ochre red earth, beside a small old carved dark wooden totem post planted in the ground, with two iron bands, a carved round emblem and hanging feathers, casting a soft shadow. Dry silver shrub and the dark mouth of a cave behind. Golden dust in the air, soft shadows, muted earthy ochre and rust, natural film grain, realistic, photographic.")}
for k,((X,Y),st,sd,p) in Q.items():
    wr(np.ascontiguousarray(o[Y:Y+768,X:X+1344]),RE+f'init-v4{k}.png'); json.dump({"profile":"panorama","prompt":p,"params":{"steps":8},"key":f"video/gorhorn-v4-{k}","seed":sd,"count":1,"initImage":f"entrega/referencias/init-v4{k}.png","strength":st},open(G+f'order-v4{k}.json','w'),indent=1)
wr(np.concatenate([o[768:,1344:],o[420:1188,760:2104]]),G+'z.png')
