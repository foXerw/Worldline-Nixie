"""P3 desk study. No device I/O. Run with KiCad 9 installed."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
d=root/'hardware/driver'
study=d/'modules'
if not __debug__:
    raise RuntimeError('enable assertions')
with (d/'interface.csv').open() as f:
    pins=list(csv.DictReader(f))
with (root/'hardware/v4/channels.csv').open() as f:
    lights=list(csv.DictReader(f))
cfg=json.loads((d/'WL-001-K.kicad_pro').read_text())
edge=cfg['board']['design_settings']['rules']['min_copper_edge_clearance']
with tempfile.TemporaryDirectory() as tmp:
    def export(board):
        xml=Path(tmp)/'board.xml'
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml',
                        '-o',xml,root/board],check=True)
        return ET.parse(xml)
    components={c.get('ref'):(c.findtext('value'),c.findtext('footprint'))
                for c in export('hardware/v3/WL-03.kicad_sch').findall('components/comp')}
    nets={x.get('name'):{p.get('ref')+'.'+p.get('pin') for p in x}
          for x in export('hardware/display/WL-001-D.kicad_sch').findall('nets/net')}

def verify(name,rows):
    path=study/name
    if '--write' in sys.argv:
        with path.open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)
    with path.open() as f:
        assert list(csv.reader(f))==rows

# Exixe byte indices are command-field identifiers, not a wiring map.
rows=[['zone','position','center_mm','role','P0_contacts','P0_analog_channels',
       'BCD_model','exixe_field_index','demo']]
for i,char in enumerate('1.048596',1):
    contacts=[r for r in pins if r['ref'].startswith(f'J{i}.')]
    group=[r for r in lights if r['position']==f'V{i}']
    assert len(contacts)==(2 if i==2 else 11)
    assert len(group)==len(contacts)-1
    for item in contacts:
        assert nets[item['net']]=={item['ref'],item['source']}
    for r in group:
        assert r['display_link'] in nets[r['display_net']]
    assert {r['symbol'] for r in group}==({'PL'} if i==2 else {f'K{x}' for x in range(10)})
    rows.append([f'M{(i+1)//2}',f'V{i}',str(20+28*(i-1)),'point' if i==2 else 'digit',
                 str(len(contacts)),str(len(group)),'separate' if i==2 else format(int(char),'04b'),
                 '11' if i==2 else str(int(char) or 10),char])
verify('zones.csv',rows)

# Counterfactual straight cuts in P0. Round and square pads have the same X extent.
pad_sizes=[]
for f in (d/'WL.pretty').glob('Link*.kicad_mod'):
    import re
    pad_sizes.extend(re.findall(r'\(pad .*?\(size ([0-9.]+) ',f.read_text()))
assert len(pad_sizes)==13 and {float(v) for v in pad_sizes}=={1.95}
for i in range(1,8):
    seam=20+28*(i-1)+14
    near=min(abs(float(p['x_mm'])-seam)-.975 for p in pins if p['ref'].startswith('J'))
    assert abs(near-1.595)<.001 and near<edge
assert 7*28+20==216 and 216<=236 and 40<=52
# Candidate substitutions only, with the real V3 THT references as input.
parts=[['Status','Original','Designator','Qty','Proposed footprint','MPN','JLCPCB Part #']]
for prefix,first,last,value,mpn,code in [
        ('R',1,50,'1k','0805W8F1001T5E','C17513'),
        ('R',51,54,'10k','0805W8F1002T5E','C17414'),
        ('C',1,8,'100n','CC0805KRX7R9BB104','C49678')]:
    refs=[f'{prefix}{n}' for n in range(first,last+1)]
    for ref in refs:
        assert components[ref]==(value,'WL:Axial' if prefix=='R' else 'WL:Disc')
    parts.append(['STUDY ONLY - NEW PCB REQUIRED',value,','.join(refs),str(len(refs)),
                  '0805',mpn,code])
verify('V3-study-only.csv',parts)
print('PASS: 79 contacts / 71 cathodes, 7 seam conflicts, 62 proposed V3 SMD positions')
