# Clean-start rerun summary (20 Dec 2026)
Environment: fresh working copy of the repository (kernels recompiled, Python 3.12, pinned libraries in requirements.txt, 2 CPU cores). The rerun was started by the AI assistant in its sandbox, not by the author on his own computer.
| Step | Script | Rows/cases | Comparison with archived results |
|---|---|---|---|
| pandapower validation | val.py | 6 grids | same max error (1.7e-5 pu) |
| Balanced hosting capacity | main.py | 144 + 72 | identical (max abs diff 0) |
| Inverter rating variants | x1.py | 264 | identical |
| ILR 1.1/1.2/1.3 | s4_ilr.py | 198 | identical |
| Zero-sequence envelope | s4_zs.py | 540 | identical |
| Realism checks | x7.py | 360 | identical |
| Screening vs exact full year | x6.py | 48 | identical; screened == exact in all 48 |
| OpenDSS Volt-VAR check | x3.py | 18 steps | identical to archive (dP up to 2% of rating, in rural1 and semiurb4) |
| OpenDSS, corrected P expectation | x3b.py | 18 steps, six grids | dP <= 1.0e-5 of rating in all 18 steps; dV 1.6e-6 pu, dQ 5.6e-5 |
| Unbalance diagnostic | diag_vuf.py | 36 cases | identical |
| Snapshot | x2.py | 6 grids | identical |
Not rerun: exp3.py/anal3.py (earlier experiments with nameplate-rated inverters in `results/main/u_*.csv`, superseded by the stage-4 scripts) and the earlier phase-selection experiment (not in the paper).
