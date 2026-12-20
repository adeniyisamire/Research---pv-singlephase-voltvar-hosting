from study import *
import time
t0=time.time(); R=[]; F=[]
import sys
for nm in sys.argv[1:]:
    c=Case(nm)
    for mode in MODES:
        for rule in ['snapshot','strict','p95']:
            for th in [False,True]:
                R.append((nm,mode,rule,th,c.hc(mode,rule,th)))
        for a in [0.5,1.0,1.5]:
            F.append(dict(grid=nm,mode=mode,alpha=a,**c.metrics(a,mode,full=True)))
    print(nm,time.time()-t0,flush=True)
    pd.DataFrame(R,columns=['grid','control','rule','thermal','hc']).to_csv(f'hc_{sys.argv[1]}.csv',index=False)
    pd.DataFrame(F).to_csv(f'fixed_{sys.argv[1]}.csv',index=False)
