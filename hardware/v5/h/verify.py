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
