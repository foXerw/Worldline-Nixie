"""Run with /usr/bin/python3 (KiCad 9 pcbnew). All dimensions in mm."""
import csv
import subprocess
import sys
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
root = Path(__file__).resolve().parents[1]
base = root/'hardware/driver/WL-001-K'
upper = root/'hardware/display/WL-001-D'
tmp = root/'build'
tmp.mkdir(exist_ok=True)

def cad(*args):
    subprocess.run(['kicad-cli', *args], check=True)

def load(project):
    pcb = project.with_suffix('.kicad_pcb')
    sch = project.with_suffix('.kicad_sch')
    cad('sch','erc','--exit-code-violations','-o',tmp/(project.name+'.erc'),sch)
    cad('pcb','drc','--schematic-parity','--exit-code-violations',
        '-o',tmp/(project.name+'.drc'),pcb)
    xml = tmp/(project.name+'.xml')
    cad('sch','export','netlist','--format','kicadxml','-o',xml,sch)
    nets = {n.get('name'):{p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in ET.parse(xml).findall('nets/net')}
    board = pcbnew.LoadBoard(str(pcb))
    box = board.GetBoardEdgesBoundingBox()
    width, depth = [round(pcbnew.ToMM(v)) for v in (box.GetWidth(),box.GetHeight())]
    assert (width,depth)==(236,52 if project==upper else 100)
    cx,cy = box.GetCenter()
    pads = {}
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        if ref[0] not in 'JH':
            continue
        for p in fp.Pads():
            x,y=p.GetPosition()
            key=ref+'.'+p.GetNumber() if ref.startswith('J') else ref
            assert key not in pads
            pads[key]=(round(pcbnew.ToMM(x-cx)+118,4),round(pcbnew.ToMM(y-cy)+50,4),
                       pcbnew.ToMM(p.GetDrillSize().x),p.GetNetname())
    return board,nets,pads

carrier,d,up=load(upper)
driver,k,low=load(base)
assert len(low)==83 and up==low
assert not list(driver.GetTracks()) and not list(driver.Zones())
assert {(x,y) for key,(x,y,drill,n) in low.items() if key.startswith('H') and drill==3.2} == {
    (5,29),(231,29),(231,71),(5,71)}
with (root/'hardware/v4/channels.csv').open() as f:
    channels=list(csv.DictReader(f))
assert len(channels)==71
rows=[['ref','x_mm','y_from_rear_mm','drill_mm','net','source','function']]
for i in range(1,9):
    name=f'/V{i}_A'
    assert d[name]=={f'J{i}.1',f'V{i}.1'}
    assert k[name]=={f'J{i}.1',f'A{i}.4'}
    for pin,label in [(1,'HVB'),(2,'PERMIT'),(3,'HRET')]:
        assert f'A{i}.{pin}' in k['/'+label]
for n,ch in enumerate(channels,1):
    name=ch['display_net']
    assert d[name]=={ch['display_link'],ch['position']+'.'+ch['tube_pin']}
    assert k[name]=={ch['display_link'],f'Q{n}.3'}
    assert k[f'/S{n}']=={f'Q{n}.1',ch['driver']+'.'+str(8+(n-1)%8)}
    assert ch['output']=='Q'+'ABCDEFGH'[(n-1)%8]
    assert f'Q{n}.2' in k['/HRET']
assert k['/B0']=={'X1.5','U1.1'} and k['/B9']=={'U9.7','X1.4'}
for i in range(1,10):
    if i<9:
        assert k[f'/B{i}']=={f'U{i}.7',f'U{i+1}.1'}
    for pin,label in enumerate(('CLK','LAT','PERMIT','AUX','HRET'),2):
        assert f'U{i}.{pin}' in k['/'+label]
assert any(nodes=={'U9.15'} for nodes in k.values())
for name,expected in {'PERMIT':'X2.6','CUT':'X2.7 X3.2','HVB':'X3.4 X4.1',
                      'RESIDUAL':'X4.3 X5.5','LOOP':'X2.2 X5.4','VALID':'X1.8 X2.1',
                      'SENSE':'X2.3 X3.5','FRAME':'X1.1 X5.3'}.items():
    assert {node for node in k['/'+name] if node.startswith('X')}==set(expected.split())
for key,(x,y,drill,name) in sorted(low.items()):
    if name:
        assert key in d[name] and key in k[name] and drill==1.05
        a,=d[name]-{key}
        b,=k[name]-{key}
    else:
        assert key.startswith('H')
        a=b='mount'
    rows.append([key,str(x),str(y),str(drill),name,a,b])
csvfile=base.parent/'interface.csv'
if '--write' in sys.argv:
    with csvfile.open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
with csvfile.open() as f:
    assert list(csv.reader(f))==rows
print("PASS: 79 electrodes, 4 mounts, 71 switch commands, latch order, protection interfaces")
