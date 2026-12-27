# uso: acaba.py <png crudo> <tinta> <salida.svg>: croma fuera, trazado, espacio 512 y viewBox recortado al dibujo
import re,subprocess,sys,os
png,ink,out=sys.argv[1:4]; W=os.path.dirname(out); b=os.path.splitext(os.path.basename(out))[0]
a=f'{W}/{b}-alpha.png'; t=f'{W}/{b}-traza.svg'
g=['python3','-m','gvig','brand']
subprocess.run(g+['matte',png,'-o',a,'--holes'],check=True)
subprocess.run(g+['trace',a,'-o',t,'--mode','color','--dp-tol','0.8','--min-island','400','--palette',ink],check=True)
s=open(t).read(); ps=re.findall(r'<path[^>]*?\sd="([^"]+)"',s)
print(b,'trazados',len(ps),'subtrazados',sum(p.count('M') for p in ps),'fills',set(re.findall(r'fill="(#[^"]+)"',s)),'letras',set(re.findall('[A-Za-z]',''.join(ps))),re.search('viewBox="[^"]+"',s)[0])
h=lambda m:f'{float(m[0])/2:g}'
ps=[re.sub(r'-?\d+(?:\.\d+)?',h,p) for p in ps]
n=[float(x) for p in ps for x in re.findall(r'-?\d+(?:\.\d+)?',p)]
x0,x1,y0,y1=min(n[::2]),max(n[::2]),min(n[1::2]),max(n[1::2]); l=max(x1-x0,y1-y0)+32
vb=f'{(x0+x1-l)/2:g} {(y0+y1-l)/2:g} {l:g} {l:g}'
open(out,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img">'+''.join(f'<path fill="{ink}" fill-rule="evenodd" d="{p}"/>' for p in ps)+'</svg>\n')
print('  viewBox',vb,'bytes',os.path.getsize(out))
