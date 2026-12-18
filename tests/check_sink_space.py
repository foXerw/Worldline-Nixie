"""Check P0 pad-spacing hypotheses with KiCad 9. No production footprints emitted."""
import csv
import json
import math
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
DRIVER=ROOT/'hardware/driver'
if not __debug__:
    raise SystemExit("Assertions are required")


def check():
    source=(DRIVER/'WL-001-K.kicad_pcb').read_text()
    rules=json.loads((DRIVER/'WL-001-K.kicad_pro').read_text())
    gap=rules['board']['design_settings']['rules']['min_clearance']
    assert gap==1.2
    # Read the design's actual Dwgs.User allocation centres, not an ideal pitch.
    cells={int(n):(float(x),float(y)) for n,x,y in
           re.findall(r'\(gr_text "Q(\d+)" \(at ([\d.]+) ([\d.]+)\) \(layer "Dwgs.User"\)',source)}
    assert set(cells)==set(range(1,72))
    data=list(csv.DictReader((DRIVER/'interface.csv').open()))
    # On the right bank rotate the whole package 180 degrees. C faces its own J.
    coords={}
    for r in data:
        if r['function'].startswith('Q'):
            n=int(r['function'][1:].split('.')[0])
            x,y=cells[n]
            dx=30+float(r['x_mm'])-x
            assert abs(abs(dx)-7.13)<.001 and abs(y-55-float(r['y_from_rear_mm']))<.001
            coords[n]=(x,y,1 if dx>0 else -1)
    assert len(coords)==71
    for pitch,diameter,hole,expect_fit in [(2.54,1.5,.8,False),(2.8,1.5,.9,True)]:
        # Every trial pad has an independent net. Do not let equal-net exemptions
        # conceal a spacing conflict. Board is discarded when the check exits.
        pads=[]
        nets=[]
        code=max(map(int,re.findall(r'\(net (\d+) "',source)))
        for n,(x,y,side) in coords.items():
            for pin,offset in enumerate((-pitch,0,pitch),1):
                code+=1
                label=f'P{n}_{pin}'
                nets.append(f'(net {code} "{label}")')
                pads.append(f'(pad "{label}" thru_hole circle (at {x+offset*side:.4f} {y:.4f}) '
                            f'(size {diameter} {diameter}) (drill {hole}) '
                            f'(layers "*.Cu" "*.Mask") (net {code} "{label}"))')
        assert len(pads)==213
        board=source.replace('(net 0 "")','(net 0 "")\n'+'\n'.join(nets),1).rstrip()[:-1]
        board+='(footprint "P0_PROBE" (layer "F.Cu") (at 0 0) (attr board_only exclude_from_bom) '
        board+='\n'.join(pads)+'))'
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'trial.kicad_pcb'
            path.write_text(board)
            path.with_suffix('.kicad_pro').write_text(json.dumps(rules))
            out=Path(tmp)/'result.json'
            subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-error',
                            '-o',out,path],check=True,stdout=subprocess.DEVNULL)
            report=json.loads(out.read_text())
            issues=report['violations']
            assert not report['unconnected_items']
            assert all(v['type']=='clearance' for v in issues),issues[:1]
            assert (not issues)==expect_fit and (pitch-diameter>=gap)==expect_fit
            if issues:
                failed=set()
                for issue in issues:
                    for item in issue['items']:
                        failed.update(map(int,re.findall(r'P(\d+)_',item['description'])))
                assert failed==set(cells)
            print(f'{pitch:g} mm pitch, {diameter:g} mm pad: gap {pitch-diameter:.2f}, '
                  f'KiCad errors {len(issues)}; planar screen only')
    # KiCad SOT-23 geometry: 1.475 x .60 rounded pads at +/- .9375.
    # Nearest opposing corners, including 0.15 mm radii.
    distance=math.hypot(1.875-1.475+.30,.95-.60+.30)-.30
    assert distance<gap
    print(f'SOT-23 opposing pad gap {distance:.3f} mm')
    assert 2*2.8+1.5<=7.4 and 4.19<=4.6
    assert 5.33+6.35>10  # conservative stand-off scenario, not a vendor minimum
    print('PASS: 71 centres, 213 simulated pads. No formed-lead or electrical approval.')


if __name__=='__main__':
    check()
