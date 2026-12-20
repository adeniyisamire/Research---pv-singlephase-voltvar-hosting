import pandas as pd, numpy as np
from core import GRIDS
import csv
A_=['exp','share','how','seed','vv','th','k0','v0','grid','hc']; B_=['how','seed','vv','th','k0','v0','exp','share','grid','hc']
rows=[]
for g in GRIDS:
    for r in list(csv.reader(open(f'u_{g}.csv')))[1:]:
        rows.append(dict(zip(A_ if r[0] in ('mc','worst') else B_,r)))
D=pd.DataFrame(rows)
for col in ['share','seed','vv','th','k0','v0','hc']: D[col]=pd.to_numeric(D[col])
D=D[~((D.exp=='mc')&(D.seed>=50))&~((~D.exp.isin(['mc','worst']))&(D.seed>=10))]
D.to_csv('unbalanced_all.csv',index=False)
rng=np.random.default_rng(0)
def pair(d):
    p=d.pivot(index='seed',columns='vv',values='hc'); return p[0].values,p[1].values
H=pd.read_csv('hc_all.csv'); 
print('MC: balanced none, vv | unbalanced median none, vv | gain median, bootstrap CI of median, p5,p95, frac<=0')
for g in GRIDS:
    n,v=pair(D[(D.grid==g)&(D.exp=='mc')]); r=100*(v/n-1)
    ci=np.percentile([np.median(rng.choice(r,len(r))) for _ in range(5000)],[2.5,97.5])
    b=H[(H.grid==g)&(H.rule=='strict')&H.thermal].set_index('control').hc
    print(g,len(r),b['none'],b['vv'],np.median(n).round(2),np.median(v).round(2),round(np.median(r),1),ci.round(1),np.percentile(r,[5,95]).round(1),(r<=0).mean())
def med(e,**kw):
    d=D[D.exp==e]
    for k,v in kw.items(): d=d[d[k]==v]
    return d
def tab(title,cases):
    print(title)
    for lab,d in cases:
        out=[]
        for g in GRIDS:
            x=d[d.grid==g]; n,v=pair(x); out.append((round(float(np.median(n)),2),round(float(np.median(v)),2),int(round(np.median(100*(v/n-1))))))
        print(lab,out)
base=D[(D.exp=='mc')&(D.seed<10)]
tab('share',[(s,med('share',share=s)) for s in (.25,.5,.75)]+[(1.0,base)])
tab('k0',[(k,med('k0',k0=k)) for k in (1.,3.,6.)]+[(4,base)])
tab('v0',[(k,med('v0',v0=k)) for k in (1.0,1.035)]+[(1.025,base)])
tab('phasebal',[('bal',med('phasebal'))]); tab('vonly',[('v',med('vonly'))]); tab('worstA',[('A',med('worst'))])
