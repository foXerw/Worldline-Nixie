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
edge=[(0,0),(164,0),(164,100),(0,100),(0,0)]
for p,q in zip(edge,edge[1:]):
    t=k.PCB_SHAPE(b)
    t.SetShape(k.SHAPE_T_SEGMENT)
    t.SetStart(xy(*p))
    t.SetEnd(xy(*q))
    t.SetWidth(k.FromMM(.05))
    t.SetLayer(k.Edge_Cuts)
    b.Add(t)
for i,(x,y) in enumerate([(5,5),(159,5),(5,95),(159,95),(55,43),(105,43),(55,83),(105,83)],1):
    part('H'+str(i),'MountingHole','MountingHole_3.2mm_M3',x,y,hide=True)
for i,(x,y) in enumerate([(12,5),(152,5),(12,95)],1):
    part('FID'+str(i),'Fiducial','Fiducial_1mm_Mask2mm',x,y,hide=True)
wire='SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm'
j=[part('J'+str(i),'Connector_Wire',wire,x-4,y,v) for i,(x,y,v) in enumerate(
    [(52,16,'IN+'),(52,28,'IN-'),(24,16,'SW-A'),(16,16,'SW-B'),(8,16,'OUT+'),(8,28,'OUT-')],1)]
f=part('F1','Fuse','Fuse_1206_3216Metric',39,16,'1A')
d=part('D1','Diode_SMD','D_SMA',29,16,'SS34')
def pin(p,n=1): return p.FindPadByNumber(str(n))
connect('VIN',pin(j[0]),pin(f,2))
connect('FUSED',pin(f),pin(d,2))
connect('SW_A',pin(d),pin(j[2]))
connect('SW_B',pin(j[3]),pin(j[4]))
connect('RETURN',pin(j[1]),pin(j[5]))
def term(i,x,y,name):
    return pin(part('J'+str(i),'Connector_Wire',wire,x,y,name))
a=term(7,82,20,'BUS+')
z=term(8,145,20,'BUS-')
for i,y in enumerate([12,28]):
    row=[part('R'+str(4*i+h+1),'Resistor_SMD','R_1206_3216Metric',x,y,'390k') for h,x in enumerate([93,106,119,132])]
    connect('BUS+',a,pin(row[0]),(82,y))
    for h in range(3):
        connect('N'+str(i*4+h),pin(row[h],2),pin(row[h+1]))
    connect('BUS-',z,pin(row[3],2),(145,y))
connect('BUS+',a,term(9,71,20,'LAMP+'))
u=part('U1','Package_TO_SOT_SMD','TO-252-2',134,59,'LR8K4-G')
r=part('R9','Resistor_SMD','R_0805_2012Metric',134,70,'453')
c=part('C1','Capacitor_SMD','C_1206_3216Metric',134,77,'2.2u')
connect('K1',term(10,117,56.72,'K1'),pin(u))
connect('ISENSE',pin(u,3),pin(r),(128.96,70))
connect('ISENSE',pin(r),pin(c),(pin(r).GetPosition().x/1e6-60,77))
connect('OUT',pin(u,2),pin(r,2),(140,59),(140,70))
connect('OUT',pin(r,2),pin(c,2),(pin(r,2).GetPosition().x/1e6-60,77))
sh=part("R10","Resistor_SMD","R_1206_3216Metric",136,86,"866")
connect("BUS-",z,pin(sh,2),(153,20),(153,86))
connect("ISENSE",pin(c),pin(sh),(125,77),(125,86))
connect("ISENSE",pin(sh),term(11,131,92,"IS+"),(131,86))
connect("BUS-",pin(sh,2),term(12,144,92,"IS-"),(144,86))
for s,x,y in [('12V ONLY',31,6),('LID',16,10),('IN+',48,20),('IN-',48,32),('OUT+',6,20),('OUT-',6,32),('K',25,20),('DANGER   HV',113,20),('HV+',82,24),('HV-',145,24),('A+',71,24),('K1',117,61),('WL-05-M2   REVIEW',82,95),('IN-14   DECK',80,63),('FRONT',80,81),('ISOLATOR BAY',25,57)]:
    label(s,x,y)
k.SaveBoard('WL-05-M2.kicad_pcb',b)
