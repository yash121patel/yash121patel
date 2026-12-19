"""Original cinematic 3D GitHub banner. Run with Blender: blender -b -t 8 -P render_banner.py"""
import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
random.seed(33)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=int(os.environ.get('BANNER_SAMPLES','16')); scene.cycles.use_denoising=False; scene.cycles.max_bounces=3; scene.cycles.diffuse_bounces=1; scene.cycles.glossy_bounces=2
scene.render.resolution_x=1120
scene.render.resolution_y=430
scene.render.resolution_percentage=int(os.environ.get('BANNER_RESOLUTION','82'))
scene.render.fps=12
scene.frame_start=1; scene.frame_end=24
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.film_transparent=False
scene.world.color=(0.015,0.02,0.035)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
try: scene.eevee.taa_render_samples=8
except: pass
def rgba(hex):
    h=hex.lstrip('#')
    return tuple(((int(h[i:i+2],16)/255+0.055)/1.055)**2.4 if int(h[i:i+2],16)/255>0.04045 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))+(1,)
def material(name, color, metallic=0, rough=.3, emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=rgba(color); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=rgba(color)
    p.inputs['Metallic'].default_value=metallic; p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=rgba(color); p.inputs['Emission Strength'].default_value=emission
    return m
def assigned(obj,mat): obj.data.materials.append(mat); return obj
cyan=material('ION CYAN','0cf4ff',.22,.22,2.8)
violet=material('PLASMA VIOLET','8550ff',.42,.2,2.7)
pink=material('HOT ROSE','ff388c',.18,.24,2.2)
gold=material('SOLAR GOLD','ffaf62',.45,.25,1.8)
blue=material('DEEP ELECTRIC BLUE','123d90',.78,.22,.2)
white=material('TITANIUM WHITE','e5faff',.05,.42,.95)
muted=material('PALE BLUE','a3bcdc',0,.6,1.05)
dark=material('DARK GLASS METAL','12233f',.76,.25,.08)
dim=material('GRID BLUE','164677',.25,.4,.25)
# Camera: 16.2 x 6.22 world units
bpy.ops.object.camera_add(location=(0,0,22)); camera=bpy.context.object; camera.rotation_euler=(0,0,0); camera.data.type='ORTHO'; camera.data.ortho_scale=16.2; scene.camera=camera
# background with luminous radial gradient, right magenta-blue and left blue-black
bpy.ops.mesh.primitive_plane_add(size=2, location=(0,0,-4)); bg=bpy.context.object; bg.scale=(10,5,1)
m=bpy.data.materials.new('Nebula gradient');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
out=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission');em.inputs[1].default_value=.85
tex=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Generated'],sep.inputs[0])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]); e=ramp.color_ramp.elements[0];e.position=0;e.color=rgba('050815')
for pos,c in [(0.36,'0a122a'),(.67,'152a5e'),(.88,'391357'),(1,'160e32')]: e=ramp.color_ramp.elements.new(pos);e.color=rgba(c)
l.new(sep.outputs['X'],ramp.inputs[0]);l.new(ramp.outputs[0],em.inputs[0]);l.new(em.outputs[0],out.inputs[0]);assigned(bg,m)
def curve(name,pts,mat,thick=.015,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=thick;c.bevel_resolution=2
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts): p.co=(*v,1)
    s.use_cyclic_u=cyclic; o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);assigned(o,mat);return o
# precision circuit grid, vanishing at horizon behind the core
for i in range(16):
    x=0.1+i*.51; curve('Perspective line',[(x,-3.05,-3.7),(4.0+(x-4)*.16,-.68,-3.7)],dim,.009)
for y in [-2.9,-2.55,-2.26,-2.02,-1.82,-1.66,-1.53,-1.42,-1.33,-1.26]:
    curve('Perspective grid',[(0.05,y,-3.69),(7.98,y,-3.69)],dim,.008)
# Frame and engineered edge details
curve('Top edge',[(-7.95,2.99,-3.5),(7.95,2.99,-3.5)],dim,.012)
curve('Bottom edge',[(-7.95,-2.99,-3.5),(7.95,-2.99,-3.5)],dim,.012)
# subtle stars
for i in range(72):
    x=random.uniform(-7.7,7.7); y=random.uniform(-2.85,2.85); z=-3.3
    if x<.1 and random.random()<.85: continue
    r=random.uniform(.008,.025);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r,location=(x,y,z));assigned(bpy.context.object,random.choice([cyan,violet,pink,muted]))
