from three import *
for nm in GRIDS:
    c=Case3(nm,150); g=c.g; C,A,P,Q=c.data(c.split(1.0,'random',0)); out=[]
    for vv in (0,1):
        f=[]
        for a in np.linspace(0.1,4,40):
            vm,cur,_=solve3(g,a*C,a*A,P,Q,vv,g.v0,4.0)
            f.append(vm.max()<=1.05 and (cur/g.Imax[None,:,None]).max()<=1)
        out.append(int(sum(f[i]!=f[i+1] for i in range(39))))
    print(nm,'feasibility transitions (none, vv):',out,flush=True)
