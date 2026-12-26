"""Generate WJ-D (two identical copies DA/DB), Debian KiCad 9."""
import pcbnew as k,csv,sys,subprocess
from pathlib import Path
if sys.argv[1:]!=["D"]: raise SystemExit("Run board.py D only. Q remains WH-Q.")
d=sys.argv[1]=='D'
tag='DA' if d else 'Q'
name='WJ-'+sys.argv[1]
W,H,G=(76,66,25) if d else (88,72,31)
with open('bom.csv') as file: vals={r['Reference']:r['Candidate'] for r in csv.DictReader(file) if r['Sheet']==tag}
with open('nodes.csv') as file: nodes={(r['Reference'],r['SymbolPin']):r['Net'] for r in csv.DictReader(file) if r['Sheet']==tag}
b=k.BOARD()
def xy(x,y):return k.VECTOR2I(round((60+x)*1e6),round((50+y)*1e6))
def line(x,y,X,Y,layer=k.F_SilkS):
    t=k.PCB_SHAPE(b);t.SetShape(k.SHAPE_T_SEGMENT);t.SetStart(xy(x,y));t.SetEnd(xy(X,Y));t.SetLayer(layer);t.SetWidth(k.FromMM(.12));b.Add(t)
def label(x,y,s):
    t=k.PCB_TEXT(b);t.SetPosition(xy(x,y));t.SetLayer(k.F_SilkS);t.SetText(s);t.SetTextSize(k.VECTOR2I_MM(.8,.8));t.SetTextThickness(k.FromMM(.13));b.Add(t)
edges=[(0,0),(W,0),(W,H),(0,H),(0,0)]
for a,c in zip(edges,edges[1:]):line(*a,*c,k.Edge_Cuts)
label(G,2.5,name+'   EVT ONLY')
label(G,H-2.5,'ISOLATION')
nets={}; found=set(); parts=[];obs=[]
def place(ref,x,y,kind='',angle=0,loc=None):
    val=vals.get(ref,kind)
    if not kind:
        kind={'R':'Resistor_SMD/R_0805_2012Metric','C':'Capacitor_SMD/C_0805_2012Metric','Q':'Package_TO_SOT_SMD/SOT-23','D':'Package_TO_SOT_SMD/SOT-23'}.get(ref[0])
        if d and ref in ['R1','R2','R3','R4']:kind='Resistor_SMD/R_1206_3216Metric'
        if d and ref in ['C1','C2','C4']:kind='Capacitor_SMD/C_1206_3216Metric'
        if val.startswith('VO617'):kind='VISHAY7'
        if val.startswith('BAT54'):kind='Diode_SMD/D_SOD-323'
    if not '/' in kind:
        f=k.FOOTPRINT(b); f.SetFPID(k.LIB_ID('WJ',kind))
        f.SetAttributes(k.FP_THROUGH_HOLE if loc else k.FP_SMD)
        if not loc:
            if kind=='VISHAY7':m,dx,pitch,sx,sy=2,4.765,2.54,1.52,1.78
            elif kind=='DGK0008A':m,dx,pitch,sx,sy=4,2.2,.65,1.4,.45
            else:m,dx,pitch,sx,sy=8,4.875,1.27,1.65,.6
            coords=[(-dx,(i-(m-1)/2)*pitch) for i in range(m)]
            coords+=[(-a,-b) for a,b in coords]
        else:coords=[(a-x,c-y) for a,c in loc]
        for i,(a,c) in enumerate(coords,1):
            p=k.PAD(f);p.SetNumber(str(i));p.SetPosition(k.VECTOR2I_MM(a,c))
            if loc:
                p.SetAttribute(k.PAD_ATTRIB_PTH);p.SetLayerSet(k.PAD.PTHMask());p.SetSize(k.VECTOR2I_MM(2,2));p.SetDrillSize(k.VECTOR2I_MM(1,1));p.SetShape(k.PAD_SHAPE_RECT if i==1 else k.PAD_SHAPE_CIRCLE)
            else:
                p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetLayerSet(k.PAD.SMDMask());p.SetSize(k.VECTOR2I_MM(sx,sy));p.SetShape(k.PAD_SHAPE_RECT)
            f.Add(p)
    else:
        lib,fp=kind.split('/')
        f=k.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',fp)
    f.SetReference(ref);f.SetValue(val);f.SetPosition(xy(x,y));f.SetOrientationDegrees(angle)
    f.Value().SetVisible(False);f.Reference().SetVisible(False)
    b.Add(f)
    if '/' not in kind:
        k.PCB_IO_KICAD_SEXPR().FootprintSave(str(Path('WJ.pretty').resolve()),f)
        if not loc:
            label(x,y,ref)
            label(x-4.4 if kind=='DGK0008A' else x-3 if not angle else x+3,y-(m-1)/2*pitch if not angle else y+(m-1)/2*pitch,'1')
    if loc:label(x,y-2.4,ref)
    for p in f.Pads():
        pin=(ref,p.GetNumber());n=nodes.get(pin,'NC')
        if pin in nodes:found.add(pin)
        if n!='NC':
            if n not in nets:
                nets[n]=k.NETINFO_ITEM(b,n);b.Add(nets[n])
            p.SetNet(nets[n])
        a=p.GetPosition();s=p.GetSize()
        if angle==90:s=k.VECTOR2I(s.y,s.x)
        obs.append([n if n!='NC' else '#NC',round(a.x/1e6-60,5),round(a.y/1e6-50,5),s.x/1e6,s.y/1e6,-1 if loc or ref.startswith('H') else 0])
    if ref in vals and not loc:parts.append([ref,val,kind.split('/')[-1],x+60,-50-y,angle])
