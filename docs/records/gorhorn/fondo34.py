# fondo33.py <recorte 1344x768> <salida> : recorte en (0,720) sobre f32 (o f31 a la derecha), igualando el color en la union
import os,sys; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
f=rd(G+'f33.png',W,H).astype(np.float32); v=rd(G+sys.argv[1],1344,768).astype(np.float32); y,x=np.mgrid[0:768,0:1344].astype(np.float32)
z=f[768:1536,0:1344].copy()
# color: medias por banda de altura junto a la union
A=v[60:560,1000:1300]; B=z[60:560,1000:1300]; g=np.clip(B.mean((0,1))/A.mean((0,1)),.7,1.6); print('ganancia',g)
v=v*(1+(g-1)*np.clip(.35+.65*x/1344,0,1)[...,None])
m=np.clip((1335-x)/110,0,1)*np.clip((y-4)/14,0,1); m=m*m*(3-2*m)
f[768:1536,0:1344]=z*(1-m[...,None])+v*m[...,None]
sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',G+sys.argv[2]],input=np.clip(f,0,255).astype(np.uint8).tobytes(),check=True)
