"""Dimensioned plan from the as-modeled bounding boxes, in millimetres."""
from case import model
from pathlib import Path
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 478"><rect width="420" height="478" fill="#f3f6f8"/><g font-family="sans-serif" text-anchor="middle" fill="#183242">']
def text(x,y,t,size=7,c='#183242'):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{t}</text>')
def obj(key,label,c):
    b=model.objects[key].obj.val().BoundingBox()
    x,y=b.xmin+128,409-b.ymax
    out.append(f'<rect x="{x}" y="{y}" width="{b.xlen}" height="{b.ylen}" rx="2" fill="{c}" stroke="#263943" stroke-width=".6"/>')
    if label:text(x+b.xlen/2,y+b.ylen/2+2,label,6 if b.xlen<60 else 8,'white')
text(210,19,'WL-05 H   /   PLAN     ·     320 × 380 × 161 mm',11)
text(210,35,'REAR    /    24 V CONTROL',7)
obj('base','','#dae3e8')
for k,l in [('G9SP_N20S','G9SP-N20S'),('DDR30G12','DDR-30'),('relay_sockets','K1   K2')]:obj(k,l,'#34506a')
for i in ('0','1'):
    obj('cable'+i,'M20','#8797a2')
    obj('D4SL'+i,'D4SL-N','#a6432a')
    obj('NK1'+i,'','#dfb381')
for k,l in [('Q_zone','Q'),('DB_zone','DA + DB'),('rear',''),('main',''),('display','T')]:obj(k,l,'#176b68' if k!='display' else '#449888')
for k,l in [('SKM15','PS1'),('C03','C03'),('sense','S')]:obj(k,l,'#283c4a')
text(210,320,'M2',9,'white')
obj('tube_envelope','','#fea64f')
text(217,376,'1',10)
text(210,441,'FRONT    /    IN-14',8)
text(210,461,'ENVELOPES ONLY    ·    COVER HIDDEN    ·    NOT A DRILL TEMPLATE',6)
Path('plan.svg').write_text('\n'.join(out+['</g></svg>']))
