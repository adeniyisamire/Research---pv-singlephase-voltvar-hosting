import sys,os,time
from p2 import *
t0=time.time(); lim=float(sys.argv[1]); f='stage4/s4_ilr.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','seed','scen']].values)) if os.path.exists(f) else set()
for nm in GRIDS:
    c=Case3(nm,400); pk=float(c.g.pvprof.max())
    for seed in list(range(10))+[-1]:
        W=np.full((len(c.cap),3),1/3) if seed<0 else W_random(c,seed)
        for ilr in (1.1,1.2,1.3):
            sc=f'ilr{ilr}'
            if (nm,seed,sc) in done: continue
            h=hc(c,W,True,srel=(1/ilr)/pk); pd.DataFrame([dict(grid=nm,seed=seed,scen=sc,hc=h)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
            if time.time()-t0>lim: print('stopped',nm,seed,sc); sys.exit()
print('done')
