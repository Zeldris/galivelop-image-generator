"""Pinta formas planas sobre una referencia de mar con ffmpeg geq (D6: sin dependencias)."""
import subprocess, sys
OW=(238,234,222)
def cond(s):
    k=s[0]
    if k=='c': _,cx,cy,r,_c=s; return f"lt(hypot(X-{cx},Y-{cy}),{r})"
    if k=='e': _,cx,cy,rx,ry,_c=s; return f"lt(hypot((X-{cx})/{rx},(Y-{cy})/{ry}),1)"
    if k=='r': _,x0,y0,x1,y1,_c=s; return f"between(X,{x0},{x1})*between(Y,{y0},{y1})"
    if k=='t':  # colmillo: arco de parábola de x0 a x1, flecha h (hacia abajo si h>0), grosor de r0 a r1
        _,x0,y0,x1,h,r0,r1,_c=s; t=f"((X-{x0})/{x1-x0})"
        return f"between(X,{x0},{x1})*lt(abs(Y-({y0}+{h}*(1-pow(2*{t}-1,2)))),{r0}+({r1-r0})*{t})"
    if k=='h':  # medio disco, la mitad de arriba
        _,cx,cy,r,_c=s; return f"lt(hypot(X-{cx},Y-{cy}),{r})*lt(Y,{cy})"
    if k=='v':  # triángulo de tres vértices
        _,x0,y0,x1,y1,x2,y2,_c=s
        e=[f"(({bx}-{ax})*(Y-{ay})-({by}-{ay})*(X-{ax}))" for ax,ay,bx,by in ((x0,y0,x1,y1),(x1,y1,x2,y2),(x2,y2,x0,y0))]
        return f"gt(gte(min(min({e[0]},{e[1]}),{e[2]}),0)+lte(max(max({e[0]},{e[1]}),{e[2]}),0),0)"
def expr(shapes,ch,i):
    e=f"{ch}(X,Y)"
    for s in shapes: e=f"if({cond(s)},{s[-1][i]},{e})"
    return e
def paint(src,dst,shapes):
    vf="format=rgb24,geq="+":".join(f"{ch}='{expr(shapes,ch,i)}'" for i,ch in enumerate('rgb'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',src,'-vf',vf,dst],check=True)
