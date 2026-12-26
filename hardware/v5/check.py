"""Run with /usr/bin/python3 under KiCad 9."""
import csv, re, zipfile, pcbnew
board=pcbnew.LoadBoard('WL-05-A.kicad_pcb')
nets={}
for f in board.GetFootprints():
    for p in f.Pads():
        if p.GetNetname():
            nets.setdefault(p.GetNetname(),set()).add(f.GetReference()+'.'+p.GetNumber())
assert nets=={'HV+':{'J1.1','R1.1'},'MID':{'R1.2','R2.1'},'A':{'R2.2','V1.1'},'K1':{'V1.3','J2.1'}}
with open('../v4/channels.csv') as file:
    assert any(r['position']=='V1' and r['symbol']=='K1' and r['tube_pin']=='3' for r in csv.DictReader(file))
with zipfile.ZipFile('WL-05-A-review.zip') as z:
    paste=z.read('WL-05-A-F_Paste.gtp').decode()
with open('BOM.csv') as file:
    assert list(csv.reader(file))[1:]==[['10k 1%','R1,R2','0805','C17414']]
with open('CPL.csv') as file:
    rows=list(csv.DictReader(file))
assert [r['Designator'] for r in rows]==['R1','R2']
assert paste.count('D03*')==4
for r in rows:
    name=r['Designator']
    points=re.findall(r'X(-?\d+)Y(-?\d+)D03',paste.split('%TO.C,'+name+'*%')[1].split('%TD')[0])
    assert len(points)==2
    f=board.FindFootprintByReference(name)
    assert f.GetValue()=='10k' and r['Layer']=='Top' and r['Rotation']=='0'
    assert [sum(map(int,a))/2 for a in zip(*points)]==[f.GetX(),-f.GetY()]==[int(r[k][:-2])*1000000 for k in ('Mid X','Mid Y')]
print('K1, four nets, BOM and both paste centers verified')
