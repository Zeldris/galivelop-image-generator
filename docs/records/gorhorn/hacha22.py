# hacha22.py : hacha q2217 (acabado de la forma propia) con mas mellas, sobre t20.png -> t22.png y k22.npy
import numpy as np, subprocess as sp, os
G=os.path.expanduser('~/.cache/gvt/gorhorn/'); W,H=2688,1536
def rd(p,w,h): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3)
def blur(m,s):
    r=int(3*s)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)).astype(np.float32); k/=k.sum()
    for ax in(0,1):
        q=np.pad(m,[(r,r) if a==ax else (0,0) for a in(0,1)],mode='edge'); o=np.zeros_like(m)
        for i,c in enumerate(k): o+=c*(q[i:i+m.shape[0]] if ax==0 else q[:,i:i+m.shape[1]])
        m=o
    return m
S=rd(G+'h17.png',1344,768).astype(np.float32); y,x=np.mgrid[0:768,0:1344].astype(np.float32); rng=np.random.default_rng(4)
nz=lambda s:(lambda n:n/n.std())(blur(rng.normal(0,1,(768,1344)).astype(np.float32),s))
def pl(P,s=.7,j=0):
    X=x+(j*nz(2.2) if j else 0); Yy=y+(j*nz(2.2) if j else 0); m=np.zeros((768,1344),bool)
    for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
        if y1!=y2: m^=((y1>Yy)!=(y2>Yy))&(X<(x2-x1)*(Yy-y1)/(y2-y1)+x1)
    return blur(m.astype(np.float32),s) if s else m.astype(np.float32)
t=lambda P:[(110+a/3,60+b/3) for a,b in P]; b_=lambda P:[(110+a/3,370+(b-990)/3) for a,b in P]
cab=pl(t([(1376,159),(1250,101),(1120,65),(1000,55),(880,58),(750,75),(600,111),(460,171),(334,272),(244,386),(272,407),(302,410),(312,450),(336,480),(296,510),(201,455),(153,551),(118,641),(94,735),(89,782),(74,850),(62,980)])+b_([(62,1042),(66,1092),(79,1200),(104,1310),(134,1400),(169,1498),(189,1530),(214,1565),(244,1618),(304,1697),(363,1741),(442,1806),(522,1856),(621,1901),(740,1931),(860,1941),(980,1938),(1100,1916),(1220,1883),(1178,1832),(1128,1752),(1067,1640),(997,1500),(962,1400),(957,1330),(967,1250),(997,1180),(1047,1158),(1078,1120)])+t([(1125,1110),(1125,795),(1106,728),(1010,703),(1001,600),(1022,500),(1077,420),(1147,340),(1247,257)]),.7)
R,g,B=S[...,0],S[...,1],S[...,2]; hueco=pl(t([(80,660),(300,660),(300,820),(80,810)])+[],1)*np.clip((R-g-52)/16,0,1)*np.clip((R-150)/30,0,1)
hueco=np.maximum(hueco,pl(t([(870,40),(1000,40),(985,140),(900,135)]),.6)*np.clip((R-g-50)/16,0,1)*np.clip((R-140)/25,0,1))
mel=np.zeros_like(R)
for P in [b_([(20,1270),(92,1284),(196,1326),(168,1352),(222,1396),(120,1404),(20,1440)]),b_([(180,1690),(272,1650),(338,1588),(352,1650),(408,1684),(350,1738),(240,1800)]),b_([(555,1990),(578,1888),(640,1812),(664,1862),(716,1842),(742,1935),(730,1990)]),t([(410,90),(486,150),(548,246),(576,204),(630,232),(622,100),(520,40)]),t([(10,872),(78,886),(166,914),(136,944),(192,980),(60,1010),(10,1010)]),b_([(890,1990),(912,1912),(958,1860),(984,1900),(1034,1884),(1062,1990)]),b_([(10,1108),(70,1120),(128,1142),(104,1160),(74,1176),(10,1180)])]: mel=np.maximum(mel,pl(P,.6,1.1))
M=cab*(1-np.clip(mel+hueco,0,1))
# canto grueso de la rotura: cara oscura hacia dentro y arista viva
mb=blur(np.clip(mel,0,1),.6); cara=np.clip(np.maximum(np.roll(np.roll(mb,6,1),3,0),np.roll(np.roll(mb,3,1),2,0)),0,1)*(1-mel); ar=np.clip(np.roll(np.roll(mb,8,1),4,0)-cara,0,1)*(1-mel)
n=nz(1.0); C=S*(1-.72*cara[...,None])+cara[...,None]*np.array([26,17,12])*(1+.4*n)[...,None]; C=C+ar[...,None]*np.array([120,92,66])*np.clip(.55+.5*n,0,1.3)[...,None]
# mango
pal=pl([(465,322),(530,331),(545,329),(582,334),(600,340),(635,343),(700,349),(760,362),(850,376),(1000,394),(1006,391),(1040,396),(1130,403),(1186,412),(1290,430),(1290,492),(1190,486),(1182,497),(1150,488),(1060,476),(1030,470),(990,464),(850,445),(760,432),(700,431),(690,428),(600,426),(575,424),(520,418),(465,413)],.7)
M=np.maximum(M,pal); L=np.concatenate([C*M[...,None],M[...,None]],-1)
r=rd(G+'t20.png',W,H).copy(); x0,x1,y0,y1=700,2030,470,1046; o=r[y0:y1,x0:x1].astype(np.float32)
yf,xf=np.mgrid[y0:y1,x0:x1].astype(np.float32)
for i in range(4): L[...,i]=blur(L[...,i],.45)
def mu(dx):
    # desplaza a lo largo del mango (pendiente 0,122)
    sx=(xf-dx-700)*4/3; sy=(yf-dx*.1185-470)*4/3; ok=(sx>=0)&(sx<1342)&(sy>=0)&(sy<766); sx=np.clip(sx,0,1342); sy=np.clip(sy,0,766); i=sx.astype(int); j=sy.astype(int); fx=(sx-i)[...,None]; fy=(sy-j)[...,None]
    return ((L[j,i]*(1-fx)+L[j,np.minimum(i+1,1343)]*fx)*(1-fy)+(L[np.minimum(j+1,767),i]*(1-fx)+L[np.minimum(j+1,767),np.minimum(i+1,1343)]*fx)*fy)*ok[...,None]
