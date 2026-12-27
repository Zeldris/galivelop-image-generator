# fondo62.py : tramos del fondo a tamano real (2688) para rehacerlos de cerca; cielo sin grano
exec(open('cara46.py').read().split("E=os.path")[0])
Z=lee('gorhorn-p6-m61.png','scale=2688:1536',2688,1536).astype(np.float32); S=caja(Z,3); t=np.clip((900-np.arange(1536))/60,0,1)[:,None,None]
fu=np.load('fig54.npy').astype(np.float32); fu=np.clip(caja(np.repeat(np.repeat(fu,2,0),2,1),6)*2,0,1)[...,None]; k=t*(1-fu)
L=Z @ np.array([.3,.59,.11],np.float32); mon=np.clip((26-caja(L,2))/8,0,1)[...,None]*np.clip((np.arange(1536)-760)/30,0,1)[:,None,None]; Z=Z*(1-k*(1-mon))+S*k*(1-mon)
for n,x in(('a',0),('b',672),('c',1344)): pon(f'init-p6-fondo-{n}.png',Z[768:,x:x+1344])
