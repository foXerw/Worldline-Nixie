"""G9SP scan-level functional reference. Not deployable. No timers qualified on hardware."""
from dataclasses import dataclass
from enum import Enum,auto
class Mode(Enum):
    BLOCK=auto()
    READY=auto()
    PRE=auto()
    VT=auto()
    VR=auto()
    IT=auto()
    IR=auto()
    RISE=auto()
    RUN=auto()
    DRAIN=auto()
    SERVICE_HOLD=auto()
M=Mode
# Illustrative bench simulation limits only, milliseconds
limits={M.PRE:500,M.VT:100,M.VR:100,M.IT:100,M.IR:100,M.RISE:1000}
@dataclass
class Controller:
    mode:Mode=M.BLOCK
    elapsed:int=0
    dwell:int=0
    service_history:bool=False
    def scan(self,si,dt,diag):
        if len(si)!=17 or any(type(x)!=bool for x in si) or type(dt)!=int or not 0<dt<=20 or diag is not True:
            return self.move(M.BLOCK)
        locked=all(si[:4]) and not any(si[4:8])
        off=all(si[8:10])
        on=not any(si[8:10])
        clear=si[10] and si[11]
        rail,start,stop_ok,service,health=si[12:]
        s=self.mode
        self.elapsed+=dt
        if not stop_ok or not locked:return self.move(M.BLOCK)
        if s in limits and self.elapsed>=limits[s]:return self.move(M.BLOCK)
        if service:
            if s==M.RUN and on and rail and health and not any(si[10:12]):
                self.service_history=True
                return self.move(M.DRAIN)
            if s not in (M.DRAIN,M.SERVICE_HOLD):return self.move(M.BLOCK)
            if not self.service_history or start:return self.move(M.BLOCK)
            if not(off and clear and not rail and not health):
                self.dwell=0
                if s==M.SERVICE_HOLD or self.elapsed>30000:return self.move(M.BLOCK)
            else:
                self.dwell+=dt
                if self.dwell>=2000:return self.move(M.SERVICE_HOLD)
            return self.move(s)
        if s in (M.DRAIN,M.SERVICE_HOLD):return self.move(M.BLOCK)
        if s in (M.BLOCK,M.READY):
            if not(off and clear and not rail and not health):return self.move(M.BLOCK)
            if not start:return self.move(M.READY)
            return self.move(M.PRE if s==M.READY else M.BLOCK)
        if s==M.PRE:
            if rail or not clear:return self.move(M.BLOCK)
            return self.move(M.VT if on and health else M.PRE)
        if not on:return self.move(M.BLOCK)
        tests={M.VT:(False,M.VR),M.VR:(True,M.IT),M.IT:(False,M.IR),M.IR:(True,M.RISE)}
        if s in tests:
            if rail or not clear:return self.move(M.BLOCK)
            expected,target=tests[s]
            return self.move(target if health==expected else s)
        if not health:return self.move(M.BLOCK)
        if s==M.RISE and not (rail and not any(si[10:12])):return self.move(M.RISE)
        return self.move(M.RUN if rail and not any(si[10:12]) else M.BLOCK)
    def move(self,s):
        if s!=self.mode:self.elapsed=0
        if s==M.BLOCK:self.service_history=False;self.dwell=0
        self.mode=s
        supply=s in (*limits,M.RUN)
        return (supply,supply,s in (M.RISE,M.RUN),False,False,s==M.VT,s==M.IT,False)
