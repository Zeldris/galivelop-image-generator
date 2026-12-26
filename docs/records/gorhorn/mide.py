import os,sys; s=open(os.path.expanduser('~/.cache/gvt/gorhorn/hacha22.py')).read(); exec(s[:s.index("S=rd(G+'h17.png'")])
a=np.load(G+'t10-orco.npy').astype(np.float32); m=a>.97; b=blur((a>.5).astype(np.float32),14); an=(b>.02)&(a<.02); y,x=np.mgrid[0:H,0:W]
for f in (sys.argv[1],'gorhorn-t36-final.png'):
    q=rd(G+f,W,H).astype(np.float32); L=q.mean(-1)
    def st(k): v=q[k]; return 'lum %.0f rgb %s R/B %.2f'%(v.mean(),v.mean(0).round(),v[:,0].mean()/v[:,2].mean())
    print(f); print(' orco     ',st(m)); 
    for n,k in (('fondo izq',(x<1100)&(y>800)),('cielo',(y<600)&(x<1200)),('roca dcha',(x>2100)&(y<900)),('suelo pies',(y>1380)&(x>1200)&(x<2000)&(a<.02)),('anillo',an)): print(' %-10s'%n,st(k))
    g=np.abs(np.diff(L,axis=1))[:-1]; print(' detalle: orco %.2f fondo izq %.2f roca %.2f suelo %.2f'%(g[m[:-1,:-1]].mean(),g[850:1500,100:800].mean(),g[200:900,2150:2600].mean(),g[1400:1520,1500:1750].mean()))
