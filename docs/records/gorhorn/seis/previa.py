# vista previa continua del viento: mismo campo que pelo.py, 60 fotogramas en vaiven, 2688x1536 a 30 fps
import subprocess, os, numpy as np
s=open('pelo.py').read(); exec(s[:s.index("for n,k in((")])
out=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/viento/viento.mp4')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','loop=loop=3:size=60','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
ys,xs=np.where(U); y0_,y1_,x0_,x1_=ys.min(),ys.max()+1,xs.min(),xs.max()+1; S=(slice(y0_,y1_),slice(x0_,x1_))
for i in range(60):
    k=.95*(1-np.cos(2*np.pi*i/60))
    x=np.clip(X[S]-DX[S]*k,0,W-1); y=np.clip(Y[S]-DY[S]*k,0,H-1); xa=np.floor(x).astype(int); ya=np.floor(y).astype(int); xb=np.minimum(xa+1,W-1); yb=np.minimum(ya+1,H-1)
    fx=(x-xa)[...,None]; fy=(y-ya)[...,None]; f=a.copy()
    f[S]=np.where(U[S][...,None],a[ya,xa]*(1-fx)*(1-fy)+a[ya,xb]*fx*(1-fy)+a[yb,xa]*(1-fx)*fy+a[yb,xb]*fx*fy,a[S])
    p.stdin.write(np.rint(f).astype(np.uint8).tobytes())
p.stdin.close(); print(p.wait())
