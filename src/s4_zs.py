import sys,os,time,itertools
from p2 import *
t0=time.time(); lim=float(sys.argv[1]); f='stage4/s4_zs.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','seed','scen','mode']].values)) if os.path.exists(f) else set()
for nm in GRIDS:
    c=Case3(nm,400); pk=float(c.g.pvprof.max()); srel=(1/1.2)/pk
    for seed in range(5):
        W=W_random(c,seed)
        for kr,kx in itertools.product((1.5,4,7),(2,4,6)):
            sc=f'{kr}x{kx}'
            for mode in ('none','vv'):
                if (nm,seed,sc,mode) in done: continue
                h=hc(c,W,mode=='vv',srel=srel,kr=float(kr),kx=float(kx))
                pd.DataFrame([dict(grid=nm,seed=seed,scen=sc,mode=mode,hc=h)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
                if time.time()-t0>lim: print('stopped',nm,seed,sc); sys.exit()
print('done')
