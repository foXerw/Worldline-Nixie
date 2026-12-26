"""Millimetres. Mechanical study only. CAD Y increases towards the rear."""
import cadquery as cq
from math import dist
model=cq.Assembly(name='WL05')
def box(x,y,z,w,d,h):
    return cq.Workplane('XY',origin=(x,y,z)).box(w,d,h,centered=False)
def cyl(x,y,z,r,h):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(h)
def add(obj,name,*color):
    model.add(obj,name=name,color=cq.Color(*color))
base=box(-78,-18,0,320,380,5)
cover=box(-78,-18,5,320,380,156).cut(box(-74,-14,4,312,372,153))
board=box(0,0,15,164,100,1.6)
deck=box(50,12,42,60,50,1.6)
for x in (5,159):
    for y in (5,95):
        base=base.union(cyl(x,y,5,4,10)).cut(cyl(x,y,4,1.35,12))
        board=board.cut(cyl(x,y,14,1.6,5))
for x in (55,105):
    for y in (17,57):
        board=board.cut(cyl(x,y,14,1.6,5))
        deck=deck.cut(cyl(x,y,41,1.6,5))
        add(cyl(x,y,16.6,3,25.4).cut(cyl(x,y,16,1.6,27)),f'post{x}_{y}',.8,.8,.8)
for x in (-68,232):
    for y in (-8,352):
        cover=cover.union(cyl(x,y,5,6.5,14)).cut(cyl(x,y,4,1.35,12))
        base=base.cut(cyl(x,y,-1,1.7,7))
# 50 mm lead on both front guides, rear stops do not constrain lateral motion.
for x in (-68,232):
    for y in (11,286):
        base=base.union(cyl(x,y,5,5,80))
        sleeve=cyl(x,y,85,5,72)
        if y==11:
            base=base.union(cyl(x,y,85,3,50))
            bore=cyl(x,y,84,3.25,55)
            if x>0:
                bore=cq.Workplane('XY',origin=(x,y,84)).slot2D(7.5,6.5).extrude(55)
            sleeve=sleeve.cut(bore)
        cover=cover.union(sleeve)
# Top-view board origin is (1,154). y increases toward front on KiCad.
rear=box(1,106,15,162,48,1.6)
bridge=box(1,106,44,162,48,3)
sense=box(54,110,56,64,40,1.6)
for x in (6,158):
    for y in (111,149):
        base=base.union(cyl(x,y,5,3.5,10)).cut(cyl(x,y,4,1.35,12))
        rear=rear.cut(cyl(x,y,14,1.6,4))
        bridge=bridge.cut(cyl(x,y,43,1.6,5))
        add(cyl(x,y,16.6,3,27.4).cut(cyl(x,y,16,1.6,29)),f'spacer{x}_{y}',.7,.7,.7)
for x in (58,114):
    for y in (114,146):
        bridge=bridge.union(cyl(x,y,47,3,9)).cut(cyl(x,y,46,1.35,12))
        sense=sense.cut(cyl(x,y,55,1.6,4))
for x in (23,133):
    bridge=bridge.cut(box(x,119,43,14,20,5))
ps1=box(16,116.4,16.6,25.4,25.4,9.9)
ps2=box(110,109.67,16.6,35.56,28.19,12.7)
add(rear,'rear',.12,.23,.24)
add(ps1,'SKM15',.4,.43,.46)
add(ps2,'C03',.24,.26,.3)
add(bridge,'bridge',.2,.22,.25)
add(sense,'sense',.06,.33,.25)
cq.exporters.export(bridge,'bridge.step')
# D4SL-N4NFA-D horizontal, front slot facing +Z. Brackets in separate lock bays.
volumes=[board,deck,bridge,ps1,ps2,rear,sense]
def reserve(name,obj,color):
    for v in volumes+[cover]:
        assert obj.val().intersect(v.val()).Volume()<1e-5,name
    volumes.append(obj)
    add(obj,name,*color)
