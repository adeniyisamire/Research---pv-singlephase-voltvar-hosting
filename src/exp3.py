import sys, os, time, pandas as pd
from three import *
def jobs():
    for seed in range(50):
        for vv in (0,1):
            yield dict(exp='mc',share=1.0,how='random',seed=seed,vv=vv,th=1,k0=4.0,v0=1.025)
    for seed in range(10):
        for vv in (0,1):
            b=dict(how='random',seed=seed,vv=vv,th=1,k0=4.0,v0=1.025)
            yield dict(b,exp='vonly',share=1.0,th=0)
            for sh in (.25,.5,.75): yield dict(b,exp='share',share=sh)
            yield dict(b,exp='phasebal',share=1.0,how='balanced')
            for k in (1.0,3.0,6.0): yield dict(b,exp='k0',share=1.0,k0=k)
            for v in (1.0,1.035): yield dict(b,exp='v0',share=1.0,v0=v)
    for vv in (0,1): yield dict(exp='worst',share=1.0,how='A',seed=0,vv=vv,th=1,k0=4.0,v0=1.025)
t0=time.time(); nm=sys.argv[1]; f=f'u_{nm}.csv'; c=Case3(nm)
done=len(pd.read_csv(f)) if os.path.exists(f) else 0
J=list(jobs())
for i in range(done,len(J)):
    j=J[i]; h=c.hc(j['vv'],j['th'],j['share'],j['how'],j['seed'],j['k0'],j['v0'])
    pd.DataFrame([dict(j,grid=nm,hc=h)]).to_csv(f,mode='a',header=(i==0),index=False)
    if time.time()-t0>float(sys.argv[2]): break
print(nm,i+1,len(J),time.time()-t0)
