"""Static DC + first order AC scenarios. No I/O. Not a safety proof."""
import csv,math,itertools
def corners(n):return itertools.product((.999,1.001),repeat=n)
with open('nodes.csv') as f: rows=list(csv.DictReader(f))
for s in ('DA','DB'):
    nodes={(r['Reference'],r['SymbolPin']):r['Net'] for r in rows if r['Sheet']==s}
    assert nodes['J2','2']==nodes['U4','4']=='STEP'
    assert nodes['C4','1']=='MEAS' and nodes['C4','2']==nodes['U2','5']=='EDGE'
    assert nodes['U2','6']=='LO' and nodes['U2','2']=='MEAS'
    links=[('STEP','tap','RETURN'),('tap',nodes['J2','1'],'HV')]
    for i in range(1,5):
        k='R'+str(i);links.append((nodes[k,'1'],nodes[k,'2'],k))
    def connected(cut):
        v={'STEP'}
        for _ in links:
            for a,b,r in links:
                if cut!=r and a in v:v.add(b)
        return 'MEAS' in v
    assert connected(None) and all(not connected(r) for a,b,r in links)
def par(*rs):return 1/sum(1/r for r in rs)
edge_limits=[]
for a,b,c,d,e in corners(5):
    p,q=200e3*a,604e3*b
    r,t=32.2e3*c,100e3*d
    offset=2.5*e*(t/(r+t)-q/(p+q))
    err=.005+20e-9*(par(p,q)+par(r,t))
    edge_limits.extend([offset-err,offset+err])
print('edge threshold mV',min(edge_limits)*1e3,max(edge_limits)*1e3)
assert min(edge_limits)>0
cutoffs=[];response=[];trials=0;recovery=[]
for a,b,c,d,e,f in corners(6):
    high,low,bias=8e6*a,82500*b,2e6*c
    load=par(high,low,bias)
    hi=2.5*d*18700*f/(1e5*e+18700*f)
    for leak,vs,voff in itertools.product([-.8e-6,0,.8e-6],[4.75,5.25],[-.006,.006]):
        def dc(v):return ((vs+v)/high+vs/bias+leak)*load
        assert dc(0)<hi+voff<dc(30) and dc(300)<vs
        cutoffs.append(((hi+voff)/load-vs/bias-leak)*high-vs)
        for _,_,wire in links:
            # Constant current leakage cancels when the true input path is broken.
            def sample(stim):
                conductance=1/high if connected(wire) else 0.
                return (conductance*stim+vs/bias+leak)/(1/low+1/bias+conductance)
            delta=sample(vs)-sample(.4)
            assert not connected(wire) and delta<min(edge_limits)
            trials+=1
        for cap,ve in itertools.product([1.5e-6,2.7e-6],[.1,.4]):
            re=par(200e3,604e3)
            tau=(load+re)*cap
            step=(vs-ve)*load/(high+4700)
            def ac(time):return step*re/(load+re)*math.exp(-time/tau)
            response.append(ac(.025));recovery.append(ac(2.5))
print('DC crossover V',min(cutoffs),max(cutoffs))
print('open scenarios per topology',trials)
print('edge 25 ms min & 2.5 s max mV',min(response)*1e3,max(recovery)*1e3)
assert min(response)>max(edge_limits) and max(recovery)<min(edge_limits)
print('negative control: synchronous 0.8uA step, mV',.8e-6*par(82500,2e6,par(200e3,604e3))*1e3)
assert .8e-6*par(82500,2e6,par(200e3,604e3))>max(edge_limits)
with open('budget.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['revision','load','tube_mA','bleed_mA','OV_mA','DA_DB_mA','total_mA','headroom_mA','one_path_1uF_seconds_210_to_30'])
    for rev,rb,rd in [('H',780,3327.5),('J',2000,8000)]:
        bleed=210/(rb*.99);ov=210/(4048.7*.999);mon=2*215.25/(rd*.999)
        for case,tube in [('estimate',2.79925),('OC upper',2.8973),('3mA',3)]:
            total=tube+bleed+ov+mon
            w.writerow([rev,case,*[round(v,6) for v in (tube,bleed,ov,mon,total,3.3-total,2*rb*.001*1.01*math.log(7))]])
            if rev=='J':assert total<3.3

# Explicit counterexample. Disconnected chain, no DC source, synchronous leakage.
z=par(82500,2e6);re=par(200e3,604e3)
base=z*5/2e6
tau=(z+re)*2.2e-6
def glitch(t):return .8e-6*par(z,re)*math.exp(-t/tau)
assert base+.8e-6*z<2.5*18700/118700
assert glitch(.025)>max(edge_limits) and glitch(2.5)<min(edge_limits)
print('synchronous error passes both pulse and return-to-low tests: unsafe for unlocking')
