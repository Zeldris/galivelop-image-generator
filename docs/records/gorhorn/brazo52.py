# brazo52.py : fuera el brazalete del brazo de la rama; base de antebrazo desnudo y recorte 4x para rehacerlo de cerca
exec(open('monta51.py').read().split("if __name__")[0])
rng=np.random.default_rng(4)
fle=np.clip(caja(poli([(612,392),(640,392),(705,420),(712,462),(690,500),(655,520),(632,522),(578,500),(585,455),(596,410)],H,W).astype(np.float64),2)*1.3,0,1)[...,None]
fon=np.roll(Z,95,1); fon=np.where((xx>668)[...,None],np.roll(Z,-0,1),fon)
der=np.clip(caja(poli([(690,440),(725,425),(722,470),(690,512),(655,528),(660,500)],H,W).astype(np.float64),2)*1.3,0,1)[...,None]
Z=Z*(1-fle)+np.roll(Z,120,1)*fle
an=np.array([(642,383),(720,390),(716,440),(690,474),(640,512),(630,530),(586,502),(594,462),(616,418)])
a=np.clip(caja(poli([tuple(p) for p in an],H,W).astype(np.float64),2)*1.15-.05,0,1)[...,None]
# sombreado de cilindro: eje codo->muneca, luz del fuego abajo a la izquierda
e0,e1=np.array([690.,405.]),np.array([610.,512.]); d=(e1-e0)/np.linalg.norm(e1-e0); t=(xx-e0[0])*(-d[1])+(yy-e0[1])*d[0]
t=t/42.; sh=np.clip(.62+.42*np.clip(t,-1.3,1.3),.12,1.1)[...,None]
piel=np.array([188,88,50])*sh**1.2+caja(rng.normal(size=(H,W,1)),1)*26*sh+caja(rng.normal(size=(H,W,1)),4)*60*sh
Z=Z*(1-a)+piel*a
if __name__=='__main__':
    pon('gorhorn-p6-m52.png',Z); pon('z.png',Z)
    sp.run(['ffmpeg','-v','error','-y','-i','gorhorn-p6-m52.png','-vf','crop=448:256:470:310,scale=1344:768:flags=lanczos','p6-brazo-init.png'],check=True)
