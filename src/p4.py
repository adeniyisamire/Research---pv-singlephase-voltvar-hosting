"""Phase 4 additions (original p2.py untouched): hosting capacity with optional voltage-unbalance limit."""
from p2 import *
def hc_vuf(c,W,vv,srel,vuflim=0.02,kr=4.0,kx=4.0):
    g=c.g; C,A,_,_=c.data(W); P0,Q0=loads_bal(c); P=P0[c.ts]; Q=Q0[c.ts]; Cinv=C*srel*g.pvprof.max()
    def ok(a):
        vm,cur,vuf=solve3x(g,a*Cinv,a*A,P,Q,vv,g.v0,kr,kx)
        return vm.max()<=1.05+1e-9 and (cur/g.Imax[None,:,None]).max()<=1 and vuf.max()<=vuflim
    lo,hi=0.0,6.0
    for _ in range(10):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if ok(mid) else (lo,mid)
    return lo
