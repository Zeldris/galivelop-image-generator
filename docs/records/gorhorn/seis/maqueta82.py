# maqueta82.py : la Hondonada entera vista desde un mirador del borde (ilustracion 1). blender -b -P maqueta80.py -- [muestras]
# Salen: hon-cuenca.png y hon-frente.png (con transparencia) y hon-fondo-z.png (distancia, para la bruma)
import re,os,sys,math
src=open(os.path.expanduser('~/.cache/gvt/gorhorn/maqueta.py')).read()
cab=src[:src.index('pared=mat(')]           # utilidades: ruido, malla, mat
cab=cab.replace("R=880.; HU=50.; HL=44.","R=450.; HU=92.; HL=84.").replace("gorhorn/'","gorhorn2/'")
exec(cab)
N=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 24
pared=mat('pared',(.13,.026,.012),(.42,.105,.042),(.05,.05,.45)); suelo=mat('suelo',(.30,.070,.030),(.56,.18,.080),(.03,.03,.03),.35); llano=mat('llano',(.22,.05,.02),(.40,.12,.05),(.01,.01,.01),.3)
cerca=mat('cerca',(.10,.022,.010),(.36,.095,.040),(.35,.35,2.2),.9); cerca.node_tree.nodes['Bump'].inputs['Distance'].default_value=.12
HT=62.; D=540.; HB=90.; C=np.array([5.,D]); Zr=-HB; Z1=Zr-HT; Z2=Z1-HT; Zf=Z2-HT   # borde, dos cornisas, fondo: tres pisos
claro=mat('claro',(.40,.15,.07),(.62,.27,.13),(.05,.05,.05),.3); medio=mat('medio',(.27,.075,.034),(.46,.15,.068),(.05,.05,.05),.3); negro=mat('negro',(.012,.006,.004),(.03,.012,.008),(.05,.05,.05),.2)
NA=3800; NV=200
a0=-math.pi/2; A=a0+np.linspace(0,2*math.pi,NA); S=(A-a0)*R; gr=np.degrees(A)   # -90..270; 0 derecha, 90 al fondo
def radio(): u=np.cos(A)*R; v=np.sin(A)*R; return 1+.13*fb(u,v,520,3,3)
# camino: nace arriba al fondo a la derecha (30 grados), cruza la pared del fondo bajando, da la vuelta por detras y la cruza otra vez hasta el suelo
baja=lambda u: Zr+np.interp(u,[30,150,390,508],[0,-HT*1.02,-HT*1.75,-3*HT])
onda=fb(S,S*0,95,700,3)*5
PA=np.where(gr>=30,baja(gr)-3*(gr>36),baja(gr+360))+onda*np.clip((gr-30)/25,0,1)**(gr>=30); PB=np.where((gr>=30)&(gr<=150),baja(gr+360)+onda,-1e4)
esc=lambda x: np.clip(x,0,1)
s=S[:,None]; v=np.linspace(0,1,NV)[None]; z=Zf+(Zr-Zf)*v
T1=Z1+fb(s,s*0,120,701,3)*9; T2=Z2+fb(s,s*0,120,705,3)*9
an1=np.clip(21+fb(s,s*0,120,711,3)*26,9,34); an2=np.clip(23+fb(s,s*0,120,715,3)*26,9,36)
rr=(R-88)*radio()[:,None]+30*v-30*np.clip(.10-v,0,1)**1.5*22
rr=rr+an1*esc((z-T1)/1.6)+an2*esc((z-T2)/1.6)
rr=rr+22*esc((z-PA[:,None])/1.6)+24*esc((z-PB[:,None])/1.6)
piso=np.floor((z-Zf)/HT-.001)
rr=rr+fb(s,z*.12+90*piso,60,9,4)*34+fb(s,z*.5,11,16,3)*5
est=np.floor(z/6.5+fb(s,z*0,60,20,2)*1.6); rr=rr+np.sin(est*12.9898)*1.8
# cuevas: boca irregular con el umbral en el camino o en una cornisa, y unas pocas mas arriba, comidas por el viento
g=np.random.default_rng(77); cuevas=[]
for linea,paso in ((PA,92),(PB,84),(T1[:,0],190),(T2[:,0],150)):
    q=g.uniform(20,80)
    while q<S[-1]-20:
        i=int(np.searchsorted(S,q)); h=linea[min(i,NA-1)]
        if Zf-2<h<Zr-14: w=float(np.clip(g.lognormal(2.85,.5),8,52)); cuevas.append((q,h+1.6,w,min(w*g.uniform(.45,1.25),32)))
        q+=g.gamma(1.7,paso/1.7)
