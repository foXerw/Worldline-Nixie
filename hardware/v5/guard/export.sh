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
pdfunite "$d/G.pdf" "$d/Q.pdf" "$d/DA.pdf" "$d/DB.pdf" WL-05-G.pdf
python3 verify.py "$d"
