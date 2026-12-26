import re,os
s=open(os.path.expanduser('~/.cache/gvt/gorhorn/montaje9.py')).read(); exec(s[:s.index("r=load(G+")])
r=load(G+'t9.png')
m=poly([(1518,858),(1535,858),(1580,905),(1580,920),(1555,920)],3); r=mix(r,np.roll(r,int(75*K),axis=1),m)   # ramita
v=r/255; L=v.mean(-1,keepdims=True)
v=v+.32*(v-.42)*np.clip(v*(1-v)*4,0,1)*.6                       # contraste en medios
v=L*0+v.mean(-1,keepdims=True)+(v-v.mean(-1,keepdims=True))*1.14 # color
f=blur(poly([(860,60),(1010,70),(1150,190),(1190,480),(1160,800),(800,800),(820,520),(700,440),(850,280)],22),1)[...,None]
v=np.clip(v,0,1); v=v*(1-f)+(v**.86*np.array([1.04,1.,.95],np.float32))*f   # relleno en Gorhorn
b=np.stack([blur(v[...,i],1.6) for i in range(3)],-1); v=v+.45*(v-b)       # nitidez
d=((X-880)/1150)**2+((Y-430)/760)**2; v=v*(1-.22*np.clip(d-.35,0,1))[...,None]
g=np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32); g=blur(g,.35); g/=g.std(); v=v+(g*.011)[...,None]
save(v*255,G+'gorhorn-t9-final.png')
