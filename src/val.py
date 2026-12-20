from core import *
import copy
rng=np.random.default_rng(1); rows=[]
for nm in GRIDS:
    g=Grid(nm); C,A=g.alloc(1.0); net=g.net
    ts=np.r_[rng.choice(g.T,20,replace=False), np.argmax(A.sum(1)-g.P.sum(1))]
    V,J=g.pf((A[ts]-g.P[ts])-1j*g.Q[ts],g.v0)
    errs=[]
    for i,t in enumerate(ts):
        m=copy.deepcopy(net); m.sgen=m.sgen.iloc[0:0]
        m.load=m.load.iloc[0:0]
        for k,b in enumerate(g.order):
            pp.create_load(m,b,p_mw=g.P[t,k]-A[t,k],q_mvar=g.Q[t,k])
        pp.runpp(m,numba=False,trafo_model='pi',tolerance_mva=1e-9)
        errs.append(np.abs(m.res_bus.vm_pu.loc[g.order].values-np.abs(V[i])))
    e=np.array(errs); rows.append((nm,g.n,len(g.lbus),g.sn*1000,e.mean(),e.max()))
df=pd.DataFrame(rows,columns=['grid','nodes','loads','trafo_kVA','mean_abs_err_pu','max_abs_err_pu']); print(df.to_string(index=False)); df.to_csv('validation.csv',index=False)
print(Grid('rural1').net.loadcases)
