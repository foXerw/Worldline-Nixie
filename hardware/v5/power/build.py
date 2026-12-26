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
    n=k.NETINFO_ITEM(b,name)
    b.Add(n)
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
j=[part('J'+str(i),'Connector_Wire',wire,x,y,v) for i,(x,y,v) in enumerate(
    [(52,16,'IN+'),(52,28,'IN-'),(24,16,'SW-A'),(16,16,'SW-B'),(8,16,'OUT+'),(8,28,'OUT-')],1)]
f=part('F1','Fuse','Fuse_1206_3216Metric',43,16,'1A')
d=part('D1','Diode_SMD','D_SMA',33,16,'SS34')
def pin(p,n=1): return p.FindPadByNumber(str(n))
connect('VIN',pin(j[0]),pin(f,2))
connect('FUSED',pin(f),pin(d,2))
connect('SW_A',pin(d),pin(j[2]))
connect('SW_B',pin(j[3]),pin(j[4]))
connect('RETURN',pin(j[1]),pin(j[5]))
for s,x,y in [('WL-05-P   LV ONLY',30,5),('12V IN +',51,20),('OUT +',8,20),('IN -',52,31),('OUT -',8,31),('LID LOOP',20,10),('NO HV',30,35),('K',29,20)]:
    label(s,x,y)
k.SaveBoard('WL-05-P.kicad_pcb',b)
