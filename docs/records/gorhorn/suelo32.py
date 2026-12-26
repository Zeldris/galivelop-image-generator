# suelo32.py : pared con cuevas (#2226) + explanada propia -> f33.png e init-v3a.png
import os,json; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
RE=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
def wr(im,p): h,w=im.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',p],input=np.clip(im,0,255).astype(np.uint8).tobytes(),check=True)
v=rd(G+'v2a.png',1344,768).astype(np.float32); e=rd(G+'explanada.png',1344,600).astype(np.float32); y,x=np.mgrid[0:768,0:1344].astype(np.float32)
# borde pie de pared / suelo en v2a
bx=[0,170,420,640,700,820,960,1060,1130,1180,1240,1310,1344]; by=[291,296,304,322,335,352,374,394,424,480,520,546,556]
b=np.interp(x[0],bx,by); m=np.clip((y-b[None]-2)/7,0,1); m*=1-np.clip((x-1130)/90,0,1)*np.clip((y-560)/40,0,1)
E=np.zeros_like(v); E[216:]=e[:552]; E=E*(np.array([.62,.60,.66],np.float32)); 
h=np.clip(1-(y-b[None])/170,0,1)[...,None]; E=E*(1-.35*h)+np.array([78,34,36],np.float32)*.35*h
o=v*(1-m[...,None])+E*m[...,None]
wr(o,RE+'init-v3a.png'); wr(o,G+'z.png')
A="Epic telephoto large format landscape photograph, Hasselblad, razor sharp. The far side of an immense sunken desert basin at sunset, seen from kilometres away: a colossal curved cliff wall of layered wind eroded red sandstone in two tiers with a ledge path, many tiny natural dark cave mouths in both tiers. In front, a vast stony desert plain that fills the basin, thousands of scattered red rocks and pebbles getting smaller and smaller towards the distance, dry cracked blood red clay between them, low dunes and dust ripples, a cluster of jagged eroded rock spires in the middle, sparse tiny dry shrubs. Low raking warm light from the left, long shadows, rich crimson and rust. Immense scale, extremely intricate geological detail, national geographic photography. Bone dry, empty, no people."
json.dump({"profile":"panorama","prompt":A,"params":{"steps":8},"key":"video/gorhorn-v3-explanada-a","seed":7201,"count":1,"initImage":"entrega/referencias/init-v3a.png","strength":.5},open(G+'order-v3a.json','w'),indent=1)
