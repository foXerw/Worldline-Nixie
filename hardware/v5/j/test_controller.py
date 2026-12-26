import csv
from controller import Scan,ACTIVE
def pins(*a):return tuple(i in a for i in range(17))
def mod(si,*a):return tuple(not x if j in a else x for j,x in enumerate(si))
off=pins(0,1,2,3,8,9,14)
pre=pins(0,1,2,3,14,16)
run=mod(pre,12)
cases=[]
def test(name,steps):
    c=Scan()
    for status,si,count in steps:
        state=c.state
        for i in range(count):
            so=c.tick(si,5,True)
            assert not any(so[3:5])
        assert c.state==status,(name,state,c.state,status)
        cases.append([name,state,5*count,''.join(str(int(x)) for x in si),status,''.join(str(int(x)) for x in so)])
start=[('BLOCK',mod(off,13),2),('READY',off,1),('SETTLE',mod(off,13),1),('BIAS',off,1000),('SAMPLE',off,1000)]
proof=[('REST',mod(off,10,11),5),('BIAS',off,500),('SAMPLE',off,1000),('REST',mod(off,10,11),5)]
normal=start+proof+[('PRE',off,500),('VT',pre,2),('VR',mod(pre,16),1),('IT',pre,1),('IR',mod(pre,16),1),('RISE',pre,1),('RUN',run,2)]
test('start',normal)
test('service',normal+[('DRAIN',mod(run,15),1),('SETTLE',mod(off,15),1),('BIAS',mod(off,15),1000),('SAMPLE',mod(off,15),1000)]+[(s,mod(v,15),k) for s,v,k in proof]+[('HOLD',mod(off,15),500),('BLOCK',mod(off,15,11),1)])
for n in (10,11):
    test('missing'+str(n),start+[('BLOCK',mod(off,n),3)])
    test('stuck'+str(n),start+proof+[('BLOCK',mod(off,n),500)])
test('open',start+[('BLOCK',off,3)])
test('second_missing',start+proof[:-1]+[('BLOCK',off,3)])
test('timeout',normal[:-6]+[('BLOCK',off,100)])
for j in range(1<<17):
    si=tuple(bool(j&(1<<i)) for i in range(17))
    out=Scan('RUN').tick(si,5,True)
    if any(out):assert si[:13]==run[:13] and si[14:]==run[14:]
for state in (*ACTIVE,'BIAS','SAMPLE','HOLD','DRAIN'):
    assert not any(Scan(state).tick(off,5,False))
with open('vectors.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['case','before','hold_ms','SI0_to_SI16','after','SO0_to_SO7'])
    w.writerows(cases)
print('RUN exhaustive, diagnostic failure and',len(cases),'timed segments OK')
