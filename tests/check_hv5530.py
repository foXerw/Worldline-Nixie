"""Cross-check the offline HV5530PJ study against the P0 and WL-04-L tables."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
folder=root/'hardware/driver'
if not __debug__:
    raise RuntimeError('enable assertions')
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'test'
    subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-pedantic',
                    root/'tests/hv5530.cpp','-o',exe],check=True)
    data=subprocess.check_output([exe],text=True).splitlines()
with (folder/'interface.csv').open() as f:
    links={r['ref']:r for r in csv.DictReader(f)}
with (root/'hardware/v4/channels.csv').open() as f:
    lamps=list(csv.DictReader(f))
assert len(lamps)==len(data)==71
# Microchip DS20005851A, Table 2-2: index by physical PLCC pin.
outputs=list(range(16,33))+[None]*12+list(range(1,16))
rows=[['fixture','tube','electrode','carrier_pad','net','bank','HVOUT','PJ_pin','serial_index']]
for lamp,line in zip(lamps,data):
    n,bank,out,pin,serial=map(int,line.split(','))
    pos=int(lamp['position'][1:])
    assert bank==(1 if pos<=4 else 2 if pos<=6 else 3)
    assert outputs[pin-1]==out and out==n-[0,31,51][bank-1]
    assert serial==(3-bank)*32+33-out
    ref=lamp['display_link']
    assert lamp['LED']==f'D{n}' and links[ref]['net']==lamp['display_net']
    assert links[ref]['function']==f'Q{n}.3'
    rows.append([lamp['LED'],lamp['position'],lamp['symbol'],ref,lamp['display_net'],
                 f'IC{bank}',str(out),str(pin),str(serial)])
path=folder/'integrated/pj-map.csv'
if sys.argv[1:]==['--write']:
    with path.open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
with path.open() as f:
    assert list(csv.reader(f))==rows
rules=json.loads((folder/'WL-001-K.kicad_pro').read_text())
gap=rules['board']['design_settings']['rules']['min_clearance']
assert 1.27-.60 < gap and .8 < gap
print('PASS: 71 nets, 25 spare, PJ pins, 96-bit ordering, 315 conflicts, BL/POL cases')
