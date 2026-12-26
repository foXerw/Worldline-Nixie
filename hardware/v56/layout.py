"""Rebuild with KiCad 9 /usr/bin/python3 and distribution footprint libraries."""
import pcbnew as k
import csv
b=k.BOARD()
b.SetCopperLayerCount(2)
mm=k.FromMM
def pt(x,y): return k.VECTOR2I(mm(x),mm(y))
b.GetDesignSettings().SetAuxOrigin(pt(0,40))
nets={}
def net(name):
    if name not in nets:
        nets[name]=k.NETINFO_ITEM(b,name)
        b.Add(nets[name])
    return nets[name]
def label(s,x,y,size=.9):
    t=k.PCB_TEXT(b)
    t.SetLayer(k.F_SilkS); t.SetText(s); t.SetPosition(pt(x,y))
    t.SetTextSize(pt(size,size)); t.SetTextThickness(mm(.15))
    b.Add(t)
def part(lib,name,ref,x,y,names,angle=0):
    f=k.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',name)
    f.SetFPID(k.LIB_ID(lib,name))
    f.SetReference(ref); f.SetPosition(pt(x,y)); f.SetOrientationDegrees(angle)
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    b.Add(f)
    pads=[]
    for i,n in enumerate(names,1):
        p=f.FindPadByNumber(str(i)); p.SetNet(net(n)); pads.append(p.GetPosition())
    return pads
def path(n,*points,back=False):
    for a,z in zip(points,points[1:]):
        t=k.PCB_TRACK(b)
        t.SetStart(a); t.SetEnd(z); t.SetLayer(k.B_Cu if back else k.F_Cu)
        t.SetWidth(mm(.4 if back else .3)); t.SetNet(net(n)); b.Add(t)
edge=k.PCB_SHAPE(b);edge.SetShape(k.SHAPE_T_RECT);edge.SetLayer(k.Edge_Cuts)
edge.SetStart(pt(0,0));edge.SetEnd(pt(80,40));edge.SetWidth(mm(.05));b.Add(edge)
for i,(x,y) in enumerate([(4,4),(76,4),(4,36),(76,36)]):
    part('MountingHole','MountingHole_3.2mm_M3','H'+str(i+1),x,y,[])
def socket(x,ref,n):
    return part('Connector_PinSocket_2.54mm','PinSocket_1x07_P2.54mm_Vertical',ref,x,4.5,n)
left=socket(32.38,'P1',['NC_D0','D1','D2','D3','D4','D5','D6'])
right=socket(47.62,'P2',['NC_USB','GND','NC_3V3','D10','NC_D9','NC_D8','D7'])
def xh(ref,x,y,n,rot):
    return part('Connector_JST','JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical'%(len(n),len(n)),ref,x,y,n,rot)
signals=['JUMP','MUTE','A','B','HOME']
panel=xh('J1',12,7.04,signals+['GND'],-90)
sound=xh('J2',69,12.12,['PIEZO','GND'],-90)
port=xh('J3',37.5,32,['TX','GND','RX'],0)
cpl=[['Designator','Mid X','Mid Y','Layer','Rotation']]
def resistor(i,x,y,n,m):
    ref='R'+str(i)
    cpl.append([ref,'%.3fmm'%x,'%.3fmm'%(40-y),'Top',0])
    a,z=part('Resistor_SMD','R_0805_2012Metric',ref,x,y,[n,m])
    b.FindFootprintByReference(ref).SetValue('1k')
    label(ref,x-4,y)
    return a,z
for i,n in enumerate(signals,1):
    a,z=resistor(i,24,4.5+i*2.54,n,'D'+str(i))
    path(n,panel[i-1],a);path('D'+str(i),z,left[i])
a,z=resistor(6,58,12.12,'D10','PIEZO')
path('D10',right[3],a);path('PIEZO',z,sound[0])
a,z=resistor(7,24,19.74,'TX','D6')
path('D6',z,left[6]);path('TX',a,pt(22,19.74),pt(22,24),pt(29,31),pt(36.5,31),port[0])
a,z=resistor(8,58,19.74,'D7','RX')
path('D7',right[6],a);path('RX',z,pt(62,19.74),pt(62,24),pt(55,31),pt(43.5,31),port[2])
path('GND',panel[5],pt(12,26),pt(40,26),pt(69,26),sound[1],back=True)
path('GND',right[1],pt(64,7.04),pt(64,14.62),sound[1],back=True)
path('GND',pt(40,26),port[1],back=True)
for t,x,y in [('J1  PANEL',12,3),('1',17,7),('6',17,19.54),('J2  PIEZO',67,8),('1',74,12),('P1',27,3),('P2',53,3),('USB-C',40,1.5),('XIAO C3',40,23),('J3  DNP',40,27),('TX G RX',40,37.5),('WL-056 A',16,34),('3V3 LOGIC',63,34),('NO HV',63,37)]:
    label(t,x,y)
with open('CPL.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(cpl)
k.SaveBoard('WL056.kicad_pcb',b)
