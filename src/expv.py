from three import *
import time
rows=[]; t0=time.time()
for seed in range(20):
    for nm in GRIDS:
        if seed==0: globals().setdefault('cache',{})[nm]=Case3(nm)
        for vv in (0,1): rows.append((nm,seed,vv,cache[nm].hc(vv,True,seed=seed,vuflim=0.02)))
    d=pd.DataFrame(rows,columns=['grid','seed','vv','hc']); d.to_csv('vuf.csv',index=False)
    if time.time()-t0>240: break
u=pd.read_csv('unbalanced_all.csv'); u=u[(u.exp=='mc')&(u.seed<=seed)]
print('seeds',seed+1)
for g in GRIDS:
    p=d[d.grid==g].pivot(index='seed',columns='vv',values='hc'); q=u[u.grid==g].pivot(index='seed',columns='vv',values='hc')
    r=100*(p[1]/p[0]-1)
    print(g,'none',p[0].median().round(2),'vv',p[1].median().round(2),'gain',r.median().round(1),r.quantile([.05,.95]).round(1).tolist(),'no-VUF medians',q[0].median().round(2),q[1].median().round(2),'share of draws where VUF lowers HC(vv)',(p[1]<q[1]-.01).mean())
