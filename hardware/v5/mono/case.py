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
# Rear module carrier is an envelope, not a drill template.
for x in (6,158):
    for y in (111,149):
        base=base.union(cyl(x,y,5,3.5,10))
add(box(1,106,15,162,48,1.6),'carrier',.12,.23,.24)
add(box(16,116,16.6,25.4,25.4,9.9),'SKM15_size_only',.4,.43,.46)
add(box(110,115,16.6,35.56,28.19,12.7),'C03_size_only',.24,.26,.3)
add(box(59,111,16.6,40,38,20),'control_reserve',.8,.45,.2)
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
model.save('WL-05-M.step')