# 3D core: crystalline sphere inside independently rotating metallic and illuminated rings
center=Vector((4.35,.1,0))
def empty(name):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=center;return o
core=empty('Core spin');core.scale=(1.12,)*3
# Faceted metallic core with glowing triangular edge wireframe
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.07,location=center); crystal=bpy.context.object;assigned(crystal,blue);crystal.parent=core;crystal.location=(0,0,0)
# shimmering alternating facets
for mat in [violet,dark,cyan,pink]:crystal.data.materials.append(mat)
for p in crystal.data.polygons:
    k=random.random();p.material_index=1 if k<.13 else 2 if k<.42 else 3 if k<.49 else 4 if k<.51 else 0
wire=crystal.copy();wire.data=crystal.data.copy();bpy.context.collection.objects.link(wire);wire.data.materials.clear();assigned(wire,cyan);mod=wire.modifiers.new('Glowing crystalline edges','WIREFRAME');mod.thickness=.009;wire.scale=(1.006,)*3
# center nucleus inside core's front surface
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.4,location=(4.35,.1,1.05));nuc=bpy.context.object;assigned(nuc,white)
# 3D orbital machinery
def torus(name,rad,minor,mat,angles,root):
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=10,location=center,major_radius=rad,minor_radius=minor)
    o=bpy.context.object;o.name=name;assigned(o,mat);o.parent=root;o.location=(0,0,0);o.rotation_euler=angles
    for p in o.data.polygons:p.use_smooth=True
    return o
roots=[]
for k,(rad,angles,mat) in enumerate([(1.48,(.79,.15,.3),cyan),(1.74,(.45,1.01,-.45),violet),(2.01,(1.15,-.18,-.68),pink)]):
    root=empty('Independent orbit %d'%k);root.scale=(1.13,)*3;roots.append(root)
    torus('Titanium orbit',rad,.075,dark,angles,root)
    torus('Neon energy rail',rad,.022,mat,angles,root)
    torus('Outer hairline',rad+.115,.013,mat,angles,root)
    # integral bright segments and micro nodes
    from mathutils import Euler
    rot=Euler(angles).to_matrix()
    for j in range(9):
        a=j*2*pi/9+k*.7;v=rot@Vector((rad*cos(a),rad*sin(a),0))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.075 if j%3 else .125,location=center+v);o=bpy.context.object;o.parent=root;o.location=v;assigned(o,white if j%3==0 else mat)
    for j in range(4):
        a=j*pi/2+.1+k*.5;pts=[rot@Vector(((rad+.04)*cos(a+t*.022),(rad+.04)*sin(a+t*.022),0)) for t in range(19)]
        o=curve('Active transmission segment',[tuple(v) for v in pts],mat,.045);o.parent=root;o.location=(0,0,0)
# Floating metallic satellites
for i in range(5):
    a=i*2*pi/5+.28;root=roots[i%3];rad=2.16;v=Vector((rad*cos(a),rad*sin(a),.28*math.sin(a*2)))
    bpy.ops.mesh.primitive_cube_add(size=.21,location=center+v);o=bpy.context.object;assigned(o,[cyan,violet,pink,gold,blue][i]);o.parent=root;o.location=v;o.rotation_euler=(.5,.7,a);bev=o.modifiers.new('Precision machined bevel','BEVEL');bev.width=.035;bev.segments=3; o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
# orbit base / pedestal in perspective
root=empty('Projection platform')
for rad,mt,minor in [(1.78,dim,.04),(1.62,cyan,.022),(1.33,violet,.018)]:
    ob=torus('Hologram platform',rad,minor,mt,(1.25,0,0),root);ob.location=(0,-2.04,-.4)
# Typography: beveled extruded metallic lettering, actual 3D bevels
fontpath='/usr/share/fonts/truetype/artifacts/jost/Jost_700Bold.ttf'
font=bpy.data.fonts.load(fontpath) if os.path.exists(fontpath) else bpy.data.fonts.get('Bfont')
def txt(body,x,y,size,mat,z=.6,extrude=.0,bevel=.0,fontobj=font,max_width=None):
    c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='LEFT';c.align_y='CENTER';c.size=size;c.font=fontobj;c.extrude=extrude;c.bevel_depth=bevel;c.bevel_resolution=3
    o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=(x,y,z);assigned(o,mat)
    bpy.context.view_layer.update()
    if max_width and o.dimensions.x>max_width:
        f=max_width/o.dimensions.x;o.scale=(f,f,f)
    return o
