# Scientific change log (revised manuscript vs. draft revision 12)
Original draft kept intact: RESEARCH_PAPER.md (archive root) and the live document revision 12. Nothing was overwritten. Data for every row: see the file named.
Research question and title: UNCHANGED.

| # | Original statement | Revised statement | Reason | Evidence file |
|---|---|---|---|---|
|1|Volt-VAR median gain 40-71% (single-phase, nameplate-rated inverters)|29-48% at base case ILR 1.2; 21-64% across ratings|Inverters were rated at array nameplate while solar output peaks at 0.60-0.63 of it; this inflated reactive capability|stage4/s4_ilr.csv, data/results_phase2/x1_rating.csv|
|2|Inverter rating = nameplate (not discussed)|Base case ILR 1.2 with stated sensitivity (ILR 1.0-1.3, 1.2x and 1.0x peak)|Rating choice must be justified by engineering meaning, not by effect size; evidence for ILR is installer guidance only|Stage A report|
|3|Balanced-model Volt-VAR gain -3% to +59%|-3% to +60% at ILR 1.2|Recomputed at base rating|stage4/s4_ilr.csv|
|4|Snapshot is 34-48% below the full year|Snapshot at the real solar peak is 1-18% conservative; the 95% level exceeded the real peak|Confounded comparison|data/results_phase2/x2_snapshot.csv|
|5|Volt-Watt gave identical results|Statement removed|Artifact of the metrics (the 1.06 pu start is above the 1.05 pu limit counted), not a finding|-|
|6|Reference [29] gave Volt-VAR settings 'matching' the study|Described as a conservation-voltage-reduction study whose Volt-VAR points are used; Volt-Watt settings differ; standard's table not accessed|Poster read in full|REFERENCE_VERIFICATION.md|
|7|Single-phase cuts no-control capacity by 40-64%|40-65% at base Z0; 17-73% across the zero-sequence range|Zero-sequence not verified|stage4/s4_zs.csv|
|8|Controlled single-phase capacity stays below the balanced no-control value|True at Z0=4Z1; reaches or exceeds it at low ratios in four of six grids|Not robust to zero-sequence assumption|stage4/s4_zs.csv|
|9|Z0=4Z1 'assumed'|Derived for equal-section four-core cable with neutral as only return (numerically checked); still an assumption, not data|First-principles derivation added|Stage A report; stage4/s4_cable_types.csv|
|10|Zero-sequence sensitivity 1,4,8|9 combinations, R0/R1 1.5-7, X0/X1 2-6, 5 draws|Defensible envelope from derivation|stage4/s4_zs.csv|
|11|OpenDSS check 'not done'|Native OpenDSS InvControl comparison at 18 steps: dV<=1.6e-6 pu, dQ<=5.6e-5 of rating; active power up to 2% of rating in two steps (unexplained)|Executed in Phase 2|data/results_phase2/x3_opendss_all.csv|
|12|Screening of time steps unverified (2/16 earlier mismatches at 200 steps)|400 steps; exact full-year match in 48/48 cases|Executed|data/results_phase2/x6_exact.csv|
|13|Unbalance limit: 20 draws, nameplate rating|10 draws x 6 grids at ILR 1.2: no capacity changed in 120 draw-results|Redone at base case|stage4/s4_real.csv|
|14|Realism not tested|Added 4.6 kW array cap (assumed) and single-phase household loads; gain positive (lowest draw 4.6%)|Audit issue 4|stage4/s4_real.csv|
|15|Phase-selection component (E8) reserved for the paper|Removed from manuscript|Prior art exists ([9] and others); novelty cannot be claimed; needs its own review and rerun at corrected rating|Stage A report|
|16|29 references|14 references, all verified to exist; 3 read in full|Unverified references removed rather than kept|REFERENCE_VERIFICATION.md|
|17|Tables for fixed-power-factor, loss, random-siting, 95% rule, balanced thermal sensitivity (rev 12)|Not carried into this manuscript|Based on nameplate rating; not re-run at base case. Preserved in archive (data/results, RESEARCH_PAPER.md)|-|
|18|Abstract/conclusion wording|Rewritten to match; limitations expanded|-|-|

## Errors found in own code during this phase
- New snapshot function first scaled loads three times too large (per-phase per-unit error). Caught because it did not reproduce earlier values; fixed; now matches.
- x2_snapshot.csv column 'strict_Vonly_old' holds hard-coded values copied from the earlier balanced run; replace by reading hc_all.csv in a future cleanup.
- Earlier figure fig_sens.pdf used the wrong baseline for its impedance rows and is not used.
## Known inconsistencies kept visible
- The monotonicity scan and the exact-screening check were run at earlier rating settings (nameplate and 1.0x peak).
- The zero-sequence study uses 5 draws (preregistered 10).
