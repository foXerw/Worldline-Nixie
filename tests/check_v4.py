"""Cross-check the logic fixture against the actual WL-001-D schematic."""
import csv
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re
import sys

base = Path('hardware/v4/WL-04-L')
def cli(*args):
    run(['kicad-cli', *args], check=True)

def nets(path, tmp):
    file = Path(tmp)/'net.xml'
    cli('sch','export','netlist','--format','kicadxml','-o',file,path.with_suffix('.kicad_sch'))
    return {net.get('name'): frozenset(node.get('ref')+'.'+node.get('pin')
                                        for node in net.findall('node'))
            for net in ET.parse(file).findall('nets/net')}

with TemporaryDirectory() as tmp:
    cli('sch','erc','--exit-code-violations','-o',tmp+'/erc',base.with_suffix('.kicad_sch'))
    cli('pcb','drc','--all-track-errors','--schematic-parity','--exit-code-violations',
        '-o',tmp+'/drc',base.with_suffix('.kicad_pcb'))
    display = nets(Path('hardware/display/WL-001-D'),tmp)
    fixture = nets(base,tmp)

expected = set()
def net(*pins):
    expected.add(frozenset(pins))

power=['J1.6','R75.2','C10.1']
ground=['J1.1','R72.2','R73.2','R74.2','R76.2','C10.2']
net('J1.2','U1.14','R72.1')
net('J1.7','U9.9','R76.1')
net('U9.7')
for j,pin in enumerate((11,12,13),3):
    net(f'J1.{j}',f'R{70+j}.1',*(f'U{i}.{pin}' for i in range(1,10)))
for i in range(1,10):
    power.extend([f'U{i}.16',f'U{i}.10',f'C{i}.1'])
    ground.extend([f'U{i}.8',f'C{i}.2'])
    if i<9:
        net(f'U{i}.9',f'U{i+1}.14')

rows=[['LED','driver','output','IC_pin','position','symbol','tube_pin','display_link','display_net']]
for pos in range(1,9):
    for pin in ([2] if pos==2 else range(3,13)):
        n=len(rows)
        chip,bit=divmod(n-1,8)
        chip+=1
        ic_pin=[15,1,2,3,4,5,6,7][bit]
        net(f'U{chip}.{ic_pin}',f'R{n}.1')
        net(f'R{n}.2',f'D{n}.2')
        ground.append(f'D{n}.1')
        symbol='PL' if pos==2 else 'K'+str((pin-2)%10)
        label=f'/V{pos}_{symbol}'
        link=f'J{pos}.{2 if pos==2 else pin-1}'
        assert display[label]=={f'V{pos}.{pin}',link}
        rows.append([f'D{n}',f'U{chip}','Q'+'ABCDEFGH'[bit],str(ic_pin),
                     f'V{pos}',symbol,str(pin),link,label])
net(*power)
net(*ground)
assert set(fixture.values()) == expected and len(fixture)==158
assert len(rows)==72
table=base.parent/'channels.csv'
if sys.argv[1:]==['--write-table']:
    with table.open('w',newline='') as fp:
        csv.writer(fp,lineterminator='\n').writerows(rows)
with table.open() as fp:
    assert list(csv.reader(fp))==rows

with ZipFile(base.parent/'WL-04-L-A-fab.zip') as fab:
    assert fab.testzip() is None
    assert {Path(f).suffix for f in fab.namelist()} == {
        '.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl','.gbrjob'}
    drill=fab.read('WL-04-L.drl').decode()
    assert re.findall(r'^T\d+C([\d.]+)',drill,re.M)==['0.400','0.900','1.000']
    assert [s.count('\nX') for s in re.split(r'^T[123]$',drill,flags=re.M)[1:]]==[161,458,7]
print('PASS: 71 logical counterparts, 465 component holes, 161 vias')
