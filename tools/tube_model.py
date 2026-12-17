"""Regenerate the approximate IN-14 mechanical envelope with CadQuery 2.x.

Use millimetres. The PCB is the XY plane at z=0. The viewer is on the
negative Y side. This model gives no insulation or manufacturing guarantees.
"""
from pathlib import Path
from math import cos, sin, tau
import cadquery as cq

DEST = Path(__file__).resolve().parents[1] / 'hardware/display/IN-14.step'
assembly = cq.Assembly(name='IN14-envelope')
brass = cq.Color(.70, .56, .29)
steel = cq.Color(.32, .34, .37)
glass = cq.Color(.69, .85, .91, .23)


def cylinder(x, y, z, radius, height):
    return cq.Workplane("XY", origin=(x, y, z)).circle(radius).extrude(height)


# The glass starts 6 mm above the carrier. Model a smooth shoulder and tip.
bulb = (cq.Workplane("XZ")
        .moveTo(0, 6).lineTo(7.5, 6).threePointArc((8.9142, 6.586), (9.5, 8))
        .lineTo(9.5, 49).threePointArc((8.3284, 51.8284), (5.5, 53))
        .lineTo(3, 53).lineTo(1.5, 56.5).lineTo(.8, 60.5)
        .lineTo(0, 60.5).close().revolve(360, (0, 0), (0, 1)))
assembly.add(bulb, name='Glass', color=glass)
for i in range(13):
    a = tau * i / 13
    lead = cylinder(-5.75 * sin(a), 5.75 * cos(a), -2.6, .25, 8.6)
    assembly.add(lead, name=f'Pin{i + 1}', color=brass)

# Internal shapes show orientation and digit height only.
for z in (15, 39):
    assembly.add(cylinder(0, 0, z, 7.9, .55), name=f'Plate{z}', color=steel)
for x in (-7, 7):
    assembly.add(cylinder(x, 0, 15, .35, 24), name=f'Support{x}', color=steel)
screen = cq.Workplane("XY", origin=(0, 3.8, 27)).box(12, .4, 21)
assembly.add(screen, name='Back', color=steel)
for z in (18, 36):
    bar = cq.Workplane("XY", origin=(0, -3.3, z)).box(11, .35, .4)
    assembly.add(bar, name=f'DigitLimit{z}', color=brass)
assembly.export(str(DEST))