s1=np.clip((xf-1640)/14,0,1)[...,None]; s2=np.clip((xf-1880)/8,0,1)[...,None]; A=mu(0)*(1-s1)+mu(308)*s1*(1-s2)+mu(600)*s2
rn=np.random.default_rng(9).normal(0,1,y1-y0); rn=np.convolve(rn,np.ones(5)/5,'same')*6
A=A*np.clip((2006+rn[:,None]-xf-(yf-850)*.1)/2,0,1)[...,None]
k=A[...,3]; orco=np.load(G+'t10-orco.npy')[y0:y1,x0:x1].astype(np.float32); mano=np.load(G+'mano21.npy')[y0:y1,x0:x1].astype(np.float32)
sb=np.roll(np.roll(blur(k,8),12,1),26,0)*orco*(1-k); o0=o.copy(); o*=(1-.55*sb)[...,None]
col=A[...,:3]; pq=np.array([1.04,.93,.86],np.float32)*.86; f=(1-k)[...,None]*o+col*pq
# junto a las manos, el mango se oscurece (contacto)
ct=np.clip(blur(mano,7)*1.3,0,1)*k*(1-mano); f*=(1-.55*ct)[...,None]
f=f*(1-mano[...,None])+o0*mano[...,None]
gr=np.random.default_rng(2).normal(0,1,k.shape).astype(np.float32); f+=(blur(gr,.7)*4.0*k*(1-mano))[...,None]
r[y0:y1,x0:x1]=np.clip(f,0,255).astype(np.uint8); np.save(G+'k22.npy',(k*(1-mano)).astype(np.float16))
sp.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',G+'t22.png'],input=r.tobytes(),check=True)
sp.run(['ffmpeg','-v','error','-y','-i',G+'t22.png','-filter_complex','split[a][b];[a]scale=1400:-2[a1];[b]crop=1400:700:700:420[b1];[a1][b1]vstack',G+'z.png'],check=True)
