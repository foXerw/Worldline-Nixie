import csv
from pathlib import Path
def write(name,h,rows):
    with open(name,'w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(h.split());w.writerows(rows)
si='LEFT_A LEFT_B RIGHT_A RIGHT_B LEFT_DOOR_AUX LEFT_LOCK_AUX RIGHT_DOOR_AUX RIGHT_LOCK_AUX EDM_K1 EDM_K2 DA_PULSE DB_PULSE SW_RAIL START STOP_OK SERVICE S_HEALTH SPARE17 SPARE18 SPARE19'.split()
so='K1 K2 ARM UNLOCK_L_INHIBIT UNLOCK_R_INHIBIT VS_PROOF IS_PROOF STIM'.split()
with open('nodes.csv') as f: pins=list(csv.DictReader(f))
actual={r['Terminal']:r['Net'] for r in pins if r['Sheet']=='G' and r['Reference']=='U1'}
rows=[]
for prefix,items in [('SI',si),('SO',so),('T',si[:4]+si[8:10])]:
    for j,item in enumerate(items):
        key=prefix+str(j)
        assert actual[key]==('NC' if 'SPARE' in item else key)
        links=['.'.join((r['Reference'],r['Terminal'])) for r in pins if r['Sheet']=='G' and r['Net']==key and r['Reference']!='U1']
        rows.append((key,item,' '.join(links),('INHIBIT' if 'INHIBIT' in item else 'NC' if 'SPARE' in item else 'REVIEW')))
write('io.csv','port tag G_terminals disposition',rows)
blocks=[
('01','Safety Gate Monitoring','SI0 SI1 T0 T1','L_OK','左锁安全通道及错时'),
('02','Safety Gate Monitoring','SI2 SI3 T2 T3','R_OK','右锁安全通道及错时'),
('03','NOR','SI4 SI5 SI6 SI7','AUX_OK','只用作辅助一致性'),
('04','AND','L_OK R_OK AUX_OK SI14 DIAG','GUARD','任何撤销均优先停止'),
('05','External Device Monitoring','PWR_REQ SI8 T4','SO0','K1镜像反馈'),
('06','External Device Monitoring','PWR_REQ SI9 T5','SO1','K2镜像反馈'),
('07','Reset','GUARD SI13 OFF_OK','NEW_START','要求释放后新启动沿'),
('08','NOR','SI10 SI11','QUIET','不得只检查两端相等'),
('09','AND','SI10 SI11','BOTH','两端均响应'),
('10','On-Delay Timer','SETTLE QUIET','BASE_DONE','5000ms'),
('11','On-Delay Timer','BIAS QUIET','FALL','5000ms后撤SO7'),
('12','On-Delay Timer','SAMPLE','SAMPLE_BEGIN','15ms'),
('13','On-Delay Timer','SAMPLE','SAMPLE_END','25ms'),
('14','On-Delay Timer','REST','RECOVER','2500ms后要求QUIET'),
('15','RS-FF','FIRST_PASS FAULT','ONE_DONE','每次重新进入清零，第二轮独立响应'),
('16','RS-FF','VT VR IT IR SI16','PROOF_DONE','检查四次反馈变化及超时'),
('17','AND','GUARD PROOF_DONE ARM_REQ','SO2','不得用通电时间代替反馈'),
('18','RS-FF','SI15 K_OFF QUIET','MAINT_ONLY','维护只停机和重测，SO3及SO4禁止'),
('19','OR','PRE VT VR IT IR RISE RUN','PWR_REQ','仅监控有效时可请求'),
('20','AND','GUARD BIAS','SO7','两块板共用激励，审查输出诊断脉冲')]
write('pages.csv','group block_family operands intent validation',blocks)
