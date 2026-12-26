# maqueta.py : la Hondonada del Eco en 3D, propia. Terraza a media pared, dos alturas, cuevas alrededor. blender -b -P maqueta.py
import bpy, numpy as np, math, os
from mathutils import Vector
G=os.path.expanduser('~/.cache/gvt/gorhorn/'); rng=np.random.default_rng(12)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
R=880.; HU=50.; HL=44.; TAN=math.radians(20)   # radio, pared alta, pared baja; la tangente queda 20 grados a la derecha del eje
def vn(x,y,s,seed):   # ruido de valor 2D
    r=np.random.default_rng(seed).random((256,256)).astype(np.float32); x=x/s; y=y/s; i=np.floor(x).astype(int); j=np.floor(y).astype(int); f=x-i; g=y-j; f=f*f*(3-2*f); g=g*g*(3-2*g)
    q=lambda a,b:r[a%256,b%256]; return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-g)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*g-.5
def fb(x,y,s,seed,o=4): return sum(vn(x,y,s/2**k,seed+k)/2**k for k in range(o))
def malla(P,mat,name):
    n,m=P.shape[:2]; me=bpy.data.meshes.new(name); idx=np.arange(n*m).reshape(n,m); f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
    me.vertices.add(n*m); me.vertices.foreach_set('co',P.reshape(-1).astype(np.float32)); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.reshape(-1)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.update(calc_edges=True); me.validate()
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); me.materials.append(mat); return ob
def mat(name,c1,c2,esc,bump=.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.95
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=esc; L.new(g.outputs['Position'],mp.inputs['Vector'])
    t=N.new('ShaderNodeTexNoise'); t.inputs['Detail'].default_value=9; t.inputs['Scale'].default_value=1; L.new(mp.outputs[0],t.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=1.2; L.new(t.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
pared=mat('pared',(.13,.022,.010),(.42,.095,.035),(.05,.05,.45)); suelo=mat('suelo',(.20,.032,.014),(.42,.09,.035),(.035,.035,.035),.35); llano=mat('llano',(.22,.05,.02),(.40,.12,.05),(.01,.01,.01),.3)
# centro de la cuenca: camara en el origen mirando a +Y; la tangente a la derecha
tx,ty=math.sin(TAN),math.cos(TAN); nx,ny=-ty,tx   # normal hacia el centro (izquierda)
RC=R+9; C=np.array([nx*RC,ny*RC])
a0=math.atan2(-C[1],-C[0]); A=a0+np.linspace(-.35,2*math.pi-.5,6500)
def radio(a,s): u=np.cos(a)*R; v=np.sin(a)*R; return 1+.055*fb(u,v,520,s,3)-.055*fb(np.array([math.cos(a0)*R]),np.array([math.sin(a0)*R]),520,s,3)
def anillo(r0,h0,h1,cuevas,seed,talud):
    nv=74; v=np.linspace(0,1,nv)[None]; a=A[:,None]; base=(r0*radio(A,3))[:,None]; s=a*R; z=h0+(h1-h0)*v
    rr=base+talud*(v-.0)**.8*.55
    rr=rr-talud*np.clip(.28-v,0,1)**1.6*7            # derrubios al pie
    rr=rr+fb(s,z*0+seed,38,seed,4)*17*(.45+.55*v)+fb(s,z*.35,9,seed+7,3)*4.2
    est=np.floor(z/5.5+fb(s,z*0,60,seed+20,2)*1.6); rr=rr+np.sin(est*12.9898)*1.5
    z=z+(fb(s,s*0,70,seed+30,4)*13)*(v**3)
    for (ca,cv,w,h) in cuevas:
        du=(s-(a0+ca)*R)/(w/2); dz=(v*(h1-h0)-cv)/h; arco=(np.abs(du)<1)&(dz>0)&(dz<np.sqrt(np.clip(1-du*du,0,1))*.55+.45); rr=np.where(arco,rr+26,rr)
    return rr,z
def cu(n,hmin,hmax,seed):
    g=np.random.default_rng(seed); q=[]; a=.10
    while a<2*math.pi-.6: q.append((a,g.choice([1.,1.,g.uniform(8,20)]),g.uniform(12,25),g.uniform(11,20))); a+=g.uniform(.022,.075)
    return q
def xyz(rr,z):
    rr,z=np.broadcast_arrays(rr,z)
    return np.stack([C[0]+np.cos(A)[:,None]*rr,C[1]+np.sin(A)[:,None]*rr,z],-1)
Zt=-.9
rl,zl=anillo(R,Zt-HL,Zt,cu(0,0,0,5),40,9); 
ru_,zu=anillo(R+22,Zt,Zt+HU,cu(0,0,0,9),80,9)
malla(xyz(rl,zl),pared,'baja'); malla(xyz(ru_,zu),pared,'alta')
# terraza entre las dos
k=np.linspace(0,1,14)[None]; rt=rl[:,-1:]*(1-k)+(ru_[:,:1]+4)*k; zt=zl[:,-1:]*(1-k)+Zt*k; malla(xyz(rt,zt+fb(A[:,None]*R,k*22,8,200,3)*.5),suelo,'terraza')
# llanura de arriba con mesetas
k=np.concatenate([np.linspace(0,1,60)**2*900,np.linspace(1000,16000,130)])[None]; rp=ru_[:,-1:]+k; P=xyz(rp,zu[:,-1:]*1.); x,y=P[...,0],P[...,1]; w=np.clip(k/120,0,1); zz=P[...,2]*(1-w)+(Zt+HU)*w+fb(x,y,300,300,4)*9*w
mes=np.clip((fb(x,y,2300,340,3)-.33)*9,0,1)*np.clip((k-1800)/1500,0,1); zz=zz+mes*(170+80*fb(x,y,900,350,3)); P[...,2]=zz; malla(P[::3],llano,'llanura')
# suelo de la cuenca
n=900; g=np.linspace(-R*1.12,R*1.12,n); x,y=np.meshgrid(g,g,indexing='ij'); d=np.hypot(x,y); z=Zt-HL+fb(x,y,120,400,5)*4.5+fb(x,y,14,410,3)*.8+np.sin(d/13+fb(x,y,80,420,2)*5)*.55
z+=np.clip(1-np.hypot(x-20,y+30)/46,0,1)**1.2*17*(1+2.2*fb(x,y,17,430,3)); malla(np.stack([x+C[0],y+C[1],z],-1),suelo,'fondo')
# rocas y matas
ico=[]
for s in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); o=bpy.context.object; co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); q=np.round(co*2.3+rng.random(3))*.16; co=co*(1+rng.normal(0,.06,(len(co),1)))+q; co[:,2]*=.75; o.data.vertices.foreach_set('co',co.reshape(-1)); o.data.materials.append(pared); ico.append(o.data); bpy.data.objects.remove(o)
def roca(x,y,z,t): o=bpy.data.objects.new('r',ico[rng.integers(5)]); o.location=(x,y,z); o.scale=(t*rng.uniform(.7,1.4),t*rng.uniform(.7,1.4),t*rng.uniform(.6,1.2)); o.rotation_euler=(0,0,rng.uniform(0,6.28)); sc.collection.objects.link(o)
for _ in range(3200):
    d=R*math.sqrt(rng.random())*.97; q=rng.uniform(0,6.28); roca(C[0]+d*math.cos(q),C[1]+d*math.sin(q),Zt-HL,rng.exponential(.8)*(1+2.2*(d/R)**6)+.3)
for _ in range(26): q=rng.uniform(0,6.28); d=rng.uniform(0,24); roca(C[0]+20+d*math.cos(q),C[1]-30+d*math.sin(q),Zt-HL+8,rng.uniform(2,7))
# luz, camara
s=bpy.data.lights.new('sol','SUN'); s.energy=5.5; s.angle=math.radians(1.2); s.color=(1,.50,.22); o=bpy.data.objects.new('sol',s); az=math.radians(-48); el=math.radians(15); o.rotation_euler=(-Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.26,.36,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42; sc.world=w
c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=36*2913/2688; c.shift_y=(912-768)/2688; c.clip_end=40000; c.clip_start=120; o=bpy.data.objects.new('c',c); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.film_transparent=True; sc.render.threads_mode='FIXED'; sc.render.threads=6
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1344; sc.render.resolution_y=768; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=G+'maqueta.png'
bpy.ops.render.render(write_still=True)
