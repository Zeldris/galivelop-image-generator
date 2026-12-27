# monta53.py : antebrazo desnudo (#2257) en su sitio sobre m52
exec(open('cara46.py').read().split("E=os.path")[0])
Z=lee('gorhorn-p6-m52.png',f'scale={W}:{H}',W,H).astype(np.float64)
b=lee('p6-brazo.png','scale=448:256:flags=area',448,256).astype(np.float64); B=Z.copy(); B[310:566,470:918]=b
g=np.clip(caja(poli([(606,330),(690,322),(735,350),(745,400),(735,450),(700,505),(650,560),(560,590),(535,560),(545,500),(575,440),(590,380)],H,W).astype(np.float64),5)*1.3,0,1)[...,None]
Z=Z*(1-g)+B*g
if __name__=='__main__':
    pon('gorhorn-p6-m53.png',Z); pon('z.png',np.vstack([Z[60:700,480:1130],]) if 0 else Z)
    sp.run(['ffmpeg','-v','error','-y','-i','p6-brazo.png','-i','gorhorn-p6-m53.png','-filter_complex','[0]scale=1120:640[a];[1]crop=560:640:520:80[b];[a][b]hstack','z.png'],check=True)
