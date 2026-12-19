"""Negative control. KiCad 9 + stock footprints. Only assigned outputs are scored."""
from pathlib import Path
import csv
import json
import os
import subprocess
import tempfile
import pcbnew as k

folder=Path(__file__).resolve().parents[1]/'hardware/driver'
library=Path(os.environ.get('KICAD9_FOOTPRINT_DIR','/usr/share/kicad/footprints'))/'Package_LCC.pretty'
with (folder/'integrated/pj-map.csv').open() as f:
    rows=list(csv.DictReader(f))
with tempfile.TemporaryDirectory() as tmp:
    target=Path(tmp)/'trial.kicad_pcb'
    b=k.BOARD()
    for i in range(1,4):
        fp=k.FootprintLoad(str(library),'PLCC-44_16.6x16.6mm_P1.27mm')
        fp.SetReference(f'IC{i}')
        fp.SetPosition(k.VECTOR2I_MM(40*i,50))
        b.Add(fp)
        for row in rows:
            if row['bank']==fp.GetReference():
                net=k.NETINFO_ITEM(b,row['net'])
                b.Add(net)
                fp.FindPadByNumber(row['PJ_pin']).SetNet(net)
    k.SaveBoard(str(target),b)
    settings=json.loads((folder/'WL-001-K.kicad_pro').read_text())
    settings['meta']['filename']='trial.kicad_pro'
    target.with_suffix('.kicad_pro').write_text(json.dumps(settings))
    result=target.with_suffix('.json')
    subprocess.run(['kicad-cli','pcb','drc','--format','json','-o',result,target],
                   check=True,stdout=subprocess.DEVNULL)
    violations=json.loads(result.read_text())['violations']
    pairs=[v for v in violations if v['type']=='clearance'
           and len(v['items'])==2 and all('/V' in p['description'] for p in v['items'])]
    if len(pairs)!=68:
        raise RuntimeError('Expected P0 gap conflicts between active outputs')
    print('EXPECTED:',len(pairs),'assigned-output clearance conflicts')
