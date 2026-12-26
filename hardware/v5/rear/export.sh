#!/bin/bash
set -eu
d=$(mktemp -d)
for n in WL-05-M2 WL-05-R WL-05-S; do
 b=$n.kicad_pcb
 kicad-cli pcb drc "$b" --exit-code-violations -o "$d/$n.rpt"
 kicad-cli pcb export pdf -l F.Cu,F.Silkscreen,Edge.Cuts --drill-shape-opt 2 -o "$n.pdf" "$b"
 kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Paste,F.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o "$d/$n/" "$b"
 kicad-cli pcb export drill -o "$d/$n/" "$b"
 zip -jq "$n-review.zip" "$d/$n/"*
 kicad-cli pcb export pos --format csv --units mm --smd-only -o "$d/$n.csv" "$b"
 awk -F, 'BEGIN{print "Designator,Mid X,Mid Y,Layer,Rotation"} /^"[RDFUC][0-9]/{gsub(/"/,"");print $1","$4"mm,"$5"mm,Top,"$6}' "$d/$n.csv" > "$n-CPL.csv"
done
