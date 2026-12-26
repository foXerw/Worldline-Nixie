"""KiCad 9, Debian libraries. Run from hardware/v5."""
import pcbnew as k
from pathlib import Path
b=k.BOARD()
def xy(x,y): return k.VECTOR2I_MM(x+100,y+60)
def part(ref,lib,name,x,y,val='',hide=False):
    path=Path('../../display') if lib=='WL' else Path('/usr/share/kicad/footprints')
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
        t.SetWidth(k.FromMM(.45))
        b.Add(t)
        p=q
edge=[(0,0),(60,0),(60,50),(0,50),(0,0)]
for p,q in zip(edge,edge[1:]):
    t=k.PCB_SHAPE(b)
    t.SetShape(k.SHAPE_T_SEGMENT)
    t.SetStart(xy(*p))
    t.SetEnd(xy(*q))
    t.SetWidth(k.FromMM(.05))
    t.SetLayer(k.Edge_Cuts)
    b.Add(t)
for i,(x,y) in enumerate([(5,5),(55,5),(5,45),(55,45)],1):
    part('H'+str(i),'MountingHole','MountingHole_3.2mm_M3',x,y,hide=True)
for i,(x,y) in enumerate([(11,5),(49,5),(11,45)],1):
    part('FID'+str(i),'Fiducial','Fiducial_1mm_Mask2mm',x,y,hide=True)
v=part('V1','WL','IN-14_PCD11.5',39,27,'IN-14')
v.Models().clear()
r,s=[part('R'+str(i),'Resistor_SMD','R_0805_2012Metric',x,13,'4.7k') for i,x in [(1,21),(2,29)]]
j,l=[part('J'+str(i),'Connector_Wire','SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm',10,y,val) for i,y,val in [(1,13,'HV+'),(2,32,'RETURN')]]
def pad(f,i=1): return f.FindPadByNumber(str(i))
connect('HV+',pad(j),pad(r))
connect('MID',pad(r,2),pad(s))
connect('A',pad(s,2),pad(v),(39,13))
connect('K1',pad(l),pad(v,3),(20,32),(28.26637,23.73363))
label('WL-05-T   /   IN-14',30,5)
label('HV+',10,17)
label('RETURN',10,36)
label('DANGER  HV',20,23)
label('FRONT   /   DIGIT 1',34,45)
k.SaveBoard('WL-05-T.kicad_pcb',b)
