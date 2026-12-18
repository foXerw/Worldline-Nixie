"""Run from the repository root with KiCad 9 and Python 3."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re

base = Path('hardware/v3/WL-03')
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

with ZipFile(base.parent/'WL-03-A-fab.zip') as fab:
    assert fab.testzip() is None
    assert {Path(f).suffix for f in fab.namelist()} == {
        '.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl','.gbrjob'}
    drill = fab.read('WL-03.drl').decode()
    blocks = re.split(r'^T[1234]$', drill, flags=re.M)[1:]
    assert [block.count('\nX') for block in blocks] == [82,334,9,4]
    assert re.findall(r'^T\d+C([\d.]+)', drill, re.M) == ['0.400','0.900','1.000','3.400']
    holes = {(round(float(x)-30+4,2),round(-float(y)-79+4,2))
             for x,y in re.findall(r'X([\d.]+)Y([-\d.]+)',blocks[-1])}

# Check the actual milled contours, independent of the OpenSCAD variables.
from collections import Counter
case = base.parent/'case'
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
print('WL-03 A OK: 50 segments, 343 component holes, 4 tray/lid mounts, 1 button')
