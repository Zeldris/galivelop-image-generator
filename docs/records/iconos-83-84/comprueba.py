# uso, desde la raíz: python3 docs/records/iconos-83-84/comprueba.py [svg de un hermano...]
# Comprueba en cada SVG de la entrega lo que pide P-fg9jnk; de los hermanos solo da el grosor, para comparar.
import os,re,subprocess,sys,tempfile
sys.path.insert(0,os.getcwd())
from gvig import png
D='entregas/portal-productos/'; TINTA={'83':'#9b3b75','84':'#798131'}; N=256
def grosor(svg):
    """Grosor del trazo (percentiles 10, 50 y 90) en % del lado del viewBox: dos veces la distancia al borde en el eje."""
    with tempfile.TemporaryDirectory() as t:
        p=os.path.join(t,'a.png'); subprocess.run(['rsvg-convert','-w',str(N),'-h',str(N),svg,'-o',p],check=True); w,h,px=png.read_rgba(p)
    a=[[px[(y*w+x)*4+3]>127 for x in range(w)] for y in range(h)]
    fuera=[(dx,dy) for r in range(1,14) for dx in range(-r,r+1) for dy in range(-r,r+1) if max(abs(dx),abs(dy))==r]
    fuera.sort(key=lambda d:d[0]**2+d[1]**2)
    def dist(x,y):
        for dx,dy in fuera:
            if not(0<=x+dx<w and 0<=y+dy<h and a[y+dy][x+dx]): return (dx*dx+dy*dy)**.5
        return 14
    d={(x,y):dist(x,y) for y in range(h) for x in range(w) if a[y][x]}
    eje=sorted(v for (x,y),v in d.items() if all(d.get((x+i,y+j),0)<=v for i in(-1,0,1) for j in(-1,0,1)))
    borde=[px[(y*w+x)*4+3] for y in range(h) for x in range(w) if x in(0,w-1) or y in(0,h-1)]
    return [round((2*eje[int(len(eje)*q)]-1)*100/N,1) for q in(.1,.5,.9)],max(borde)
mal=0
for f in sorted(x for x in os.listdir(D) if re.match(r'8[34]-icono-.*\.svg$',x)):
    s=open(D+f).read(); vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',s)[1].split()]
    n=[float(v) for d in re.findall(r' d="([^"]+)"',s) for v in re.findall(r'-?\d+(?:\.\d+)?',d)]
    x0,x1,y0,y1=min(n[::2]),max(n[::2]),min(n[1::2]),max(n[1::2]); g,b=grosor(D+f)
    c={'una tinta, la pedida':set(re.findall(r'#[0-9a-fA-F]{3,8}',s))=={TINTA[f[:2]]},
       'solo trazados: ni texto, ni imagen, ni cuadrado':set(re.findall(r'<([a-zA-Z]+)',s))=={'svg','path'},
       'sin fondo: borde transparente':b==0,
       'espacio de 512':min(n)>=0 and max(n)<=512,
       'viewBox recortado (16 de margen)':abs(max(x1-x0,y1-y0)+32-vb[2])<1 and vb[2]==vb[3],
       'mismo grosor (p90/p10 <= 1,5)':g[2]/g[0]<=1.5}
    mal+=sum(not v for v in c.values()); print(f,'grosor %',g,*(f'\n  {"ok " if v else "MAL"} {k}' for k,v in c.items()))
for h in sys.argv[1:]: print('hermano',os.path.basename(h),'grosor %',grosor(h)[0])
sys.exit(bool(mal))
