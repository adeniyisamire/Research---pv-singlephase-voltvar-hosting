import os, sys, pandas as pd
from study import *
V={'base':{},'v0=1.00':dict(v0=1.00),'v0=1.035':dict(v0=1.035),'Vmax=1.04':dict(lim=1.04),'Vmax=1.06':dict(lim=1.06),
'Z x0.8':dict(z=0.8),'Z x1.2':dict(z=1.2),'load x0.7':dict(lf=0.7),'load x1.3':dict(lf=1.3),
'steep volt-var':dict(vv=([0.92,0.98,1.01,1.05],[0.44,0,0,-0.44]))}
for nm in sys.argv[1:]:
    c=Case(nm); f=f'sens_{nm}.csv'
    R=[tuple(r) for r in pd.read_csv(f).values] if os.path.exists(f) else []
    for k,kw in V.items():
        for mode in ['none','vv']:
            if any(r[1]==k and r[2]==mode for r in R): continue
            R.append((nm,k,mode,c.hc(mode,'strict',True,**kw)))
            pd.DataFrame(R,columns=['grid','case','control','hc']).to_csv(f,index=False)
        pd.DataFrame(R,columns=['grid','case','control','hc']).to_csv(f'sens_{nm}.csv',index=False)
    S=[(nm,i,m,c.hc(m,'snapshot',True,rng_seed=i)) for i in range(200) for m in ['none','vv']]
    pd.DataFrame(S,columns=['grid','draw','control','hc']).to_csv(f'site_{nm}.csv',index=False)
    print(nm,flush=True)
