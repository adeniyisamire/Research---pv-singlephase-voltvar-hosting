from p4 import *
import numpy as np, pandas as pd
rows=[]
for nm in GRIDS:
    c=Case3(nm,400); g=c.g; srel=(1/1.2)/float(g.pvprof.max())
    for seed in range(3):
        W=W_random(c,seed); C,A,_,_=c.data(W); P0,Q0=loads_bal(c); P=P0[c.ts];Q=Q0[c.ts]; Cinv=C*srel*g.pvprof.max()
        for vv in (False,True):
            def st(a):
                vm,cur,vuf=solve3x(g,a*Cinv,a*A,P,Q,vv,g.v0,4.0,4.0); return vm.max(),(cur/g.Imax[None,:,None]).max(),vuf.max()
            lo,hi=0.0,6.0
            for _ in range(10):
                mid=(lo+hi)/2; v,th,u=st(mid); ok=v<=1.05+1e-9 and th<=1
                lo,hi=(mid,hi) if ok else (lo,mid)
            v,th,u=st(lo)
            # which limit fails just above
            v2,th2,u2=st(hi)
            rows.append(dict(grid=nm,seed=seed,vv=vv,hc=lo,vuf_at_hc=u,vmax=v,thermal=th,above_v=v2,above_th=th2,above_vuf=u2))
        print(nm,seed,flush=True)
df=pd.DataFrame(rows); df.to_csv('diag_vuf.csv',index=False)
print(df.groupby(['grid','vv'])[['hc','vuf_at_hc','above_vuf','above_v','above_th']].agg(['min','max']).round(4).to_string())
