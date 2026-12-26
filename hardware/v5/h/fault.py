"""Static assumption sweep. Terminal pair model, not transient or safety evidence."""
from itertools import product
import csv
with open('nodes.csv') as f:
    rows=list(csv.DictReader(f))
for sheet in ['DA','DB']:
    m={(r['Reference'],r['SymbolPin']):r['Net'] for r in rows if r['Sheet']==sheet}
    chain=[(m['J2','2'],m['J2','1'],'RETURN'),('HV','tap','HV')]
    for j in range(1,5):
        start,end=[m['R'+str(j),idx] for idx in ('1','2')]
        chain.append(('tap' if start=='HV' else start,end,'R'+str(j)))
    assert m['J2','2']=='VISO' and m['J2','1']=='HV'
    assert m['R5','1']=='MEAS' and m['R5','2']=='RET'
    assert m['U2','2']==m['U2','5']=='MEAS'
    assert {r for r,p in m if m[r,p]=='MEAS'}=={'R4','R5','U2'}
    def path(fault):
        on={'VISO'}
        for _ in chain:
            for a,b,ref in chain:
                if ref!=fault and (a in on or b in on):on.update([a,b])
        return 'MEAS' in on
    assert path(None)
    assert all(not path(ref) for _,_,ref in chain)

def legacy_open():
    return 5*82500/(2e6+82500)
def window(c):
    va,vref,r,low,r8,r9,r10,r11,offset1,offset2,leak=c
    a,b=3.28e6*(1+.001*r),47500*(1+.001*low)
    def divider(x,y,z):return (2.5+.0025*vref)*z*(1+y*.001)/(1e5*(1+x*.001)+z*(1+y*.001))
    lo=divider(r10,r11,1330)+.005*offset1
    hi=divider(r8,r9,18000)+.005*offset2
    i=500e-9*leak
    return lo,hi,i*b,lambda hv:((hv+5+va*.25)/a+i)/(1/a+1/b),hi*(1+a/b)-5-va*.25-i*a
old=legacy_open()
assert .104<old<.425
bounds=[];faults=0
for c in product((-1,1),repeat=11):
    lo,hi,broken,v,trip=window(c)
    assert broken<lo<v(0)<hi<v(30) and v(300)<4.75
    for wire in ('HV','RETURN','R1','R2','R3','R4'):
        # Opening any one breaks the only series path. No other galvanic return assumed.
        assert not path(wire) and not (lo<broken<hi)
        faults+=1
    bounds.append(trip)
print('old open',old,'nominal new open 0 V, zero bus',window([0]*11)[3](0))
print(faults,'open cases, 2048 corners, threshold V',min(bounds),max(bounds))
print('210 V remaining mA',3.3-2.79925-210/(780*.99)-210/(4048.7*.999)-2*215.25/(3327.5*.999))

# Negative control: excessive leakage can hide an open; protect against false confidence.
assert window([0]*11)[0]<.8e-6*47500<window([0]*11)[1]
print('negative control 800 nA leakage: false clear possible')
