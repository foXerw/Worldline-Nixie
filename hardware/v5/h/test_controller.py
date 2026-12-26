from controller import Controller,M
def bits(*high):return tuple(i in high for i in range(17))
off=bits(0,1,2,3,8,9,10,11,14)
pre=bits(0,1,2,3,10,11,14,16)
test=bits(0,1,2,3,10,11,14)
run=bits(0,1,2,3,12,14,16)
def setbit(x,n,v):return x[:n]+(v,)+x[n+1:]
def scan(x):
    y=c.scan(x,10,True)
    assert not any(y[3:5])
    return y
c=Controller()
start=setbit(off,13,True)
for x,s in [(start,M.BLOCK),(off,M.READY),(start,M.PRE),(pre,M.VT),(test,M.VR),(pre,M.IT),(test,M.IR),(pre,M.RISE),(run,M.RUN)]:
    scan(x);assert c.mode==s
for i in range(17):
    c=Controller(M.RUN)
    if i!=13:assert not any(scan(setbit(run,i,not run[i])))
for i in range(1<<17):
    x=tuple(bool(i&(1<<j)) for j in range(17))
    c=Controller(M.RUN)
    y=scan(x)
    if any(y):assert x[:13]==run[:13] and x[14:]==run[14:]
for s in M:
    assert not any(Controller(s).scan(run,10,False))
for s in (M.VT,M.VR,M.IT,M.IR):
    c=Controller(s,95)
    assert not any(scan(test))
for i in (10,11):
    c=Controller(M.RUN)
    scan(setbit(run,15,True))
    svc=setbit(off,15,True)
    for _ in range(200):scan(setbit(svc,i,False))
    assert c.mode==M.DRAIN
    for _ in range(199):scan(svc)
    assert c.mode==M.DRAIN
    scan(svc);assert c.mode==M.SERVICE_HOLD
    scan(setbit(svc,i,False));assert c.mode==M.BLOCK
    assert not any(scan(start))
print('131072 RUN input combinations, sequence, test timeout, feedback and rebound OK')
