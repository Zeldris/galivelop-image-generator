exec(open('cara46.py').read().split("E=os.path")[0])
R=lee('gorhorn-p1-colmillos.png','scale=2688:1536',2688,1536).astype(np.float64); T=lee('gorhorn-p6-m61.png','scale=2688:1536',2688,1536).astype(np.float64)
s=.97; ux,uy,cw,ch=1190,130,1000,1180; b=T[uy:uy+ch,ux:ux+cw]; yy,xx=np.mgrid[0:ch,0:cw]
i=np.clip((((xx+ux)/2-815)/s+717)*2,0,2687).astype(int); j=np.clip((((yy+uy)/2-243)/s+205)*2,0,1535).astype(int); a=R[j,i]
l=np.array([.3,.59,.11])
def m(n,x0,y0,x1,y1):
    o=[]
    for I in (a,b):
        z=I[y0:y1,x0:x1]; L=z @ l; d=L-caja(L,3); e=caja(L,3)-caja(L,14); c=z.reshape(-1,3).mean(0); sat=((z.max(-1)-z.min(-1))/np.maximum(z.max(-1),1)).mean()
        o.append(f"rgb {c.round().astype(int)} sat {sat:.2f} tono-std {(z[...,0]/np.maximum(z.sum(-1),1)).std():.3f} fino {d.std()/L.mean():.3f} medio {e.std()/L.mean():.3f}")
    print(f"{n:10s} REF {o[0]}\n{'':10s} HOG {o[1]}")
m('cara',290,110,420,240); m('barba',290,260,420,340); m('pecho',400,470,640,680); m('brazo',720,470,900,640); m('mano',660,700,860,900); m('hombro',600,240,860,420); m('collar',320,430,440,570)
pon('z4.png',np.hstack([a[60:760,40:900],b[60:760,40:900]]))

m('muslo-pi',470,960,640,1100); pon('compara-color.png',np.hstack([a,b]))
