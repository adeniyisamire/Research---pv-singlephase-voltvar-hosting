"""Sequential PV adoption: which phase should each new single-phase inverter use?"""
import sys, os, time, numpy as np, pandas as pd
from three import *
RULES=['random','roundrobin','capacity','volt1','volt20','model']
def loads3(c,loadcase,seed):
    """T_all x n x 3 load arrays; 'single' puts each load point wholly on one random phase."""
    g=c.g; load=g.net.load
    P=np.repeat(g.P[:,:,None],3,2); Q=np.repeat(g.Q[:,:,None],3,2)
    if loadcase=='single':
        import simbench
        pr=simbench.get_absolute_values(g.net,profiles_instead_of_study_cases=True)
        ph=np.random.default_rng(5000+seed).integers(0,3,len(load))
        P=np.zeros_like(P); Q=np.zeros_like(Q)
        for j,b in enumerate(c.lbus):
            P[:,b,ph[j]]+=3*pr[('load','p_mw')][load.index[j]].values
            Q[:,b,ph[j]]+=3*pr[('load','q_mvar')][load.index[j]].values
    return P,Q
def assign(c,rule,seed,P,Q,aref=0.8,noise=0.002,k0=4.0):
    """Return m x 3 phase matrix. Installations arrive in random order."""
    g=c.g; m=len(c.cap); rng=np.random.default_rng(seed); order=rng.permutation(m)
    mrng=np.random.default_rng(10_000+seed)           # measurement randomness
    idx=np.arange(m)%g.pvprof.shape[1]; tot=g.pvprof.sum(1); sunny=np.where(tot>=np.quantile(tot[tot>0.01],0.8))[0]
    design=int(np.argmax(tot*g.pvprof.shape[0]-g.P.sum(1)/max(g.sn,1e-9)))
    W=np.zeros((m,3)); inst=np.zeros(3); done=[]
    def flows(ts,extra=None):
        n=g.n; C=np.zeros((n,3)); A=np.zeros((len(ts),n,3))
        for j,f in done+([extra] if extra else []):
            C[c.lbus[j],f]+=3*aref*c.cap[j]; A[:,c.lbus[j],f]+=3*aref*c.cap[j]*g.pvprof[ts,idx[j]]
        return solve3(g,C,A,P[ts],Q[ts],False,g.v0,k0)[0]
    for i,j in enumerate(order):
        if rule=='random': f=int(rng.integers(3))
        elif rule=='roundrobin': f=i%3
        elif rule=='capacity': f=int(rng.choice(np.flatnonzero(inst<=inst.min()+1e-12)))
        elif rule in('volt1','volt20'):
            ts=mrng.choice(sunny,1 if rule=='volt1' else 20,replace=False)
            v=flows(ts)[:,c.lbus[j],:]; v=(v+mrng.normal(0,noise,v.shape)).mean(0)
            f=int(rng.choice(np.flatnonzero(v<=v.min()+1e-7)))
        else:                                              # full network model: try all three phases
            score=[flows(np.array([design]),(j,f)).max() for f in range(3)]
            score=np.array(score); f=int(rng.choice(np.flatnonzero(score<=score.min()+1e-7)))
        W[j,f]=1; inst[f]+=c.cap[j]; done.append((j,f))
    return W
def hc(c,W,P,Q,vv,k0=4.0):
    g=c.g; C,A,_,_=c.data(W); P=P[c.ts]; Q=Q[c.ts]
    def ok(a):
        vm,cur,_=solve3(g,a*C,a*A,P,Q,vv,g.v0,k0)
        return vm.max()<=1.05+1e-9 and (cur/g.Imax[None,:,None]).max()<=1
    lo,hi=0.0,6.0
    for _ in range(10):
        mid=(lo+hi)/2
        lo,hi=(mid,hi) if ok(mid) else (lo,mid)
    return lo
def jobs():
    for seed in range(20):
        for lc in ['balanced','single']:
            for rule in RULES:
                yield dict(exp='main',load=lc,rule=rule,seed=seed,aref=0.8,noise=0.002,k0=4.0)
    for seed in range(10):
        for aref in (0.4,1.5): yield dict(exp='aref',load='balanced',rule='volt20',seed=seed,aref=aref,noise=0.002,k0=4.0)
        for nz in (0.0,0.01):
            for r in ('volt1','volt20'): yield dict(exp='noise',load='balanced',rule=r,seed=seed,aref=0.8,noise=nz,k0=4.0)
        for k in (1.0,6.0):
            for r in ('random','volt20','capacity'): yield dict(exp='k0',load='balanced',rule=r,seed=seed,aref=0.8,noise=0.002,k0=k)
if __name__=='__main__':
    t0=time.time(); limit=float(sys.argv[1]); J=list(jobs())
    for nm in GRIDS:
        f=f'ph_{nm}.csv'; done=len(pd.read_csv(f)) if os.path.exists(f) else 0
        if done>=len(J): continue
        c=Case3(nm,200); cache={}
        for i in range(done,len(J)):
            j=J[i]; key=(j['load'],j['seed'] if j['load']=='single' else 0)
            if key not in cache: cache={key:loads3(c,*key)}
            P,Q=cache[key]
            W=assign(c,j['rule'],j['seed'],P,Q,j['aref'],j['noise'],j['k0'])
            r=dict(j,grid=nm,hc_none=hc(c,W,P,Q,False,j['k0']),hc_vv=hc(c,W,P,Q,True,j['k0']) if j['load']=='balanced' or j['rule'] in RULES else np.nan)
            pd.DataFrame([r]).to_csv(f,mode='a',header=(i==0),index=False)
            if time.time()-t0>limit: print(nm,i+1,len(J)); sys.exit()
        print(nm,'done',time.time()-t0,flush=True)
