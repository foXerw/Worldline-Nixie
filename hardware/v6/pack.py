from pathlib import Path
import csv,hashlib,zipfile,os,xml.etree.ElementTree as ET
os.chdir(Path(__file__).parent)
fw=Path('../../firmware/v6')
with open('vectors.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['seven_ascii','V1','V2','V3','V4','V5','V6','V7','V8','USB_example'])
    for digits in ['1048596','0571024','0000001','1000001']+[str(i)*7 for i in range(10)]+['1048596']:
        w.writerow(['D='+digits,digits[0],'DOT',*digits[1:],'WL6,'+digits+',95'])
ET.parse('04D.svg')
payload={}
for f in ['README.md','factory.md','mechanical.md','acceptance.csv','vectors.csv','04D.svg','04D.step','WL060_fit.step','guard_envelope.step','OEM_envelope.step','preview.png']:
    payload[f]=Path(f).read_bytes()
# Keep source tree paths so the PlatformIO and native tests can run in the extracted kit.
for f in ['README.md','platformio.ini','RX60-USB-test.bin','SHA256SUMS','src/main.cpp','src/receiver.hpp']:
    payload['firmware/v6/'+f]=(fw/f).read_bytes()
for f in ['firmware/WorldlineTrainer/display.hpp','tests/v6.cpp']:
    payload[f]=Path('../../'+f).read_bytes()
payload['README.md']=payload['README.md'].replace(b'../../firmware/v6/',b'firmware/v6/').replace(b'../v56/first/',b'https://github.com/foXerw/Worldline-Nixie/tree/main/hardware/v56/first/').replace(b'../v5/lite/china.md',b'https://github.com/foXerw/Worldline-Nixie/blob/main/hardware/v5/lite/china.md').replace(b'[WL060-review.zip](WL060-review.zip)',b'WL060-review.zip')
payload['START.txt']='仅供原厂评估，非生产包。先看 README.md 与 factory.md。STEP 为接口和占位。RX60 只在独立测试板上输出 USB 预览，不能刷入 V5.6 控制器。正式机芯由原厂移植和验证。'.encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(payload['firmware/v6/RX60-USB-test.bin'])==(fw/'SHA256SUMS').read_text().split()[0]
payload['CHECKSUMS']=(''.join(sha(v)+'  '+k+'\n' for k,v in payload.items())).encode()
with zipfile.ZipFile('WL060-review.zip','w') as z:
    for k,v in sorted(payload.items()):z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile('WL060-review.zip') as z:
    assert not z.testzip() and all(z.read(k)==v for k,v in payload.items())
    print(len(payload),'files verified')
