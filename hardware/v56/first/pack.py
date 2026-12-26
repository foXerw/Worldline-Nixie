from pathlib import Path
import csv,hashlib,zipfile,re,os,xml.etree.ElementTree as ET
os.chdir(Path(__file__).parent)
fw=Path('../../../firmware/v56')
digest=lambda data:hashlib.sha256(data).hexdigest()
assert digest((fw/'WL056-A.bin').read_bytes())==(fw/'SHA256SUMS').read_text().split()[0]
with zipfile.ZipFile('../WL056-A.zip') as g:
    assert g.testzip() is None
    paste=g.read('WL056-F_Paste.gtp').decode()
    rows=list(csv.DictReader(open('../CPL.csv')))
    assert {r['Designator'] for r in rows}=={'R'+str(i) for i in range(1,9)}
    for row in rows:
        section=paste.split('%TO.C,'+row['Designator']+'*%')[1].split('%TD')[0]
        pads=re.findall('X([0-9]+)Y([0-9]+)D03',section)
        assert len(pads)==2
        for j,k in enumerate(['Mid X','Mid Y']):
            assert abs(sum(int(p[j]) for p in pads)/2e6-float(row[k][:-2]))<.001
    for suffix,count in [('PTH',25),('NPTH',4)]:
        assert len(re.findall('^X',g.read('WL056-'+suffix+'.drl').decode(),re.M))==count
files={}
def add(path,folder=''):
    p=Path(path)
    data=p.read_bytes()
    if p.suffix=='.svg':ET.fromstring(data)
    if p.suffix=='.csv':
        rows=list(csv.reader(data.decode().splitlines()))
        assert all(len(r)==len(rows[0]) for r in rows),p
    files[folder+p.name]=data
for p in 'buy.csv hardware.csv wire.csv FAI.csv order.md build.md review.md'.split():add(p)
for f in 'WL056-A.zip BOM.csv CPL.csv map.svg board.png'.split():add('../'+f,'10_pcba/')
for i in range(1,6):
    p,=Path('parts').glob('0'+str(i)+'*.step')
    add(p,'20_mech/parts/')
    add('drawings/'+p.stem+'.svg','20_mech/drawings/')
add('reference/coupon.step','20_mech/trial/')
for f in ['reference/assembly.step','reference/exploded.step','exploded.png']:add(f,'20_mech/view/')
for f in ['WL056-A.bin','SHA256SUMS']:add(fw/f,'30_flash/')
files['00_START.txt']='WL-056 C 首件询价包。先看 order.md 和 review.md。10_pcba 内小 ZIP 仅供 PCB 上传。20_mech 只加工 parts，trial 先试配，view 禁止下单。30_flash 用于工厂烧录。按 FAI.csv 验收，未放行批量。'.encode()
files['CHECKSUMS.sha256']=''.join(digest(data)+'  '+name+'\n' for name,data in files.items()).encode()
out='WL056-C-FAI.zip'
with zipfile.ZipFile(out,'w') as z:
    for name,data in sorted(files.items()):
        z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
    assert not z.testzip() and len(z.namelist())==30
    assert all(z.read(k)==v for k,v in files.items())
print(out,len(files),digest(Path(out).read_bytes()))
