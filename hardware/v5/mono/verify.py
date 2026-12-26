import pcbnew as k
import csv,math,zipfile,re
for code,num in [('M',13),('T',2)]:
    n='WL-05-'+code
    b=k.LoadBoard(n+'.kicad_pcb')
    nets={}
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname():
                nets.setdefault(p.GetNetname(),set()).add(f.GetReference()+'.'+p.GetNumber())
    if code=='M':
        assert nets['BUS+']==set('J7.1 J9.1 R1.1 R5.1'.split())
        assert nets['BUS-']==set('J8.1 R4.2 R8.2 U1.3 R9.1 C1.1'.split())
        assert nets['K1']=={'J10.1','U1.1'}
        assert nets['OUT']=={'U1.2','C1.2','R9.2'}
        assert nets['SW_A']=={'D1.1','J3.1'} and nets['SW_B']=={'J4.1','J5.1'}
        assert nets['VIN']=={'J1.1','F1.2'} and nets['FUSED']=={'F1.1','D1.2'}
        assert nets['RETURN']=={'J2.1','J6.1'}
        for i in (1,2,3,5,6,7):
            assert {f'R{i}.2',f'R{i+1}.1'} in nets.values()
    else:
        assert nets['A']=={'V1.1','R2.2'} and nets['K1']=={'V1.3','J2.1'}
        assert nets['HV+']=={'J1.1','R1.1'} and nets['MID']=={'R1.2','R2.1'}
    with open(n+'-BOM.csv') as file:
        refs=[v for row in csv.DictReader(file) for v in row['Designator'].split(',')]
    with open(n+'-CPL.csv') as file:
        rows=list(csv.DictReader(file))
    assert len(set(refs))==num==len(rows) and sorted(refs)==sorted(r['Designator'] for r in rows)
    with zipfile.ZipFile(n+'-review.zip') as z:
        paste=z.read(n+'-F_Paste.gtp').decode()
    for r in rows:
        ref=r['Designator']
        f=b.FindFootprintByReference(ref)
        assert [f.GetX(),-f.GetY()]==[float(r[key][:-2])*1e6 for key in ('Mid X','Mid Y')]
        assert r['Layer']=='Top' and float(r['Rotation'])==0
        assert '%TO.C,'+ref+'*%' in paste
    print(n,num,'nets and placements OK')
lo=1.14e3/(453*1.001)+.005
hi=1.26e3/(453*.999)+.015
total=hi+210/(780*.99)
print('mA scenario',lo,hi,total,'tube V ceiling at 200V',200-9.4*1.01*hi-12-1.26)
assert 2.5<lo<hi<3 and total<3.3
print('1uF single chain time to 30 V',1.56*1.01*math.log(7))
