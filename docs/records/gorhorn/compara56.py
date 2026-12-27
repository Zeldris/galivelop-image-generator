# compara56.py : referencia (9/10) y hoguera, con la cabeza al mismo tamano, en color y en gris con el mismo contraste
exec(open('cara46.py').read().split("E=os.path")[0])
R=lee('gorhorn-p1-colmillos.png','scale=2688:1536',2688,1536).astype(np.float64); T=lee('gorhorn-p6-m55.png','scale=2688:1536',2688,1536).astype(np.float64)
s=.97; cw,ch=1000,1180; ux,uy=1190,130
b=T[uy:uy+ch,ux:ux+cw]; yy,xx=np.mgrid[0:ch,0:cw]
i=np.clip((((xx+ux)/2-815)/s+717)*2,0,2687).astype(int); j=np.clip((((yy+uy)/2-243)/s+205)*2,0,1535).astype(int); a=R[j,i]
g=lambda I:(lambda L:np.repeat(np.clip((L-np.percentile(L,2))/(np.percentile(L,99)-np.percentile(L,2)),0,1)[...,None]**.62*255,3,2))(I @ np.array([.3,.59,.11]))
A=np.hstack([a,b]); B=np.hstack([g(a),g(b)]); pon('compara-color.png',A); pon('compara-gris.png',B); pon('z.png',np.vstack([A[::2,::2],B[::2,::2]]))
