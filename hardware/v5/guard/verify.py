"""Verify actual exported KiCad connectivity and simple static scenarios."""
from xml.etree import ElementTree as ET
import csv,sys,itertools
from pathlib import Path
folder=Path(sys.argv[1])
with open('nodes.csv') as f: rows=list(csv.DictReader(f))
for sheet in ['G','Q','DA','DB']:
    root=ET.parse(folder/(sheet+'.xml'))
    want={(r['Reference'],r['SymbolPin']):r['Net'] for r in rows if r['Sheet']==sheet and r['Net']!='NC'}
    have={}
    for n in root.findall('.//nets/net'):
        name=n.get('name').lstrip('/')
        if name.startswith('unconnected-'):continue
        assert len(n.findall('node'))>=2,(sheet,name)
        for a in n.findall('node'):have[a.get('ref'),a.get('pin')]=name
    assert want==have,set(want.items())^set(have.items())
    print(sheet,len(have),'terminals')
def bound(r,bias,ref,Vos,top,bot):
    limit=ref*bot/(bot+top)+Vos
    return limit*(1+8e6/r+8e6/2e6)-4*bias
ts=[bound(82500,5,2.5,0,100000,20500)]
print('nominal threshold',ts[0])
for signs in itertools.product([-1,1],repeat=8):
    a,b,c,d,e,f,g,h=signs
    upper=8e6*(1+a*.001)
    bias=2e6*(1+b*.001)
    r=82500*(1+c*.001)
    v=5+d*.25
    limit=2.5*(1+e*.001)*20500*(1+f*.001)/(100000*(1+g*.001)+20500*(1+f*.001))+h*.005
    ts.append(limit*(1+upper/r+upper/bias)-upper*v/bias)
print('static envelope',min(ts),max(ts))
assert 20<min(ts)<max(ts)<30
print('command estimate',4.096*10/11.93*10000/10047*60)
print('remaining mA at 210V',3.3-2.79925-210/(780*.99)-210/(4048.7*.999)-2*210/7992)
