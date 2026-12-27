# hacha66.py (Blender): el hacha rota de Gorhorn, maqueta propia: media luna con bisel, ojo grueso, mango que la atraviesa y un gran trozo partido
import bpy,math,random
import numpy as np
random.seed(4); r=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,base,met,rug,esc=6,var=.35,bump=.25,base2=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rug
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=esc; no.inputs['Detail'].default_value=12; cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.38; cr.color_ramp.elements[1].position=.66
    cr.color_ramp.elements[0].color=(*base,1); cr.color_ramp.elements[1].color=(*(base2 or [c*(1+var) for c in base]),1); co=N.new('ShaderNodeTexCoord'); L.new(co.outputs['Object'],no.inputs['Vector']); L.new(no.outputs['Fac'],cr.inputs['Fac']); L.new(cr.outputs['Color'],b.inputs['Base Color'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=esc*2.2; n2.inputs['Detail'].default_value=10; L.new(co.outputs['Object'],n2.inputs['Vector']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.05; L.new(n2.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs['Normal'],b.inputs['Normal']); return m
hie=mat('hierro',(.022,.020,.020),.8,.50,3.5,base2=(.060,.034,.024),bump=.6); ace=mat('acero',(.13,.115,.10),.95,.34,9,bump=.35); viv_=mat('rotura',(.80,.74,.68),.85,.38,14,bump=.9); mad=mat('madera',(.030,.018,.011),0,.75,5,1.2,.5); cue=mat('cuero',(.026,.010,.008),0,.62,8,.9,.6); aro=mat('aro',(.030,.026,.025),.8,.48,6,base2=(.075,.040,.026),bump=.5)
root=bpy.data.objects.new('hacha',None); sc.collection.objects.link(root)
def ob(n,v,f,ms,idx=None,suave=True):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [me.materials.append(m) for m in ms]
    if idx is not None: me.polygons.foreach_set('material_index',idx)
    if suave: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); o.parent=root; return o
# hoja: x hacia el filo (-x), z a lo largo del mango; centro en z=0
nu,nv=520,150; U=np.linspace(-1,1,nu); V=np.linspace(0,1,nv)
an=U*1.30; ox=-(1.95*np.cos(an)-.25); oz=1.80*np.sin(an)
mel=np.zeros(nu)
for c,w,h in((-.62,.030,.09),(-.33,.018,.05),(.02,.045,.15),(.17,.014,.04),(-.86,.02,.06)): mel=np.maximum(mel,h*np.clip(1-np.abs(U-c)/w,0,1)**.8)
mel+=.006*np.abs(np.interp(U,np.linspace(-1,1,140),r.normal(size=140)))
ix=-.13-.92*np.clip(np.abs(U)-.16,0,1)**.75+.62*np.clip(np.abs(U)-.62,0,1); iz=.40*np.sign(U)*np.abs(U)**.55+1.36*np.sign(U)*np.abs(U)**3.2
d=np.hypot(ox-ix,oz-iz); X=ix[:,None]+(ox-ix)[:,None]*V[None]*(1-(mel/np.maximum(d,.1)))[:,None]; Zz=iz[:,None]+(oz-iz)[:,None]*V[None]*(1-(mel/np.maximum(d,.1)))[:,None]
dist=(1-V)[None]*d[:,None]; th=.030+.095*np.clip(dist/1.1,0,1)**.8; th=np.where(dist<.17,.004+(.020+.012)*dist/.17,th+.012); th+=.006*np.interp(np.arange(nu),np.linspace(0,nu,60),r.normal(size=60))[:,None]*(dist>.17)
# rotura: falta el cuerno de arriba, linea quebrada
fz=.60+.34*(-X)-.0; qu=np.interp(-X.ravel(),np.linspace(0,1.6,26),np.cumsum(r.normal(size=26))*.030+r.normal(size=26)*.075).reshape(X.shape); viv=Zz<(.98-.52*(-X)+qu); idg=lambda i,j:i*nv+j
vs=[(X[i,j],-th[i,j],Zz[i,j]) for i in range(nu) for j in range(nv)]+[(X[i,j],th[i,j],Zz[i,j]) for i in range(nu) for j in range(nv)]; off=nu*nv
cel=viv[:-1,:-1]&viv[1:,:-1]&viv[:-1,1:]&viv[1:,1:]; F=[];M=[]
for i in range(nu-1):
    for j in range(nv-1):
        if not cel[i,j]: continue
        a,b,c,e=idg(i,j),idg(i+1,j),idg(i+1,j+1),idg(i,j+1); s=1 if dist[i,j]<.155 else 0; F+= [(a,b,c,e),(off+a,off+e,off+c,off+b)]; M+=[s,s]
        for (di,dj,p,q) in((-1,0,a,e),(1,0,c,b),(0,-1,b,a),(0,1,e,c)):
            k,l=i+di,j+dj
            if not(0<=k<nu-1 and 0<=l<nv-1) or not cel[k,l]: F.append((p,q,off+q,off+p)); M.append(2 if (0<=k<nu-1 and 0<=l<nv-1) else (1 if dj==1 else 0))
ho=ob('hoja',vs,F,[hie,ace,viv_],M,False)
def tubo(n,z0,z1,ra,rb,m,seg=48,anillos=40,dx=lambda z:0,aplasta=1.,rug=.0):
    v=[];f=[]
    for k in range(anillos+1):
        z=z0+(z1-z0)*k/anillos; ra_=ra+(rb-ra)*k/anillos
        for s in range(seg):
            a=2*math.pi*s/seg; q=ra_*(1+rug*r.normal()); v.append((q*math.cos(a)+dx(z),q*math.sin(a)*aplasta,z))
    for k in range(anillos):
        for s in range(seg): f.append((k*seg+s,k*seg+(s+1)%seg,(k+1)*seg+(s+1)%seg,(k+1)*seg+s))
    f+=[tuple(range(seg))[::-1],tuple(range(anillos*seg,(anillos+1)*seg))]; o=ob(n,v,f,[m]); md=o.modifiers.new('e','EDGE_SPLIT'); return o
cu=lambda z:.05*math.sin(z*1.1)
tubo('mango',-4.75,.98,.125,.105,mad,anillos=120,dx=cu,rug=.012); tubo('pomo',-4.85,-4.62,.165,.15,aro,dx=cu)
# ojo: bloque de hierro grueso que abraza el mango y entra en la hoja
tubo('ojo',-.56,.56,.235,.235,aro,anillos=30,dx=cu,rug=.012,aplasta=.95)
for z in(-.62,.60,-.30,.28): tubo('aro',z-.055,z+.055,.275,.275,aro,anillos=4,dx=cu,rug=.01)
v=[];f=[]
for sx,(x,h,t) in enumerate(((-.05,.52,.17),(-.30,.44,.13),(-.62,.30,.095))): v+=[(x,-t,-h),(x,t,-h),(x,t,h),(x,-t,h)]
for k in(0,4): f+=[(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7)]
f+=[(8,9,10,11),(3,2,1,0)]; q=ob('cuna',v,f,[aro],suave=False); bv=q.modifiers.new('b','BEVEL'); bv.width=.03; bv.segments=3
for z in(-.2,.2):
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(-.36,s*.125,z)); o=bpy.context.object; o.parent=root; o.data.materials.append(aro)
def vueltas(z0,z1,n):
    for k in range(n):
        z=z0+(z1-z0)*(k+.5)/n; bpy.ops.mesh.primitive_torus_add(major_radius=.128,minor_radius=.036,major_segments=48,minor_segments=10,location=(cu(z),0,z),rotation=(r.normal()*.05,.20+r.normal()*.05,0)); o=bpy.context.object; o.scale=(1,1,1.5); o.parent=root; o.data.materials.append(cue); [setattr(p,'use_smooth',True) for p in o.data.polygons]
vueltas(-1.75,-.72,15); vueltas(-4.25,-2.95,18)
root.rotation_euler=(math.radians(-7),math.radians(15),math.radians(24))
import sys; px,py=738,1300; esc=212.
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=py/esc; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(0,-20,0); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
root.location=(.80,0,1.62)
def luz(t,loc,rot,e,c,size=2):
    l=bpy.data.lights.new(t,t); l.energy=e; l.color=c; o=bpy.data.objects.new(t,l); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o)
    if t=='AREA': l.size=size
    else: l.angle=math.radians(3)
luz('SUN',(0,0,0),(math.radians(62),0,math.radians(-112)),5.,(1.,.72,.42)); luz('AREA',(-7,-4,1.5),(math.radians(90),0,math.radians(-60)),380,(1.,.78,.52),5); luz('AREA',(3,-8,4),(math.radians(62),0,math.radians(20)),150,(.85,.62,.5),7)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.34,.17,.10,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=72; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.render.resolution_x=px; sc.render.resolution_y=py; sc.render.threads_mode='FIXED'; sc.render.threads=6
sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=__import__('os').path.expanduser('~/.cache/gvt/gorhorn/hacha66.png'); bpy.ops.render.render(write_still=True)
