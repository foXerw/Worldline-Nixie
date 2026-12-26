"""WL060 supplier interface control model, millimetres. CadQuery 2.7."""
from pathlib import Path
import cadquery as cq
import os,itertools,json
os.chdir(Path(__file__).parent)
def box(x,y,z,w,d,h,r=0):
    a=cq.Workplane().box(w,d,h,centered=False)
    if r:a=a.edges('|Z').fillet(r)
    return a.val().translate((x,y,z))
def cyl(x,y,z,d,h):
    return cq.Solid.makeCylinder(d/2,h,(x,y,z))
def save(s,file):
    cq.exporters.export(s,file+'.step')
    a=cq.importers.importStep(file+'.step').val()
    assert a.isValid() and abs(a.Volume()-s.Volume())<.01
mount=[(x,y) for x in (25,251) for y in (61,103)]
# Replace 04 with a dimensionally identical, four-hole load spreader.
old=cq.importers.importStep('../v56/first/parts/04_lid.step').val().translate((0,48.5,52))
base=cq.importers.importStep('../v56/first/reference/assembly.step').val()
fixed=[a for a in base.Solids() if not (abs(a.Volume()-old.Volume())<.001 and a.intersect(old).Volume()>old.Volume()-.01)]
assert len(fixed)==len(base.Solids())-1
plate=old.cut(*[cyl(x,y,51,3.6,4) for x,y in mount])
save(plate.translate((0,-48.5,-52)),'04D')
pod=box(18,54,54,240,56,32,4).cut(*[cyl(x,y,53,3,7) for x,y in mount])
guard=box(24,59,86,228,46,70,6).cut(box(27,62,85,222,40,68,3))
save(pod.translate((-18,-54,-54)),'OEM_envelope')
save(guard.translate((-24,-59,-86)),'guard_envelope')
parts=[('bridge',plate,'alloy'),('OEM',pod,'green'),('guard',guard,'glass')]
for i,(x,y) in enumerate(mount):
    parts.append((f'screw{i}',cyl(x,y,52,3,6).fuse(cyl(x,y,49,6,3)),'steel'))
for i in range(8):
    tube=cq.Workplane().circle(9.5).extrude(60.5).edges('>Z').fillet(8).val().translate((40+28*i,82,86))
    parts.append(('V'+str(i+1),tube,'amber'))
for (n,a,_),(m,b,_) in itertools.combinations(parts,2):
    if not a.BoundingBox().wrapped.IsOut(b.BoundingBox().wrapped):
        assert a.intersect(b).Volume()<1e-5,(n,m)
for n,a,_ in parts:
    for b in fixed:
        if not a.BoundingBox().wrapped.IsOut(b.BoundingBox().wrapped):
            assert a.intersect(b).Volume()<1e-5,n
# M3 driver access below new lid during bench assembly
for x,y in mount:
    assert plate.intersect(cyl(x,y,40,3,15)).Volume()<1e-6
for g in [box(129,106,17,18,35,12),box(50,110,63,22,32,14),box(193,110,63,22,32,14)]:
    for a in fixed+[p[1] for p in parts]:
        assert g.intersect(a).Volume()<1e-5
ass=cq.Assembly(name='WL060')
ass.add(cq.Compound.makeCompound(fixed),name='WL056C',color=cq.Color(.19,.2,.2))
colors={'glass':(.75,.88,1,.20),'green':(.04,.24,.18),'amber':(1,.48,.12,.7),'alloy':(.45,.43,.4),'steel':(.6,.6,.6)}
for name,s,c in parts:ass.add(s,name=name,color=cq.Color(*colors[c]))
ass.export('WL060_fit.step')
read=cq.importers.importStep('WL060_fit.step').val()
assert read.isValid() and len(read.Solids())==len(fixed)+len(parts)
print('V6 fit OK',len(read.Solids()),'solids; nominal Ø19 spacing 9, top clearance 6.5 mm')
if os.getenv('MESH'):
    mesh=[]
    for name,s,c in parts:
        v,f=s.tessellate(.05,.15)
        mesh.append((name,[p.toTuple() for p in v],f,c,(0,0,0)))
    Path(os.environ['MESH']).write_text(json.dumps(mesh))
