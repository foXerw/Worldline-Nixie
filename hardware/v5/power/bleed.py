"""KiCad 9, Debian libraries. Run from hardware/v5/power."""
import pcbnew as k
from pathlib import Path
b=k.BOARD()
def xy(x,y): return k.VECTOR2I_MM(x+100,y+60)
def part(ref,lib,name,x,y,val='',hide=False):
    path=Path('../display') if lib=='WL' else Path('/usr/share/kicad/footprints')
    f=k.FootprintLoad(str((path/(lib+'.pretty')).resolve()),name)
    f.SetReference(ref)
    f.SetValue(val or name)
    f.SetPosition(xy(x,y))
    f.Reference().SetVisible(not hide)
    b.Add(f)
    return f
def label(s,x,y):
    t=k.PCB_TEXT(b)
    t.SetLayer(k.F_SilkS)
    t.SetPosition(xy(x,y))
    t.SetText(s)
    t.SetTextSize(k.VECTOR2I_MM(1,1))
    t.SetTextThickness(k.FromMM(.16))
    b.Add(t)
def connect(name,a,z,*via):
    n=b.FindNet(name) or k.NETINFO_ITEM(b,name)
    if not b.FindNet(name): b.Add(n)
    a.SetNet(n)
    z.SetNet(n)
    p=a.GetPosition()
    for q in [xy(*v) for v in via]+[z.GetPosition()]:
        t=k.PCB_TRACK(b)
        t.SetStart(p)
        t.SetEnd(q)
        t.SetNet(n)
        t.SetLayer(k.F_Cu)
        t.SetWidth(k.FromMM(1.0))
        b.Add(t)
        p=q
edge=[(0,0),(60,0),(60,40),(0,40),(0,0)]
for p,q in zip(edge,edge[1:]):
    t=k.PCB_SHAPE(b)
    t.SetShape(k.SHAPE_T_SEGMENT)
    t.SetStart(xy(*p))
    t.SetEnd(xy(*q))
    t.SetWidth(k.FromMM(.05))
    t.SetLayer(k.Edge_Cuts)
    b.Add(t)
for i,(x,y) in enumerate([(5,5),(55,5),(5,35),(55,35)],1):
    part('H'+str(i),'MountingHole','MountingHole_3.2mm_M3',x,y,hide=True)
for i,(x,y) in enumerate([(11,5),(49,5),(11,35)],1):
    part('FID'+str(i),'Fiducial','Fiducial_1mm_Mask2mm',x,y,hide=True)
wire='SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm'
def pin(p,n=1): return p.FindPadByNumber(str(n))
a=part('J1','Connector_Wire',wire,8,20,'BUS+')
z=part('J2','Connector_Wire',wire,52,20,'BUS-')
for i,y in enumerate([13,27]):
    row=[part('R'+str(4*i+h+1),'Resistor_SMD','R_1206_3216Metric',x,y,'240k') for h,x in enumerate([15,25,35,45])]
    connect('BUS+',pin(a),pin(row[0]),(8,y))
    for h in range(3):
        connect('N'+str(i*4+h),pin(row[h],2),pin(row[h+1]))
    connect('BUS-',pin(z),pin(row[3],2),(52,y))
for s,x,y in [('WL-05-B   BLEED',30,5),('HV +',13,20),('HV -',47,20),('DANGER  210V',30,20),('NOT A SAFE INDICATOR',32,35)]:
    label(s,x,y)
k.SaveBoard('WL-05-B.kicad_pcb',b)
