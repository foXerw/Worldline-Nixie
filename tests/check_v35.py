"""Run from the repository root with KiCad 9 and Python 3."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re

base = Path('hardware/v3.5/WL-035')
sch, pcb = (base.with_suffix('.kicad_' + ext) for ext in ('sch', 'pcb'))
with TemporaryDirectory() as tmp:
    xml = Path(tmp) / 'nets.xml'
    def cli(*args):
        run(['kicad-cli', *args], check=True)
    cli('sch', 'erc', '--exit-code-violations', '-o', tmp+'/erc', sch)
    cli('pcb', 'drc', '--schematic-parity', '--all-track-errors',
        '--exit-code-violations', '-o', tmp+'/drc', pcb)
    cli('sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml, sch)
    actual = {frozenset(n.get('ref')+'.'+n.get('pin') for n in net)
              for net in ET.parse(xml).findall('nets/net')}

expected = set()
def net(*pins):
    expected.add(frozenset(pins))

power = ['J1.6', 'C9.1', 'R54.2']
ground = ['J1.1', 'J2.2', 'C9.2', 'R51.2', 'R52.2', 'R53.2']
net('J1.7', 'J2.1')
net('J1.2', 'R51.1', 'U8.14')
for j, pin in enumerate((11, 12, 13), 3):
    net(f'J1.{j}', f'R{49+j}.1', *(f'U{i}.{pin}' for i in range(1, 9)))
net('U1.9')
r = 0
for i in range(1, 9):
    if i > 1:
        net(f'U{i}.9', f'U{i-1}.14')
    power.extend([f'U{i}.16', f'U{i}.10', f'C{i}.1'])
    ground.extend([f'U{i}.8', f'C{i}.2', f'DS{i}.3', f'DS{i}.8'])
    for q, segment in zip([15,1,2,3,4,5,6,7], [7,6,4,2,1,9,10,5]):
        source, target = f'U{i}.{q}', f'DS{i}.{segment}'
        if (i == 2) == (segment == 5):
            r += 1
            net(source, f'R{r}.1')
            net(target, f'R{r}.2')
        else:
            net(source)
            net(target)
net(*ground)
net(*power)
assert r == 50 and actual == expected, actual ^ expected

with ZipFile(base.parent/'WL-035-A-fab.zip') as fab:
    assert fab.testzip() is None
    assert {Path(f).suffix for f in fab.namelist()} == {
        '.gtl','.gtp','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl','.gbrjob'}
    paste=fab.read("WL-035-F_Paste.gtp").decode()
    edge=fab.read("WL-035-Edge_Cuts.gm1").decode()
    drill = fab.read('WL-035.drl').decode()
    blocks = re.split(r'^T[1234]$', drill, flags=re.M)[1:]
    assert [block.count('\nX') for block in blocks] == [132,210,9,4]
    assert re.findall(r'^T\d+C([\d.]+)', drill, re.M) == ['0.400','0.900','1.000','3.400']
    holes = {(round(float(x)+4,2),round(96.52-float(y)+4,2))
             for x,y in re.findall(r'X([\d.]+)Y([-\d.]+)',blocks[-1])}

# Check the actual milled contours, independent of the OpenSCAD variables.
from collections import Counter
case = Path("hardware/v3")/'case'
lines = (case/'cut.dxf').read_text().splitlines()
points = [(float(lines[i+1]),float(lines[i+3])) for i in range(0,len(lines),2)
          if lines[i].strip() == '10']
for x,y in holes | {(189.42,19.24)}:
    radius = 1.8 if (x,y) in holes else 6.15
    assert sum(abs(((a-x)**2+(104.52-b-y)**2)**.5-radius)<.002 for a,b in points)==72
verts = [tuple(map(float,line.split()[1:])) for line in
         (case/'tray.stl').read_text().splitlines() if line.strip().startswith('vertex')]
edges = Counter()
for i in range(0,len(verts),3):
    a,b,c = verts[i:i+3]
    edges.update([(a,b),(b,c),(c,a)])
assert all(n == 1 and edges[b,a] == 1 for (a,b),n in edges.items())
assert [max(axis) for axis in zip(*verts)] == [211.2,104.52,41.6]
for x,y in holes:
    ring = {(a,b) for a,b,z in verts if z==10 and
            abs(((a-x)**2+(104.52-b-y)**2)**.5-1.8)<.002}
    assert len(ring)==72

import csv
import sys
from decimal import Decimal as D
if not __debug__:
    raise SystemExit('Enable assertions')
with TemporaryDirectory() as tmp:
    pos=Path(tmp)/'pos.csv'
    cli('pcb','export','pos','--side','front','--format','csv','--units','mm',
        '--use-drill-file-origin','--smd-only','-o',pos,pcb)
    with pos.open() as f:
        smd={p['Ref']:p for p in csv.DictReader(f)}
    def netlist(path):
        xml=Path(tmp)/'board.xml'
        cli('sch','export','netlist','--format','kicadxml','-o',xml,path)
        doc=ET.parse(xml)
        return ({p.get('ref'):p.findtext('value') for p in doc.findall('components/comp')},
                {n.get('name'):{(p.get('ref'),p.get('pin')) for p in n} for n in doc.findall('nets/net')})
    assert netlist(sch)==netlist('hardware/v3/WL-03.kicad_sch')
assert len(smd)==62
assert set(re.findall(r'X(\d+)Y(\d+)D0[12]',edge))=={(x,y) for x in ('0','203200000') for y in ('0','96520000')}
assert paste.count('D03*')==124 and '%FSLAX46Y46*%' in paste
flashes=dict(re.findall(r'%TO.C,(\w+)\*%\n(.*?)%TD',paste,re.S))
assert flashes.keys()==smd.keys()
cpl=[['Designator','Mid X','Mid Y','Layer','Rotation']]
for ref,p in smd.items():
    assert p['Side']=='top' and D(p['Rot'])==0 and p['Package']==ref[0]+'0805'
    x,y=D(p['PosX']),D(p['PosY'])
    assert {(D(u)/1000000,D(v)/1000000) for u,v in re.findall(r'X(\d+)Y(\d+)D03',flashes[ref])}=={(x-1,y),(x+1,y)}
    cpl.append([ref,f'{x:.3f}mm',f'{y:.3f}mm','Top','0'])
bom=[['Comment','Designator','Footprint','LCSC Part #','Manufacturer Part Number','Quantity']]
with open('hardware/driver/modules/V3-study-only.csv') as f:
    for item in csv.DictReader(f):
        refs=item['Designator'].split(',')
        assert len(refs)==int(item['Qty'])
        assert all(smd[r]['Val']==item['Original'] for r in refs)
        comment={'1k':'1k 1%','10k':'10k 1%','100n':'100nF X7R 50V'}[item['Original']]
        bom.append([comment,item['Designator'],'0805',item['JLCPCB Part #'],item['MPN'],item['Qty']])
assert Counter(r for row in bom[1:] for r in row[1].split(','))==Counter(smd.keys())
for suffix,rows in [('BOM',bom),('CPL',cpl)]:
    path=base.parent/f'WL-035-A-{suffix}.csv'
    if '--write' in sys.argv:
        with path.open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    with path.open() as f:
        assert list(csv.reader(f))==rows
print('PASS: V3 nets and values, 62 placements, 124 paste flashes, 219 THT holes, case registration')
