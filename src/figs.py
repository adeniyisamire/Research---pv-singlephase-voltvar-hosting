import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from core import GRIDS
plt.rcParams.update({'font.size':8,'font.family':'serif','axes.spines.top':False,'axes.spines.right':False})
H=pd.read_csv('hc_all.csv'); U=pd.read_csv('unbalanced_all.csv'); D=pd.read_csv('phase_all.csv'); R=pd.read_csv('phase_summary.csv')
# Fig 1 workflow
fig,ax=plt.subplots(figsize=(3.5,2.6)); ax.axis('off')
boxes=[('SimBench LV grid\n+ 1-year profiles',.5,.92),('Allocate PV per\nload point, phase rule',.5,.72),('Three-phase power flow\n+ Volt-VAR (C kernel)',.5,.52),('Limits: V ≤ 1.05 pu,\nthermal ≤ 100%',.5,.32),('Bisection → hosting\ncapacity α',.5,.12)]
for t,x,y in boxes:
    ax.add_patch(FancyBboxPatch((x-.38,y-.07),.76,.14,boxstyle='round,pad=0.01',fc='#eef3f8',ec='#456'));ax.text(x,y,t,ha='center',va='center',fontsize=7)
for y in (.85,.65,.45,.25): ax.annotate('',xy=(.5,y-.0),xytext=(.5,y+.06),arrowprops=dict(arrowstyle='->',color='#456'))
ax.set_xlim(0,1);ax.set_ylim(0,1);plt.savefig('paper/figs/fig_workflow.pdf',bbox_inches='tight');plt.close()
# Fig 2 balanced vs single-phase
h=lambda g,m:H[(H.grid==g)&(H.control==m)&(H.rule=='strict')&H.thermal].hc.iloc[0]
mc=U[U.exp=='mc']; med=lambda g,v:mc[(mc.grid==g)&(mc.vv==v)].hc.median()
x=np.arange(6); w=.2; fig,ax=plt.subplots(figsize=(3.5,2.3))
for i,(lab,vals) in enumerate([('Balanced, none',[h(g,'none') for g in GRIDS]),('Balanced, Volt-VAR',[h(g,'vv') for g in GRIDS]),('Single-phase, none',[med(g,0) for g in GRIDS]),('Single-phase, Volt-VAR',[med(g,1) for g in GRIDS])]):
    ax.bar(x+(i-1.5)*w,vals,w,label=lab)
ax.set_xticks(x,GRIDS,rotation=30);ax.set_ylabel('Hosting capacity α');ax.legend(fontsize=6,frameon=False,ncol=2);plt.tight_layout();plt.savefig('paper/figs/fig_balanced_vs_single.pdf');plt.close()
# Fig 3 rules
fig,axs=plt.subplots(1,2,figsize=(7.1,2.3),sharey=True)
for a,lc,t in zip(axs,['balanced','single'],['Balanced household loads','Single-phase household loads']):
    for i,r in enumerate(['roundrobin','capacity','volt1','volt20','model']):
        d=R[(R.load==lc)&(R.rule==r)].set_index('grid').loc[GRIDS]
        a.bar(np.arange(6)+(i-2)*.16,d.gain_pct,.16,yerr=[d.gain_pct-d.ci_lo,d.ci_hi-d.gain_pct],capsize=1,label={'roundrobin':'Round robin','capacity':'Feeder capacity balance','volt1':'1 voltage reading','volt20':'20 readings avg','model':'Network model'}[r])
    a.axhline(0,color='k',lw=.5);a.set_xticks(range(6),GRIDS,rotation=30);a.set_title(t,fontsize=8)
axs[0].set_ylabel('Median gain in α over random phase (%)');axs[0].legend(fontsize=6,frameon=False,ncol=2);plt.tight_layout();plt.savefig('paper/figs/fig_rules.pdf');plt.close()
# Fig 4 sensitivity
M=D[(D.exp=='main')&(D.load=='balanced')&(D.seed<10)]; rows=[]
for g in GRIDS:
    rnd=M[(M.grid==g)&(M.rule=='random')].set_index('seed').hc_none
    f=lambda s:float((100*(s.set_index('seed').hc_none/rnd.loc[s.seed]-1)).median())
    r={'Z0/Z1 = 1':f(D[(D.grid==g)&(D.exp=='k0')&(D.rule=='volt20')&(D.k0==1)]),'Z0/Z1 = 4 (base)':f(M[(M.grid==g)&(M.rule=='volt20')]),'Z0/Z1 = 6':f(D[(D.grid==g)&(D.exp=='k0')&(D.rule=='volt20')&(D.k0==6)]),
       'noise 0.2% (base)':f(M[(M.grid==g)&(M.rule=='volt1')]),'noise 1%':f(D[(D.grid==g)&(D.exp=='noise')&(D.rule=='volt1')&(D.noise==.01)]),'design α 0.4':f(D[(D.grid==g)&(D.exp=='aref')&(D.aref==.4)]),'design α 1.5':f(D[(D.grid==g)&(D.exp=='aref')&(D.aref==1.5)])}
    rows.append(r)
S=pd.DataFrame(rows,index=GRIDS); S.to_csv('phase_sens_paired.csv'); print(S.round(0))
fig,ax=plt.subplots(figsize=(3.5,2.4)); im=ax.imshow(S.T.values,cmap='Blues',vmin=0,vmax=80,aspect='auto')
ax.set_xticks(range(6),GRIDS,rotation=30);ax.set_yticks(range(len(S.columns)),S.columns,fontsize=6.5)
for i in range(S.shape[1]):
    for j in range(6): ax.text(j,i,f'{S.T.values[i,j]:.0f}',ha='center',va='center',fontsize=6.5)
plt.tight_layout();plt.savefig('paper/figs/fig_sens.pdf');plt.close()
