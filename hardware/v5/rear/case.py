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
base=box(-10,-10,0,184,172,5)
cover=box(-10,-10,5,184,172,114).cut(box(-7,-7,4,178,166,112))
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
for x in (-4,168):
    for y in (-4,154):
        cover=cover.union(cyl(x,y,5,5,14)).cut(cyl(x,y,4,1.35,12))
        base=base.cut(cyl(x,y,-1,1.7,7))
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
# Two independent switch keep-outs. Real hardware dimensions still required.
for i,x in enumerate([7,135]):
    block=box(x,10,22,22,14,22)
    tongue=box(x+8,14,45,6,6,71)
    for obj in (deck,bridge,cover):
        assert block.val().intersect(obj.val()).Volume()<1e-7
        assert tongue.val().intersect(obj.val()).Volume()<1e-7
    add(block,'switch_space'+str(i),.96,.5,.12)
    add(tongue,'actuator_space'+str(i),.64,.74,.77,.5)
for a,b in [(bridge,ps1),(bridge,ps2),(bridge,sense),(bridge,cover),(rear,base),(rear,board),(rear,cover)]:
    assert a.val().intersect(b.val()).Volume()<1e-7
add(base,'base',.14,.15,.19)
add(board,'main',.06,.33,.25)
add(deck,'display',.08,.38,.29)
add(cyl(89,35,43.6,9.5,60.5),'tube_envelope',.98,.61,.23,.65)
add(cover,'guard',.69,.82,.96,.23)
assert 116-43.6-60.5>10
for s,n in [(base,'base'),(cover,'guard')]:
    assert len(s.solids().vals())==1 and s.val().isValid()
    cq.exporters.export(s,n+'.step')
for a,b in [(cover,board),(cover,base),(board,base),(cover,deck)]:
    assert a.val().intersect(b.val()).Volume()<1e-6
model.save('WL-05-R.step')
