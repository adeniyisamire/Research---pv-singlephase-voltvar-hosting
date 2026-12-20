from phase import *
rows=[]
for nm in ['rural1','semiurb4']:
    a=Case3(nm,200); b=Case3(nm,full=True)
    for seed in (0,1):
        for rule in ('random','volt1'):
            P,Q=loads3(a,'single',seed); W=assign(a,rule,seed,P,Q)
            for vv in (False,True):
                x=hc(a,W,P,Q,vv); y=hc(b,W,P,Q,vv); rows.append((nm,seed,rule,vv,round(x,4),round(y,4)))
                print(rows[-1],flush=True)
pd.DataFrame(rows,columns=['grid','seed','rule','vv','screened','full_year']).to_csv('screen8.csv',index=False)
