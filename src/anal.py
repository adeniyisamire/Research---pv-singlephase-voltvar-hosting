import pandas as pd, numpy as np, glob, copy, pandapower as pp
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from study import *
S=pd.concat([pd.read_csv(f'sens_{g}.csv') for g in GRIDS]); S.to_csv('sens_all.csv',index=False)
p=S.pivot_table(index='case',columns=['grid','control'],values='hc')
gain=pd.DataFrame({g:100*(p[g]['vv']/p[g]['none']-1) for g in GRIDS}); print(gain.round(0).to_string()); print(p.round(2).T.to_string())
for g in GRIDS:
    d=pd.read_csv(f'site_{g}.csv').pivot(index='draw',columns='control',values='hc')
    r=100*(d.vv/d['none']-1); print(g,d.quantile([.05,.5,.95]).round(2).to_dict(),r.quantile([.05,.5,.95]).round(1).tolist(),(r<0).mean())
# audit: independent check of controlled solution at the hosting limit
H=pd.read_csv('hc_all.csv')
for g in GRIDS:
    c=Case(g); a=H[(H.grid==g)&(H.control=='vv')&(H.rule=='strict')&H.thermal].hc.iloc[0]
    C,A=c.g.alloc(a); A=A[c.sun]; v,cur,pw,q=solve(c.g,C,A,c.P,c.Q,'vv',c.g.v0)
    load=(cur/c.g.Imax).max(1); ts=[v.max(1).argmax(),load.argmax()]; ev=0; el=0; vm=0; ll=0
    for t in ts:
        m=copy.deepcopy(c.g.net); m.sgen=m.sgen.iloc[0:0]; m.load=m.load.iloc[0:0]
        for k,b in enumerate(c.g.order): pp.create_load(m,b,p_mw=c.P[t,k]-pw[t,k],q_mvar=c.Q[t,k]-q[t,k])
        pp.runpp(m,numba=False,trafo_model='pi')
        ev=max(ev,np.abs(m.res_bus.vm_pu.loc[c.g.order].values-v[t]).max())
        vm=max(vm,m.res_bus.vm_pu.loc[c.g.order].max()); ll=max(ll,m.res_line.loading_percent.max(),m.res_trafo.loading_percent.max())
    worst=np.unravel_index((cur/c.g.Imax).argmax(),cur.shape)[1]
    print('AUDIT',g,a,round(float(ev),6),round(float(vm),4),round(float(ll),1),'binding element', 'transformer' if worst==0 else 'line', round(float(v.max()),4))
# figure
base=H[(H.rule=='strict')]
fig,ax=plt.subplots(1,2,figsize=(10,3.8),sharey=True)
for a_,th,t in zip(ax,[False,True],['Voltage limit only','Voltage and thermal limits']):
    d=base[base.thermal==th].pivot(index='grid',columns='control',values='hc').loc[GRIDS]
    x=np.arange(6); a_.bar(x-.2,d['none'],.4,label='No control'); a_.bar(x+.2,d['vv'],.4,label='Volt-VAR')
    a_.set_xticks(x,GRIDS,rotation=35); a_.set_title(t)
ax[0].set_ylabel('Hosting capacity (PV kWp / transformer kVA)'); ax[0].legend(); plt.tight_layout()
plt.savefig('/mnt/user-data/outputs/fig1_hosting_capacity.png',dpi=180)
