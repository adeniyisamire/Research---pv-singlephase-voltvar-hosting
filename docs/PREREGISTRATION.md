# Phase 2 analysis plan (written BEFORE the Phase 2 runs; 2026-12-18)
Author (per user): Samuel I. Adeniyi. Affiliation, ORCID, funding: not provided.
All runs: seeds 0-9 (10 draws per grid), six SimBench grids, voltage <= 1.05 pu and thermal <= 100%, strict rule, base upstream 1.025 pu unless stated. Medians of paired ratios with bootstrap 95% CI over draws. No p-values. Draw count fixed in advance.
H1 inverter rating: with inverter apparent power = 1.0 x peak solar output, the median Volt-VAR gain (single-phase, balanced loads) is smaller than at nameplate rating in >= 5 of 6 grids and still > 0 in >= 4 of 6. If gain <= 0 in >= 3 grids the headline Volt-VAR claim is withdrawn.
H2 snapshot: a snapshot with solar at the profile peak gives hosting capacity within 15% of the strict full-year value in >= 4 of 6 grids. If so, the earlier 34-48% gap was a level artifact.
H3 zero-sequence: median Volt-VAR gain stays > 0 in every grid for R0/R1 and X0/X1 each in {1,2,4,8}. Otherwise report which combinations fail.
H4 realism: with single-phase inverters capped at 4.6 kVA (assumed value, unverified) or with single-phase household loads, the median gain stays > 0 in every grid.
H5 screening: 400-step screened capacity is within 5% of exact full-year capacity in >= 90% of checked cases (checked cases: 2 draws per grid, both control modes).
H6 native Volt-VAR: OpenDSS InvControl vs the study's solver: voltages within 0.001 pu and inverter reactive power within 5% of rating at converged state.
Departures from this plan will be listed in the report.
