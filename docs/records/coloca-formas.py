"""Pinta formas planas sobre una referencia de mar con ffmpeg geq (D6: sin dependencias)."""
import subprocess, sys
OW=(238,234,222)
def cond(s):
    k=s[0]
    if k=='c': _,cx,cy,r,_c=s; return f"lt(hypot(X-{cx},Y-{cy}),{r})"
    if k=='e': _,cx,cy,rx,ry,_c=s; return f"lt(hypot((X-{cx})/{rx},(Y-{cy})/{ry}),1)"
    if k=='r': _,x0,y0,x1,y1,_c=s; return f"between(X,{x0},{x1})*between(Y,{y0},{y1})"
def expr(shapes,ch,i):
    e=f"{ch}(X,Y)"
    for s in shapes: e=f"if({cond(s)},{s[-1][i]},{e})"
    return e
def paint(src,dst,shapes):
    vf="format=rgb24,geq="+":".join(f"{ch}='{expr(shapes,ch,i)}'" for i,ch in enumerate('rgb'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',src,'-vf',vf,dst],check=True)
