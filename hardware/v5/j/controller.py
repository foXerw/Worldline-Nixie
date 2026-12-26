"""Offline G9SP-N20S reference. No native code, hardware outputs or release authority."""
from dataclasses import dataclass
ACTIVE=('PRE','VT','VR','IT','IR','RISE','RUN')
DEADLINE={'PRE':500,'VT':100,'VR':100,'IT':100,'IR':100,'RISE':1000}
@dataclass
class Scan:
    state:str='BLOCK'
    ms:int=0
    first:bool=True
    service:bool=False
    def enter(self,state):
        if state!=self.state:self.ms=0
        self.state=state
        if state=='BLOCK':self.service=False;self.first=True
        return (state in ACTIVE,state in ACTIVE,state in ('RISE','RUN'),
                False,False,state=='VT',state=='IT',state=='BIAS')
    def tick(self,i,dt=5,diagnostic=False):
        fail=lambda:self.enter('BLOCK')
        if diagnostic is not True or type(dt)!=int or dt!=5 or len(i)!=17 or any(type(x)!=bool for x in i):return fail()
        if not all(i[:4]) or any(i[4:8]) or not i[14]:return fail()
        off=all(i[8:10]); on=not any(i[8:10])
        quiet=not any(i[10:12]); pulse=all(i[10:12])
        rail,start,stop_ok,svc,health=i[12:]
        s=self.state
        self.ms+=dt
        if s in DEADLINE and self.ms>=DEADLINE[s]:return fail()
        if svc!=self.service:
            if svc and s=='RUN' and on and rail and health and quiet and not start:
                self.service=True
                self.first=True
                return self.enter('DRAIN')
            return fail()
        if s=='DRAIN':
            if self.ms>30000 or start:return fail()
            if off and not rail and not health and quiet:return self.enter('SETTLE')
            return self.enter(s)
        if s in ('BLOCK','READY','SETTLE','BIAS','SAMPLE','REST','HOLD'):
            if not off or rail or health:return fail()
            if s in ('BLOCK','READY'):
                if not quiet:return fail()
                if not start:return self.enter('READY')
                return self.enter('SETTLE') if s=='READY' else fail()
            if s=='HOLD':
                return self.enter('HOLD') if quiet and not start else fail()
            if s in ('SETTLE','BIAS'):
                if not quiet:return fail()
                return self.enter(('BIAS' if s=='SETTLE' else 'SAMPLE') if self.ms>=5000 else s)
            if s=='SAMPLE':
                if self.ms>=15 and not pulse:return fail()
                if self.ms>=25:
                    return self.enter('REST') if pulse else fail()
                return self.enter(s)
            if self.ms<2500:return self.enter(s)
            if not quiet:return fail()
            if self.first:
                self.first=False
                return self.enter('BIAS')
            return self.enter('HOLD' if self.service else 'PRE')
        if not quiet:return fail()
        if s=='PRE':
            if rail:return fail()
            return self.enter('VT' if on and health else s)
        if not on:return fail()
        if s in ('VT','VR','IT','IR'):
            if rail:return fail()
            target={'VT':'VR','VR':'IT','IT':'IR','IR':'RISE'}
            return self.enter(target[s] if health==(s in ('VR','IR')) else s)
        if not health:return fail()
        if s=='RISE':return self.enter('RUN' if rail else s)
        if s=='RUN' and rail:return self.enter(s)
        return fail()
