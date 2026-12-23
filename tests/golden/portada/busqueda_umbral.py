import re,sys,itertools
sys.path.insert(0,'.')
from gvig.check import grid as G, prims as P
base='piloto/portal-marca/portal-web-final/portal/'
rows=[l.split('|') for l in open('tests/golden/portada/marcas.md') if re.match(r'\| \d+ ',l)]
fam=["NAVY=#0f2a4d,#1b3a66","BLUE=#2f6fa8,#4a86b8,#6a9cc4","LIGHT=#cfe0ec,#a9c6dc","CREAM=#f2ecda,#ffffff,#e8e2cf","GREEN=#3f8f4a"]
lab=[];F=[]
for r in rows:
    g=G.load(base+r[2].strip(' `'));lab.append(r[3].strip()=='si')
    d={}
    for i in range(4):
        for j in range(3):
            d['free_%d%d'%(i,j)]=P.free_zone(g,[i/4,j/3,.25,1/3])['free_pct']
    cs=P.color_share(g,fam);d.update({k:v for k,v in cs['by_family'].items()});d['other']=cs['other']
    F.append(d)
best=[]
for k in F[0]:
    vals=sorted(set(f[k] for f in F))
    for t in vals:
        for sg in (1,-1):
            a=sum(((f[k]>=t) if sg>0 else (f[k]<=t))==l for f,l in zip(F,lab))
            best.append((a,k,t,sg))
best.sort(reverse=True);print(best[:8])
print('--- rango de los si; no fuera del rango')
for k in F[0]:
    s=[f[k] for f,l in zip(F,lab) if l]; lo,hi=min(s),max(s)
    out=[i+1 for i,(f,l) in enumerate(zip(F,lab)) if not l and not lo<=f[k]<=hi]
    if len(out)>=3: print(k,round(lo,1),round(hi,1),out)
