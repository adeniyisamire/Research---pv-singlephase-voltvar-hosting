# (1) balanced limit vs published balanced results  (2) OpenDSS  (3) screening vs full year
from three import *
import opendssdirect as dss, time
H=pd.read_csv('hc_all.csv'); rows=[]
for nm in GRIDS:
    g=Grid(nm); c=Case3(nm)
    for vv in [False,True]:
        for th in [False,True]:
            a=c.hc(vv,th,share=0.0); b=H[(H.grid==nm)&(H.control==('vv' if vv else 'none'))&(H.rule=='strict')&(H.thermal==th)].hc.iloc[0]
            rows.append((nm,vv,th,a,b))
    # OpenDSS, unbalanced, no control
    C,A,P,Q=c.data(c.split(1.0,'random',3)); t=len(c.ts)-1
    vm,cur,vuf=solve3(g,1.0*C,1.0*A[t:t+1],P[t:t+1],Q[t:t+1],False,g.v0,4.0)
    dss.Text.Command('clear'); zb=0.16   # ohm base: 0.4^2 / 1 MVA
    z=g.Z[0]*zb
    dss.Text.Command(f'new circuit.c basekv=0.4 pu={g.v0} phases=3 bus1=src r1={z.real} x1={z.imag} r0={z.real} x0={z.imag}')
    dss.Text.Command('new line.tr bus1=src bus2=b0 phases=3 r1=1e-7 x1=1e-7 r0=1e-7 x0=1e-7 c1=0 c0=0 length=1')
    for k in range(1,g.n):
        z=g.Z[k]*zb
        dss.Text.Command(f'new line.l{k} bus1=b{g.par[k]} bus2=b{k} phases=3 r1={z.real} x1={z.imag} r0={4*z.real} x0={4*z.imag} c1=0 c0=0 length=1')
    for k in range(g.n):
        for f in range(3):
            p=(P[t,k,f]-min(A[t,k,f],C[k,f]))/3*1000; q=Q[t,k,f]/3*1000
            if abs(p)+abs(q)>0: dss.Text.Command(f'new load.d{k}_{f} bus1=b{k}.{f+1} phases=1 kv={0.4/3**.5} kw={p} kvar={q} model=1 vminpu=0.5 vmaxpu=1.5')
    dss.Text.Command('set voltagebases=[0.4]'); dss.Text.Command('calcv'); dss.Text.Command('set tolerance=1e-9'); dss.Text.Command('solve')
    assert dss.Solution.Converged()
    err=0
    for k in range(g.n):
        dss.Circuit.SetActiveBus(f'b{k}'); v=np.array(dss.Bus.puVmagAngle())[0::2]
        err=max(err,np.abs(v-vm[0,k]).max())
    print('OPENDSS',nm,err,flush=True)
df=pd.DataFrame(rows,columns=['grid','vv','thermal','three_phase_screened','balanced_full_year'])
df.to_csv('val3_balanced.csv',index=False); print(df.round(3).to_string(index=False))
for nm in ['rural1','semiurb4','urban6']:
    a=Case3(nm); b=Case3(nm,full=True)
    for vv in [False,True]:
        for seed in [1,2]:
            print('SCREEN',nm,vv,seed,round(a.hc(vv,True,seed=seed),3),round(b.hc(vv,True,seed=seed),3),flush=True)
