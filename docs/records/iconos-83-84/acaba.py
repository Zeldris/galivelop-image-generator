# uso, desde la raíz del repo: python3 docs/records/iconos-83-84/acaba.py <png crudo de 1024> <tinta> <croma> <salida.svg>
# Sube el crudo a 2048, suaviza el escalón de píxel, traza solo la tinta a tamaño completo (la orden `gvig brand trace` reduce a 512 y deja
# dientes), lo pasa al espacio de 512 y recorta el viewBox al dibujo con 16 de margen.
import os,re,subprocess,sys
sys.path.insert(0,os.getcwd())
from gvig import brand
png,ink,bg,out=sys.argv[1:5]; b=os.path.splitext(out)[0]; tol=float(os.environ.get('TOL','2.2')); cor=float(os.environ.get('CORNER','40'))
subprocess.run(['ffmpeg','-v','error','-y','-i',png,'-vf','scale=2048:2048:flags=bicubic,gblur=sigma=2.5','-pix_fmt','rgb24',b+'-suave.png'],check=True)
brand.trace(b+'-suave.png',b+'-traza.svg','color',palette=f'{ink},{bg}',ink_only=True,paper=bg,dp_tol=tol,min_island=800,max_side=2048,corner_deg=cor)
s=open(b+'-traza.svg').read(); num=r'-?\d+(?:\.\d+)?'
ps=[re.sub(num,lambda m:f'{round(float(m[0])/4,2):g}',p) for p in re.findall(r'<path[^>]*?\sd="([^"]+)"',s)]
assert ps and set(re.findall('[A-Za-z]',''.join(ps)))<=set('MLCZ')
n=[float(x) for p in ps for x in re.findall(num,p)]
x0,x1,y0,y1=min(n[::2]),max(n[::2]),min(n[1::2]),max(n[1::2]); l=max(x1-x0,y1-y0)+32
vb=' '.join(f'{v:.4g}' for v in ((x0+x1-l)/2,(y0+y1-l)/2,l,l))
open(out,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img">'+''.join(f'<path fill="{ink}" fill-rule="evenodd" d="{p}"/>' for p in ps)+'</svg>\n')
print(os.path.basename(out),'trazados',len(ps),'subtrazados',sum(p.count('M') for p in ps),'viewBox',vb,'bytes',os.path.getsize(out))
