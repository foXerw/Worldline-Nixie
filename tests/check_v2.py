"""Run from the repository root with KiCad 9 and Python 3."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re

base = Path('hardware/v2/WL-02')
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

expected = [
    'J1.1 J2.2 U1.8 DS1.3 DS1.8 C1.2 R8.2 R9.2 R10.2',
    'J1.6 J2.1 U1.10 U1.16 C1.1 R11.2',
    'J1.2 R8.1 U1.14', 'J1.3 R9.1 U1.11',
    'J1.4 R10.1 U1.12', 'J1.5 R11.1 U1.13',
    'DS1.5', 'U1.7', 'U1.9'
]
for i, (q, led) in enumerate(zip([15,1,2,3,4,5,6], [7,6,4,2,1,9,10]), 1):
    expected.extend([f'U1.{q} R{i}.1', f'R{i}.2 DS1.{led}'])
diff = actual ^ {frozenset(row.split()) for row in expected}
assert not diff, diff

with ZipFile(base.parent/'WL-02-A-fab.zip') as fab:
    assert fab.testzip() is None
    assert {Path(f).suffix for f in fab.namelist()} == {
        '.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl','.gbrjob'}
    drill = fab.read('WL-02.drl').decode()
    assert [len(re.findall('^X', block, re.M)) for block in
            re.split(r'^T[123]$', drill, flags=re.M)[1:]] == [2,50,8]
    assert re.findall(r'^T\d+C([\d.]+)', drill, re.M) == ['0.400','0.900','1.000']
print('WL-02 A OK: 20 nets, 3 NC, 58 component holes, 2 vias')
