"""Offline design checks. No device I/O, no safety certification."""
import pcbnew as k
import csv,itertools,zipfile
def check(board,num,groups):
    n='WL-05-'+board
    b=k.LoadBoard(n+'.kicad_pcb')
    nets={}
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname():
                nets.setdefault(p.GetNetname(),set()).add(f.GetReference()+'.'+p.GetNumber())
    for name,items in groups.items():
        assert nets[name]==set(items.split()),(name,nets[name])
    with open(n+'-BOM.csv') as f:
        refs=[i for r in csv.DictReader(f) for i in r['Designator'].split(',')]
    with open(n+'-CPL.csv') as f:
        pos=list(csv.DictReader(f))
    assert len(pos)==len(set(refs))==num and sorted(refs)==sorted(r['Designator'] for r in pos)
    with zipfile.ZipFile(n+'-review.zip') as z:
        paste=z.read(n+'-F_Paste.gtp').decode()
    for r in pos:
        a=r['Designator']
        p=b.FindFootprintByReference(a)
        assert '%TO.C,'+a+'*%' in paste
        assert [p.GetX(),-p.GetY()]==[float(r[x][:-2])*1e6 for x in ('Mid X','Mid Y')]
        assert r['Layer']=='Top' and float(r['Rotation'])==0
    print(board,num,'placements OK')
check('M2',14,{'ISENSE':'U1.3 R9.1 C1.1 R10.1 J11.1','BUS-':'J8.1 R4.2 R8.2 R10.2 J12.1','SW_A':'D1.1 J3.1','SW_B':'J4.1 J5.1','K1':'U1.1 J10.1'})
check('R',5,{'LV+':'PS1.1 J1.1','LV-':'PS1.2 J2.1','SEC-':'PS1.4 J4.1','SEC+':'PS1.6 J6.1','PGM':'PS2.3 J7.1','CIN':'PS2.1 J8.1','HV':'PS2.4 J10.1 R1.2','VS':'R4.1 R5.1 J12.1','CRET':'PS2.2 PS2.5 J9.1 J11.1 R5.2'})
check('S',4,{'REF':'D1.1 R1.1 U1.2 U1.6','GND':'J2.1 D1.2 C1.1 U1.4','SEC+':'J1.1 U1.8 R1.2 C1.2','VS':'J5.1 U1.3','IS':'J6.1 U1.5','V_OK_LOW':'J3.1 U1.1','I_OK_LOW':'J4.1 U1.7'})
ov,oc=[],[]
for a,b,c,d,e in itertools.product([-1,1],repeat=5):
    high=4e6*(1+a*.001)
    low=48700*(1+b*.001)
    ref=2.5*(1+c*.001)+d*.004
    ov.append(ref*(1+high/low)+e*50e-9*high)
    oc.append(1000*(ref/(866*(1+a*.001))+e*50e-9))
print('OV V / OC mA scenario',min(ov),max(ov),min(oc),max(oc))
assert 205<min(ov)<max(ov)<210 and 2.8<min(oc)<max(oc)<3
print('remaining mA at 210 V',3.3-2.79925-210/(780*.99)-210/(4048.7*.999))
