# Run Blender 4.3 in background after MESH=/tmp/56c.json python make.py
import bpy as b,json,math
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=16
s.cycles.use_denoising=False
s.render.resolution_percentage=100
s.render.resolution_x=1500
s.render.resolution_y=1200
s.world=b.data.worlds.new('studio')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.065,.078,.093,1)
s.view_settings.view_transform='AgX'
materials={}
for name,rgb in dict(graphite='333b44',black='161e20',alloy='c6b599',steel='9da5a2',wood='813e1c',green='0d463e',red='dc1408',ivory='eedfc6',glass='aecde1',amber='ad8362',fire='ff6120',ink='191f20',light='ffdda1').items():
    m=b.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;p=nodes['Principled BSDF']
    col=[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=.38
    if name in ['steel','graphite','alloy']:p.inputs['Metallic'].default_value=.65
    if name=='wood':
        tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4
        coords=nodes.new('ShaderNodeTexCoord');vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,1,17)
        ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.052,.012,.004,1);ramp.color_ramp.elements[1].color=(.34,.128,.038,1)
        for a,z in [(coords.outputs['Generated'],vec.inputs[0]),(vec.outputs[0],tex.inputs[0]),(tex.outputs[0],ramp.inputs[0]),(ramp.outputs[0],p.inputs[0])]:m.node_tree.links.new(a,z)
    materials[name]=m
def text(t,x,y,z,sz,mat='ink',front=False):
    b.ops.object.text_add(location=(x,y,z))
    o=b.context.object;o.data.body=t;o.data.size=sz;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.materials.append(materials[mat])
    if front:o.rotation_euler[0]=math.pi/2
def light(x,y,z,w):
    b.ops.object.light_add(type='AREA',location=(x,y,z))
    o=b.context.object;o.data.energy=w;o.data.shape='DISK';o.data.size=320
    o.rotation_euler=(Vector((138,60,40))-o.location).to_track_quat('-Z','Y').to_euler()
light(-120,-140,460,1700000);light(360,250,350,1700000)
b.ops.object.camera_add()
s.camera=cam=b.context.object;cam.data.type='ORTHO';cam.data.clip_end=3000
data=json.load(open('/tmp/56c.json'))
# Also run MESH=/tmp/pod6.json python fit.py
data=[a for a in data if a[0] not in ['06','04','Display'] and not a[0].startswith(('V','Boss'))]
data+=json.load(open('/tmp/pod6.json'))
for key in ('glass','amber'):
    m=materials[key];nodes=m.node_tree.nodes
    p=nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.14
    mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.085 if key=='glass' else .17
    link=m.node_tree.links.new
    link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    link(p.outputs[0],mix.inputs[2]);link(mix.outputs[0],nodes['Material Output'].inputs[0])
p=materials['fire'].node_tree.nodes['Principled BSDF']
p.inputs['Emission Color'].default_value=(1,.155,.012,1)
p.inputs['Emission Strength'].default_value=6
for name,v,f,m,_ in data:
    mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
    o=b.data.objects.new(name,mesh);s.collection.objects.link(o);mesh.materials.append(materials[m])
for x,t in [(65,'J U M P'),(138,'M U T E'),(211,'L E V E L')]:text(t,x,9,54.05,3.7)
text('WL  060',28,25,54.05,5);text('N o.  0001',249,25,54.05,3.6)
text('W O R L D L I N E      /      L A B O R A T O R Y     +     0 6 0',138,-.02,26,4,'light',True)
def cylinder(x,y,z,r,h,m):
    b.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=(x,y,z))
    b.context.object.data.materials.append(materials[m])
for i,digit in enumerate('1.048596'):
    x=40+28*i
    cylinder(x,82,90,9.8,8,'black')
    for z in (101,132):cylinder(x,82,z,8,1.4,'steel')
    for a in (-1,1):cylinder(x+a*7,82,111,.42,42,'steel')
    text(digit,x+(4 if i==1 else 0),78,116,28,'fire',True)
    o=b.context.object;o.scale.x=.82;o.data.extrude=.18
    text('V0'+str(i+1),x,53.96,70,3.2,'light',True)
center=Vector((138,60,71))
cam.location=center+Vector((148,-700,235))
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=352
s.render.resolution_y=960
s.render.filepath=__import__('os').getcwd()+'/preview.png'
b.ops.render.render(write_still=True)
