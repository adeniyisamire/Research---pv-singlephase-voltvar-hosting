import ctypes, numpy as np, pandas as pd
from core import Grid,GRIDS,VV
lib=ctypes.CDLL('./kern.so')
D=lambda a:np.ascontiguousarray(a,dtype=np.float64)
MODES={'none':0,'pf95':1,'vv':2,'vvvw':3}
def solve(g,C,A,P,Q,mode,v0,vv=VV):
    T,n=P.shape; o=[np.zeros((T,n)) for _ in range(4)]
    args=[D(g.Z.real),D(g.Z.imag),D(C),D(A),D(P),D(Q)]
    ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    par=np.ascontiguousarray(g.par,dtype=np.int32); x,y=D(vv[0]),D(vv[1])
    bad=lib.run(T,n,ptr(par),*map(ptr,args),MODES[mode],ctypes.c_double(v0),ctypes.c_double(.95),ptr(x),ptr(y),*map(ptr,o))
    assert bad==0,(g.name,mode,bad)
    return o
class Case:
    def __init__(s,name):
        g=s.g=Grid(name); sun=g.pvprof.max(1)>0.01
        s.sun=sun; s.week=(np.arange(g.T)//672)[sun]; s.P=g.P[sun]; s.Q=g.Q[sun]
        load=g.net.load
        s.Ps=np.zeros((1,g.n)); s.Qs=np.zeros((1,g.n))
        for b,p,q in zip(g.lbus,load.p_mw,load.q_mvar): s.Ps[0,b]+=0.1*p; s.Qs[0,b]+=0.122543*q
    def metrics(s,alpha,mode,snap=False,v0=None,rng_seed=None,lf=1.0,vv=VV,z=1.0,full=False):
        g=s.g; v0=g.v0 if v0 is None else v0
        rng=None if rng_seed is None else np.random.default_rng(rng_seed)
        C,A=g.alloc(alpha,rng)
        if snap: A=0.95*C[None,:]; P,Q=s.Ps,s.Qs
        else: A=A[s.sun]; P,Q=s.P*lf,s.Q*lf
        Z=g.Z; g.Z=Z*z
        try: v,cur,p,q=solve(g,C,A,P,Q,mode,v0,vv)
        finally: g.Z=Z
        m={'vmax':v.max(),'load_pct':100*(cur/g.Imax).max()}
        if not snap:
            wk=np.zeros((53,g.n)); cnt=np.bincount(s.week,minlength=53)
            np.add.at(wk,s.week,(v>m.get('lim',s.lim)).astype(float))
            m['wkfrac']=(wk/672).max()     # share of all 15-min steps in the week
        if full:
            avail=A.sum()/4; m.update(curt_pct=100*(1-p.sum()/A.sum()),loss_MWh=((cur**2)*(g.Z.real*z)).sum()/4,
              q_Mvarh=np.abs(q).sum()/4, avail_MWh=avail)
            has=C>0; c=1-p.sum(0)[has]/A.sum(0)[has]; h=1-c
            m.update(worst_curt_pct=100*c.max(), jain=h.sum()**2/(len(h)*(h**2).sum()))
        return m
    lim=1.05
    def hc(s,mode,rule,thermal,lim=1.05,**kw):
        s.lim=lim
        def ok(a):
            m=s.metrics(a,mode,snap=(rule=='snapshot'),**kw)
            v = m['vmax']<=lim+1e-9 if rule!='p95' else (m['wkfrac']<=0.05 and m['vmax']<=1.10)
            return v and (not thermal or m['load_pct']<=100)
        lo,hi=0.0,6.0
        if ok(hi): return hi
        for _ in range(10):
            mid=(lo+hi)/2
            lo,hi=(mid,hi) if ok(mid) else (lo,mid)
        return lo
