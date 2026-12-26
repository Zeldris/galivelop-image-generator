# une43.py : hierro de cerca (v5h) sobre r42, limpieza y guarda del orco -> r43.npy, gorhorn-t43-final.png
import os; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
def esc(p,w,h): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3).astype(np.float32)
o=np.load(G+'r42.npy').astype(np.float32); k=np.load(G+'k40.npy').astype(np.float32)
X,Y,w,h=640,500,896,512; sl=(slice(Y,Y+h),slice(X,X+w)); q=esc(G+'v5h.png',w,h); b=o[sl]; y,x=np.mgrid[Y:Y+h,X:X+w].astype(np.float32)
# hacha = union de la vieja y de lo oscuro de la nueva, pegado a ella
osc=np.clip((95-q.mean(-1))/25,0,1); cerca=blur(k[sl],10)>.02; n=np.maximum(np.clip((k[sl]-.2)/.5,0,1),osc*cerca)
m=np.clip(blur(n,3)*2.2,0,1)*np.clip((1218-x)/14,0,1)*np.clip((x-X)/30,0,1)
an=np.clip(blur((m>.05).astype(np.float32),12)*2,0,1)*(1-(blur(n,4)>.02)); W3=an[...,None]; q=q*((b*W3).sum((0,1))/(q*W3).sum((0,1)))   # mismo cielo en el borde
br=np.clip((q[...,0]-q[...,2]-95)/40,0,1)[...,None]*(y<540)[...,None]; q=q*(1-br)+np.array([196,184,150],np.float32)*br   # destello naranja: luz del cielo
o[sl]=b*(1-m[...,None])+q*m[...,None]
# mota del suelo (figurita) : clona el suelo de al lado
yy,xx=np.mgrid[1430:1500,2410:2480].astype(np.float32); d=np.clip(1.6-np.hypot((xx-2446)/20,(yy-1467)/20),0,1)[...,None]; o[1430:1500,2410:2480]=o[1430:1500,2410:2480]*(1-d)+o[1430:1500,2500:2570]*d
o=np.clip(o,0,255).astype(np.uint8); np.save(G+'r43.npy',o)
sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','2688x1536','-i','-',G+'gorhorn-t43-final.png'],input=o.tobytes(),check=True)
# comprobar el orco aprobado, lejos de los contactos
al=np.load(G+'t10-orco.npy').astype(np.float32); t=rd(G+'gorhorn-t9-final.png',W,H).astype(np.float32); g=(al>.97)&(blur(k,8)<.01); g[1360:]=False
D=np.abs(o.astype(np.float32)-t).max(-1)[g]; print('orco: media %.3f, >8: %.2f %%, pixeles %d'%(D.mean(),(D>8).mean()*100,g.sum()))
