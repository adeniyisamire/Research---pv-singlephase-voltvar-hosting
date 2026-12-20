import sys,os,time
from p2 import *
t0=time.time(); lim=float(sys.argv[1]); f='x1_rating.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','seed','scen']].values)) if os.path.exists(f) else set()
for nm in GRIDS:
    c=Case3(nm,400)
    for seed in list(range(10))+[-1]:                       # -1 = balanced three-phase PV (reference)
        W=np.full((len(c.cap),3),1/3) if seed<0 else W_random(c,seed)
        for scen in ['none','vv_nameplate','vv_1.2peak','vv_1.0peak']:
            if (nm,seed,scen) in done: continue
            vv=scen!='none'; srel={'none':None,'vv_nameplate':None,'vv_1.2peak':1.2,'vv_1.0peak':1.0}[scen]
            h=hc(c,W,vv,srel=srel); pd.DataFrame([dict(grid=nm,seed=seed,scen=scen,hc=h)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
            if time.time()-t0>lim: print('stopped at',nm,seed,scen); sys.exit()
print('x1 done')