def port(i,pts):place('J'+str(i),*pts[0],'PORT'+tag+str(i),loc=pts)
for i,(x,y) in enumerate([(4,4),(W-4,4),(W-4,H-4),(4,H-4)],1):
    place('H'+str(i),x,y,'MountingHole/MountingHole_3.2mm_M3')
    obs.append(['#HOLE',x,y,6,6,-1])
for i,(x,y) in enumerate([(10,4),(W-10,4),(10,H-4)],1):
    place('FID'+str(i),x,y,'Fiducial/Fiducial_1mm_Mask2mm')
    obs.append(['#FID',x,y,2.5,2.5,-1])
if d:
    port(1,[(5,y) for y in (15,21,27,33,39)])
    port(2,[(71,14),(71,28)])
    for i,x in enumerate([64,57,50,43],1):place('R'+str(i),x,14,angle=180)
    obs.append(['#hv',58,11,40,14,-1])
    place('U1',G,29,'DVE0016A')
    place('U2',50,39,'DGK0008A')
    for ref,x,y in [('U4',G,11),('R17',13,11),('R18',35,16),('R6',51,24),('R15',55,52),('R16',55,57),('C4',51,46),('U3',G,50),('C1',15,26.4),('C2',36,25),('C3',55,35),('R5',43,24),('R7',60,26),('D1',60,32),('R8',44,30),('R9',44,35),('R10',62,42),('R11',62,47),('R12',44,47),('R13',44,52),('Q1',37,47),('R14',36,55),('R103',13,44),('R203',13,49),('Q3',13,54),('R303',7,42)]:
        place(ref,x,y,angle=180 if ref=='U3' else 90 if ref=='C1' else 0)
else:
    port(1,[(x,6) for x in (43,49,55,61,67,73,79)])
    port(2,[(5,y) for y in (14,20,26,32)])
    port(3,[(5,y) for y in (42,48,54)])
    port(4,[(77,62),(83,62)])
    for i,y in [(2,11),(3,20),(5,29),(6,39),(7,49),(10,60)]:
        place('U'+str(i),G,y,angle=180 if i in (5,10) else 0)
    place('U1',54,30,'Package_SO/SOIC-14_3.9x8.7mm_P1.27mm')
    place('U4',78,33,'Package_TO_SOT_SMD/SOT-23-5')
    place('Q1',55,15,'Package_SO/SOIC-8_3.9x4.9mm_P1.27mm')
    for ref,x,y in [('Q2',46,21),('Q5',14,31),('Q10',14,59),('Q8',60,54),('Q9',52,59),('C1',61,26),('C2',82,28),('D1',66,38),('D2',66,43),('D4',73,18)]:
        place(ref,x,y)
    for i,x,y in [(1,46,11),(2,46,16),(3,46,27),(4,46,32),(5,67,11),(6,79,12),(7,59,42),(8,17,10),(9,40,15),(11,17,18),(12,65,18),(13,73,24),(14,73,29),(15,76,39),(16,82,39),(17,61,21),(18,41,29),(19,18,39),(20,18,48),(21,44,42),(22,44,50),(23,42,60),(24,60,48),(25,52,53),(105,18,24),(205,12,24),(305,12,36),(110,19,54),(210,12,53),(310,18,65)]:
        place('R'+str(i),x,y)
assert found==set(nodes),set(nodes)-found
if d:
    for xp,yp,net in [(20.125,25.825,'LV0'),(29.875,27.095,'VISO'),(47.8,39.975,'RET')]:
        obs.append(['#lane'+net,xp+(-1.6 if xp<25 or xp>40 else 1.6),yp,2,.05,0])
data=f'{W} {H} {G}\n'+''.join(' '.join(map(str,o))+'\n' for o in obs)
traces=subprocess.check_output(['/tmp/route'],input=data,text=True)
for row in traces.splitlines():
    net,*nums=row.split()
    x,y,z,X,Y,Z=map(float,nums)
    if z!=Z:
        t=k.PCB_VIA(b);t.SetPosition(xy(x,y));t.SetWidth(k.F_Cu,k.FromMM(.8));t.SetDrill(k.FromMM(.4))
    else:
        t=k.PCB_TRACK(b);t.SetStart(xy(x,y));t.SetEnd(xy(X,Y));t.SetLayer(k.F_Cu if z==0 else k.B_Cu);t.SetWidth(k.FromMM(.18 if d else .22))
    t.SetNet(nets[net]);b.Add(t)
k.SaveBoard(name+'.kicad_pcb',b)
with open(name+'-CPL.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for ref,val,kind,x,y,ang in parts:w.writerow([ref,str(x)+'mm',str(y)+'mm','Top',ang])
with open(name+'-BOM.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for ref,val,kind,*_ in parts:w.writerow([val,ref,kind,''])
