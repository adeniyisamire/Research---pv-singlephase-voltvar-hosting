# Independent check of three-phase Volt-VAR: feed the kernel's converged Q and P to OpenDSS, compare voltages and curve consistency
from three import *
import opendssdirect as dss
ipx=lambda v:np.interp(v,[.92,.98,1.02,1.08],[.44,0,0,-.44])
for nm in GRIDS:
    g=Grid(nm); c=Case3(nm,200); C,A,P,Q=c.data(c.split(1.0,'random',3)); a=0.9; C=a*C; A=a*A
    t=int(np.argmax(A.sum((1,2))-P.sum((1,2)))); vm,cur,_=solve3(g,C,A[t:t+1],P[t:t+1],Q[t:t+1],True,g.v0,4.0)
    q=ipx(vm[0])*C; p=np.minimum(np.minimum(A[t],C),np.sqrt(np.maximum(C**2-q**2,0)))
    dss.Text.Command('clear'); zb=0.16; z=g.Z[0]*zb
    dss.Text.Command(f'new circuit.c basekv=0.4 pu={g.v0} phases=3 bus1=src r1={z.real} x1={z.imag} r0={z.real} x0={z.imag}')
    dss.Text.Command('new line.tr bus1=src bus2=b0 phases=3 r1=1e-7 x1=1e-7 r0=1e-7 x0=1e-7 c1=0 c0=0 length=1')
    for k in range(1,g.n):
        z=g.Z[k]*zb; dss.Text.Command(f'new line.l{k} bus1=b{g.par[k]} bus2=b{k} phases=3 r1={z.real} x1={z.imag} r0={4*z.real} x0={4*z.imag} c1=0 c0=0 length=1')
    for k in range(g.n):
        for f in range(3):
            pk=(P[t,k,f]-p[k,f])/3*1000; qk=(Q[t,k,f]-q[k,f])/3*1000
            if abs(pk)+abs(qk)>0: dss.Text.Command(f'new load.d{k}_{f} bus1=b{k}.{f+1} phases=1 kv={0.4/3**.5} kw={pk} kvar={qk} model=1 vminpu=0.5 vmaxpu=1.5')
    dss.Text.Command('set voltagebases=[0.4]'); dss.Text.Command('calcv'); dss.Text.Command('set tolerance=1e-9'); dss.Text.Command('solve')
    err=0
    for k in range(g.n):
        dss.Circuit.SetActiveBus(f'b{k}'); v=np.array(dss.Bus.puVmagAngle())[0::2]; err=max(err,np.abs(v-vm[0,k]).max())
    print(nm,'max |V diff| vs OpenDSS',f'{err:.2e}','max Vmag',round(vm.max(),4),'max reactive/rating',round(float(np.abs(q).max()/max(C.max(),1e-9)),3),flush=True)
