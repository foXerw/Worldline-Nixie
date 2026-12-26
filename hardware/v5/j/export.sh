#!/bin/bash
set -eu
d=$(mktemp -d)
python3 circuits.py
for n in G Q DA DB; do
 kicad-cli sch erc --exit-code-violations "$n.kicad_sch" -o "$d/$n.erc" > "$d/$n.log"
 tail -1 "$d/$n.erc"
 kicad-cli sch export netlist --format kicadxml "$n.kicad_sch" -o "$d/$n.xml"
 kicad-cli sch export pdf "$n.kicad_sch" -o "$d/$n.pdf"
done
pdfunite "$d/G.pdf" "$d/Q.pdf" "$d/DA.pdf" "$d/DB.pdf" WL-05-J.pdf
python3 verify.py "$d"
for n in WJ-D WJ-M3; do
 b=$n.kicad_pcb
 kicad-cli pcb drc "$b" --exit-code-violations -o "$d/$n.rpt"
 kicad-cli pcb export pdf -l F.Cu,F.Silkscreen,Edge.Cuts --drill-shape-opt 2 -o "$n.pdf" "$b"
 kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Paste,F.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o "$d/$n/" "$b"
 kicad-cli pcb export drill -o "$d/$n/" "$b"
 (cd "$d/$n"; zip -q "$d/$n-review.zip" *)
 cp "$d/$n-review.zip" .
done
/usr/bin/python3 inspect_pcb.py "$d"
python3 model.py
python3 test_controller.py
python3 handoff.py
