"""KiCad 9 functional terminal schematics. No footprint or production assignments."""
from uuid import uuid5,NAMESPACE_URL
from pathlib import Path
import csv
def uid(s):return str(uuid5(NAMESPACE_URL,'WL05J/'+s))
def fx(z=1.3):return f'(effects (font (size {z} {z})))'
def prop(k,v,x,y):return f'(property "{k}" "{v}" (at {x} {y} 0) {fx(1.6)})'
bom=[]; table=[];library=[]
def sheet(tag,title,cols):
    root=uid(tag);defs=[];body=[]
    def text(t,x,y,z):
        body.append(f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {z} {z}) (bold yes)) (justify left bottom)) (uuid "{uid(tag+t+str(x)+str(y))}"))')
    text('WL-05J /  '+tag+'     '+title,20,25,4)
    text('REVIEW ONLY    /    DO NOT BUILD OR ENERGIZE    /    Named nets local to each drawing    /    Port symbols use functional terminal names',20,34,1.8)
    for col,(caption,parts) in enumerate(cols):
        x=53.34+col*137.16;y=55.88
        text(caption,x-30,48,2.5)
        for ref,value,pins in parts:
            pairs=[a.split(':') for a in pins.split()]
            h=2.54*len(pairs)
            symbol=tag+'_'+ref
            pre=tag+'-'+ref
            bom.append([tag,ref,value])
            lib=[];inst=[]
            for num,(name,net) in enumerate(pairs,1):
                k=pre+str(num)+'/'+name
                dy=(num-1)*2.54
                lib.append(f'(pin passive line (at 35.56 {-dy} 180) (length 5.08) (name "{name}" {fx(1.05)}) (number "{num}" {fx(.9)}))')
                inst.append(f'(pin "{num}" (uuid "{uid(k)}"))')
                table.append([tag,ref,num,name,net])
                if net=='NC':
                    body.append(f'(no_connect (at {x+35.56} {y+dy}) (uuid "{uid(k+"nc")}"))')
                else:
                    body.append(f'(wire (pts (xy {x+35.56} {y+dy})(xy {x+43.18} {y+dy})) (stroke (width 0)(type default)) (uuid "{uid(k+"w")}"))')
                    body.append(f'(label "{net}" (at {x+43.18} {y+dy} 0) (effects (font (size 1.25 1.25)) (justify left bottom)) (uuid "{uid(k+"l")}"))')
            defs.append(f'(symbol "WL:{symbol}" (pin_names (offset 1.27)) (exclude_from_sim no)(in_bom yes)(on_board no) {prop("Reference","X",0,3)} {prop("Value",value,0,0)} (symbol "{symbol}_0_1" (rectangle (start -30.48 1.27)(end 30.48 {1.27-h})(stroke (width .22)(type default))(fill(type background)))) (symbol "{symbol}_1_1" {" ".join(lib)}))')
            body.append(f'(symbol (lib_id "WL:{symbol}") (at {x} {y} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board no)(dnp no)(uuid "{uid(pre)}") {prop("Reference",ref,x-22,y-3.1)} {prop("Value",value,x-6,y+h/2-1.27)} {" ".join(inst)} (instances (project "{tag}" (path "/{root}" (reference "{ref}")(unit 1)))))')
            y+=h+7.62
        assert y<396,(tag,col,y)
    library.extend(i.replace('"WL:', '"') for i in defs)
    Path(tag+'.kicad_sch').write_text(f'(kicad_sch (version 20250114)(generator "worldline")(uuid "{root}")(paper "A2")(title_block(title "{title}")(rev "EVT - NO POWER"))(lib_symbols {" ".join(defs)}) {" ".join(body)} (sheet_instances(path "/"(page "1"))))')
def two(ref,v,a,b):return (ref,v,'1:'+a+' 2:'+b)
def opt(ref,a,k,c,e):return (ref,'VO617A-4X017T',f'A:{a} K:{k} E:{e} C:{c}')
def out(i,an,cat,signal):
    return [opt('U'+str(i),an,cat,'OP'+str(i),'LV0'),two('R'+str(100+i),'10k','OP'+str(i),'B'+str(i)),two('R'+str(200+i),'47k','B'+str(i),'LV24'),('Q'+str(i),'BC857B',f'B:B{i} E:LV24 C:{signal}'),two('R'+str(300+i),'10k',signal,'LV0')]
