import ctypes, numpy as np, pandas as pd
from core import Grid, GRIDS
lib=ctypes.CDLL('./kern3.so')
ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def solve3(g,C,A,P,Q,vv,v0,k0):
    T,n,_=P.shape
    Z=g.Z; kk=np.full(n,k0,float); kk[0]=1.0          # Dyn transformer: Z0 = Z1
    Zs=np.ascontiguousarray((kk*Z+2*Z)/3); Zm=np.ascontiguousarray((kk*Z-Z)/3)
    par=np.ascontiguousarray(g.par,dtype=np.int32)
    vm=np.zeros((T,n,3)); cur=np.zeros((T,n,3)); vuf=np.zeros((T,n))
    arr=[np.ascontiguousarray(x,dtype=float) for x in (C,A,P,Q)]
    bad=lib.run3(T,n,ptr(par),ptr(Zs),ptr(Zm),*map(ptr,arr),int(vv),ctypes.c_double(v0),ptr(vm),ptr(cur),ptr(vuf))
    assert bad==0,(g.name,bad)
    return vm,cur,vuf

class Case3:
    def __init__(s,name,ntop=400,full=False):
        g=s.g=Grid(name); load=g.net.load; m=len(load)
        C1,A1=g.alloc(1.0)
        export=A1.sum(1)-g.P.sum(1)
        s.ts=np.where(g.pvprof.max(1)>0.01)[0] if full else np.argsort(export)[-ntop:]
        cap=load.p_mw.values/load.p_mw.sum()*g.sn     # MW per load at alpha=1
        s.cap=cap; idx=np.arange(m)%g.pvprof.shape[1]; s.shape=g.pvprof[np.ix_(s.ts,idx)]
    def split(s,share,how,seed):
        """fraction of each load point's PV on each phase (m x 3)."""
        m=len(s.cap); rng=np.random.default_rng(seed); W=np.full((m,3),1/3)
        single=rng.permutation(m)[:int(round(share*m))]
        if how=='random': ph=rng.integers(0,3,len(single))
        elif how=='balanced':                    # greedy: largest first onto lightest phase
            tot=np.zeros(3); single=single[np.argsort(-s.cap[single])]; ph=[]
            for j in single: f=int(tot.argmin()); tot[f]+=s.cap[j]; ph.append(f)
        else: ph=np.zeros(len(single),int)
        for j,f in zip(single,ph): W[j]=0; W[j,f]=1
        return W
    def data(s,W,load_single=False,seed=0):
        g=s.g; T=len(s.ts); n=g.n
        C=np.zeros((n,3)); A=np.zeros((T,n,3))
        for j,b in enumerate(s.lbus):
            C[b]+=3*s.cap[j]*W[j]; A[:,b,:]+=3*s.cap[j]*np.outer(s.shape[:,j],W[j])
        P=np.repeat(g.P[s.ts][:,:,None],3,2); Q=np.repeat(g.Q[s.ts][:,:,None],3,2)
        return C,A,P,Q
    @property
    def lbus(s): return s.g.lbus
    def hc(s,vv,thermal,share=1.0,how='random',seed=0,k0=4.0,v0=None,lim=1.05,vuflim=None):
        g=s.g; v0=g.v0 if v0 is None else v0
        C,A,P,Q=s.data(s.split(share,how,seed))
        def ok(a):
            vm,cur,vuf=solve3(g,a*C,a*A,P,Q,vv,v0,k0)
            r=vm.max()<=lim+1e-9
            if thermal: r=r and (cur/g.Imax[None,:,None]).max()<=1
            if vuflim: r=r and vuf.max()<=vuflim
            return r
        lo,hi=0.0,6.0
        for _ in range(10):
            mid=(lo+hi)/2
            lo,hi=(mid,hi) if ok(mid) else (lo,mid)
        return lo
