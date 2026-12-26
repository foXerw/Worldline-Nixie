import math,csv,re,zipfile
for code,count in [('B',8),('P',2)]:
    n='WL-05-'+code
    with zipfile.ZipFile(n+'-review.zip') as z:
        paste=z.read(n+'-F_Paste.gtp').decode()
    with open(n+'-BOM.csv') as f:
        refs=[r for row in csv.DictReader(f) for r in row['Designator'].split(',')]
    with open(n+'-CPL.csv') as f:
        rows=list(csv.DictReader(f))
    assert sorted(refs)==sorted(r['Designator'] for r in rows)
    assert len(set(refs))==len(rows)==count and paste.count('D03*')==2*count
    for r in rows:
        assert r['Layer']=='Top' and float(r['Rotation'])==0
        pts=re.findall(r'X(-?\d+)Y(-?\d+)D03',paste.split('%TO.C,'+r['Designator']+'*%')[1].split('%TD')[0])
        assert len(pts)==2
        assert [sum(map(int,a))/2 for a in zip(*pts)]==[float(r[k][:-2])*1e6 for k in ('Mid X','Mid Y')]
    print(n,'paste centers OK')
# hypothetical 210 V upper design bound, no continued sourcing
for c in (.1,1,4.7,10):
    t=960e3*1.01*c*1e-6*math.log(210/30)
    print(f'{c} uF: {t/2:.3f} s dual, {t:.3f} s single, {0.0005*c*210**2:.2f} mJ')
assert 3+210/475.2 < 5
# guarantee for ALL resistor tolerance corners with ideal 200 V
print('Tube voltage window at exactly 200V:',200-3*19.8,200-2.5*20.2)
