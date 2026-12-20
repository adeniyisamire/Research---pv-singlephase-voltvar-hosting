import sys,os,time
from p2 import *
t0=time.time(); lim=float(sys.argv[1]); f='x6_exact.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','seed','scen','mode']].values)) if os.path.exists(f) else set()
for nm in GRIDS:
    full=Case3(nm,full=True)
    for seed in (0,1):
        for sc in ('balanced_loads','loads_single'):
            for mode in ('none','vv'):
                if (nm,seed,sc,mode) in done: continue
                c0=Case3(nm,400); c=Case3(nm,400); W=W_random(c,seed); loads=loads_single(c,seed) if sc=='loads_single' else None
                s=hc(c0,W,mode=='vv',srel=1.0,loads=loads)
                e,it=hc_exact(c,full,W,mode=='vv',loads=loads,srel=1.0)
                pd.DataFrame([dict(grid=nm,seed=seed,scen=sc,mode=mode,screened=s,exact=e,iters=it)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
                if time.time()-t0>lim: print('stopped',nm,seed,sc,mode); sys.exit()
print('done')
