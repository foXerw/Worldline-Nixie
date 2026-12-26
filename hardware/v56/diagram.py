from pathlib import Path
svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 690">
<rect width="1060" height="690" fill="#111a21"/>
<g fill="#f2eee5" font-family="monospace" font-size="17">''']
def txt(x,y,s,color='#f2eee5'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}">{s}</text>')
def path(d):
    svg.append(f'<path d="{d}" fill="none" stroke="#80d6bd" stroke-width="2"/>')
txt(42,48,'WL–056 A    /    XIAO ESP32C3     •     USB-C 5 V     /     SIGNAL MAP','#ffbe76')
txt(42,88,'P1 / P2 numbered from USB end.     R1–R8 = 1 kΩ.     GND = P2.2')
for i,(r,p,out,fn) in enumerate([
(1,'P1.2   D1   GPIO3','J1.1','SW1    JUMP     NO → GND'),
(2,'P1.3   D2   GPIO4','J1.2','SW2    MUTE   closed → GND'),
(3,'P1.4   D3   GPIO5','J1.3','ENC1   A'),
(4,'P1.5   D4   GPIO6','J1.4','ENC1   B        C → GND'),
(5,'P1.6   D5   GPIO7','J1.5','ENC1   PUSH     NO → GND'),
(6,'P2.4   D10  GPIO10','J2.1','BZ1    PIEZO → J2.2'),
(7,'P1.7   D6   GPIO21','J3.1','TX     RESERVED / DNP'),
(8,'P2.7   D7   GPIO20','J3.3','RX     RESERVED / DNP')]):
    y=145+i*54
    txt(42,y,p);path(f'M245 {y-6}h95v-10h70v20h-70v-10m70 0h100')
    txt(364,y,'R'+str(r),'#ffbe76');txt(525,y,out);txt(650,y,fn)
txt(42,583,'P2.2 GND  ─────  J1.6 (SW1, SW2, ENC1 C and PUSH return)  /  J2.2  /  J3.2','#80d6bd')
txt(42,624,'NC    P1.1 D0    P2.1 VBUS    P2.3 3V3    P2.5 D9    P2.6 D8')
txt(42,662,'INPUT_PULLUP on D1–D5.    J3 = 3.3 V logic only.    No power output.','#ffbe76')
Path('map.svg').write_text('\n'.join(svg+['</g></svg>']))