for _ in range(62): w=float(np.clip(g.lognormal(2.2,.55),5,26)); cuevas.append((g.uniform(0,S[-1]),g.uniform(Zf+10,Zr-16),w,w*g.uniform(.5,1.3)))
cue=np.zeros(rr.shape,bool)
for n,(sa,zb,w,h) in enumerate(cuevas):
    i0,i1=np.searchsorted(S,[sa-w,sa+w]); 
    if i1-i0<3: continue
    du=(s[i0:i1]-sa)/(w/2); dz=(z-zb)/h; du=du+fb(s[i0:i1],z,9,800+n,3)*.9+(dz-.4)*g.uniform(-.5,.5)
    m=(dz>0)&(np.abs(du)**1.7+np.clip(dz,0,9)**2.0*(1+.5*fb(s[i0:i1],z*0,6,900+n,2))<1); cue[i0:i1]|=m
rr=np.where(cue,rr+26,rr)
z=z+np.clip(fb(s,s*0,80,39,4)+.12,0,1)*13*(v**9)
def xyz(rr,z): rr,z=np.broadcast_arrays(rr,z); return np.stack([C[0]+np.cos(A)[:,None]*rr,C[1]+np.sin(A)[:,None]*rr,z],-1)
ob=malla(xyz(rr,z),pared,'pared'); ob.data.materials.append(claro); ob.data.materials.append(negro); ob.data.materials.append(medio)
zm=z[:-1,:-1]; pend=np.zeros(zm.shape,bool)
for L in (PA[:,None],PB[:,None]): L=L[:-1]; pend|=(zm>L-.9)&(zm<L+1.7)&(L<Zr-4)&(zm<Zr-1)
cor=np.zeros(zm.shape,bool)
for L in (T1,T2): cor|=(zm>L[:-1]-.9)&(zm<L[:-1]+1.7)
mi=np.where(cue[:-1,:-1],2,np.where(pend,1,np.where(cor,3,0))).astype(np.int32)
if len(ob.data.polygons)==mi.size: ob.data.polygons.foreach_set('material_index',mi.reshape(-1))
else: print('OJO: caras',len(ob.data.polygons),mi.size)
ru_=rr; zu=z
k=np.concatenate([np.linspace(0,1,80)**2*900,np.linspace(1000,20000,150)])[None]; P=xyz(ru_[:,-1:]+k,zu[:,-1:]*1.); x,y=P[...,0],P[...,1]; w=np.clip(k/90,0,1); zz=P[...,2]*(1-w)+Zr*w+fb(x,y,260,300,5)*16*w
mes=np.clip((fb(x,y,2600,346,3)-.22)*9,0,1)*np.clip((k-1500)/1500,0,1); P[...,2]=zz+mes*(210+110*fb(x,y,900,350,3)); malla(P[::2],llano,'llanura')
n=1000; g=np.linspace(-R*1.15,R*1.15,n); x,y=np.meshgrid(g,g,indexing='ij'); d=np.hypot(x,y); z=Zf+fb(x,y,130,400,5)*6+fb(x,y,14,410,3)*.8+np.sin(d/13+fb(x,y,80,420,2)*5)*.6
malla(np.stack([x+C[0],y+C[1],z],-1),suelo,'fondo')
ico=[]
for s in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); o=bpy.context.object; co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); q=np.round(co*2.3+rng.random(3))*.16; co=co*(1+rng.normal(0,.05,(len(co),1)))+q; co[:,2]*=.75; o.data.vertices.foreach_set('co',co.reshape(-1)); o.data.materials.append(pared); ico.append(o.data); bpy.data.objects.remove(o)
def roca(x,y,z,t,m=None):
    o=bpy.data.objects.new('r',ico[rng.integers(5)]); o.location=(x,y,z); o.scale=(t*rng.uniform(.7,1.4),t*rng.uniform(.7,1.4),t*rng.uniform(.6,1.2)); o.rotation_euler=(0,0,rng.uniform(0,6.28)); sc.collection.objects.link(o)
    if m: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    return o
