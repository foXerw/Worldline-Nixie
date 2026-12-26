"""Generate 1:1 coordinate drawings from the manufacturing dimensions in make.py."""
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
exec(Path('make.py').read_text().split('for name,s in pieces.items():')[0])
Path('drawings').mkdir(exist_ok=True)
def text(x,y,t,h=3.6):
    s.append(f'<text x="{x}" y="{y}" font-size="{h}" fill="#173242" stroke="none">{t}</text>')
def rect(x,y,w,h,r=0):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>')
def line(x,y,u,v):
    s.append(f'<path d="M{x} {y} L{u} {v}" stroke="#488188"/>')
for n,(name,obj) in enumerate(pieces.items(),1):
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297"><g stroke="#172d37" fill="none" stroke-width=".22" font-family="sans-serif">']
    rect(8,8,404,281)
    text(18,22,'WL–056   /   C     •     '+name,7)
    text(286,21,'mm    /    1 : 1    /    TOP +Z    /    A3',4.5)
    bb=obj.BoundingBox()
    w,h,t=[round(v,2) for v in [bb.xlen,bb.ylen,bb.zlen]]
    text(18,34,f'X × Y × Z     {w:g} × {h:g} × {t:g}     /     '+['G10   BLACK   NO COPPER','ABS   BLACK','6061-T6   BRUSHED','ABS   DARK GREEN','WALNUT   OIL   x2','ABS   FIT CHECK ONLY'][n-1],4.6)
    x,y=28,169
    rect(x,y-h,w,h,1.5 if n==5 else 0)
    text(x,183,'O (0,0)     → X     FRONT     /     Y ↑ REAR')
    text(x+w/2,165-h,f'{w:g}')
    text(13,y-h/2,f'{h:g}')
    line(x,161-h,x+w,161-h);line(24,y,24,y-h)
    for u in [x,x+w]:line(u,159-h,u,164-h)
    for v in [y,y-h]:line(21,v,26,v)
    table=[]
    def pattern(letter,pts,d):
        for i,(u,v) in enumerate(pts):
            v-=48.5 if n in [4,6] else 0
            s.append(f'<circle cx="{x+u}" cy="{y-v}" r="{d/2}"/>')
            line(x+u-2,y-v,x+u+2,y-v);line(x+u,y-v-2,x+u,y-v+2)
            table.append(f'{letter}{i+1:02}     {u:6g}     {v:6g}      {d:g}')
            text(x+u+2.5 if u<260 and letter!='K' else x+u-10,y-v+1,f"{letter}{i+1:02}",2.6)
    if n==2:
        rect(38,59,256,100,7)
        text(75,110,'THRU POCKET    X10…266    Y10…110    4 × R7',4.4)
        for u in [152,180]:line(u,49,u,59)
        text(28,195,'REAR WALL     /     X increasing right (view from inside)    /    Z local from ring bottom')
        rect(28,201,276,50);rect(152,220,28,20,4)
        text(40,230,'USB   28 × 20   R4   THRU 10     X138   Z21')
    if n in [1,2,3]:pattern('A',front,3.8)
    if n in [1,2,4,6]:pattern('B',rear,3.8)
    if n==1:pattern('P',posts,3.4)
    if n==3:
        for key,(u,v,d) in zip('JME',controls):pattern(key,[(u,v)],d)
        pattern('K',[(131.90,26)],2.39)
        text(28,203,'K01 = standard locking ring, 6.10 left of M01. K01 to M01 pitch ±0.05. No small ring.')
        text(28,214,'J01 Ø16.10 +0.10/0    M01 Ø6.35 +0.10/0    K01 Ø2.39 +0.10/0    E01 Ø7.20 +0.10/0')
        text(28,225,'Local callouts override general tolerance. All critical sizes after anodizing. Confirm on coupon.')
    if n==6:
        pattern('S',display,3.5);pattern('V',tubes,23)
        text(28,205,'Trial lid only. Replaces 04. Do not energize tubes.')
    if n==5:text(60,120,'4 × R1.5 on edges parallel to Z.   Grain along Y.   Bond using 0.3 mm tape.')
    if table:
        text(318,47,'ID          X           Y         Ø THRU',4)
        s.append('<g font-family="monospace" xml:space="preserve">')
        for j,row in enumerate(table):text(318,56+j*8,row,3.55)
        s.append('</g>')
    text(18,266,'General ±0.20    /    hole centres ±0.10 per axis    /    holes +0.15, −0.00    /    after finish    /    deburr 0.2 max',4)
    text(18,280,'Check 50 mm scale before using as a template. STEP controls geometry. Review first article before release.')
    line(341,278,391,278);line(341,276,341,280);line(391,276,391,280)
    Path('drawings/'+name+'.svg').write_text('\n'.join(s+['</g></svg>']))
