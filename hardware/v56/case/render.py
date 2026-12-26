# Run Blender 4.3 in background after MESH=/tmp/56b.json python make.py
import bpy as b,json,math
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.render.resolution_percentage=100
s.render.resolution_x=1500
s.render.resolution_y=1200
s.world=b.data.worlds.new('studio')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.7,.72,.76,1)
s.view_settings.view_transform='AgX'
materials={}
for name,rgb in dict(graphite='333b44',black='161e20',alloy='c6b599',steel='9da5a2',wood='813e1c',green='0d463e',red='dc1408',ivory='eedfc6',glass='ed9e52',ink='191f20',light='ffdda1').items():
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
light(-120,-140,460,4000000);light(360,250,350,2700000)
b.ops.object.camera_add()
s.camera=cam=b.context.object;cam.data.type='ORTHO';cam.data.clip_end=3000
data=json.load(open('/tmp/56b.json'))
for expanded in [True,False]:
    for o in list(s.objects):
        if o.type in ['MESH','FONT']:b.data.objects.remove(o,do_unlink=True)
    for name,v,f,m,offset in data:
        if expanded and (name in ['06','Display'] or name.startswith(('Boss','V'))):continue
        if not expanded and name=='04':continue
        mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
        o=b.data.objects.new(name,mesh);s.collection.objects.link(o);mesh.materials.append(materials[m])
        if expanded:o.location=offset
        if name.startswith('V'):
            p=materials[m].node_tree.nodes['Principled BSDF']
            p.inputs['Transmission Weight'].default_value=.65;p.inputs['Roughness'].default_value=.2
    dz=86 if expanded else 0
    for x,t in [(65,'J U M P'),(138,'M U T E'),(211,'L E V E L')]:text(t,x,9,54.05+dz,3.7)
    text('WL  056',29,25,54.05+dz,5)
    text('N o.  0001',249,25,54.05+dz,3.6)
    for i in range(0 if expanded else 8):text('V0'+str(i+1),40+28*i,64,54.05+dz,3,'light')
    text('W O R L D L I N E      /      L A B O R A T O R Y     +     0 5 6',138,-.02,26+(18 if expanded else 0),4,'light',True)
    center=Vector((138,23 if expanded else 60,49 if expanded else 47))
    cam.location=center+Vector((230,-600,470 if expanded else 310))
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=465 if expanded else 350
    s.render.resolution_y=1440 if expanded else 940
    s.render.filepath=__import__('os').getcwd()+'/'+('exploded.png' if expanded else 'concept.png')
    b.ops.render.render(write_still=True)
