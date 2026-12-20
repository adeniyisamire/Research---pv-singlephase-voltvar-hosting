import sys,os,time
from p4 import *
t0=time.time(); lim=float(sys.argv[1]); f='stage4/s4_real.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','seed','scen','mode']].values)) if os.path.exists(f) else set()
cache={}
for nm in GRIDS:
    c=Case3(nm,400); srel=(1/1.2)/float(c.g.pvprof.max())
    for seed in range(10):
        for sc in ('cap4.6','loads_single','vuf2'):
            for mode in ('none','vv'):
                if (nm,seed,sc,mode) in done: continue
                vv=mode=='vv'
                if sc=='cap4.6': h=hc(c,W_random(c,seed,4.6),vv,srel=srel)
                elif sc=='loads_single': h=hc(c,W_random(c,seed),vv,srel=srel,loads=loads_single(c,seed))
                else: h=hc_vuf(c,W_random(c,seed),vv,srel)
                pd.DataFrame([dict(grid=nm,seed=seed,scen=sc,mode=mode,hc=h)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
                if time.time()-t0>lim: print('stopped',nm,seed,sc); sys.exit()
print('done')
