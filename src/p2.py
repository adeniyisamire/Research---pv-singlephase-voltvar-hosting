"""Phase 2 tools: generalised three-phase hosting capacity with inverter rating, R/X zero-sequence ratios,
inverter-size caps, unbalanced loads, snapshot rule and exact (active-set) full-year verification."""
import ctypes, numpy as np, pandas as pd, simbench
from core import Grid, GRIDS
from three import Case3, lib, ptr
RES=6.0/1024
def solve3x(g,C,A,P,Q,vv,v0,kr=4.0,kx=4.0):
    T,n,_=P.shape; Z1=g.Z.copy(); Z0=kr*Z1.real+1j*kx*Z1.imag; Z0[0]=Z1[0]      # transformer Z0 = Z1
    Zs=np.ascontiguousarray((Z0+2*Z1)/3); Zm=np.ascontiguousarray((Z0-Z1)/3)
    par=np.ascontiguousarray(g.par,dtype=np.int32)
    vm=np.zeros((T,n,3)); cur=np.zeros((T,n,3)); vuf=np.zeros((T,n))
    arr=[np.ascontiguousarray(x,dtype=float) for x in (C,A,P,Q)]
    bad=lib.run3(T,n,ptr(par),ptr(Zs),ptr(Zm),*map(ptr,arr),int(vv),ctypes.c_double(v0),ptr(vm),ptr(cur),ptr(vuf))
    assert bad==0,(g.name,bad)
    return vm,cur,vuf
def set_ts(c,ts):
    g=c.g; m=len(c.cap); idx=np.arange(m)%g.pvprof.shape[1]
    c.ts=np.asarray(ts); c.shape=g.pvprof[np.ix_(c.ts,idx)]
def loads_single(c,seed):
    g=c.g; pr=simbench.get_absolute_values(g.net,profiles_instead_of_study_cases=True); load=g.net.load
    ph=np.random.default_rng(5000+seed).integers(0,3,len(load)); P=np.zeros((g.T,g.n,3)); Q=np.zeros_like(P)
    for j,b in enumerate(c.lbus):
        P[:,b,ph[j]]+=3*pr[('load','p_mw')][load.index[j]].values; Q[:,b,ph[j]]+=3*pr[('load','q_mvar')][load.index[j]].values
    return P,Q
def loads_bal(c):
    g=c.g; return np.repeat(g.P[:,:,None],3,2),np.repeat(g.Q[:,:,None],3,2)
def W_random(c,seed,cap_kva=None):
    """phase fractions per load point; cap_kva: number of inverters fixed at alpha=1, each on a random phase."""
    m=len(c.cap); rng=np.random.default_rng(seed)
    if cap_kva is None: return np.eye(3)[rng.integers(0,3,m)]
    W=np.zeros((m,3)); n=np.maximum(1,np.ceil(c.cap*1000/cap_kva).astype(int))
    for j in range(m):
        for f in rng.integers(0,3,n[j]): W[j,f]+=1/n[j]
    return W
def hc(c,W,vv,srel=None,kr=4.0,kx=4.0,loads=None,v0=None,thermal=True,hi0=6.0,vmax=1.05):
    """Hosting capacity on the step set c.ts. srel: inverter rating as multiple of peak solar output (None = nameplate)."""
    g=c.g; v0=g.v0 if v0 is None else v0
    C,A,_,_=c.data(W); P0,Q0=loads if loads is not None else loads_bal(c); P=P0[c.ts]; Q=Q0[c.ts]
    Cinv=C if srel is None else C*srel*g.pvprof.max()
    def ok(a):
        vm,cur,_=solve3x(g,a*Cinv,a*A,P,Q,vv,v0,kr,kx)
        return vm.max()<=vmax+1e-9 and (not thermal or (cur/g.Imax[None,:,None]).max()<=1)
    lo,hi=0.0,hi0
    for _ in range(10):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if ok(mid) else (lo,mid)
    return lo
def hc_exact(c,cfull,W,vv,loads=None,**kw):
    """Active-set verification on the full daylight year; adds violating steps until feasible."""
    g=c.g; srel=kw.get('srel'); kr=kw.get('kr',4.0); kx=kw.get('kx',4.0); v0=g.v0
    lo=hc(c,W,vv,loads=loads,**kw); P0,Q0=loads if loads is not None else loads_bal(c)
    for it in range(6):
        C,A,_,_=cfull.data(W); Cinv=C if srel is None else C*srel*g.pvprof.max()
        vm,cur,_=solve3x(g,lo*Cinv,lo*A,P0[cfull.ts],Q0[cfull.ts],vv,v0,kr,kx)
        bad=(vm.max((1,2))>1.05+1e-9)|((cur/g.Imax[None,:,None]).max((1,2))>1)
        if not bad.any(): return lo,it
        score=vm.max((1,2))-1.05; steps=cfull.ts[np.argsort(-score)[:100]]
        set_ts(c,np.union1d(c.ts,steps)); lo=hc(c,W,vv,loads=loads,hi0=lo+RES,**kw)
    return lo,-1
def snapshot_hc(g,level,vv=False,vmax=1.05,thermal=True):
    """Balanced snapshot: load 10% of rated P (Q 12.25% of rated Q), PV at `level` of nameplate."""
    load=g.net.load; n=g.n; P=np.zeros((1,n,3)); Q=np.zeros((1,n,3)); C=np.zeros((n,3))
    for b,p,q in zip(g.lbus,load.p_mw,load.q_mvar): P[0,b,:]+=0.1*p; Q[0,b,:]+=0.122543*q
    cap=load.p_mw.values/load.p_mw.sum()*g.sn
    for j,b in enumerate(g.lbus): C[b,:]+=cap[j]
    def ok(a):
        vm,cur,_=solve3x(g,a*C,a*level*C[None],P,Q,vv,g.v0)
        return vm.max()<=vmax+1e-9 and (not thermal or (cur/g.Imax[None,:,None]).max()<=1)
    lo,hi=0.0,6.0
    for _ in range(10):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if ok(mid) else (lo,mid)
    return lo