for side,x in enumerate((-43,207)):
    bracket=box(x-23,29,5,46,80,46)
    body=box(x-19.5,0,51,39,179.9,39)
    for dx in (-11,11):
        bore=cyl(x+dx,42.9,46,2.15,46)
        body=body.cut(bore)
        bracket=bracket.cut(bore)
    body=body.cut(box(x-12,9.4,60,24,4,31))
    # 29 mm key tongue, 1.5 mm nominal shoulder gap. No teeth modeled.
    key=box(x-17.5,10.4,91.5,35,2,28).union(box(x-11.35,10.4,62.5,22.7,2,29))
    clamp=box(x-19,12.4,94,38,12,63)
    for dx in (-7.5,7.5):
        cutter=cq.Workplane('XZ',origin=(x+dx,26,113)).circle(2.15).extrude(18)
        key=key.cut(cutter)
        clamp=clamp.cut(cutter)
    cover=cover.union(clamp)
    reserve('mount'+str(side),bracket,(.31,.37,.41))
    reserve('D4SL'+str(side),body,(.72,.18,.09))
    reserve('NK1'+str(side),key,(.67,.72,.76))
    reserve('cable'+str(side),box(x-15,180,51,30,58,34),(.5,.5,.5,.35))
    if not side:
        cq.exporters.export(bracket,'lock-mount.step')
for i,x in enumerate([-15,176]):
    base=base.union(box(x,-5,5,3,180,113))
base=base.union(box(-16,240,5,245,4,135))
# DIN mounting plane at Y=345. Electrical containment not represented.
base=base.union(box(-55,345,5,275,4,142))
reserve('G9SP_N20S',box(-48,260,24,130,85,110),(.78,.72,.42))
reserve('DDR30G12',box(93,290.5,34,35,54.5,90),(.48,.55,.62))
reserve('relay_sockets',box(137,263,22,74,82,115),(.48,.51,.55))
for tag,x,y,w,h,z in [('Q',-8,161,88,72,20),('DA',89,164,76,66,20),('DB',89,164,76,66,60)]:
    card=box(x,y,z,w,h,1.6)
    for dx in (4,w-4):
        for dy in (4,h-4):
            px,py=x+dx,y+dy
            card=card.cut(cyl(px,py,z-1,1.6,4))
            if tag!='DB':
                base=base.union(cyl(px,py,5,3.5,15)).cut(cyl(px,py,10,1.35,11))
            else:
                standoff=cyl(px,py,21.6,3,38.4).cut(cyl(px,py,21,1.6,40))
                reserve(f'spacer{px}_{py}',standoff,(.72,.72,.72))
    reserve(tag+'_zone',card,(.09,.5,.32))
for n,key in enumerate([volumes[9],volumes[13]]):
    # Full vertical extraction, with no representation of the locking pawl.
    assert key.val().BoundingBox().zmin==62.5
    for lift in (0,1,5,15,27.5,30,50,65):
        assert key.translate((0,0,lift)).val().intersect(volumes[8+4*n].val()).Volume()<1e-6
for a,b in [(bridge,ps1),(bridge,ps2),(bridge,sense),(bridge,cover),(rear,base),(rear,board),(rear,cover)]:
    assert a.val().intersect(b.val()).Volume()<1e-7
for obj in volumes: assert obj.val().intersect(base.val()).Volume()<1e-5
add(base,'base',.14,.15,.19)
add(board,'main',.06,.33,.25)
add(deck,'display',.08,.38,.29)
add(cyl(89,35,43.6,9.5,60.5),'tube_envelope',.98,.61,.23,.65)
add(cover,'guard',.69,.82,.96,.23)
assert 157-43.6-60.5>10
for s,n in [(base,'base'),(cover,'guard')]:
    assert len(s.solids().vals())==1 and s.val().isValid()
    cq.exporters.export(s,n+'.step')
for a,b in [(cover,board),(cover,base),(board,base),(cover,deck)]:
    assert a.val().intersect(b.val()).Volume()<1e-6
model.save('WL-05-H.step')