sheet('G','Guard controller and power isolation',[
('01   External supply and contactors',[
('J1','GST90A24-P1M','plus:ADAPTER minus:LV0'),
('PS1','DDR-30G-12','IN+:LV24 IN-:LV0 OUT+:M2_J1 OUT-:M2_J2'),
('J2','M2 harness','J1:M2_J1 J2:M2_J2 J3:M2_J3 J4:M2_J4'),
('PS2','TSR 1-2450','IN:LV24 GND:LV0 OUT:LV5'),
('J3','DA + DB power','24:LV24 5:LV5 0:LV0'),
('K1','G7SA-2A2B DC24','A1:SO0 A2:LV0 NOa:M2_J3 NOb:MID NCa:T4 NCb:SI8'),
('K2','G7SA-2A2B DC24','A1:SO1 A2:LV0 NOa:MID NOb:M2_J4 NCa:T5 NCb:SI9'),
('D1','1N4007','K:SO0 A:LV0'),('D2','1N4007','K:SO1 A:LV0'),
('J4','Q control','ARM:SO2 Q_OK:SI12 24:LV24 0:LV0')]),
('02   Safety controller I/O',[
('U1','G9SP-N20S','V1:LV24 G1:LV0 V2:LV24 G2:LV0 '+' '.join(f'{a}{i}:{a}{i}' if i<n else f'{a}{i}:NC' for a,m,n in [('SI',20,17),('SO',8,8),('T',6,6)] for i in range(m))),
('J5','DA / DB status','A:SI10 B:SI11 STIM:SO7'),
('PB1','START NO','a:LV24 b:SI13'),('PB2','STOP NC','a:LV24 b:SI14'),('PB3','SERVICE NO','a:LV24 b:SI15'),
('J6','S diagnostic feedback','PROOF:SI16 0:LV0 VT:SO5 IT:SO6')]),
('03   Mechanical lock pair',[
('LS1','D4SL-N4NFA-D','1:T0 2:SI0 3:T1 4:SI1 5:LV24 6:SI4 7:LV24 8:SI5 9_E1:SO3 10_E2:LV0'),
('LS2','D4SL-N4NFA-D','1:T2 2:SI2 3:T3 4:SI3 5:LV24 6:SI6 7:LV24 8:SI7 9_E1:SO4 10_E2:LV0')]),
('04   Fuse allocation',[
two('F1','Input protection TBD','ADAPTER','LV24'),
two('C1','10u 50V','LV24','LV0'),two('C2','22u 10V','LV5','LV0')])])
sheet('Q','Secondary supply trip latch and programming command',[
('01   Power switch and local latch',[
('J1','R / S harness','R6:SEC12 R4:SEC0 R8:SW12 R9:SEC0 R7:PGM S3:VOK S4:IOK'),
('Q1','AO4407A','S:SEC12 S:SEC12 S:SEC12 G:GATE D:SW12 D:SW12 D:SW12 D:SW12'),
two('R1','10k','SEC12','GATE'),two('R2','1k','GATE','DRAIN'),
('Q2','MMBT3904','B:BASE E:ENABLE C:DRAIN'),
two('R3','22k','QBAR','BASE'),two('R4','100k','BASE','SEC0'),
('U1','CD4013BM','Q:NC Qbar:QBAR CLK:SEC0 RESET:RESET D:SEC0 SET:TRIP VSS:SEC0 SET2:SEC0 D2:SEC0 R2:SEC0 CLK2:SEC0 QB2:NC Q2:NC VDD:SEC12'),
two('C1','100n','SEC12','SEC0')]),
('02   Fault OR and arm interlock',[
two('R5','10k','SEC12','VOK'),two('R6','10k','SEC12','IOK'),
('D1','BAT54WS','K:TRIP A:VOK'),('D2','BAT54WS','K:TRIP A:IOK'),two('R7','100k','TRIP','SEC0'),
('J2','G control','SO2:ARM 0:LV0 24:LV24 SI12:Q_OK'),
two('R8','4.7k','ARM','LED'),opt('U2','LED','LV0','RESET','SEC0'),
two('R9','22k','SEC12','RESET'),
opt('U3','LED2','LV0','ENABLE','SEC0'),two('R11','4.7k','ARM','LED2')]),
('03   Nominal 205 V command',[
two('R12','3.9k','SW12','REF'),('D4','LM4040A41IDBZR','K:REF A:SEC0 NC:NC'),
two('R13','1.93k 0.1%','REF','SETPOINT'),two('R14','10k 0.1%','SETPOINT','SEC0'),
('U4','OPA197DBVR','OUT:BUF V-:SEC0 IN+:SETPOINT IN-:BUF V+:SW12'),
two('C2','100n','SW12','SEC0'),two('R15','47R','BUF','PGM'),two('R16','10k','PGM','SEC0'),
two('R17','4.7k','SW12','SEC0')]),
('04   Feedback and test injection',[two('R18','2.2k','SW12','STATUS')]+out(5,'STATUS','SEC0','Q_OK')+[
('J3','Test and proof','SO5:VT SO6:IT SI16:HEALTH'),('J4','S inputs','S5:VS S6:IS'),
two('R19','4.7k','VT','VLED'),two('R20','4.7k','IT','ILED'),
opt('U6','VLED','LV0','SEC12','VX'),opt('U7','ILED','LV0','SEC12','IX'),
two('R21','100k','VX','VS'),two('R22','2.2k','IX','IS'),
two('R23','2.2k','SEC12','HA'),
('Q8','2N7002','G:HB S:SEC0 D:HS'),
two('R24','22k','TRIP','HB'),
two('R25','10k','SEC12','HS'),
('Q9','MMBT3904','B:HS E:SEC0 C:HC')
]+out(10,'HA','HC','HEALTH'))])
for tag,node,port in [('DA','SOURCE','SI10'),('DB','LOAD','SI11')]:
    sheet(tag,node+' residual window  /  isolated, continuously supplied',[
    ('01   Always-on isolation',[
    ('J1','G auxiliary','5:LV5 24:LV24 0:LV0 '+port+':PULSE STIM:STIM'),
    ('U1','UCC12050DVE','EN:LV5 GNDP:LV0 VINP:LV5 SYNC:LV0 SYNC_OK:NC NC:LV0 NC:LV0 NC:LV0 GNDS:RET NC:RET NC:RET NC:RET SEL:VISO VISO:VISO GNDS:RET GNDS:RET'),
    two('C1','10u X7R','LV5','LV0'),two('C2','10u X7R','VISO','RET'),two('C3','100n','VISO','RET')]),
    ('02   Local sensing and bias',[
    ('J2',node+' pickoff','HV:HV RETURN:STEP')]+
    [two('R'+str(i+1),'2M 0.1% 1206',a,b) for i,(a,b) in enumerate(zip(['HV','A','B','C'],['A','B','C','MEAS']))]+[
    two('R5','82.5k 0.1%','MEAS','RET'),two('R6','2M 0.1%','MEAS','VISO'),
    two('R7','2.2k','VISO','REF'),('D1','LM4040A25IDBZR','K:REF A:RET NC:NC'),
    two('R8','100k 0.1%','REF','HI'),two('R9','18.7k 0.1%','HI','RET'),
    two('R10','32.2k 0.1%','REF','LO'),two('R11','100k 0.1%','LO','RET')]),
    ('03   Window and return signal',[
    ('U2','TLV1702DGK','OUTA:OK INA-:MEAS INA+:HI GND:RET INB+:EDGE INB-:LO OUTB:OK VCC:VISO'),
    two('R12','10k','VISO','OK'),two('R13','100k','OK','RET'),
    ('Q1','MMBT3904','B:OK E:RET C:SINK'),two('R14','820R','VISO','AN')]),
    ('04   Controller input',out(3,'AN','SINK','PULSE')+[two('R15','200k 0.1%','REF','EDGE'),two('R16','604k 0.1%','EDGE','RET'),two('C4','2.2u X7R','MEAS','EDGE'),two('R17','4.7k','STIM','LIGHT'),opt('U4','LIGHT','LV0','STEP','RET'),two('R18','4.7k','STEP','VISO')])])
with open('bom.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['Sheet','Reference','Candidate']);w.writerows(bom)
with open('nodes.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['Sheet','Reference','SymbolPin','Terminal','Net']);w.writerows(table)

Path('WL.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "worldline") '+'\n'.join(library)+')')
