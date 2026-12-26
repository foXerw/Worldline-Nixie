"""KiCad 9, Debian libraries. Run from hardware/v5/rear."""
import pcbnew as k
from pathlib import Path
b=k.BOARD()
def xy(x,y): return k.VECTOR2I_MM(x+60,y+60)
def part(ref,lib,name,x,y,val='',hide=False):
    path=Path('../display') if lib=='WL' else Path('/usr/share/kicad/footprints')
    f=k.FootprintLoad(str((path/(lib+'.pretty')).resolve()),name)
    f.SetReference(ref)
    f.SetValue(val or name)
    f.SetPosition(xy(x,y))
    f.Reference().SetVisible(not hide)
    b.Add(f)
    if ref.startswith("PS"): k.PCB_IO_KICAD_SEXPR().FootprintSave(str(Path("Review.pretty").resolve()),f)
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
        t.SetWidth(k.FromMM(0.6))
        b.Add(t)
        p=q
edge=[(0,0),(162,0),(162,48),(0,48),(0,0)]
for p,q in zip(edge,edge[1:]):
    t=k.PCB_SHAPE(b)
    t.SetShape(k.SHAPE_T_SEGMENT)
    t.SetStart(xy(*p))
    t.SetEnd(xy(*q))
    t.SetWidth(k.FromMM(.05))
    t.SetLayer(k.Edge_Cuts)
    b.Add(t)
for i,(x,y) in enumerate([(5,5),(157,5),(5,43),(157,43)],1):
    part('H'+str(i),'MountingHole','MountingHole_3.2mm_M3',x,y,hide=True)
for i,(x,y) in enumerate([(12,5),(150,5),(12,43)],1):
    part('FID'+str(i),'Fiducial','Fiducial_1mm_Mask2mm',x,y,hide=True)
def module(ref,name,x,y,outline,holes,dia,drill):
    f=k.FOOTPRINT(b)
    f.SetReference(ref)
    f.SetValue(name)
    f.SetFPID(k.LIB_ID('Review',name))
    f.SetAttributes(k.FP_THROUGH_HOLE)
    f.SetPosition(xy(x,y))
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    for i,(dx,dy) in enumerate(holes,1):
        p=k.PAD(f)
        p.SetNumber(str(i))
        p.SetShape(k.PAD_SHAPE_CIRCLE if i!=1 else k.PAD_SHAPE_RECT)
        p.SetAttribute(k.PAD_ATTRIB_PTH)
        p.SetLayerSet(k.PAD.PTHMask())
        p.SetPosition(xy(x+dx,y+dy))
        p.SetSize(k.VECTOR2I_MM(dia,dia))
        p.SetDrillSize(k.VECTOR2I_MM(drill,drill))
        f.Add(p)
    b.Add(f)
    if ref.startswith("PS"): k.PCB_IO_KICAD_SEXPR().FootprintSave(str(Path("Review.pretty").resolve()),f)
    a,c,w,h=outline
    for p,q in zip([(a,c),(a+w,c),(a+w,c+h),(a,c+h)],[(a+w,c),(a+w,c+h),(a,c+h),(a,c)]):
        t=k.PCB_SHAPE(b)
        t.SetShape(k.SHAPE_T_SEGMENT)
        t.SetLayer(k.F_SilkS)
        t.SetWidth(k.FromMM(.14))
        t.SetStart(xy(*p))
        t.SetEnd(xy(*q))
        b.Add(t)
    return [None]+[f.FindPadByNumber(str(i+1)) for i in range(len(holes))]
s=module('PS1','SKM15A-12',27.7,24.9,(15,12.2,25.4,25.4),[(2.54,10.16),(-2.54,10.16),(-10.16,10.16),(-10.16,-10.16),(0,-10.16),(10.16,-10.16)],2.1,1.35)
h=module('PS2','C03',133.13,27.57,(109,16.14,35.56,28.19),[(0,0),(0,12.7),(-2.54,-6.35),(-17.78,-6.35),(8.89,2.54)],2.08,1.32)
def j(i,x,y,v):
    return part('J'+str(i),'Connector_Wire','SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm',x,y,v).FindPadByNumber('1')
for i,x,y,n in [(1,31,43,'LV+'),(2,24,43,'LV-'),(4,18,6,'SEC-'),(6,38,6,'SEC+')]:
    connect(n,s[i],j(i,x,y,n))
connect('PGM',h[3],j(7,131,7,'PGM'))
connect('CIN',h[1],j(8,152,23,'CIN'),(136,24),(146,24))
connect('CRET',h[2],h[5],(142.02,40.27))
connect('CRET',h[5],j(9,152,34,'CRET'))
connect('HV',h[4],j(10,104,21.22,'HV'))
connect('CRET',h[2],j(11,104,40.27,'CRET'))
def pad(f,i=1):return f.FindPadByNumber(str(i))
row=[part('R'+str(i+1),'Resistor_SMD','R_1206_3216Metric',x,21.22,'1M') for i,x in enumerate([96,86,76,66])]
connect('HV',b.FindFootprintByReference('J10').FindPadByNumber('1'),pad(row[0],2))
for i in range(3):connect('DIV'+str(i),pad(row[i]),pad(row[i+1],2))
r=part('R5','Resistor_SMD','R_1206_3216Metric',60,33,'48.7k')
connect('VS',pad(row[-1]),pad(r),(55,21.22),(55,33))
connect('VS',pad(r),j(12,52,33,'VS'))
connect('CRET',pad(r,2),b.FindFootprintByReference('J11').FindPadByNumber('1'),(70,33),(77.27,40.27))
for t,x,y in [('R1   HV   REVIEW',80,6),('PS1',28,24),('PS2',120,32),('LV+',38,43),('HV+',104,25),('HV-',104,44),('PGM',138,7),('NO TOUCH',82,29)]:
    label(t,x,y)
k.SaveBoard('WL-05-R.kicad_pcb',b)
