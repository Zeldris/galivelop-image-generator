# cuevas31.py : cuevas a los dos niveles, sin blanco de charco ni hueco a la izquierda -> f32.png e inits v2a / v2b
import os,json; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
n=rd(G+'f31.png',W,H).astype(np.float32); y,x=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(8)
q=n[735:875,100:200][:,::-1].copy(); w=(np.clip((95-np.arange(100))/30,0,1)[None]*np.clip((875-np.arange(735,875))/12,0,1)[:,None])[...,None]; n[735:875,:100]=n[735:875,:100]*(1-w)+q*w
# suelo y pared baja: del malva al rojo de la Hondonada
L=n.mean(-1,keepdims=True); mal=np.clip((n[...,2]/(n[...,0]+1)-.42)/.35,0,1)*np.clip((y-850)/40,0,1); n=n+(L*np.array([1.62,.72,.62],np.float32)-n)*(mal*.75)[...,None]
C=[]  # x, base, ancho, alto (escala final)
for gx,w,h in ((95,34,30),(205,44,42),(300,30,28),(395,50,46),(500,34,30),(600,46,50),(700,30,28),(790,52,46),(965,54,52),(1135,44,50),(1290,56,56)): C.append((gx/1.4,560+406/1.4,w/1.4,h/1.4))
for gx,b,w,h in ((60,540,54,50),(170,542,70,66),(330,540,46,44),(470,542,76,70),(640,540,56,52),(745,541,40,36),(880,545,78,74),(1010,548,50,48),(1160,552,72,66),(1330,560,60,60)): C.append((gx/1.4,560+b/1.4,w/1.4,h/1.4))
C+= [(1105,962,58,62),(1240,985,70,74)]
Y_,X_,N_=y,x,n
for cx,b,w,h in C:
    sl=(slice(int(b-h*1.6),int(b+8)),slice(max(int(cx-w),0),int(cx+w))); y,x,n=Y_[sl],X_[sl],N_[sl]
    j=rng.normal(0,.02,7); th=np.arctan2(y-(b-h*.45),x-cx); rr=1+sum(j[k]*np.cos((k+2)*th+k) for k in range(5)); dx=(x-cx)/(w/2)/rr; dy=(b-y)/h/rr
    d=np.where(dy<.45,np.abs(dx),np.hypot(dx,(dy-.45)/.55)); m=np.clip((1-d)*w*.22+.5,0,1)*np.clip((b-y)/2+.5,0,1); aro=np.clip(1-np.abs(d-1.09)/.10,0,1)*np.clip((b-y)/2,0,1)
    n=n*(1+(aro*np.clip(.2+dx*.35,0,.5))[...,None]); n=n*(1-m[...,None])+np.array([13,5,5],np.float32)*(1+1.4*np.clip(dx,0,1))[...,None]*m[...,None]
    N_[sl]=n
n=N_
f=np.clip(n,0,255).astype(np.uint8); RE=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/')
def wr(im,p): h,w=im.shape[:2]; sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',p],input=im.tobytes(),check=True)
wr(f,G+'f32.png'); wr(f[720:1488,0:1344],RE+'init-v2a.png'); wr(f[330:1098,860:2204],RE+'init-v2b.png')
wr(np.concatenate([f[720:1488,0:1344],f[330:1098,860:2204]]),G+'z.png')
A="Epic telephoto large format landscape photograph, Hasselblad, razor sharp. The far side of an immense sunken desert basin at sunset, seen from kilometres away: a colossal curved cliff wall of layered wind eroded red sandstone in two tiers, with a narrow ledge path between them, and many natural dark cave mouths of different sizes in both tiers, tiny because of the distance, rubble at their feet. In front, the vast flat basin floor of finely cracked dry blood red clay, dust ripples, countless tiny pebbles, sparse tiny dry shrubs, a cluster of jagged eroded red rocks. Low raking warm light from the left, deep black shadows, rich crimson and rust. Immense scale, extremely intricate geological detail, national geographic photography. Bone dry, empty, no people."
B="Epic large format landscape photograph, Hasselblad, razor sharp. An immense curved cliff wall of a sunken desert basin at sunset, layered wind eroded red sandstone sweeping from the left distance and rising to the right, in two tiers with a narrow ledge path between them, with many natural dark cave mouths in the rock, small in the distance and larger nearby, fallen rubble and scree, dry hanging roots. Low raking golden sunlight from the left grazes the rock, deep black shadows in every crack, rich crimson and rust. Deep violet sunset sky above the rim. Immense scale, extremely intricate geological detail, national geographic photography. Bone dry, empty, no people."
for k,p,sd in (('a',A,7101),('b',B,7102)): json.dump({"profile":"panorama","prompt":p,"params":{"steps":8},"key":f"video/gorhorn-v2-pared-{k}","seed":sd,"count":1,"initImage":f"entrega/referencias/init-v2{k}.png","strength":.5},open(G+f'order-v2{k}.json','w'),indent=1)
