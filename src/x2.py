from p2 import *
old={'rural1':1.07,'rural2':.74,'rural3':.81,'semiurb4':.76,'semiurb5':.72,'urban6':.96}   # Table 2 snapshot, none, voltage only
oldS={'rural1':2.06,'rural2':1.17,'rural3':1.22,'semiurb4':1.35,'semiurb5':1.18,'urban6':1.59}
rows=[]
for nm in GRIDS:
    g=Grid(nm); pk=g.pvprof.max(); W=np.full((len(g.lbus),3),1/3)
    r=dict(grid=nm,peak=round(float(pk),3),snap95_Vonly=snapshot_hc(g,.95,thermal=False),old_table2_snap=old[nm],snap_peak_Vonly=snapshot_hc(g,pk,thermal=False),strict_Vonly_old=oldS[nm],snap95_VT=snapshot_hc(g,.95),snap_peak_VT=snapshot_hc(g,pk))
    r['ratio_snap95_to_strict']=r['snap95_Vonly']/oldS[nm]; r['ratio_snappeak_to_strict']=r['snap_peak_Vonly']/oldS[nm]; rows.append(r)
d=pd.DataFrame(rows); d.to_csv('x2_snapshot.csv',index=False); print(d.round(3).to_string(index=False))
