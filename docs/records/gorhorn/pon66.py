# pon66.py: hacha propia apoyada en la pared y totem propio (t43) a los pies, con sombra de contacto; la figura no se toca
exec(open('cara46.py').read().split("E=os.path")[0])
W2,H2=2688,1536; B=lee('gorhorn-p1-colmillos.png',f'scale={W2}:{H2}',W2,H2).astype(np.float32); B0=B.copy()
if B.max()>2: esc=255.
else: esc=1.
R=os.path.expanduser('~/Desktop/Desarrollos/galivelop-image-generator/examples/tarkor/entrega/referencias/gorhorn/gorhorn-t43-final.png')
def suave(m,r): return caja(caja(m,r),r)
import subprocess
w,h=738,1300; q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','hacha66.png','-f','rawvideo','-pix_fmt','rgba','-'],capture_output=True).stdout,np.uint8).reshape(h,w,4).astype(np.float32)/255
def capa(rgb,a,x,y,osc,dx,dy,r,base=B):
    hh,ww=a.shape; M=np.zeros((H2,W2),np.float32); C=np.zeros((H2,W2,3),np.float32); y1=min(H2,y+hh); x1=min(W2,x+ww); M[y:y1,x:x1]=a[:y1-y,:x1-x]; C[y:y1,x:x1]=rgb[:y1-y,:x1-x]
    s=np.roll(np.roll(M,dy,0),dx,1); s=suave(s,r)*osc+suave(np.roll(M,6,1),7)*.30; s=np.clip(s,0,.8)[...,None]; base[:]=base*(1-s*np.array([.86,.95,1.],np.float32)); base[:]=base*(1-M[...,None])+C*M[...,None]*esc
HX,HY=1945,150
capa(q[...,:3]*np.array([.86,.74,.68],np.float32),q[...,3],HX,HY,.55,46,24,26)
# totem: pixeles propios de t43
x0,y0,cw,ch=1990,1170,260,350; T=lee(R,f'scale={W2}:{H2},crop={cw}:{ch}:{x0}:{y0},scale={int(cw*1.2)}:{int(ch*1.2)}:flags=lanczos',int(cw*1.2),int(ch*1.2)).astype(np.float32)/esc
z=lambda X,Y:(((X-999)/2.225+1940-x0)*1.2,(Y/2.225+1076-y0)*1.2)
P=[z(*p) for p in[(1232,300),(1262,290),(1330,288),(1395,292),(1445,288),(1500,290),(1562,312),(1568,400),(1577,410),(1576,455),(1570,470),(1572,585),(1582,640),(1590,740),(1575,830),(1563,900),(1552,936),(1536,925),(1500,926),(1430,928),(1340,922),(1270,905),(1238,885),(1228,860),(1230,790),(1238,780),(1236,480),(1228,470),(1228,405),(1233,400)]]
m=suave(poli(P,T.shape[0],T.shape[1]).astype(np.float32),1); TX,TY=1975,1075
capa(T*np.array([1.0,.94,.9],np.float32),m,TX,TY,.55,38,8,16)
np.save('pon66.npy',B); pon('pon66.png',B)
