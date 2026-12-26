# limpia48.py : quita restos de la hoguera montada y prepara la pasada suave de union (init-p5-union.png)
exec(open("cara46.py").read().split("# fuera los colmillos")[0].replace("S=lee(E","S=0;0 and lee(E").replace("C=lee(","C=0;0 and lee("))
W,H=2688,1536
T=lee('gorhorn-p3-v47.png','null',W,H); X0,Y0=1000,40; w,h=1008,576   # recorte 1008x576 -> 1344x768
t=T[Y0:Y0+h,X0:X0+w].copy(); H,W=h,w
q=lambda L:[(1100+x*1.12-X0,60+y*1.12-Y0) for x,y in L]
t=tapa(t,q([(155,392),(262,392),(262,412),(250,448),(160,448)]),-62,44,4)
t=tapa(t,q([(238,352),(292,352),(296,384),(270,384),(240,380)]),-60,-62,3)
t=tapa(t,q([(246,172),(270,172),(268,206),(248,206)]),-30,-10,3)
e=1008/1100; yh,xh=np.mgrid[0:H,0:W]; ih=np.clip(1.6-np.hypot(xh-533*e,(yh-413*e)*.8)/(13*e),0,1)*np.clip((t.mean(-1)-70)/30,0,1)
t=t*(1-ih[...,None])+t.mean(-1,keepdims=True)*np.array([.88,1.12,1.32])*ih[...,None]
T[Y0:Y0+h,X0:X0+w]=t; pon('gorhorn-p3-v48.png',T); pon('t48.png',t)
