#!/bin/bash
set -eu
cd "$(dirname "$0")"
pcb=WL056.kicad_pcb
tmp=$(mktemp -d)
kicad-cli pcb drc --exit-code-violations -o "$tmp/report" "$pcb"
kicad-cli pcb export gerbers --use-drill-file-origin -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o "$tmp/" "$pcb"
kicad-cli pcb export drill --drill-origin plot --excellon-separate-th -o "$tmp/" "$pcb"
zip -j "$tmp/WL056-A.zip" "$tmp"/WL056*.* -x '*.gbrjob'
cp "$tmp/WL056-A.zip" .
