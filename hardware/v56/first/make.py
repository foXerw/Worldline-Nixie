"""CadQuery 2.7. Units mm. Work origin lower left at front of base."""
import cadquery as q
from pathlib import Path
import json, itertools, os
os.chdir(Path(__file__).parent)
for d in ['parts','reference']:Path(d).mkdir(exist_ok=True)
def box(x,y,z,w,d,h,r=0):
    s=q.Workplane().box(w,d,h,centered=False)
    if r:s=s.edges('|Z').fillet(r)
    return s.val().translate((x,y,z))
def rod(x,y,z,d,h):
    return q.Solid.makeCylinder(d/2,h,(x,y,z))
def holes(s,xy,d=3.8):
    return s.cut(*[rod(x,y,-1,d,60) for x,y in xy])
def pair(a,b,ys):return [(x,y) for y in ys for x in (a,b)]
front=pair(5,271,[6,41])+[(138,5)]
rear=pair(5,271,[56,114])+[(95,115),(181,115)]
posts=pair(102,174,[71,103])
display=pair(25,251,[61,103])
tubes=[(40+28*i,82) for i in range(8)]
controls=[(65,26,16.1),(138,26,6.35),(211,26,7.2)]
base=holes(holes(box(0,0,0,276,120,2),front+rear),posts,3.4)
usb=q.Workplane('XZ').box(28,20,18).edges('|Y').fillet(4).val().translate((138,115,23))
frame=holes(box(0,0,2,276,120,50).cut(box(10,10,1,256,100,52,7),usb),front+rear)
panel=holes(box(0,0,52,276,48,2),front)
for x,y,d in controls:panel=holes(panel,[(x,y)],d)
panel=holes(panel,[(131.9,26)],2.39)
lid=holes(box(0,48.5,52,276,71.5,2),rear)
jig=holes(holes(lid,display,3.5),tubes,23)
walnut=box(-6.3,0,2,6,120,50,1.5)
pieces={'01_base':base,'02_ring':frame,'03C_controls':panel,'04_lid':lid,'05_cheek_x2':walnut,'06_dryfit':jig}
for name,s in pieces.items():
    file=('reference/' if name.startswith('06') else 'parts/')+name+'.step'
    q.exporters.export(s.translate(-s.BoundingBox().center+q.Vector(s.BoundingBox().xlen/2,s.BoundingBox().ylen/2,s.BoundingBox().zlen/2)),file)
    back=q.importers.importStep(file).val()
    assert back.isValid() and len(back.Solids())==1 and abs(back.Volume()-s.Volume())<0.01
# Optional same-thickness fit coupon, separate from the production order.
coupon=box(0,0,0,110,36,2)
for x,d in [(18,16.1),(48.9,2.39),(55,6.35),(92,7.2)]:
    coupon=holes(coupon,[(x,18)],d)
q.exporters.export(coupon,'reference/coupon.step')
assert q.importers.importStep('reference/coupon.step').val().isValid()
items=[]
def add(name,s,mat,dz=0,dx=0):
    items.append((name,s,mat,dx,dz))