# pearlescent gradient metal material for name
name_mat=material('HOLOGRAPHIC TITANIUM','ffffff',.1,.35,1.1); nn=name_mat.node_tree.nodes;ll=name_mat.node_tree.links;pp=nn.get('Principled BSDF')
tc=nn.new('ShaderNodeTexCoord');ss=nn.new('ShaderNodeSeparateXYZ');rr=nn.new('ShaderNodeValToRGB')
rr.color_ramp.elements[0].color=rgba('ffffff');rr.color_ramp.elements[1].color=rgba('ffb4ef')
for pos,col in [(.28,'69edff'),(.57,'bac7ff'),(.78,'9261ff')]:e=rr.color_ramp.elements.new(pos);e.color=rgba(col)
ll.new(tc.outputs['Generated'],ss.inputs[0]);ll.new(ss.outputs['X'],rr.inputs[0]);ll.new(rr.outputs[0],pp.inputs['Base Color']);ll.new(rr.outputs[0],pp.inputs['Emission Color'])
txt('YASH.DEV  /  ENGINEERING',-7.45,2.17,.27,cyan,extrude=.004,bevel=.002)
txt('YASH PATEL',-7.45,1.28,1.59,name_mat,z=.82,extrude=.075,bevel=.012,max_width=8.0)
txt('FULL-STACK  +  AI ENGINEER',-7.43,.15,.48,white,extrude=.012,bevel=.003,max_width=8.1)
txt('General Manager · CodePov Technology',-7.43,-.52,.36,muted,max_width=8.2)
txt('GenAI  /  Microservices  /  Cloud Architecture',-7.43,-1.00,.29,muted,max_width=8)
# Accent beam and metric station
curve('Cyan accent',[(-7.45,.64,.25),(-1.4,.64,.25)],dim,.017)
curve('Accent hot edge',[(-7.45,.64,.27),(-5.85,.64,.27)],cyan,.021)
def plate(x,y,w,h,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x+w/2,y,0));o=bpy.context.object;o.scale=(w,h,.13);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assigned(o,mat);mod=o.modifiers.new('Beveled alloy','BEVEL');mod.width=.055;mod.segments=4;o.modifiers.new('Smooth normals','WEIGHTED_NORMAL')
plate(-7.46,-1.95,3.12,.68,dark);plate(-4.13,-1.95,3.55,.68,dark)
curve('Metric left',[(-7.41,-2.24,.16),(-4.4,-2.24,.16)],cyan,.017)
curve('Metric right',[(-4.08,-2.24,.16),(-.63,-2.24,.16)],violet,.017)
txt('4+ YEARS EXPERIENCE',-7.30,-1.95,.29,cyan,z=.25,max_width=2.82)
txt('GUJARAT, INDIA',-3.95,-1.95,.29,white,z=.25,max_width=3.16)
# right labels placed clear of orbit

# Lighting
def light(name,loc,energy,col,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.color=rgba(col)[:3];o.data.shape='DISK';o.data.size=size;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
light('CYAN KEY',(1,4,7),1100,'78dfff',5)
light('MAGENTA RIM',(8,-2,4),1000,'fa55ff',4)
light('WHITE SOFTBOX',(-5,4,8),1300,'ffffff',6)
# glare compositor
scene.use_nodes=True;n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear()
r=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=2.2;g.size=7;o=n.new('CompositorNodeComposite');l.new(r.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],o.inputs['Image'])
# seamless 24-frame loop, distinct orbital speeds
for i in range(1,25):
    t=(i-1)*2*pi/24
    core.rotation_euler=(.22*sin(t),.43*cos(t),t);core.keyframe_insert(data_path='rotation_euler',frame=i)
    for j,root in enumerate(roots):
        root.rotation_euler=(.16*sin(t+j),.16*cos(t+j),(1 if j%2==0 else -1)*t);root.keyframe_insert(data_path='rotation_euler',frame=i)
    nuc.scale=(1+.09*sin(t),)*3;nuc.keyframe_insert(data_path='scale',frame=i)
scene.frame_set(1)
out=os.environ.get('BANNER_OUTPUT','/tmp/yash3dframes');os.makedirs(out,exist_ok=True)
scene.render.filepath=out+'/frame_'
if os.environ.get('BANNER_PREVIEW')=='1':
    scene.render.filepath=out+'/preview.png';bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
