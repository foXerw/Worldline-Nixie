from xml.etree import ElementTree as ET
from pathlib import Path
import csv,sys,zipfile,pcbnew as k
for code,sheets,width,height,mid in [('D',['DA','DB'],76,66,25)]:
    name='WJ-'+code
    b=k.LoadBoard(name+'.kicad_pcb')
    have={(f.GetReference(),p.GetNumber()):p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()}
    for sheet in sheets:
        want={}
        for net in ET.parse(Path(sys.argv[1])/(sheet+'.xml')).findall('.//nets/net'):
            label=net.get('name').lstrip('/')
            if label.startswith('unconnected-'):continue
            for p in net.findall('node'):want[p.get('ref'),p.get('pin')]=label
        assert have==want,(set(have.items())^set(want.items()))
    with open(name+'-CPL.csv') as f:rows=list(csv.DictReader(f))
    with open(name+'-BOM.csv') as f:parts=list(csv.DictReader(f))
    assert sorted(r['Designator'] for r in rows)==sorted(r['Designator'] for r in parts)
    with zipfile.ZipFile(name+'-review.zip') as z:
        paste=z.read(name+'-F_Paste.gtp').decode()
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" fill="#112d35"/><rect x="{mid-3.9}" width="7.8" height="{height}" fill="#284650"/>']
    def text(x,y,s,col='white',size=1.2):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-family="sans-serif" text-anchor="middle">{s}</text>')
    text(mid,3,name+'   TOP / EVT')
    for t in b.GetTracks():
        x1=t.GetStart().x/1e6-60-mid
        x2=t.GetEnd().x/1e6-60-mid
        assert x1*x2>0 and min(abs(x1),abs(x2))-(t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth())/2e6>=3.80
    for f in b.GetFootprints():
        ref=f.GetReference()
        x=f.GetX()/1e6-60;y=f.GetY()/1e6-50
        if ref.startswith('FID'): continue
        if not ref.startswith(('J','H')):
            r,=[r for r in rows if r['Designator']==ref]
            assert '%TO.C,'+ref+'*%' in paste
            assert [f.GetX(),-f.GetY()]==[float(r[key][:-2])*1e6 for key in ('Mid X','Mid Y')]
            assert r['Layer']=='Top' and (float(r['Rotation'])-f.GetOrientationDegrees())%360==0
        for p in f.Pads():
            box=p.GetBoundingBox()
            assert box.GetRight()/1e6-60<=mid-3.8 or box.GetLeft()/1e6-60>=mid+3.8
            a=p.GetPosition().x/1e6-60;c=p.GetPosition().y/1e6-50
            w=box.GetWidth()/1e6;h=box.GetHeight()/1e6
            color='#ffaf4b' if p.GetNumber()=='1' else '#8abfbe'
            svg.append(f'<rect x="{a-w/2}" y="{c-h/2}" width="{w}" height="{h}" rx=".1" fill="{color}"/>')
            if ref.startswith('J'):text(a,c+.35,p.GetNumber(),'#112d35',1.1)
        if not ref.startswith('H'):
            text(x,y+(.35 if ref.startswith('U') else -2.05),ref)
    text(mid,height-1.6,'REVIEW   /   AMBER = PIN 1')
    Path(name+'.svg').write_text('\n'.join(svg+['</svg>']))
    print(name,len(rows),'placements, schematic parity and central copper exclusion OK')
def padmap(board):
    return {(f.GetReference(),p.GetNumber()):p.GetNetname() for f in board.GetFootprints() for p in f.Pads()}
m=k.LoadBoard('WJ-M3.kicad_pcb')
prev=k.LoadBoard('../rear/WL-05-M2.kicad_pcb')
assert padmap(m)==padmap(prev)
with open('WJ-M3-BOM.csv') as f:
    bom={ref:row['Comment'] for row in csv.DictReader(f) for ref in row['Designator'].split(',')}
with open('WJ-M3-CPL.csv') as f:
    pos=list(csv.DictReader(f))
assert len(pos)==len(bom)==14
for r in pos:
    ref=r['Designator']
    p=m.FindFootprintByReference(ref)
    assert [p.GetX(),-p.GetY()]==[float(r[key][:-2])*1e6 for key in ('Mid X','Mid Y')]
    assert r['Layer']=='Top' and float(r['Rotation'])==p.GetOrientationDegrees()
    if ref in ['R'+str(i) for i in range(1,9)]:
        assert p.GetValue()=='1M' and bom[ref].startswith('1M ')
print('M3 14 placements, revised bleeders, M2 pin parity OK')
