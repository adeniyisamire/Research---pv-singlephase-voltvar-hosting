import pandas as pd, numpy as np
from scipy.stats import wilcoxon
from core import GRIDS
D=pd.concat([pd.read_csv(f'ph_{g}.csv') for g in GRIDS]); D.to_csv('phase_all.csv',index=False)
rng=np.random.default_rng(0)
def boot(x): return np.percentile([np.median(rng.choice(x,len(x))) for _ in range(4000)],[2.5,97.5])
M=D[D.exp=='main']; out=[]
for lc in ['balanced','single']:
  for g in GRIDS:
    d=M[(M.grid==g)&(M.load==lc)].pivot(index='seed',columns='rule',values='hc_none'); v=M[(M.grid==g)&(M.load==lc)].pivot(index='seed',columns='rule',values='hc_vv')
    for rule in ['roundrobin','capacity','volt1','volt20','model']:
        r=100*(d[rule]/d['random']-1); rv=100*(v[rule]/v['random']-1)
        try: p=wilcoxon(d[rule]-d['random']).pvalue
        except: p=np.nan
        ci=boot(r.values)
        out.append(dict(load=lc,grid=g,rule=rule,med_none=d[rule].median(),med_random=d['random'].median(),gain_pct=r.median(),ci_lo=ci[0],ci_hi=ci[1],frac_better=(r>0).mean(),p=p,gain_vv_pct=rv.median()))
R=pd.DataFrame(out); R.to_csv('phase_summary.csv',index=False)
pd.set_option('display.width',250)
print(R.pivot_table(index=['load','grid'],columns='rule',values='gain_pct').round(0).to_string())
print(R[R.rule=='volt1'][['load','grid','med_random','med_none','gain_pct','ci_lo','ci_hi','frac_better','p']].round(3).to_string(index=False))
# share of the model rule's improvement captured by local voltage rules
for lc in ['balanced','single']:
  for rule in ['volt1','volt20','capacity','roundrobin']:
    c=[]
    for g in GRIDS:
        d=M[(M.grid==g)&(M.load==lc)].pivot(index='seed',columns='rule',values='hc_none')
        c.append(((d[rule]-d['random']).median())/max(((d['model']-d['random']).median()),1e-9))
    print(lc,rule,'share of model gain per grid',np.round(c,2))
# volt1 vs capacity paired
for lc in ['balanced','single']:
    for g in GRIDS:
        d=M[(M.grid==g)&(M.load==lc)].pivot(index='seed',columns='rule',values='hc_none'); r=100*(d['volt1']/d['capacity']-1)
        print(lc,g,'volt1 vs capacity median %',round(r.median(),1),'frac volt1>capacity',round((r>0).mean(),2))
# sensitivity
S=D[D.exp!='main']
print(S.groupby(['exp','grid','rule','aref','noise','k0']).hc_none.median().round(2).unstack('grid').to_string())
