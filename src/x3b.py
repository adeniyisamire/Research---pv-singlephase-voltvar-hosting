# Native OpenDSS Volt-VAR (InvControl) vs the study's solver, same grid / phases / loads / solar
from p2 import *
import opendssdirect as dss, sys
ipx=lambda v:np.interp(v,[.92,.98,1.02,1.08],[.44,0,0,-.44])
def run(nm,seed=3,srel=1.0,frac=0.9,nsteps=3,kr=4.0,kx=4.0):
    c=Case3(nm,400); g=c.g; W=W_random(c,seed); a=frac*hc(c,W,True,srel=srel,kr=kr,kx=kx)
    C,A,_,_=c.data(W); P0,Q0=loads_bal(c); Cinv=C*srel*g.pvprof.max()
    exp=A.sum((1,2))-P0[c.ts].sum((1,2)); steps=[int(np.argmax(exp)),int(np.argsort(exp)[len(exp)//2]),int(np.argsort(exp)[len(exp)//4])][:nsteps]
    rows=[]
    for s in steps:
        t=c.ts[s]; vm,cur,_=solve3x(g,a*Cinv,a*A[s:s+1],P0[t:t+1],Q0[t:t+1],True,g.v0,kr,kx)
        dss.Text.Command('clear'); zb=0.16; z=g.Z[0]*zb
        dss.Text.Command(f'new circuit.c basekv=0.4 pu={g.v0} phases=3 bus1=src r1={z.real} x1={z.imag} r0={z.real} x0={z.imag}')
        dss.Text.Command('new line.tr bus1=src bus2=b0 phases=3 r1=1e-7 x1=1e-7 r0=1e-7 x0=1e-7 c1=0 c0=0 length=1')
        for k in range(1,g.n):
            z=g.Z[k]*zb; dss.Text.Command(f'new line.l{k} bus1=b{g.par[k]} bus2=b{k} phases=3 r1={z.real} x1={z.imag} r0={kr*z.real} x0={kx*z.imag} c1=0 c0=0 length=1')
        for k in range(g.n):
            for f in range(3):
                pl=P0[t,k,f]/3*1000; ql=Q0[t,k,f]/3*1000
                if pl+ql>0: dss.Text.Command(f'new load.d{k}_{f} bus1=b{k}.{f+1} phases=1 kv={0.4/3**.5} kw={pl} kvar={ql} model=1 vminpu=0.5 vmaxpu=1.5')
        names=[]
        for k in range(g.n):
            for f in range(3):
                if C[k,f]>0:
                    kva=a*Cinv[k,f]/3*1000; pm=a*A[s,k,f]/3*1000
                    dss.Text.Command(f'new pvsystem.pv{k}_{f} bus1=b{k}.{f+1} phases=1 kv={0.4/3**.5} kva={kva} pmpp={pm} irradiance=1 temperature=25 pf=1 %cutin=0.0001 %cutout=0.0001 vminpu=0.5 vmaxpu=1.5')
                    names.append((k,f,kva))
        dss.Text.Command('new xycurve.vvc npts=4 xarray=[0.92 0.98 1.02 1.08] yarray=[0.44 0 0 -0.44]')
        dss.Text.Command('new invcontrol.ic mode=VOLTVAR voltage_curvex_ref=rated vvc_curve1=vvc refreactivepower=VARMAX deltaq_factor=0.5 varchangetolerance=0.00001 voltagechangetolerance=0.00001 eventlog=no')
        dss.Text.Command('set voltagebases=[0.4]'); dss.Text.Command('calcv'); dss.Text.Command('set controlmode=static maxcontroliter=500 maxiter=100 tolerance=1e-9'); dss.Text.Command('solve')
        vd=np.zeros((g.n,3)); 
        for k in range(g.n):
            dss.Circuit.SetActiveBus(f'b{k}'); nodes=dss.Bus.Nodes(); mags=np.array(dss.Bus.puVmagAngle())[0::2]
            for nd,mg in zip(nodes,mags):
                if nd in (1,2,3): vd[k,nd-1]=mg
        dp=0;dq=0; pr=[]
        for k,f,kva in names:
            dss.Circuit.SetActiveElement(f'PVSystem.pv{k}_{f}'); pw=dss.CktElement.Powers(); pg,qg=-pw[0],-pw[1]
            qexp=ipx(vd[k,f])*kva; pexp=min(a*A[s,k,f]/3*1000,float(np.sqrt(max(kva**2-qexp**2,0)))); dq=max(dq,abs(qg-qexp)/kva); dp=max(dp,abs(pg-pexp)/kva); pr.append(pg/max(pexp,1e-9))
        rows.append(dict(grid=nm,step=int(t),alpha=round(a,3),max_dV=float(np.abs(vd-vm[0]).max()),max_Vsolver=float(vm.max()),max_Vdss=float(vd.max()),max_dQ_over_rating=dq,max_dP_over_rating=dp,P_ratio_med=float(np.median(pr)),converged=dss.Solution.Converged()))
        print(rows[-1],flush=True)
    return rows
if __name__=='__main__':
    R=[]
    for nm in (sys.argv[1:] or GRIDS): R+=run(nm)
    pd.DataFrame(R).to_csv(f'x3b_opendss_{"_".join(sys.argv[1:]) or "all"}.csv',index=False)