for _ in range(2600): d=R*(1-.42*rng.random()**1.6)*.92; q=rng.uniform(0,6.28); roca(C[0]+d*math.cos(q),C[1]+d*math.sin(q),Zf,rng.exponential(.9)*(1+2.6*(d/R)**6)+.3)
lejos=[o for o in sc.collection.objects]
# primer termino: repisa con borde irregular y pared de roca a la derecha
gx=np.linspace(-26,26,900); gy=np.linspace(4,34,900); x,y=np.meshgrid(gx,gy,indexing='ij')
borde=8.2+np.interp(x,[-14,-7,-3,2,6,10],[14.5,10.5,8.2,8.6,12,17])-8.2+fb(x,x*0,5,500,4)*3.2
z=-4.1+fb(x,y,7,510,5)*1.5+np.interp(x,[-14,-8,-4,3,26],[1.6,.5,0,0,0]); z=np.floor(z/.28+fb(x,y,3,515,2))*.28*.55+z*.45
sube=np.clip((x-(5.2+.12*y)+fb(x,y,4,520,4)*2.4)/3.4,0,1); sube=sube*sube*(3-2*sube); z=z+sube*(11+fb(x,y,5,530,4)*6)+np.sin((z+sube*11)*5)*.10*sube
cae=np.clip((y-borde)/1.6,0,1); z=z-cae**1.5*60*(1-.0*sube); z=z+fb(x,y,.9,540,3)*.12
frente=[malla(np.stack([x,y,z],-1),cerca,'repisa')]
def cota(px,py): i=int(np.clip(np.searchsorted(gx,px),0,899)); j=int(np.clip(np.searchsorted(gy,py),0,899)); return float(z[i,j])
for _ in range(130):
    px=rng.uniform(-13,7); py=rng.uniform(5.5,15); h=cota(px,py)
    if h>-6.5: frente.append(roca(px,py,h,min(rng.lognormal(math.log(.13),.75),.9),cerca))
for px,py,t in [(-9.4,10,.7),(-7.6,10.2,.4),(-10.8,11.2,1.0),(4.9,10.3,.7)]: frente.append(roca(px,py,cota(px,py)+.1,t,cerca))
# luz y camara
s=bpy.data.lights.new('sol','SUN'); s.energy=5.; s.angle=math.radians(1.5); s.color=(1,.62,.34); o=bpy.data.objects.new('sol',s); az=math.radians(-42); el=math.radians(18); o.rotation_euler=(-Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.50,.40,.34,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75; sc.world=w
c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=36*801/1344; c.shift_y=(268-384)/1344; c.clip_end=60000; c.clip_start=1; o=bpy.data.objects.new('c',c); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.film_transparent=True; sc.render.threads_mode='FIXED'; sc.render.threads=6
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1344; sc.render.resolution_y=768; sc.render.image_settings.color_mode='RGBA'
def saca(ver,no,n):
    for q in no: q.hide_render=True
    for q in ver: q.hide_render=False
    sc.render.filepath=G+n; bpy.ops.render.render(write_still=True)
saca(lejos,frente,'h82-cuenca.png'); saca(frente,lejos,'h82-frente.png')
m=bpy.data.materials.new('dist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); cd=nt.nodes.new('ShaderNodeCameraData'); dv=nt.nodes.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=6000; em=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd.outputs['View Distance'],dv.inputs[0]); nt.links.new(dv.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],ou.inputs[0])
sc.view_layers[0].material_override=m; sc.view_settings.view_transform='Raw'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.image_settings.color_depth='16'; saca(lejos,frente,'h82-fondo-z.png')
