# choza3d.py (Blender): maqueta propia de la choza orca de las llanuras (diseño: choza-basica-orco-llanuras del juego). blender -b -P choza3d.py -- salida.png [muestras]
# Armazon de huesos de gargantua por fuera, cruzados arriba y atados; pieles rotas por dentro; entrada baja con dos huesos y dintel. Unidades: metros.
import bpy,math,sys
import numpy as np
from mathutils import Vector as Ve
ar=sys.argv[sys.argv.index('--')+1:]; SAL=ar[0]; MU=int(ar[1]) if len(ar)>1 else 48; r=np.random.default_rng(11)
FA='f' in ar[2:]   # tercer argumento «f»: version de fantasia (huesos mas gruesos, torcidos y oscuros, mas cantidad, luz de fuego contra cielo frio)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c1,c2,rug,esc,bump,c3=None,vor=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rug; co=N.new('ShaderNodeTexCoord')
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=esc; no.inputs['Detail'].default_value=12; L.new(co.outputs['Object'],no.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.36; e[1].position=.66; e[0].color=(*c1,1); e[1].color=(*c2,1)
    if c3: k=e.new(.5); k.color=(*c3,1)
    L.new(no.outputs['Fac'],cr.inputs['Fac']); sal=cr.outputs['Color']
    if vor:   # parches: cada celda, un tono
        vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=vor; L.new(co.outputs['Object'],vo.inputs['Vector']); hs=N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'],hs.inputs['Color']); mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.45; mr.inputs['To Max'].default_value=1.45; L.new(hs.outputs[0],mr.inputs['Value'])
        mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(sal,mx.inputs[0]); L.new(mr.outputs[0],mx.inputs['Scale']); sal=mx.outputs[0]
    L.new(sal,b.inputs['Base Color']); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=esc*3; n2.inputs['Detail'].default_value=10; L.new(co.outputs['Object'],n2.inputs['Vector']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.05; L.new(n2.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs['Normal'],b.inputs['Normal']); return m
if FA: _m=mat; mat=lambda n,a,b,*k:_m(n,*[tuple(x*q for x,q in zip(z,{'hueso':(.80,.62,.42),'piel':(1.25,.80,.62)}.get(n,(1,1,1)))) for z in (a,b)],*k)
HU=mat('hueso',(.11,.062,.030),(.50,.365,.215),.7,3.2,.7,(.31,.21,.115)); CU=mat('cuerda',(.018,.010,.007),(.055,.030,.018),.9,14,.8); PI=mat('piel',(.040,.012,.007),(.21,.058,.030),.72,2.2,.8,(.115,.034,.019),1.1); TI=mat('tierra',(.085,.034,.022),(.17,.074,.048),1,1.6,.7)
def malla(n,v,f,m):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def marco(P):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=np.cross(T[0],[.31,.2,.93]); u/=np.linalg.norm(u); U=[]
    for t in T: u=u-t*(u@t); u/=np.linalg.norm(u); U.append(u.copy())
    U=np.array(U); return T,U,np.cross(T,U)
def hueso(P,ra,cab=1.55,m=HU):   # tubo con dos cabezas de dos lobulos, estrecho en medio y torcido
    if FA: ra*=1.38
    n=70; s=np.linspace(0,1,len(P)); q=np.linspace(0,1,n); P=np.stack([np.interp(q,s,P[:,i]) for i in range(3)],1); T,U,V=marco(P); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); d=np.minimum(q,1-q)*L; g=ra*2.1
    c=np.exp(-((d-g*.42)/(g*.62))**2); rr=ra*(.86+.16*np.cos(q*9+r.uniform(0,6))+(cab-.9)*c); rr*=np.sqrt(np.clip(1-np.clip((g*.40-d)/(g*.42),0,1)**2,.02,1)); w=36; a=np.arange(w)/w*2*np.pi; v=[]
    rug=r.normal(size=(n//5+2,w//4+1)); rug[:,-1]=rug[:,0]; f0=r.uniform(0,3)
    for i in range(n):
        lob=1+.34*c[i]*np.cos(2*(a+f0))-.10*c[i]; ii=i/5; k=int(ii); fr=ii-k; fila=np.interp(a/(2*np.pi)*(w//4),np.arange(w//4+1),rug[k]*(1-fr)+rug[k+1]*fr); R=rr[i]*lob*(1+.055*fila); v+=list(P[i]+U[i]*(np.cos(a)*R)[:,None]+V[i]*(np.sin(a)*R)[:,None])
    f=[(i*w+j,i*w+(j+1)%w,(i+1)*w+(j+1)%w,(i+1)*w+j) for i in range(n-1) for j in range(w)]+[tuple(range(w))[::-1],tuple(range((n-1)*w,n*w))]; return malla('hueso',v,f,m)
def cuerda(c,t,ra,vueltas,gr=.024,cruz=True):   # atado: helice irregular alrededor de una direccion
    if FA: ra*=1.32; gr*=1.25
    t=np.array(t,float); t/=np.linalg.norm(t); u=np.cross(t,[.2,.31,.93]); u/=np.linalg.norm(u); w=np.cross(t,u); n=int(vueltas*18); a=np.linspace(0,vueltas*2*np.pi,n); al=np.linspace(-1,1,n)*vueltas*gr*.95+r.normal(size=n)*gr*.25; R=ra+gr*.6+np.abs(np.interp(np.arange(n),np.arange(0,n+9,9),r.normal(size=len(np.arange(0,n+9,9)))))*gr*.9
    P=np.array(c)+t*al[:,None]+u*(np.cos(a)*R)[:,None]+w*(np.sin(a)*R)[:,None]; cola=[P[-1]+np.array([r.normal()*.03,r.normal()*.03,-.05*k]) for k in range(1,int(r.integers(3,8)))]; P=np.vstack([P,cola]); cv=bpy.data.curves.new('c','CURVE'); cv.dimensions='3D'; cv.bevel_depth=gr*.62; cv.bevel_resolution=2; sp=cv.splines.new('POLY'); sp.points.add(len(P)-1)
    for i,p in enumerate(P): sp.points[i].co=(*map(float,p),1)
    cv.materials.append(CU); sc.collection.objects.link(bpy.data.objects.new('cuerda',cv))
R0,H0=(4.05,5.75) if FA else (3.85,3.95); PX=.86 if FA else 1.12   # PX: panza de la cupula
def cupula(an,t,k=1.): return np.array([math.sin(an)*R0*k*math.cos(t)**PX,-math.cos(an)*R0*k*math.cos(t)**PX,H0*k*math.sin(t)**.98])
# costillas: an=0 mira a camara (-y)
ANG=[-2.75,-2.2,-1.75,-1.36,-.98,-.52,.50,.92,1.30,1.72,2.15,2.7]
if FA: ANG=[-2.75,-2.3,-1.9,-1.6,-1.33,-1.08,-.80,-.47,.44,.74,1.02,1.28,1.56,1.88,2.3,2.7]
for an in ANG:
    j=r.normal(size=3)*(.13 if FA else .05); T=np.linspace(.0,1.50,60); P=np.array([cupula(an+j[0]*math.sin(t*2),t,1.03) for t in T]); d=P[-1]-P[-4]; d/=np.linalg.norm(d); d=d*1.0+np.array([0,0,.95]); d/=np.linalg.norm(d); ex=r.uniform(.8,1.7) if FA else r.uniform(.75,1.35); P=np.vstack([P,[P[-1]+d*ex*k/8 for k in range(1,9)]]); P[:,2]-=.10; P[:,2]=np.maximum(P[:,2],-.12)
    n=len(P); c1=int(n*r.uniform(.36,.46)); ra=r.uniform(.105,.185) if FA else r.uniform(.112,.142); hueso(P[:c1+4],ra); Q=P[c1-4:].copy(); of=np.array([math.sin(an),-math.cos(an),.35])*.10; Q+=of; hueso(Q,ra*.74,1.45)
    for i,(ve,k) in enumerate(((9,c1),(6,c1-5),(5,int(n*.70)))): tt=P[min(k+1,n-1)]-P[k-1]; cuerda(P[k]+of*(.5 if i<2 else 1),tt,ra*(1.22 if i<2 else .80),ve,.026)
for k in range(5): cuerda((r.normal()*.12,r.normal()*.12,H0*1.03+.02+.05*k),(r.normal()*.5,r.normal()*.5,1),.24,5)
# correas de hueso entre costillas, a dos alturas
for a,b,t in ((-1.36,-.98,.50),(-.98,-.52,.66),(.50,.92,.62),(.92,1.30,.46),(-.52,.50,1.12),(.92,1.30,.95),(-1.36,-.98,.92)):
    A,B=cupula(a,t,1.06),cupula(b,t+r.normal()*.05,1.06); e=(B-A)*.10; q=np.linspace(0,1,30)[:,None]; P=A-e+(B-A+2*e)*q; P[:,2]+=.06*np.sin(q[:,0]*np.pi); hueso(P,.075,1.6); cuerda(A,B-A,.10,5); cuerda(B,B-A,.10,5)
# pieles: cupula hundida entre costillas, rota por abajo y con desgarros
na,nt=520,170; A=np.linspace(-np.pi,np.pi,na); TT=np.linspace(.0,1.53,nt); ang=np.array(sorted(ANG)); ang=np.r_[ang[-1]-2*np.pi,ang,ang[0]+2*np.pi]
def ruido(nx,ny,sx,sy):
    g=r.normal(size=(ny+2,nx+2)); g[:,-2]=g[:,0]; y=np.linspace(0,ny,sy); x=np.linspace(0,nx,sx); y0=y.astype(int); x0=x.astype(int); fy=(y-y0)[:,None]; fx=(x-x0)[None]; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); return (g[y0][:,x0]*(1-fx)+g[y0][:,x0+1]*fx)*(1-fy)+(g[y0+1][:,x0]*(1-fx)+g[y0+1][:,x0+1]*fx)*fy
def piel(k,umbral,sem,t0=0,t1=9):
    ru=ruido(26,9,na,nt)*.5+ruido(70,24,na,nt)*.35+ruido(190,60,na,nt)*.22; ar=ruido(60,14,na,nt)*.016+ruido(22,6,na,nt)*.020; v=[]
    for j,t in enumerate(TT):
        for i,an in enumerate(A):
            q=np.searchsorted(ang,an); q=min(max(q,1),len(ang)-1); w=(an-ang[q-1])/(ang[q]-ang[q-1]); hu=.15*math.sin(np.pi*min(max(w,0),1))*math.cos(t)**.5; v.append(cupula(an,t,k-hu*.55+ar[j,i]))
    v=np.array(v).reshape(nt,na,3); f=[]
    for j in range(nt-1):
        for i in range(na-1):
            x,y,z=v[j,i]; t=TT[j]; an=A[i]; borde=.015+.07*max(0,ru[j,i])
            if t<borde or t<t0 or t>t1: continue
            if ru[j,i]>umbral+.35*math.sin(min(t,1.5)): continue
            if y<0 and abs(x-.0)<.86+.10*ru[j,i] and z<1.42+.13*ru[j,i]: continue
            f.append((j*na+i,j*na+i+1,(j+1)*na+i+1,(j+1)*na+i))
    o=malla('piel',v.reshape(-1,3),f,PI); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.022; return o
piel(.955,1.02,1); piel(.985,.12,2,.25,1.35)
malla('fondo',[(-3.2,1.2,-.1),(3.2,1.2,-.1),(3.0,1.2,1.7),(-3.0,1.2,1.7)],[(0,1,2,3)],CU)
if FA:   # huesos sueltos apoyados y atravesados: armazon denso, irregular
    for k in range(15):
        s=r.choice([-1,1]); a=s*r.uniform(.50,1.75); b=a+r.normal()*.30; t1=r.uniform(.45,1.0); A_=cupula(a,.02,1.13); B_=cupula(b,t1,1.08); q=np.linspace(0,1,40)[:,None]; P=A_+(B_-A_)*q*1.08; fu=np.array([math.sin(a),-math.cos(a),.5]); P=P+fu*(np.sin(q*np.pi)*r.uniform(.15,.35)); ra=r.uniform(.055,.105); hueso(P,ra,1.6); cuerda(P[int(r.uniform(22,34))],P[-1]-P[0],ra*1.7,int(r.integers(4,8)))
    for k in range(6):
        a=r.choice([-1,1])*r.uniform(.6,1.5); t1=r.uniform(.35,.95); A_=cupula(a-.22,t1,1.09); B_=cupula(a+.22,t1+r.normal()*.15,1.09); hueso(A_+(B_-A_)*np.linspace(-.1,1.1,30)[:,None],r.uniform(.05,.075),1.6)
if FA:   # costuras gruesas en las pieles: guia para que la pintura las respete
    cv=bpy.data.curves.new('pt','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.017; cv.materials.append(CU); sc.collection.objects.link(bpy.data.objects.new('puntadas',cv))
    for a0,b0,a1,b1 in ((-.30,.62,-.12,1.40),(.28,.60,.20,1.42),(-.45,.86,.45,.80),(-.95,.10,-.80,1.2),(-.78,.55,-.40,.50),(.62,.08,.60,1.25),(.60,.52,1.0,.60),(1.15,.1,1.1,1.2),(-1.25,.1,-1.15,1.2),(-1.2,.8,-.85,.72)):
        n=int(17*math.hypot((a1-a0)*3,(b1-b0)*4)/2)
        for i in range(n):
            q=i/n; a=a0+(a1-a0)*q+.03*math.sin(q*11); b=b0+(b1-b0)*q+.02*math.sin(q*9); h=r.uniform(.022,.040); dv=abs(b1-b0)>abs(a1-a0); sp=cv.splines.new('POLY'); sp.points.add(2)
            for m,(da,db,k) in enumerate(((-h,r.normal()*.006,.985),(0,0,1.012),(h,r.normal()*.006,.985))): sp.points[m].co=(*map(float,cupula(a+(da if dv else db),b+(db if dv else da*.8),k)),1)
# jirones que cuelgan en la entrada y bajo las correas
for k in range(34):
    en=k<13; x=r.uniform(-.85,.85) if en else 0
    if en: p0=np.array([x,-R0*.90+.10*abs(x),1.50]); la=np.array([1,0,0]); L=r.uniform(.12,.55)
    else: an=r.choice([-1,1])*r.uniform(.42,1.9); p0=cupula(an,r.uniform(.25,.85),1.0); la=np.array([math.cos(an),math.sin(an),0]); L=r.uniform(.15,.45)
    w=r.uniform(.05,.16); n=9; v=[];fu=np.array([p0[0],p0[1],0])/np.linalg.norm(p0[:2])
    for i in range(n): q=i/(n-1); ww=w*(1-q)**.6+.006; c=p0+np.array([0,0,-L*q])+fu*(.05*math.sin(q*5+k)); v+=[c-la*ww*r.uniform(.6,1),c+la*ww*r.uniform(.6,1)]
    malla('jiron',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],PI).modifiers.new('s','SOLIDIFY').thickness=.012
ln=lambda a,b,c=0.:np.array([np.array(a)+(np.array(b)-np.array(a))*q+np.array([c*math.sin(q*np.pi),0,0]) for q in np.linspace(0,1,40)])
# entrada: dos huesos gruesos y dintel atravesado
y=-R0*1.03; hueso(ln((-1.16,y,-.12),(-.98,y+.14,1.72),.06),.165,1.45); hueso(ln((1.06,y-.05,-.12),(1.0,y+.12,1.66),-.05),.180,1.42); hueso(ln((-1.75,y-.02,1.80),(1.62,y-.06,1.63))+np.array([0,0,1])*(.07*np.sin(np.linspace(0,np.pi,40)))[:,None],.115,1.6)
for x,z in ((-1.0,1.72),(1.0,1.66)): cuerda((x,y+.03,z),(1,0,.0),.21,8); cuerda((x,y+.03,z-.12),(.1,.0,1),.21,6)
hueso(ln((1.52,y+.12,-.1),(1.36,y+.35,1.12)),.095,1.7); hueso(ln((-1.62,y+.15,-.1),(-1.40,y+.4,1.2)),.10,1.7)
# estacas de hueso a los lados
for x,yy,z,ra in ((-4.25,-1.4,2.15,.085),(-4.55,-.7,1.15,.06),(4.0,-1.75,2.45,.095),(4.45,-1.0,1.75,.075),(4.72,-.5,1.45,.065)):
    g=r.normal()*.12; hueso(ln((x,yy,-.12),(x*1.02+g,yy+.1,z),.10*np.sign(x)),ra,1.35); cuerda((x*1.012+g*.6+.05*np.sign(x),yy+.06,z*.62),(.05,0,1),ra*1.15,10)
for k in range(16):
    s=r.choice([-1,1]); x=s*r.uniform(1.5,4.6); yy=-R0*math.sqrt(max(.02,1-(x/4.7)**2))-r.uniform(.15,.65); a=r.uniform(0,6.3); L=r.uniform(.12,.42); hueso(ln((x,yy,.035),(x+L*math.cos(a),yy+L*math.sin(a),.05)),r.uniform(.018,.04),1.9)
# tierra
n=160; X=np.linspace(-16,16,n); Y=np.linspace(-13,60,n); hg=ruido(40,40,n,n)*.030+ruido(110,110,n,n)*.014; malla('suelo',[(X[i],Y[j],hg[j,i]-.02) for j in range(n) for i in range(n)],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],TI)
bpy.ops.mesh.primitive_plane_add(size=900,location=(0,300,-.03)); bpy.context.object.data.materials.append(TI)
# camara y luz: tarde fria y blanda, contraluz suave
ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-17.6 if FA else -14.6,.95); co.rotation_euler=(math.radians(90),0,0); ca.sensor_width=36; ca.lens=36*11.9/11.2; ca.shift_y=.17 if FA else .11
def luz(p,e,c,t):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=t; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Ve((0,0,1.4))-Ve(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
if FA: luz((-9.5,-6.5,2.0),2100,(1.,.47,.17),1.6); luz((7,6,7.5),2600,(.45,.68,1.),3); luz((3,-15,6),620,(.5,.68,1.),6)
else: luz((-7,-9,8),900,(.80,.88,1.),6); luz((6,7,8),1500,(.72,.86,1.),6)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.20,.30,.36,1); bg.inputs[1].default_value=.9
if FA: bg.inputs[0].default_value=(.055,.115,.165,1); bg.inputs[1].default_value=.55
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=MU; sc.cycles.use_denoising=True; sc.render.resolution_x=1344; sc.render.resolution_y=768; sc.render.threads_mode='FIXED'; sc.render.threads=6; sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='PNG'; sc.render.filepath=SAL; bpy.ops.render.render(write_still=True)
