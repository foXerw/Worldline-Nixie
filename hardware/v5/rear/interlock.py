"""Functional specification for a monitored hardware interlock. No hardware control."""
from dataclasses import dataclass,replace
from itertools import product
@dataclass(frozen=True)
class Input:
    lid_a:bool=True
    lid_b:bool=True
    locked:bool=True
    supply_ok:bool=True
    ov_ok:bool=True
    oc_ok:bool=True
    diagnostic_ok:bool=True
    contact_ok:bool=True # external timing/feedback supervisor
    stopped_feedback:bool=True
    discharged_a:bool=True
    discharged_b:bool=True
    start:bool=False
    service:bool=False
    stop:bool=False

def step(state,i):
    clear=i.stopped_feedback and i.discharged_a and i.discharged_b
    permit=all((i.lid_a,i.lid_b,i.locked,i.supply_ok,i.ov_ok,i.oc_ok,
                i.diagnostic_ok,i.contact_ok)) and not(i.service or i.stop)
    unlock=i.service and i.supply_ok and i.diagnostic_ok and i.contact_ok and clear and state!='RUN'
    if not permit: return 'BLOCK',False,unlock
    if state=='RUN': return 'RUN',True,False
    if not clear: return 'BLOCK',False,False
    if not i.start: return 'READY',False,False
    if state=='READY': return 'RUN',True,False
    return 'BLOCK',False,False

if __name__=='__main__':
    count=0
    for s in ('BLOCK','READY','RUN'):
        for bits in product((False,True),repeat=len(Input.__annotations__)):
            i=Input(*bits)
            after,on,unlock=step(s,i)
            assert not(on and unlock)
            assert not on or (all(bits[:8]) and not i.stop and not i.service)
            assert not unlock or (i.service and all(bits[8:11]) and i.diagnostic_ok and i.contact_ok and i.supply_ok)
            if on and s!='RUN': assert s=='READY' and i.start and all(bits[8:11])
            count+=1
    base=Input()
    for name in list(Input.__annotations__)[:8]:
        state=step('RUN',replace(base,**{name:False}))[0]
        for start,expected in [(True,False),(True,False),(False,False),(True,True)]:
            state,on,_=step(state,replace(base,start=start))
            assert on==expected
            if start and state=='RUN': break
        assert state=='RUN'
        assert step('BLOCK',replace(base,start=True))[0]=='BLOCK'
    print(count,'state/input combinations checked')
