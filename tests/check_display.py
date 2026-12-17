"""Check the actual KiCad XML netlist and physical board against IN-14 pin numbers.

Run with a Python interpreter that provides KiCad 9 pcbnew, e.g.
    /usr/bin/python3 tests/check_display.py
"""
from pathlib import Path
import math
import subprocess
import xml.etree.ElementTree as ET
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
BUILD.mkdir(exist_ok=True)
BASE = ROOT / 'hardware/display/WL-001-D'
SCH = BASE.with_suffix('.kicad_sch')
PCB = BASE.with_suffix('.kicad_pcb')
NET = BUILD / 'display.xml'


def run(*args):
    subprocess.run(['kicad-cli', *args], check=True)


def check_netlist():
    run('sch', 'erc', '--exit-code-violations', '-o', BUILD / 'erc.rpt', SCH)
    run('pcb', 'drc', '--schematic-parity', '--all-track-errors',
        '--exit-code-violations', '-o', BUILD / 'drc.rpt', PCB)
    run('sch', 'export', 'netlist', '--format', 'kicadxml', '-o', NET, SCH)
    expected = {}
    open_pins = set()
    for i in range(1, 9):
        tube, link = f'V{i}', f'J{i}'
        expected[f'/{tube}_A'] = {(tube, 1), (link, 1)}
        if i == 2:
            expected['/V2_PL'] = {('V2', 2), ('J2', 2)}
            open_pins.update((tube, p) for p in range(3, 14))
        else:
            open_pins.update([(tube, 2), (tube, 13)])
            for d in range(10):
                pin = 12 if d == 0 else d + 2
                expected[f'/{tube}_K{d}'] = {(tube, pin), (link, pin - 1)}
    for net in ET.parse(NET).findall('nets/net'):
        nodes = {(n.get('ref'), int(n.get('pin'))) for n in net.findall('node')}
        if len(nodes) == 1:
            assert 'no_connect' in net.find('node').get('pintype')
            open_pins.remove(nodes.pop())
        else:
            assert nodes == expected.pop(net.get('name')), (net.get('name'), nodes)
    assert not expected and not open_pins
    print('PASS   8 independent anodes, 70 digits, 1 point, 25 intentional opens')


def check_geometry():
    board = pcbnew.LoadBoard(str(PCB))
    bounds = board.GetBoardEdgesBoundingBox()
    cx, cy = bounds.GetCenter()
    assert board.GetDesignSettings().m_MinClearance >= pcbnew.FromMM(1.20)
    assert abs(pcbnew.ToMM(bounds.GetWidth()) - 236) < .06
    assert abs(pcbnew.ToMM(bounds.GetHeight()) - 52) < .06
    assert len(board.GetFootprints()) == 20
    for i in range(1, 9):
        tube = board.FindFootprintByReference(f'V{i}')
        x, y = tube.GetPosition()
        assert y == cy and x == cx + pcbnew.FromMM(28 * (i - 4.5))
        assert len(tube.Pads()) == 13
        for pad in tube.Pads():
            px, py = pad.GetPosition()
            # Top view, front at +Y on the PCB. Pin 1 at the rear, 2 on the left.
            angle = math.tau * (int(pad.GetNumber()) - 1) / 13
            assert abs(pcbnew.ToMM(px - x) + 5.75 * math.sin(angle)) < .001
            assert abs(pcbnew.ToMM(py - y) + 5.75 * math.cos(angle)) < .001
            assert pad.GetDrillSize().x == pcbnew.FromMM(.9)
        link = board.FindFootprintByReference(f'J{i}')
        for pad in link.Pads():
            p = int(pad.GetNumber())
            px, py = pad.GetPosition()
            assert abs(pcbnew.ToMM(px - x) - (-11.43 if p <= 6 else 11.43)) < .001
            row = p - 1 if p <= 6 else 12 - p
            assert abs(pcbnew.ToMM(py - y) - 5.08 * (row - 2.5)) < .001
    print('PASS   236 x 52 mm carrier, tube pitch, all 104 tube holes and link positions')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without Python -O so that assertions are active.')
    check_netlist()
    check_geometry()
