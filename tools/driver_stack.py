"""CadQuery 2.7, mm. Unpowered dimensional study only. Origin at lower board centre."""
from pathlib import Path
import csv
import itertools
import cadquery as cq

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'hardware/driver'
case=cq.Assembly(name='WL-001-P0-NO-POWER')
with (DIR/'interface.csv').open() as f:
    pads={r['ref']:(float(r['x_mm'])-118,50-float(r['y_from_rear_mm']),
                    float(r['drill_mm'])) for r in csv.DictReader(f)}

def box(w,d,z,h,x=0,y=0):
    return cq.Workplane('XY',origin=(x,y,z)).box(w,d,h,centered=(True,True,False))

def post(x,y,z,r,h):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(h)

def add(s,name,color):
    case.add(s,name=name,color=cq.Color(*color))

# 260 x 124, base ends at 76, inner top at 142.
base=box(260,124,0,76).edges('|Z').fillet(7).cut(box(252,116,4,74).edges('|Z').fillet(3))
cap=box(260,124,76,70).edges('|Z').fillet(7).cut(box(252,116,75,67).edges('|Z').fillet(3))
add(base,'Tray-envelope',(.09,.14,.19))
add(cap,'Hood-envelope',(.68,.88,.94,.18))
lower=box(236,100,42,1.6).edges('|Z').fillet(3)
for drill in (1.05,3.2):
    pts=[(x,y) for x,y,d in pads.values() if d==drill]
    lower=lower.faces('>Z').workplane(centerOption='CenterOfBoundBox').pushPoints(pts).hole(drill)
add(lower,'Driver-P0',(.08,.32,.27))
# Preserve the original KiCad STEP coordinate system, including its actual lead protrusion.
upper=cq.importers.importStep(str(ROOT/'docs/WL-001-D.step')).translate((-148,105,67.6))
solids=upper.solids().vals()
board=max(solids,key=lambda s:s.Volume())
glass=[s for s in solids if s.BoundingBox().zlen>50]
assert len(glass)==8
add(board,'Carrier',(.07,.24,.21))
for i,g in enumerate(sorted(glass,key=lambda s:s.Center().x),1):
    add(g,f'Glass-{i}',(.72,.87,.94,.3))
inside=[s for s in solids if s is not board and s not in glass]
add(cq.Compound.makeCompound(inside),'Tube-internals',(.58,.44,.26))
legs=[]
links=[]
for key,(x,y,d) in pads.items():
    if key.startswith('H'):
        for z,h in [(4,38),(43.6,24)]:
            leg=post(x,y,z,3,h).cut(post(x,y,z-1,1.6,h+2))
            legs.append(leg.val())
    else:
        links.append(post(x,y,43.6,.45,24).val())
add(cq.Compound.makeCompound(legs),'Insulating-post-reserves',(.8,.82,.79))
add(cq.Compound.makeCompound(links),'Contact-axes-only',(.82,.55,.17))
reserves=[]
def reserve(name,w,d,z,h,x,y,c):
    block=box(w,d,z,h,x,y)
    add(block,name,c)
    reserves.append((name,block.val()))

for i in range(1,9):
    x=28*(i-4.5)
    reserve(f'A{i}',21,16,43.6,15,x,36,(.95,.51,.16))
for i in range(1,10):
    reserve(f'U{i}',22,15,43.6,10,25*(i-5),-37,(.31,.56,.78))
for r in csv.DictReader((DIR/'interface.csv').open()):
    if not r['function'].startswith('Q'):
        continue
    x,y,_=pads[r['ref']]
    sign=1 if int(r['ref'].split('.')[1])<=6 else -1
    reserve(r['function'].split('.')[0],7.4,4.6,43.6,10,x+7.13*sign,y,(.51,.36,.65))
# Space budget only, no implicit electrical barrier or module choice.
for i,(x,w) in enumerate([(-88,34),(-48,34),(3,56),(53,32),(91,32)],1):
    reserve(f'X{i}',w,68,10,24,x,0,(.38,.45,.52))
assert len(reserves)==93 and len(links)==79
def overlaps(a,b):
    return all(min(getattr(a,k+'max'),getattr(b,k+'max')) >
               max(getattr(a,k+'min'),getattr(b,k+'min'))+1e-4 for k in 'xyz')
objects=reserves+[(str(i),s) for i,s in enumerate(legs+links)]
bounds=[(key,s.BoundingBox()) for key,s in objects]
for (key,b),(other,c) in itertools.combinations(bounds,2):
    assert not overlaps(b,c),(key,other)
for key,b in bounds:
    assert b.xmin>=-126.001 and b.xmax<=126.001 and b.ymin>=-58.001 and b.ymax<=58.001
    assert b.zmin>=3.999 and b.zmax<=67.601
upper_bb=upper.val().BoundingBox()
assert all(b.zmax<upper_bb.zmin for key,b in bounds[:len(reserves)])
assert all(abs(g.Center().x-28*(i-3.5))<.01 for i,g in enumerate(sorted(glass,key=lambda s:s.Center().x)))
assert abs(142-upper_bb.zmax-12.305)<.01
assert abs(upper_bb.zmin-53.6-12.995)<.01
assert lower.val().isValid() and base.val().isValid() and cap.val().isValid()
print(f'Nominal roof gap {142-upper_bb.zmax:.3f} mm; lead to Q envelope {upper_bb.zmin-53.6:.3f} mm')
case.export(str(DIR/'stack.step'))
