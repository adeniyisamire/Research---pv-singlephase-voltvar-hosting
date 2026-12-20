"""Vectorised radial power flow and inverter-control study on SimBench LV grids."""
import numpy as np, pandas as pd, simbench, pandapower as pp
GRIDS=['rural1','rural2','rural3','semiurb4','semiurb5','urban6']

class Grid:
    def __init__(s,name):
        s.name=name
        net=simbench.get_simbench_net(f'1-LV-{name}--0-sw'); s.net=net
        prof=simbench.get_absolute_values(net,profiles_instead_of_study_cases=True)
        t=net.trafo.iloc[0]; s.sn=t.sn_mva; s.v0=float(net.ext_grid.vm_pu.iloc[0])
        adj={}
        for i,l in net.line.iterrows():
            zb=net.bus.vn_kv[l.from_bus]**2
            z=complex(l.r_ohm_per_km,l.x_ohm_per_km)*l.length_km/l.parallel/zb
            imax=l.max_i_ka*l.parallel*l.df*np.sqrt(3)*net.bus.vn_kv[l.from_bus]  # pu on 1 MVA
            for a,b in((l.from_bus,l.to_bus),(l.to_bus,l.from_bus)): adj.setdefault(a,[]).append((b,z,imax))
        r=t.vkr_percent/100/t.sn_mva; x=np.sqrt((t.vk_percent/100/t.sn_mva)**2-r**2)
        order=[t.lv_bus]; par=[-1]; Z=[complex(r,x)]; Imax=[t.sn_mva]; seen={t.lv_bus,t.hv_bus}; k=0
        while k<len(order):
            for b,z,im in adj.get(order[k],[]):
                if b not in seen: seen.add(b); order.append(b); par.append(k); Z.append(z); Imax.append(im)
            k+=1
        s.order=order; s.par=par; s.Z=np.array(Z); s.Imax=np.array(Imax); s.n=len(order)
        pos={b:i for i,b in enumerate(order)}
        s.lbus=np.array([pos[b] for b in net.load.bus])
        T=len(prof[('load','p_mw')]); s.T=T
        def onbus(a):
            out=np.zeros((T,s.n))
            for j,b in enumerate(s.lbus): out[:,b]+=a[:,j]
            return out
        s.P=onbus(prof[('load','p_mw')][net.load.index].values)
        s.Q=onbus(prof[('load','q_mvar')][net.load.index].values)
        pv=prof[('sgen','p_mw')][net.sgen.index].values/net.sgen.p_mw.values
        s.pvprof=pv  # per-unit PV shapes shipped with this grid

    def alloc(s,alpha,rng=None):
        """kWp (MW) and profile per load connection; total = alpha * transformer rating."""
        w=s.net.load.p_mw.values.astype(float).copy(); m=len(w)
        if rng is not None:                      # random siting: random half of customers, random sizes
            pick=rng.choice(m,max(1,m//2),replace=False); z=np.zeros(m); z[pick]=w[pick]*rng.uniform(.5,1.5,len(pick)); w=z
        cap=alpha*s.sn*w/w.sum()
        idx=np.arange(m)%s.pvprof.shape[1]
        C=np.zeros(s.n); 
        np.add.at(C,s.lbus,cap)
        A=np.zeros((s.pvprof.shape[0],s.n))
        for j,b in enumerate(s.lbus): A[:,b]+=cap[j]*s.pvprof[:,idx[j]]
        return C,A

    def pf(s,S,v0,tol=1e-7):
        """Backward/forward sweep. S = complex net injection (T x n), per unit on 1 MVA."""
        V=np.full(S.shape,v0,dtype=complex)
        for it in range(100):
            J=-np.conj(S/V)                       # current drawn at each node
            for k in range(s.n-1,0,-1): J[:,s.par[k]]+=J[:,k]
            W=np.empty_like(V); W[:,0]=v0-s.Z[0]*J[:,0]
            for k in range(1,s.n): W[:,k]=W[:,s.par[k]]-s.Z[k]*J[:,k]
            d=np.abs(W-V).max(); V=W
            if d<tol: return V,J
        raise RuntimeError('power flow did not converge')

VV=([0.92,0.98,1.02,1.08],[0.44,0,0,-0.44])   # IEEE 1547-2018 Cat. B default volt-var
VW=([1.06,1.10],[1.0,0.2])                   # volt-watt: full power to 1.06, 0.2 pu at 1.10

def solve(g,C,A,P,Q,mode,v0,pf_fixed=0.95):
    T,n=P.shape; qpv=np.zeros((T,n)); lim=np.ones((T,n)); has=C>0
    def ppv():
        p=np.minimum(A,lim*C)
        if mode in('vv','vvvw'): p=np.minimum(p,np.sqrt(np.maximum(C**2-qpv**2,0)))
        if mode=='pf': p=np.minimum(p,pf_fixed*C)
        return p
    for it in range(400):
        p=ppv()
        if mode=='pf': qpv=-p*np.tan(np.arccos(pf_fixed))
        V,J=g.pf((p-P)+1j*(qpv-Q),v0)
        if mode in('none','pf'): break
        v=np.abs(V); err=0
        if mode in('vv','vvvw'):
            new=np.interp(v,*VV)*C; dq=new-qpv; qpv=qpv+0.2*dq; err=np.abs(dq[:,has]/C[has]).max()
        if mode in('vw','vvvw'):
            new=np.interp(v,*VW); dl=new-lim; lim=lim+0.1*dl; err=max(err,np.abs(dl[:,has]).max())
        if err<2e-3: break
    else: raise RuntimeError(f'control loop did not converge {g.name} {mode} {err}')
    return V,J,ppv(),qpv
