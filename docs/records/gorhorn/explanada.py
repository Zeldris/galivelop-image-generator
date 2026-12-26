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
Zt=-.9; ZF=Zt-HL
def alt(x,y):
    d=np.hypot(x-CX,y-CY); z=fb(x,y,260,400,6)*5+np.clip(fb(x,y,90,440,5)-.12,0,1)*9+np.sin(d/16+fb(x,y,120,420,2)*6)*.35
    c=np.clip(1-d/60,0,1); return ZF+z+c**1.5*16*np.clip(.6+3*fb(x,y,15,430,4),0,3)
CX,CY=-165.,640.
v=np.linspace(0,1,900); dist=150*(2600/150)**v; an=np.radians(np.linspace(-29,6,1300)); y=dist[:,None]*np.cos(an); x=dist[:,None]*np.sin(an); malla(np.stack([x,y,alt(x,y)],-1),suelo,'fondo')
# rocas y matas
ico=[]
for s in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); o=bpy.context.object; co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); q=np.round(co*2.3+rng.random(3))*.16; co=co*(1+rng.normal(0,.06,(len(co),1)))+q; co[:,2]*=.75; o.data.vertices.foreach_set('co',co.reshape(-1)); o.data.materials.append(pared); ico.append(o.data); bpy.data.objects.remove(o)
def roca(x,y,z,t): o=bpy.data.objects.new('r',ico[rng.integers(5)]); o.location=(x,y,z); o.scale=(t*rng.uniform(.7,1.4),t*rng.uniform(.7,1.4),t*rng.uniform(.6,1.2)); o.rotation_euler=(0,0,rng.uniform(0,6.28)); sc.collection.objects.link(o)
def r1(n,t0): 
    for _ in range(n):
        d=170*(2300/170)**(rng.random()**.75); q=math.radians(rng.uniform(-28,5)); x,y=d*math.sin(q),d*math.cos(q); w=float(fb(np.array([x]),np.array([y]),160,900,3)[0]); 
        if w<rng.uniform(-.35,.25): continue
        roca(x,y,float(alt(np.array([x]),np.array([y]))[0]),min(rng.lognormal(math.log(t0),.6),3.2))
r1(9000,.62)
for _ in range(60): q=rng.uniform(0,6.28); d=abs(rng.normal(0,34)); x,y=CX+d*math.cos(q),CY+d*math.sin(q); o=roca(x,y,float(alt(np.array([x]),np.array([y]))[0]),rng.uniform(1,4.5)*(1.6-d/70 if d<60 else .6))
# luz, camara
s=bpy.data.lights.new('sol','SUN'); s.energy=9; s.angle=math.radians(1.2); s.color=(1,.50,.22); o=bpy.data.objects.new('sol',s); az=math.radians(-62); el=math.radians(9); o.rotation_euler=(-Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.26,.36,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42; sc.world=w
c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=36*2913/2688; c.shift_y=(912-768)/2688; c.clip_end=40000; c.clip_start=120; o=bpy.data.objects.new('c',c); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.film_transparent=True; sc.render.threads_mode='FIXED'; sc.render.threads=6
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=2688; sc.render.resolution_y=1536; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=G+'explanada.png'
sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x=0; sc.render.border_max_x=.5; sc.render.border_min_y=0; sc.render.border_max_y=600/1536
bpy.ops.render.render(write_still=True)