add('01',base,'graphite',-46)
add('02',frame,'black',18)
add('03',panel,'alloy',86)
add('04',lid,'green',86)
add('05L',walnut,'wood',18,-32)
add('05R',walnut.translate((282.6,0,0)),'wood',18,32)
pcb=holes(box(98,67,10,80,40,1.6),posts,3.2)
add('PCB',pcb,'green',-20)
for i,(x,y) in enumerate(posts):add('Spacer'+str(i),rod(x,y,2,6,8).cut(rod(x,y,1,3,10)),'ivory',-34)
add('XIAO_envelope',box(129.11,84.4025,11.6,17.78,20.955,15),'black',-12)
for i,x in enumerate([105,163]):add('XH'+str(i),box(x,85,11.6,9,17,18),'ivory',-12)
add('BZ1',rod(219,73,2,14,11),'black',-40)
add('Antenna',box(32,70,2,44,12,2),'graphite',-40)
# Nominal hardware envelopes. Contacts, nuts, tabs and wiring are schematic.
add('SW1',rod(65,26,35,16,19).fuse(rod(65,26,54,18,1.5)),'steel',110)
add('SW1_nut',rod(65,26,49,22.2,3).cut(rod(65,26,48,16,5)),'steel',52)
add('SW2',box(134.57,19.65,37,6.86,12.7,15),'black',52)
add('Bushing',rod(138,26,52,6.35,8.89),'steel',110)
add('LockTab',rod(131.9,26,52,2.2,1),'steel',52)
add('Lever',rod(138,26,60.89,3,10.5),'steel',110)
add('ENC1',box(204,18.5,41,14,15,11),'black',52)
add('M7',rod(211,26,52,7,7),'steel',110)
shaft=rod(211,26,59,6,13).cut(box(212.5,22,62,3,8,12))
add('D6_shaft',shaft,'steel',110)
# D=14.5 bore, G=4.5 counterbore. Bottom 5.5 above finished face.
dial=rod(211,26,59.5,15.5,16.5).cut(rod(211,26,59,11,5),rod(211,26,58,6,16))
add('Dial',dial,'graphite',138)
for i,(x,y) in enumerate(front+rear):
    add('Bolt'+str(i),rod(x,y,-6,3,60).fuse(rod(x,y,54,5.6,2)),'steel',126)
    add('Washer'+str(i),rod(x,y,-.5,7,.5).cut(rod(x,y,-1,3.4,2)),'steel',-53)
    add('Hex'+str(i),q.Workplane().polygon(6,6.35).extrude(2.4).val().translate((x,y,-2.9)).cut(rod(x,y,-3,3,4)),'steel',-61)
for i,(x,y) in enumerate(pair(19,257,[18,102])):add('Foot'+str(i),rod(x,y,-10,16,10),'black',-68)
colors=dict(graphite='40454a',black='222826',alloy='c8bca6',steel='b7bab9',wood='884523',green='184c42',red='bf2a18',ivory='f1dfbe',glass='f4b778')
def check(group):
    for (n,a,*_),(m,b,*_) in itertools.combinations(group,2):
        if not a.BoundingBox().wrapped.IsOut(b.BoundingBox().wrapped):
            assert a.intersect(b).Volume()<.0001,(n,m)
def shift(name,dx,dz):
    # Pull the low voltage tray forward for visibility in the service view.
    return (dx,-112 if name in ['PCB','BZ1','Antenna','XIAO_envelope','XH0','XH1'] or name.startswith('Spacer') else 0,dz)
def save(group,file,explode=False):
    ass=q.Assembly(name='WL056')
    for name,s,mat,dx,dz in group:
        color=q.Color(*[int(colors[mat][j:j+2],16)/255 for j in [0,2,4]])
        ass.add(s.translate(shift(name,dx,dz)) if explode else s,name='p'+name,color=color)
    ass.export('reference/'+file+'.step')
    read=q.importers.importStep('reference/'+file+'.step').val()
    assert read.isValid() and len(read.Solids())==len(group)
check(items)
save(items,'assembly')
save(items,'exploded',True)
current=items.copy()
future=[t for t in items if t[0]!='04']
items=[]
add('06',jig,'green',86)
add('Display',holes(box(20,56,43.4,236,52,1.6),display,3.2),'green',60)
for i,(x,y) in enumerate(display):add('Boss'+str(i),rod(x,y,45,6,7).cut(rod(x,y,44,3,9)),'ivory',75)
for i,(x,y) in enumerate(tubes):
    add('V'+str(i+1),q.Workplane().circle(9.5).extrude(60.5).edges('>Z').fillet(8).val().translate((x,y,45)),'glass',140)
future+=items
check(future)
save(future,'dryfit')
plug=box(129,107,17,18,34,12)
for name,s,*_ in future:assert plug.intersect(s).Volume()<.0001,name
print('6 part round trips, 3 assemblies, no solid overlap, USB gauge clear')
if os.getenv('MESH'):
    mesh=[]
    for name,s,mat,dx,dz in future+[current[3]]:
        v,f=s.tessellate(.05,.15)
        mesh.append((name,[p.toTuple() for p in v],f,mat,shift(name,dx,dz)))
    Path(os.environ['MESH']).write_text(json.dumps(mesh))
