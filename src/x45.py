import sys,os,time,itertools
from p2 import *
t0=time.time(); lim=float(sys.argv[1]); f='x45.csv'
done=set(map(tuple,pd.read_csv(f)[['grid','exp','seed','scen','mode']].values)) if os.path.exists(f) else set()
jobs=[]
for nm in GRIDS:
    for seed in range(5):
        for kr,kx in itertools.product((1,4,8),(1,4,8)): jobs.append((nm,'rx',seed,f'{kr}x{kx}'))
    for seed in range(10):
        for sc in ('cap4.6','loads_single'): jobs.append((nm,'real',seed,sc))
cache={}
for nm,exp,seed,sc in jobs:
    if all((nm,exp,seed,sc,m) in done for m in ('none','vv')): continue
    if nm not in cache: cache={nm:Case3(nm,400)}
    c=cache[nm]; kr=kx=4.0; loads=None; W=W_random(c,seed)
    if exp=='rx': kr,kx=map(float,sc.split('x'))
    elif sc=='cap4.6': W=W_random(c,seed,4.6)
    else: loads=loads_single(c,seed)
    for mode in ('none','vv'):
        h=hc(c,W,mode=='vv',srel=1.0,kr=kr,kx=kx,loads=loads)
        pd.DataFrame([dict(grid=nm,exp=exp,seed=seed,scen=sc,mode=mode,hc=h)]).to_csv(f,mode='a',header=not os.path.exists(f),index=False)
    if time.time()-t0>lim: print('stopped',nm,exp,seed,sc); sys.exit()
print('done')
