"""Non-deployable reference sequence. Events are qualified by external monitors.
No I/O or timers. Service unlocking disabled by design pending sensing review.
"""
from dataclasses import dataclass,replace
@dataclass(frozen=True)
class Feedback:
    locks:bool=True
    stop_ok:bool=True
    clear_a:bool=True
    clear_b:bool=True
    edm_off:bool=True
    edm_on:bool=False
    health:bool=False
    switched:bool=False
    start:bool=False
    service:bool=False
    timeout:bool=False
    line_fault:bool=False
def step(s,i):
    clear=i.clear_a and i.clear_b
    if i.service or not i.locks or not i.stop_ok or i.timeout or i.line_fault:
        return 'BLOCK'
    if s in ('READY','BLOCK'):
        if not clear or not i.edm_off or i.edm_on or i.switched or i.health:return 'BLOCK'
        if not i.start:return 'READY'
        return 'PRE' if s=='READY' else 'BLOCK'
    if s=='PRE':
        if i.switched or not clear:return 'BLOCK'
        return 'TEST_V' if i.edm_on and not i.edm_off and i.health else 'PRE'
    if not i.edm_on or i.edm_off:return 'BLOCK'
    if s in ('TEST_V','REST_V','TEST_I','REST_I'):
        if i.switched or not clear:return 'BLOCK'
        if s=='TEST_V' and not i.health:return 'REST_V'
        if s=='REST_V' and i.health:return 'TEST_I'
        if s=='TEST_I' and not i.health:return 'REST_I'
        if s=='REST_I' and i.health:return 'RISE'
        return s
    if not i.health:return 'BLOCK'
    if s=='RISE':return 'RUN' if i.switched and not i.clear_a and not i.clear_b else s
    if s=='RUN' and i.switched and not i.clear_a and not i.clear_b:return s
    return 'BLOCK'
def outputs(s):
    return {0:s not in ('BLOCK','READY'),1:s not in ('BLOCK','READY'),
            2:s in ('RISE','RUN'),3:False,4:False,5:s=='TEST_V',6:s=='TEST_I'}
if __name__=='__main__':
    off=Feedback()
    on=replace(off,edm_off=False,edm_on=True,health=True)
    test=replace(on,health=False)
    run=replace(on,switched=True,clear_a=False,clear_b=False)
    s='BLOCK'
    for i,expected in [(replace(off,start=True),'BLOCK'),(off,'READY'),(replace(off,start=True),'PRE'),(on,'TEST_V'),(test,'REST_V'),(on,'TEST_I'),(test,'REST_I'),(on,'RISE'),(run,'RUN')]:
        s=step(s,i)
        assert s==expected
        for fault in [dict(service=True),dict(locks=False),dict(stop_ok=False),dict(timeout=True),dict(line_fault=True)]:
            assert not any(outputs(step(s,replace(i,**fault))).values())
    for key in ['health','switched','clear_a','clear_b','edm_on','edm_off']:
        assert step('RUN',replace(run,**{key:not getattr(run,key)}))=='BLOCK'
    print('startup, both tests, inhibited unlocking and fault cases OK')
